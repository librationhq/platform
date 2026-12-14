"""§5.2 Route — ownership resolved from the graph, explainably.

The stage's own law, verbatim, because every line below answers to it:

    Deterministic. `(issue_class, entities, urgency, calendar)` → the
    graph release in force resolves owner, backups, and SLA clocks; the
    **rule path is recorded** (which edges, which release) so every
    routing is explainable and replayable. No owner resolvable →
    `routing_exception` → operator with the partial path shown. Ownership
    is a typed assignment: `{owner_ref, accepted_sla, ack_deadline}`;
    acknowledgment clocks start at assignment; `route.resolved` /
    `route.exception` sealed. **AI never routes** — it classified; the
    graph routes; a human can always override (override recorded with
    reason).

**"AI NEVER ROUTES" IS ENFORCED BY THE SIGNATURE, NOT BY A COMMENT.**
`resolve()` takes an already-ratified `issue_class`, already-ratified
entity ids, an urgency, and a calendar window. There is no parameter
through which a model's output could enter, and no call into a provider
anywhere beneath it. A model decided what KIND of problem this is,
upstream and on the record; from here the graph decides who owns it.

**THE TRAVERSABLE EDGE SET IS DERIVED, NEVER ENUMERATED.** `0005` gave
every ratified edge type an expansion law, and the four that routing
walks carry `expands = routing_never` — the mark that tells impact
computation never to traverse them. The same field partitions both
directions, so routing reads its own set out of the ratified ontology at
resolution time. A fifth routing edge in a future release is picked up
with no change here. The alternative — a tuple of four names in Python —
is the could-stale, could-handpick class that eight doors of G-15 kept
finding, and the design named it as this slice's most likely defect.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

#: The class gate's reading surface. Routing NEVER touches
#: `spine.graph_*`; it holds no privilege on them (0031), so naming the
#: views here is a convenience, not the enforcement.
NODES = "graph.nodes"
EDGES = "graph.edges"

#: `expands = routing_never` is the ontology's own mark for a
#: routing/policy edge. Read, never listed.
ROUTING_MARK = "routing_never"


@dataclass(frozen=True)
class Assignment:
    """§5.2's typed assignment. `owner_ref` is a DUTY SEAT, never a
    person: routing needs to know which desk answers, not who is sitting
    at it (§10 minimization). The seat resolves to a human at assignment
    time, which is a later stage's business."""
    owner_ref: str
    backups: tuple[str, ...]
    accepted_sla: timedelta
    ack_deadline: datetime
    release_id: str
    #: WHICH EDGES, in order, with their types — §5.2's "rule path is
    #: recorded … so every routing is explainable and replayable".
    rule_path: tuple[tuple[str, str, str], ...]
    #: **THE SUCCESS PATH USED TO THROW THESE AWAY**, and a property
    #: found it: `_partition_known` computes both buckets before
    #: routing, `RoutingException` carried them, and `Assignment`
    #: carried neither. So a report naming two assets — one owned, one
    #: the release has never heard of — resolved to an owner, sealed
    #: clean, and told nobody that half the report was invisible. **A
    #: successful routing that silently drops a named entity is the
    #: presumed-versus-confirmed defect at the routing layer**: the card
    #: looks fully handled and one of the things a person reported was
    #: never seen at all.
    #:
    #: The property that caught it (class 10, "every named entity lands
    #: in exactly one bucket") had been written to SKIP assignments,
    #: because the dataclass could not answer for them. **A property
    #: narrowed to what the implementation can answer measures the
    #: implementation, not the law.**
    reached: tuple[str, ...] = field(default_factory=tuple)
    unknown_entities: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class RoutingException:
    """No owner resolvable. **The PARTIAL PATH is the point.**

    The design predicted I would record the failure and forget the path
    so far, and the path so far is the half an operator can act on: it
    says how far the graph got and where it stopped, which is the
    difference between "we could not route this" and "we reached the
    elevator, found no owning desk for a pest report, and stopped".
    """
    reason: str
    reached: tuple[str, ...]
    partial_path: tuple[tuple[str, str, str], ...]
    release_id: str
    #: Every entity the caller named that the release does not contain.
    #: Separated from `reached` because "I do not know this asset" and "I
    #: know it and nobody owns it" are different operator problems.
    unknown_entities: tuple[str, ...] = field(default_factory=tuple)


