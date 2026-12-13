"""WHO HOLDS A LAST-INCH FOLLOW-UP (issues #1041 and #560, first slice;
delegated decision DD-001).

A follow-up (`spine.restore_reach_tasks`) is a person the machine did not
reach. Before this module the escalations read named only the notice's owner,
and on a routed notice that is a duty seat of the campus graph, a rota nobody
can sign in as (0032: "SEATS, NOT PEOPLE"). DD-001: each follow-up names one
console seat that can sign in, resolved from whoever holds the owning duty at
that moment, with the on-call seat as the fallback.

**THE ORDER (one statement, `_HOLDER`, as `appeal.py::_route` reads its own):**
the card's live assignee on a card that is not closed (basis
`card_assignee`); the notice's owner when it is itself a console seat (a
correction's authorizer; `notice_owner`); the on-call contact
(`on_call_contact`); the roster's backup at its current revision
(`on_call_backup`); the campus-wide on-call grant, then the approver grant,
by handle (`campus_on_call`, `campus_approver`). Each an ACTIVE seat of this
campus and never a shield seat (`roles.SHIELD_SEATS`). Nobody resolves: the
row is still written, holder NULL, basis `none`, and a later beat names one.

**THE WINDOW (`ack_window`)** is the routing policy's own, in whole minutes:
the tightest `governed_by` policy of the notice's owner in the graph release in
force at the moment of naming. For urgency class u it is the minimum, over every
governing policy and over u and every less urgent class, of the policy's named
`ack_minutes` (clamped by `sla_minutes` so `ack <= sla`, with absent or empty
`sla_minutes={}` non-fatal for `ack_minutes`-only policies), else routing's
`_UNGOVERNED_ACK`. So a more urgent notice never gets a longer window, a looser
policy never hides a tighter one, and no number is invented. Anything unreadable
gives the fallback.

**THE DEADLINE** is the earlier of the follow-up's opening plus the window and
every earlier holding's deadline: a later naming never extends the clock.

This module pages nobody, records no acknowledgement and seals nothing of its
own; the opener carries the first holding in its `restore_reach.opened` seal.
A holding names a seat; it does not establish that the seat was told.
"""
from __future__ import annotations

import logging

from packages.spine.roles import CAMPUS_WIDE_SEATS, SHIELD_SEATS
from packages.spine.route.resolve import (
    _UNGOVERNED_ACK, _one_hop, _positive_minutes, _release_in_force,
    routing_edge_types)
from packages.spine.tenancy import assert_session_tenant

_LOG = logging.getLogger(__name__)

#: The notice urgency classes (0075's CHECK), least urgent first.
URGENCY_ORDER = ("routine", "elevated", "urgent", "critical")

