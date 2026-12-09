"""Who holds a role on a campus: the one reader of `spine.operator_roles`.

The table is migration 0137's, and on the fictional campus its rows are the
registry `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md` (the founder's ruling 259
of 2026-10-13, class 5). ARCHITECTURE §7.1: "Every acting human maps to a
tenant named-humans registry entry … approvals and appeals resolve to these,
by construction", with roles "scoped by zone/building where the graph says
so". A grant names a seat of `spine.operators`; a seat that has left
(`active` false, 0092) holds nothing.

**Who will call it, and for what (no caller is wired in this unit, REG-1):**
  - AC-2's cure 5: `notify/compose.py::record_approval` trusts its
    `approver_ref` argument for every caller but the console; it will ask
    `holds(..., role="approver", zone=<the card's zone>)` and refuse an
    approval by a seat that holds no approval right there.
  - AC-16's fork F-2 (ARCHITECTURE §7.1, "only the tenant's designated shield
    officer resolves them"): the shield resolution will ask
    `holders(..., role="shield_officer")`, then `"shield_backup"` when the
    officer's seat has left.

**Zones are read literally.** A campus-wide grant (NULL zone) answers for
every zone and for `zone=None`; a zoned grant answers for its own zone only.
ponytail: containment is not walked (a grant on `zone-north` does not answer
for `bldg-aspen` inside it); the caller resolves a card's zone. Upgrade: walk
the graph's `contains` edges here if a consumer needs it.

**For AC-2's cure-5 brief (round 2, door 5107's A2).** A card located at a
space, an entrance or an asset carries none of the four zone and building
nodes the registry grants, so a zoned approver is refused on it (fail
closed). Either the caller resolves the card's place to its nearest ancestor
zone or building node and asks for that, or this reader walks `contains`.
Which one is the hand's to choose at AC-2's round; nothing here chooses it.

(2026-11-22, issue #651: ~~"no caller is wired in this unit"~~: the appeal's
routing is its first caller. `appeal.py` reads `CAMPUS_WIDE_SEATS` and
`SHIELD_SEATS` below inside its own routing statement: after the on-call
contact and the roster's backup, a member's contest reaches the seats this
registry names campus-wide, the on-call role before the approval right, by
handle, and never a shield seat.)
"""
from __future__ import annotations

from packages.spine.tenancy import assert_session_tenant

#: 0137's `operator_roles_role_is_known`, the same four words: a role outside
#: them is refused on read as the CHECK refuses it on write, so a caller's
#: typo never reads as "nobody holds it" (round 2, door 5107's A4).
_ROLES = ("approver", "shield_officer", "shield_backup", "on_call")

_HOLDS = (
    "FROM spine.operator_roles r JOIN spine.operators o "
    "ON o.tenant_id = r.tenant_id AND o.handle = r.handle "
    "WHERE r.tenant_id = %(t)s AND o.tenant_id = %(t)s AND r.role = %(r)s "
    "AND o.active AND (r.zone IS NULL OR r.zone = %(z)s)")


#: The seats this registry names CAMPUS-WIDE that can hold a member's appeal
#: (issue #651), as a subquery of `(rank, handle)` over `%(t)s`: the on-call
#: role (rank 0) before the approval right (rank 1); the caller orders by
#: rank, then handle, and joins `spine.operators` for an active seat. It is
#: a fragment, not a function, because the appeal's routing reads it in ONE
#: statement with the rest of its order and with the seats she contests.
CAMPUS_WIDE_SEATS = (
    "SELECT CASE r.role WHEN 'on_call' THEN 0 ELSE 1 END AS rank, r.handle "
    "FROM spine.operator_roles r WHERE r.tenant_id = %(t)s "
    "AND r.zone IS NULL AND r.role IN ('on_call', 'approver')")

#: The shield seats (AC-16, #596; ruling 140): outside the dispatch and
#: approval chain, so an appeal is never routed to one (issue #651). A
#: subquery of `handle` over `%(t)s`.
SHIELD_SEATS = (
    "SELECT r.handle FROM spine.operator_roles r WHERE r.tenant_id = %(t)s "
    "AND r.role IN ('shield_officer', 'shield_backup')")


def _known(role: str) -> None:
    if role not in _ROLES:
        raise ValueError(f"{role!r} is not one of the four roles {_ROLES}: "
                         "an unknown role is refused, never answered as "
                         "nobody holding it")