def routing_edge_types(cur, ontology_release: str) -> frozenset[str]:
    """The edge types routing may traverse, DERIVED from the ratified
    ontology. See the module docstring for why this is not a literal."""
    # **`graph.edge_expansion`, NOT `spine.ontology_types`.** A door
    # found routing reading base tables in a schema the routing role
    # holds no USAGE on: as `spine_routing_reader` this raised
    # `permission denied for schema spine` before doing anything, so the
    # code could only ever run as something more privileged — and the
    # "class gate as a PRIVILEGE" was a true fact about a role NOTHING
    # ROUTES AS. Reading only `graph` is what makes the claim about the
    # code path instead of about a role in a catalog.
    cur.execute(
        "SELECT edge_type FROM graph.edge_expansion "
        "WHERE release_id = %s AND expands = %s",
        (ontology_release, ROUTING_MARK))
    return frozenset(r[0] for r in cur.fetchall())


def _release_in_force(cur, tenant_id: str) -> tuple[str, str]:
    """The release in force is the most recently RATIFIED one.

    **`ORDER BY release_id DESC` was a STRING sort wearing a recency
    order's clothes** — a door measured `…/v10` losing to `…/v9`
    because '9' > '1', so the tenth ratification would have silently
    kept routing on the ninth's graph: decommissioned seats staying
    owners, new owners never reached. Ratification is the act that
    makes a release current (every release row records `ratified_at`),
    so the date is the law and the id is only the TIEBREAK for two
    ratified the same day — where it is again a string, which is named
    as a residue in the ledger (Q-17) rather than hidden here."""
    cur.execute(
        "SELECT release_id, ontology_release FROM graph.releases "
        "WHERE tenant_id = %s "
        "ORDER BY ratified_at DESC, release_id DESC LIMIT 1", (tenant_id,))
    row = cur.fetchone()
    if row is None:
        raise ValueError(
            "no graph release is in force for this tenant: routing cannot "
            "resolve an owner from a graph that does not exist, and "
            "guessing one would be the opposite of §5.2's determinism")
    return row[0], row[1]