#: The fallback window in whole minutes: routing's own, never a new number.
_FALLBACK_MINUTES = int(_UNGOVERNED_ACK.total_seconds() // 60)

#: A holding's seat that may hold it NOW: `h` is the holding, the campus
#: parameter is `%(t)s`. Both reads (escalations, dispatch) serve the holder
#: through this one rule, so a seat that left or became a shield seat holds
#: nothing on either.
SEAT_HOLDS = (
    "(h.holder_ref IS NOT NULL AND EXISTS (SELECT 1 FROM spine.operators o "
    "WHERE o.tenant_id = h.tenant_id AND o.handle = h.holder_ref "
    "AND o.active) AND h.holder_ref NOT IN (" + SHIELD_SEATS + "))")

_HOLDER = (
    "WITH seat AS ("
    "  SELECT 0 AS step, 0 AS rank, a.assignee_ref AS ref, "
    "         'card_assignee' AS basis "
    "  FROM spine.notices n "
    "  JOIN spine.assignment_states a ON a.tenant_id = n.tenant_id "
    "   AND a.card_id = n.card_id "
    "  JOIN spine.cards c ON c.tenant_id = a.tenant_id "
    "   AND c.card_id = a.card_id "
    "  WHERE n.tenant_id = %(t)s AND n.notice_id = %(n)s "
    "  AND a.state IN ('assigned', 'assignee_acknowledged') "
    "  AND c.base NOT IN ('resolved', 'closed_unverified', "
    "                     'closed_not_campus', 'merged') "
    "  UNION ALL SELECT 1, 0, n.owner_ref, 'notice_owner' "
    "  FROM spine.notices n WHERE n.tenant_id = %(t)s AND n.notice_id = %(n)s "
    "  UNION ALL SELECT 2, 0, k.contact_ref, 'on_call_contact' "
    "  FROM spine.oncall_contacts k WHERE k.tenant_id = %(t)s "
    "  UNION ALL SELECT 3, 0, b.seat_ref, 'on_call_backup' "
    "  FROM spine.oncall_roster b WHERE b.tenant_id = %(t)s "
    "  AND b.slot = 'backup' "
    "  AND b.revision = (SELECT max(m.revision) FROM spine.oncall_roster m "
    "    WHERE m.tenant_id = %(t)s) "
    "  UNION ALL SELECT 4, w.rank, w.handle, "
    "         CASE w.rank WHEN 0 THEN 'campus_on_call' "
    "                     ELSE 'campus_approver' END "
    "  FROM (" + CAMPUS_WIDE_SEATS + ") w) "
    "SELECT o.handle, seat.basis FROM seat JOIN spine.operators o "
    "  ON o.tenant_id = %(t)s AND o.handle = seat.ref AND o.active "
    "WHERE o.handle NOT IN (" + SHIELD_SEATS + ") "
    "ORDER BY seat.step, seat.rank, seat.ref LIMIT 1")


def resolve_holder(cur, *, tenant_id: str,
                   notice_id: str) -> tuple[str | None, str]:
    """`(handle, basis)` of the seat that holds a follow-up on `notice_id`
    now, or `(None, 'none')` when no seat resolves."""
    cur.execute(_HOLDER, {"t": tenant_id, "n": notice_id})
    row = cur.fetchone()
    return (row[0], row[1]) if row else (None, "none")


def _named(value) -> int | None:
    """A policy's number for a class, when it is one a window can be: a
    whole number of minutes in the schema's bounds. Anything else is not
    named, and the class takes the fallback."""
    if type(value) is int and 1 <= value <= 1440:
        return value
    return None


def _policy_window(attrs, *, urgency: str,
                   classes: tuple[str, ...] | None) -> tuple[int, list[int]]:
    """Compute `(window, named)` for one policy's `attrs` at `urgency`.

    Honours both `ack_minutes` and `sla_minutes` (keeping `ack <= sla`, p14),
    monotonicity across `classes` (p15), and tight-policy clamping on
    unrecognized urgencies (p16). Absent or empty `sla_minutes={}` stays
    non-fatal for `ack_minutes`-only policies; a non-dict `sla_minutes` or a
    non-empty `sla_minutes` dict with missing/invalid values on an evaluated
    band fails tight to `_FALLBACK_MINUTES` without loosening a tighter valid
    clock. `named` lists every valid policy-named whole-minute value (`<= 1440`)
    that may legitimately be credited to this policy when `window in named`.
    """
    if not isinstance(attrs, dict):
        return _FALLBACK_MINUTES, []
    ack_map = attrs.get("ack_minutes")
    ack_dict = ack_map if isinstance(ack_map, dict) else {}
    has_sla_key = "sla_minutes" in attrs
    raw_sla = attrs.get("sla_minutes")
    sla_optional = (not has_sla_key) or (type(raw_sla) is dict and not raw_sla)
    sla_malformed = (not sla_optional) and not isinstance(raw_sla, dict)
    sla_dict = raw_sla if isinstance(raw_sla, dict) else {}

    if classes is None:
        tight: list[int] = []
        for v in ack_dict.values():
            m = _named(v)
            if m is not None and m < _FALLBACK_MINUTES:
                tight.append(m)
        for v in sla_dict.values():
            m = _positive_minutes(v)
            if m is not None and m < _FALLBACK_MINUTES:
                tight.append(m)
        if tight:
            return min(tight), tight
        return _FALLBACK_MINUTES, []

    has_normal = ("normal" in ack_dict) or ("normal" in sla_dict)
    if urgency == "normal":
        bands = ["normal" if has_normal else "routine"]
    else:
        bands = list(classes)
        if (urgency in ("urgent", "critical")
                and has_normal and "normal" not in bands):
            bands.append("normal")

    named: list[int] = []
    candidates: list[int] = []
    for c in bands:
        ack_val = _named(ack_dict.get(c))
        if sla_optional:
            if ack_val is not None:
                named.append(ack_val)
                candidates.append(ack_val)
            else:
                candidates.append(_FALLBACK_MINUTES)
            continue
        if sla_malformed:
            if ack_val is not None and ack_val < _FALLBACK_MINUTES:
                named.append(ack_val)
                candidates.append(ack_val)
            else:
                candidates.append(_FALLBACK_MINUTES)
            continue
        sla_val = _positive_minutes(sla_dict.get(c))
        if ack_val is not None and sla_val is not None:
            eff = min(ack_val, sla_val)
            named.append(eff)
            candidates.append(eff)
        else:
            tight_axis = [
                v for v in (ack_val, sla_val)
                if v is not None and v < _FALLBACK_MINUTES
            ]
            if tight_axis:
                eff = min(tight_axis)
                named.append(eff)
                candidates.append(eff)
            else:
                candidates.append(_FALLBACK_MINUTES)
    return min(candidates), named


def ack_window(conn, cur, *, tenant_id: str, owner_ref: str | None,
               urgency: str | None) -> tuple[int, str, str | None]:
    """`(minutes, window_source, window_policy)` for a notice owned by
    `owner_ref` at `urgency`, from the release in force now. When multiple
    `governed_by` policies govern `owner_ref`, the tightest (minimum) window
    across all of them wins (ties prefer an explicit policy over the
    ungoverned fallback, then lexicographically smallest policy id). The
    graph is read inside its own savepoint, so a failure reading it gives the
    fallback and leaves the caller's transaction usable."""
    fallback = (_FALLBACK_MINUTES, "ungoverned", None)
    if urgency not in URGENCY_ORDER or owner_ref is None:
        if owner_ref is None or urgency is None:
            return fallback
    try:
        with conn.transaction():
            release_id, ontology = _release_in_force(cur, tenant_id)
            walkable = routing_edge_types(cur, ontology)
            policies = _one_hop(cur, release_id, owner_ref, "governed_by",
                                walkable, [])
            if not policies:
                return fallback
            policy_list = ((policies,) if isinstance(policies, str)
                           else tuple(policies))
            cur.execute(
                "SELECT node_id, attrs FROM graph.nodes "
                "WHERE tenant_id = %s AND release_id = %s "
                "AND node_id = ANY(%s) ORDER BY node_id",
                (tenant_id, release_id, list(policy_list)))
            rows = cur.fetchall()
    except Exception:  # noqa: BLE001 — the window falls back, never fails
        _LOG.warning("last-inch window: the graph could not be read; the "
                     "fallback window applies")
        return fallback
    if urgency in URGENCY_ORDER or urgency is None:
        classes: tuple[str, ...] | None = URGENCY_ORDER[
            :URGENCY_ORDER.index(urgency) + 1]
    elif urgency == "normal":
        classes = ("normal",)
    elif urgency == "emergency":
        classes = (*URGENCY_ORDER[:3], "normal", "emergency")
    else:
        classes = None
    attrs_by_id = {node_id: attrs for node_id, attrs in rows}
    best: tuple[int, str, str | None] | None = None
    best_key: tuple[int, int, str] | None = None
    for policy in sorted(policy_list):
        window, named = _policy_window(
            attrs_by_id.get(policy), urgency=urgency, classes=classes)
        if window in named:
            cand = (window, "policy", policy)
            key = (window, 0, policy)
        else:
            cand = fallback
            key = (window, 1, "")
        if best_key is None or key < best_key:
            best, best_key = cand, key
    return best if best is not None else fallback


_INSERT = (
    "INSERT INTO spine.last_inch_holders (tenant_id, task_id, holder_ref, "
    "basis, ack_window_minutes, window_source, window_policy, ack_deadline, "
    "from_holding) "
    "SELECT t.tenant_id, t.task_id, %(h)s, %(b)s, %(w)s, %(src)s, %(pol)s, "
    "  LEAST(t.opened_at + %(w)s * interval '1 minute', "
    "        (SELECT min(p.ack_deadline) FROM spine.last_inch_holders p "
    "          WHERE p.tenant_id = t.tenant_id AND p.task_id = t.task_id)), "
    "  %(from)s "
    "FROM spine.restore_reach_tasks t "
    "WHERE t.tenant_id = %(t)s AND t.task_id = %(task)s "
    "ON CONFLICT (tenant_id, task_id) WHERE ended_at IS NULL DO NOTHING "
    "RETURNING holding_id, holder_ref, basis, ack_window_minutes, "
    "  ack_deadline")


def hold(conn, cur, *, tenant_id: str, task_id: str, notice_id: str,
         from_holding: str | None = None) -> dict | None:
    """Write the holding of follow-up `task_id` in the caller's transaction
    (the caller holds the notice's lock). Returns the seal's four facts plus
    the holding's id, or None when a live holding already stood."""
    holder, basis = resolve_holder(cur, tenant_id=tenant_id,
                                   notice_id=notice_id)
    cur.execute("SELECT owner_ref, urgency FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tenant_id, notice_id))
    notice = cur.fetchone()
    owner, urgency = notice if notice else (None, None)
    window, source, policy = ack_window(conn, cur, tenant_id=tenant_id,
                                        owner_ref=owner, urgency=urgency)
    cur.execute(_INSERT, {"t": tenant_id, "task": task_id, "h": holder,
                          "b": basis, "w": window, "src": source,
                          "pol": policy, "from": from_holding})
    row = cur.fetchone()
    if row is None:
        return None
    holding_id, holder_ref, basis, minutes, deadline = row
    return {"holding_id": str(holding_id), "holder": holder_ref,
            "basis": basis, "ack_window_minutes": minutes,
            "ack_deadline": deadline.isoformat()}


#: The open follow-ups that need naming: no live holding, a live `none`
#: holding, or a live holding whose seat no longer holds (`SEAT_HOLDS`).
_UNHELD = (
    "SELECT t.task_id, t.notice_id FROM spine.restore_reach_tasks t "
    "LEFT JOIN spine.last_inch_holders h ON h.tenant_id = t.tenant_id "
    " AND h.task_id = t.task_id AND h.ended_at IS NULL "
    "WHERE t.tenant_id = %(t)s AND t.resolved_at IS NULL "
    "AND (%(n)s::uuid IS NULL OR t.notice_id = %(n)s::uuid) "
    "AND (h.holding_id IS NULL OR h.basis = 'none' OR NOT " + SEAT_HOLDS
    + ") ORDER BY t.opened_at, t.task_id")

#: The same question for one follow-up, asked again under its notice's lock.
_LIVE = (
    "SELECT t.resolved_at IS NULL, h.holding_id, h.basis, " + SEAT_HOLDS
    + " FROM spine.restore_reach_tasks t "
    "LEFT JOIN spine.last_inch_holders h ON h.tenant_id = t.tenant_id "
    " AND h.task_id = t.task_id AND h.ended_at IS NULL "
    "WHERE t.tenant_id = %(t)s AND t.task_id = %(task)s")


def hold_unheld(conn, *, tenant_id: str,
                notice_id: str | None = None) -> None:
    """Name a seat for every open follow-up (of `notice_id`, when given)
    that nobody holds: no live holding, a live `none` holding, or a holder
    who has left or is now a shield seat. One transaction per follow-up,
    under its notice's lock, re-read after the lock. When the resolver now
    gives a different seat, the live row is ended (`named` for a `none`
    row, `holder_left` for a departed seat) and the new one points back at
    it. Still nobody over a live `none` row: nothing is written. A failure
    on one follow-up is logged by notice id and the rest go on; this never
    raises into the beat. Requires an idle AUTOCOMMIT connection."""
    try:
        with conn.cursor() as cur:
            # a set from a tenant-scoped table: the session must see this
            # campus, or an empty answer would read as nothing unheld
            assert_session_tenant(cur, tenant_id)
            cur.execute(_UNHELD, {"t": tenant_id, "n": notice_id})
            unheld = cur.fetchall()
    except Exception:  # noqa: BLE001 — never the beat
        _LOG.warning("last-inch naming: the unheld follow-ups could not be "
                     "read")
        return
    for task_id, task_notice in unheld:
        try:
            with conn.transaction(), conn.cursor() as cur:
                cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
                cur.execute(
                    "SELECT notice_id FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "FOR NO KEY UPDATE", (tenant_id, task_notice))
                cur.fetchone()
                cur.execute(_LIVE, {"t": tenant_id, "task": task_id})
                row = cur.fetchone()
                if row is None or not row[0]:
                    continue
                _, live_id, live_basis, holds = row
                if live_id is not None and live_basis != "none" and holds:
                    continue
                holder, _ = resolve_holder(cur, tenant_id=tenant_id,
                                           notice_id=str(task_notice))
                if holder is None and live_basis == "none":
                    continue
                if live_id is not None:
                    cur.execute(
                        "UPDATE spine.last_inch_holders SET ended_at = now(), "
                        "ended_reason = %s WHERE tenant_id = %s "
                        "AND holding_id = %s AND ended_at IS NULL",
                        ("named" if live_basis == "none" else "holder_left",
                         tenant_id, live_id))
                hold(conn, cur, tenant_id=tenant_id, task_id=str(task_id),
                     notice_id=str(task_notice),
                     from_holding=None if live_id is None else str(live_id))
        except Exception:  # noqa: BLE001 — one follow-up, never the beat
            _LOG.warning("last-inch naming failed for a follow-up on notice "
                         "%s", task_notice)