def holds(conn, *, tenant_id: str, handle: str, role: str,
          zone: str | None = None) -> bool:
    """True when the seat `handle` holds `role` on this campus for `zone`
    (None: a question no zone narrows, so only a campus-wide grant answers),
    and the seat is active. Refuses (ValueError) when the session cannot see
    `tenant_id`, because a False read through row-level security that
    matched nothing is the silent zero `tenancy.py` exists to refuse, and
    refuses a role outside the four."""
    _known(role)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT EXISTS (SELECT 1 " + _HOLDS
                    + " AND r.handle = %(h)s)",
                    {"t": tenant_id, "r": role, "z": zone, "h": handle})
        return cur.fetchone()[0]


def holders(conn, *, tenant_id: str, role: str,
            zone: str | None = None) -> list[str]:
    """The active seats holding `role` on this campus for `zone`, sorted by
    handle (the same zone rule and refusals as `holds`)."""
    _known(role)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT DISTINCT r.handle " + _HOLDS
                    + " ORDER BY r.handle",
                    {"t": tenant_id, "r": role, "z": zone})
        return [handle for (handle,) in cur.fetchall()]


#: Maximum ancestor hops walked when resolving a notice's graph seed to its
#: enclosing building/zone nodes (`may_approve_notice`, #636).
_MAX_SCOPE_HOPS = 16


def _ancestors(cur, *, tenant_id: str, release_id: str,
               seed: str) -> frozenset[str]:
    """`seed` plus every enclosing ancestor reached via `contains` (parent ->
    child) or `part_of`/`located_in` (child -> parent) in `release_id`.

    Reads `graph.edges` (0031/0033), never the raw base table, so §6.1's
    `epistemic_class <> 'hypothesis'` quarantine binds on both the edge and
    its endpoints.
    """
    seen = {seed}
    frontier = [seed]
    for _ in range(_MAX_SCOPE_HOPS):
        if not frontier:
            break
        cur.execute(
            "SELECT CASE WHEN edge_type = 'contains' THEN src_node "
            "ELSE dst_node END "
            "FROM graph.edges "
            "WHERE tenant_id = %s AND release_id = %s AND ("
            "(edge_type = 'contains' AND dst_node = ANY(%s)) OR "
            "(edge_type IN ('part_of', 'located_in') AND src_node = ANY(%s)))",
            (tenant_id, release_id, frontier, frontier))
        nxt = [node for (node,) in cur.fetchall() if node not in seen]
        seen.update(nxt)
        frontier = nxt
    return frozenset(seen)


def may_approve_notice(conn, *, tenant_id: str, handle: str,
                       card_id: str, harm_correction: bool,
                       snapshot_id: str | None = None) -> bool:
    """True iff active seat `handle` holds the `approver` right covering this
    notice (#636).

    A campus-wide `approver` grant (`zone IS NULL`) answers for every notice,
    including confessions and unzoned spaces. A zoned `approver` grant answers
    only when the assessment snapshot (`snapshot_id` when pinned, else the
    newest lineage snapshot) records graph seeds and every seed's ancestor
    chain (`self`, `located_in`, `part_of`, `contains`, read through the
    quarantined `graph.edges` view) meets at least one granted zone; otherwise
    fails closed (`False`).
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT r.zone "
            "FROM spine.operator_roles r JOIN spine.operators o "
            "ON o.tenant_id = r.tenant_id AND o.handle = r.handle "
            "WHERE r.tenant_id = %s AND o.tenant_id = %s "
            "AND r.handle = %s AND r.role = 'approver' AND o.active",
            (tenant_id, tenant_id, handle))
        granted = [row[0] for row in cur.fetchall()]
        if not granted:
            return False
        if any(z is None for z in granted):
            return True
        granted_zones = frozenset(granted)
        if snapshot_id is not None:
            cur.execute(
                "SELECT graph_release_ref, seeds FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND harm_correction = %s AND snapshot_id = %s",
                (tenant_id, card_id, bool(harm_correction), snapshot_id))
        else:
            cur.execute(
                "SELECT graph_release_ref, seeds FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND card_id = %s AND harm_correction = %s "
                "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1",
                (tenant_id, card_id, bool(harm_correction)))
        snap = cur.fetchone()
        if snap is None or not snap[1]:
            return False
        release_id, seeds = snap
        for seed in seeds:
            if _ancestors(cur, tenant_id=tenant_id, release_id=release_id,
                          seed=seed).isdisjoint(granted_zones):
                return False
        return True