def resolve(cur, *, tenant_id: str, issue_class: str,
            entities: list[str], urgency: str, calendar_window: str,
            now: datetime) -> Assignment | RoutingException:
    """Resolve ownership, or refuse with the path so far.

    `now` is passed in rather than read from the clock: a routing
    decision must be replayable, and a function that reads `now()`
    internally can never be replayed to the same answer.
    """
    release_id, ontology = _release_in_force(cur, tenant_id)
    walkable = routing_edge_types(cur, ontology)
    if not walkable:
        raise ValueError(
            f"the ratified ontology {ontology!r} marks no edge type "
            f"{ROUTING_MARK!r}, so routing has nothing lawful to traverse. "
            "This is a release defect, not a routing outcome — refusing "
            "loudly beats resolving through edges impact reserves")

    known, unknown = _partition_known(cur, release_id, entities)
    path: list[tuple[str, str, str]] = []
    reached: list[str] = list(known)

    found = _first_owner(cur, release_id, known, issue_class, walkable, path)
    owner = found
    # **THE CALENDAR WAS ACCEPTED AND IGNORED, WHICH IS A LIE IN A
    # SIGNATURE.** §5.2's inputs are `(issue_class, entities, urgency,
    # calendar)`; the seed models `scheduled_at` from each seat to a
    # window; and resolution used none of it. A parameter a function
    # takes and does not read teaches every caller that it matters when
    # it does not — so it is used here or it comes out, and it is used.
    if owner is not None:
        owner = _answering_in_window(cur, release_id, owner, calendar_window,
                                     walkable, path)
    if owner is None:
        # **TWO CAUSES, TWO REASONS — a door's P1, and it was the grave
        # kind.** This used to return ONE reason string for both ways of
        # arriving here, and the string was the first cause's: "no duty
        # seat owns this issue class". When `_first_owner` HAD found an
        # owner and `_answering_in_window` found nobody on shift, that
        # sentence was FALSE — and it was sealed into the append-only
        # store alongside a partial path whose `route_to` hop affirms
        # the owner it denies. An auditor reading the reason would
        # repair the wrong thing (add a redundant edge) while the real
        # defect (a rota gap) kept the next card unanswered too. The
        # reason names the cause that actually happened, and property
        # p22 holds the reason to the path across the whole generated
        # corpus.
        if found is None:
            reason = ("no duty seat owns this issue class for any named "
                      "entity in the release in force")
        else:
            reason = ("an owning desk was reached and no seat in its "
                      f"chain answers the {calendar_window!r} window — "
                      "a rota gap, not a missing owner")
        return RoutingException(
            reason=reason,
            reached=tuple(reached), partial_path=tuple(path),
            release_id=release_id, unknown_entities=tuple(unknown))

    backups = _chain(cur, release_id, owner, "backup_to", walkable, path)
    policies = _one_hop(cur, release_id, owner, "governed_by", walkable, path)
    ack, sla = _tightest_clocks(cur, release_id, policies, urgency)
    ack_deadline = _compute_ack_deadline(now, ack)
    return Assignment(
        owner_ref=owner, backups=tuple(backups), accepted_sla=sla,
        ack_deadline=ack_deadline, release_id=release_id,
        rule_path=tuple(path), reached=tuple(reached),
        unknown_entities=tuple(unknown))


def _max_ack_deadline(now: datetime) -> datetime:
    """Maximum `datetime` in `now.tzinfo` that remains safely convertible to
    UTC (`astimezone(timezone.utc)` never raises `OverflowError`).

    For UTC and non-negative offsets (`offset >= 0`), `datetime.max` with
    `now.tzinfo` converts to a UTC time `<= datetime.max` and stays safe.
    For negative offsets (`offset < 0`), `datetime.max` in local time exceeds
    UTC `datetime.max`, so we convert UTC `datetime.max` into `now.tzinfo`.
    """
    tz = now.tzinfo
    if tz is None or now.utcoffset() is None:
        return datetime.max
    local_max = datetime.max.replace(tzinfo=tz)
    try:
        local_max.astimezone(timezone.utc)
        return local_max
    except OverflowError:
        return datetime.max.replace(tzinfo=timezone.utc).astimezone(tz)


def _compute_ack_deadline(now: datetime, ack: timedelta) -> datetime:
    """Add `ack` (falling back to `_UNGOVERNED_ACK` and then the maximal
    UTC-convertible timestamp in `now.tzinfo`) so neither local addition nor
    downstream `.astimezone(timezone.utc)` conversion can raise `OverflowError`.
    """
    for delta in (ack, _UNGOVERNED_ACK):
        try:
            candidate = now + delta
        except OverflowError:
            continue
        tz = candidate.tzinfo
        offset = candidate.utcoffset() if tz is not None else None
        if offset is None:
            return candidate
        try:
            candidate.astimezone(timezone.utc)
            return candidate
        except OverflowError:
            if offset < timedelta(0):
                continue
            return datetime.min.replace(tzinfo=timezone.utc).astimezone(tz)
    return _max_ack_deadline(now)


def _partition_known(cur, release_id, entities):
    unique = list(dict.fromkeys(entities))
    cur.execute("SELECT node_id FROM graph.nodes WHERE release_id = %s "
                "  AND node_id = ANY(%s)", (release_id, unique))
    known = {r[0] for r in cur.fetchall()}
    # Deduplicated with first-seen order preserved from the caller's list
    # so the record reads the way the operator's screen will, and a
    # repeated entity ID never inflates `reached` or `unknown_entities`
    # (matching `criteria/expand.py`).
    return ([e for e in unique if e in known],
            [e for e in unique if e not in known])


def _first_owner(cur, release_id, entities, issue_class, walkable, path):
    """The first entity, in the caller's order, with a `route_to` edge
    whose `issue_class` matches — or whose `issue_class` is absent, which
    the release uses to mean "any class of this entity"."""
    if "route_to" not in walkable:
        return None
    for entity in entities:
        cur.execute(
            "SELECT dst_node, attrs->>'issue_class' FROM graph.edges "
            "WHERE release_id = %s AND src_node = %s AND edge_type = "
            "'route_to' ORDER BY dst_node", (release_id, entity))
        for dst, edge_class in cur.fetchall():
            if edge_class is None or edge_class == issue_class:
                path.append((entity, "route_to", dst))
                return dst
    return None


def _answering_in_window(cur, release_id, seat, window, walkable, path):
    """The first seat, from `seat` down its backup chain, that answers in
    `window`.

    **THE RELEASE SEMANTIC, DECIDED AND RECORDED HERE RATHER THAN LEFT
    IMPLICIT:** a seat with NO `scheduled_at` edge at all is available in
    every window; a seat WITH them must list this one. The graph declares
    a rota only where there is one, so silence means "no restriction",
    not "never on duty". The other reading — silence means unavailable —
    would take every unscheduled seat out of routing the moment a single
    rota was added somewhere else in the release, which is a trap laid
    for whoever writes the next graph.

    This is why the campus seeds `seat-facilities-oncall` against
    `cal-after-hours`: at 2 a.m. the vertical-transport desk is dark, and
    a routing decision that cheerfully assigns a closed desk is a card
    nobody picks up until morning.
    """
    # **AN EXPLICIT ROTA BEATS SILENCE, and a door had to measure that.**
    # The first version returned the first seat that was "available",
    # and an UNSCHEDULED seat counts as available in every window — so at
    # 2 a.m. an entrance report stopped at `seat-access-coordinator`, an
    # administrative day role with no rota at all, and never reached
    # `seat-facilities-oncall`, the desk the release seeds FOR NIGHTS.
    # The section's own stated purpose is that "a routing decision that
    # cheerfully assigns a closed desk is a card nobody picks up until
    # morning", and it was doing exactly that.
    #
    # The semantic is unchanged and still recorded: silence means "no
    # rota declared", not "never on duty" — the opposite reading would
    # remove every unscheduled seat from routing the moment one rota
    # appeared elsewhere in a release. What changes is the ORDER: a seat
    # that DECLARES this window is preferred over one that merely fails
    # to exclude itself. Only if the whole chain declares nothing does
    # silence win, which is the honest fallback rather than the default.
    chain: list[str] = []
    parent: dict[str, str] = {}
    seen = {seat}
    queue = deque([seat])
    while queue:
        node = queue.popleft()
        chain.append(node)
        if "backup_to" not in walkable:
            continue
        cur.execute(
            "SELECT dst_node FROM graph.edges WHERE release_id = %s "
            "AND src_node = %s AND edge_type = 'backup_to' "
            "ORDER BY dst_node", (release_id, node))
        for (dst,) in cur.fetchall():
            if dst in seen:
                continue
            seen.add(dst)
            parent[dst] = node
            queue.append(dst)

    rotas: dict[str, set[str | None]] = {}
    for want_explicit in (True, False):
        for candidate in chain:
            if candidate not in rotas:
                rotas[candidate] = _rota(cur, release_id, candidate)
            declared = rotas[candidate]
            if want_explicit and window not in declared:
                continue
            if not want_explicit and declared:
                continue
            hops: list[tuple[str, str, str]] = []
            cur_node = candidate
            while cur_node != seat:
                prev = parent[cur_node]
                hops.append((prev, "backup_to", cur_node))
                cur_node = prev
            hops.reverse()
            path.extend(hops)
            return candidate
    return None


def _rota(cur, release_id, seat):
    """The windows this seat DECLARES. Empty means it declares none —
    which is not the same as declaring it is never on duty."""
    cur.execute(
        "SELECT n.attrs->>'window' FROM graph.edges e JOIN graph.nodes n "
        "ON n.release_id = e.release_id AND n.node_id = e.dst_node "
        "WHERE e.release_id = %s AND e.src_node = %s "
        "  AND e.edge_type = 'scheduled_at'", (release_id, seat))
    return {r[0] for r in cur.fetchall()}


def _chain(cur, release_id, start, edge_type, walkable, path):
    """Follow every outgoing `edge_type` edge from `start` in deterministic
    breadth-first (`ORDER BY dst_node`) order until no unseen node remains.

    **THE BOUND IS DERIVED, NOT INVENTED.** The design predicted I would
    pick a depth like 5 and call it bounded. A visited-set traversal cannot
    revisit a node, so tracking what has been seen bounds the walk by the
    release's own node count — the graph's shape decides, not my taste.
    The seed contains a deliberate escalation CYCLE so this is witnessed
    rather than argued: without the visited set, that pair does not
    terminate.

    `spine.graph_edges` keys edges by `(tenant_id, release_id, src_node,
    edge_type, dst_node)`, so a seat may hold multiple outgoing `backup_to`
    edges (branching trees, diamonds, cycles). Traversing every outgoing
    edge in BFS order guarantees every reachable backup seat lands in
    `Assignment.backups` (and therefore in `implicated_refs` on elevated
    cards under Floor-2 W6-3).
    """
    if edge_type not in walkable:
        return []
    # **THE BELT, AND IT IS DERIVED TOO.** A visited-set traversal cannot
    # visit more nodes than the release contains, so the release's own size
    # is the bound — no invented depth. This is NOT the correctness
    # mechanism; `seen` is. It exists because I measured what happens
    # when `seen` is removed and the answer was **a HANG, not a red**:
    # the suite never returns, CI reports a job timeout, and nobody gets
    # a message naming the defect. A guard whose failure mode is silence
    # is the thing this whole campaign is about, so the belt converts it
    # into a loud, named error.
    cur.execute("SELECT count(*) FROM graph.nodes WHERE release_id = %s",
                (release_id,))
    ceiling = cur.fetchone()[0]
    out: list[str] = []
    seen = {start}
    recorded_hops = set(path)
    queue = deque([start])
    while queue:
        node = queue.popleft()
        cur.execute(
            "SELECT dst_node FROM graph.edges WHERE release_id = %s "
            "AND src_node = %s AND edge_type = %s ORDER BY dst_node",
            (release_id, node, edge_type))
        for (dst,) in cur.fetchall():
            if dst in seen:
                continue
            seen.add(dst)
            out.append(dst)
            if len(out) > ceiling:
                raise RuntimeError(
                    f"the {edge_type!r} walk from {start!r} exceeded the "
                    f"release's own node count ({ceiling}) without repeating a "
                    "node, which is impossible for a simple traversal — the "
                    "cycle guard is not holding, and without this bound the "
                    "call would not return at all")
            hop = (node, edge_type, dst)
            if hop not in recorded_hops:
                path.append(hop)
                recorded_hops.add(hop)
            queue.append(dst)
    return out


def _one_hop(cur, release_id, start, edge_type, walkable, path):
    """Return every outgoing `edge_type` destination one hop from `start` in
    deterministic `dst_node` order, recording each traversed edge on `path`.
    Empty tuple when `edge_type` is not walkable or no edge exists."""
    if edge_type not in walkable:
        return ()
    cur.execute(
        "SELECT dst_node FROM graph.edges WHERE release_id = %s "
        "AND src_node = %s AND edge_type = %s ORDER BY dst_node",
        (release_id, start, edge_type))
    dsts = tuple(row[0] for row in cur.fetchall())
    for dst in dsts:
        path.append((start, edge_type, dst))
    return dsts


#: The floor a seat with no governing policy falls back to. Named, not
#: buried: an unpoliced seat gets the TIGHTEST clock rather than the
#: loosest, because the failure direction that harms a person is the one
#: where nobody is watching a slow response. The same pair serves a
#: governed seat whose policy omits the report's urgency (`_clocks`).
#:
#: PROVISIONAL (ruling 209; decided for issue 956 on 26 November 2026): both
#: numbers bind the fictional campus only; a real campus sets its own at
#: seating. Their row is in `exchange/PROVISIONAL_SETTINGS.md` (the section
#: of 2026-11-26, issue 956). Witnessed through the route entry by
#: `test_ungoverned_seat_clock`.
_UNGOVERNED_ACK = timedelta(minutes=5)
_UNGOVERNED_SLA = timedelta(minutes=30)


#: Hard upper bound on any policy clock in whole minutes (1 year, matching
#: `console_api.py`; safely below PostgreSQL `INT4` max and `datetime.max`
#: overflow). Any value outside `[1, _MAX_POLICY_MINUTES]` fails tight.
_MAX_POLICY_MINUTES = 525_600


def _positive_minutes(value) -> int | None:
    """An exact whole positive integer number of minutes in
    `[1, _MAX_POLICY_MINUTES]`, matching `owed._named`'s whole-minute
    discipline and rejecting booleans, floats, strings, zero, negatives,
    and overflow/INT4-exceeding values."""
    if type(value) is not int or value < 1 or value > _MAX_POLICY_MINUTES:
        return None
    return value


def _tightest_clocks(cur, release_id, policies, urgency):
    """Compute the tightest (minimum) positive `(ack, sla)` across every
    governing policy edge on the seat. When multiple `governed_by` policies
    apply, each clock axis takes its minimum across all of them so a looser
    policy can never hide a tighter safety clock regardless of `dst_node`
    order."""
    if policies is None:
        policy_list: tuple[str, ...] = ()
    elif isinstance(policies, str):
        policy_list = (policies,)
    else:
        policy_list = tuple(policies)
    if not policy_list:
        return _clocks(cur, release_id, None, urgency)
    pairs = [_clocks(cur, release_id, policy, urgency)
             for policy in policy_list]
    return min(ack for ack, _ in pairs), min(sla for _, sla in pairs)


def _clocks(cur, release_id, policy, urgency):
    # `calendar_window` was a parameter here and never read — **my own
    # law ("an accepted-and-ignored parameter is a lie in a signature"),
    # re-created one function after I applied it.** A door found it.
    # Removed rather than used: the window selects WHO answers, and the
    # policy sets the clocks for whoever that is.
    if policy is None:
        return _UNGOVERNED_ACK, _UNGOVERNED_SLA
    cur.execute("SELECT attrs FROM graph.nodes WHERE release_id = %s "
                "AND node_id = %s", (release_id, policy))
    row = cur.fetchone()
    attrs = row[0] if row and isinstance(row[0], dict) else {}
    ack_map = attrs.get("ack_minutes")
    sla_map = attrs.get("sla_minutes")
    ack = _positive_minutes(
        ack_map.get(urgency) if isinstance(ack_map, dict) else None)
    sla = _positive_minutes(
        sla_map.get(urgency) if isinstance(sla_map, dict) else None)
    if ack is None or sla is None:
        # An urgency the policy omits on either axis is not a reason to invent
        # a generous clock or loosen a tighter named one (#1194). FAIL TOWARD
        # THE SAFE DIRECTION on each axis while keeping `sla >= ack`.
        ack_td = (_UNGOVERNED_ACK if ack is None
                  else min(timedelta(minutes=ack), _UNGOVERNED_ACK))
        sla_td = (_UNGOVERNED_SLA if sla is None
                  else min(timedelta(minutes=sla), _UNGOVERNED_SLA))
        return min(ack_td, sla_td), sla_td
    ack_td = timedelta(minutes=ack)
    sla_td = timedelta(minutes=sla)
    return min(ack_td, sla_td), sla_td
