"""§5.5 step 1 — expand affected entities across typed dependency edges.

**WHAT THIS IS NOT, FIRST.** This is step 1 of six. It does **not**
resolve entities to people, does not union declared dependencies, does
not dedupe, and seals nothing. `spine.impact_snapshots` is untouched.

**THE RULES ARE NOT MINE.** §5.5 asks for *"per-edge-type rules … all
rule versions recorded"*, and the ontology already ratifies them — so
this module DERIVES its traversal from `graph.edge_expansion` and
contains **no literal list of edge types**. If a new edge type is
ratified tomorrow, this expands it the same day, by whatever mark it
carries. A hand-kept list here would be the defect this campaign has
paid for more than any other.

**IT READS `graph.*` AND NEVER `spine.*`.** A door found routing reading
base tables in a schema the routing role holds no USAGE on: the code
could only ever run as something more privileged, so the epistemic-class
gate was a true fact about a role nothing runs as. The same discipline
binds here, and `test_criteria_expand` asserts it against this module's
own source rather than trusting the author.

**TRUNCATION IS VISIBLE, NEVER SILENT** (§5.5, curing B-P3a): hitting
the depth bound is *"a visible narrowing at the margin"*, so `Expansion`
carries `truncated_at_depth` and the frontier that was NOT followed. A
caller cannot obtain the reached set without also obtaining the fact
that it is short — they are one object.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

#: The marks that CONTINUE a traversal, and the direction each follows.
#: Derived from the ratified vocabulary rather than chosen here: `fwd`
#: follows src→dst, `rev` follows dst→src.
_FOLLOW = {"fwd": "fwd", "rev": "rev"}

#: `terminal` marks the five PERSON-ATTACHING edges — `member_of`,
#: `occupies`, `uses_route`, `uses_service`, `declared_depends_on`.
#:
#: **STEP 1 DOES NOT TRAVERSE THEM.** A door confirmed this is right and
#: gave a stronger ground than the one I first argued: **`0005`'s own
#: ontology header defines the mark as "terminal MEMBER RESOLUTION"**,
#: so deferring it out of entity-expansion is what the ontology SAYS,
#: not an inference from a missing direction. (My original argument —
#: that the mark states no direction, and all five are written
#: person→thing so reaching a person means reversing them — is true and
#: is why guessing would have been wrong; it is just the weaker reason.)
#:
#: **BUT THE HAND-OFF I NAMED WAS WRONG, AND A DOOR CAUGHT THAT TOO.**
#: These five do NOT all belong to step 3:
#:   * `member_of` and `occupies` → step 3 (entities → people through
#:     memberships), and `spine.memberships.relation` carries
#:     `residence` / `registration` / `role` to receive them.
#:   * `declared_depends_on` → **step 4**, "Union declared dependencies",
#:     with its own `high_need_on_blocks` flag and its own table
#:     (`spine.declared_dependencies`). Not step 3 at all.
#:   * `uses_route` and `uses_service` → **NOTHING RECEIVES THEM TODAY.**
#:     `spine.memberships.relation` has no route or service member, so
#:     these two ratified edge types currently land NOWHERE. Recorded in
#:     `fix_plan.md` as a real gap rather than papered over by widening
#:     the relation set ahead of the step that would use it — inventing
#:     a receiver before its consumer exists is how a mechanism arrives
#:     with nobody to say what it means.
_TERMINAL = "terminal"

#: `doubt_only` edges are traversed ONLY under a doubt-expansion —
#: `adjacent_to` carries it, with the `relations` (below / above /
#: shares_wall / shares_chase / same_surface) that are §5.5's worked
#: example: *"water intrusion: include floor below"*.
_DOUBT_ONLY = "doubt_only"


@dataclass(frozen=True)
class Reached:
    """An entity the expansion arrived at, and WHY.

    `path` is the edge trace §5.5 requires a recipient to carry — the
    reason this entity is in the set, in the order it was derived.
    """
    node: str
    depth: int
    path: tuple[tuple[str, str, str], ...]
    under_doubt: bool = False


#: Every mark the engine knows how to honour. A ratified mark it does
#: NOT know is a law it cannot apply, and applying no law silently is
#: the narrowing §5.5 forbids "in every form" — so an unknown mark
#: REFUSES rather than skipping. A door ratified `fwd_bidirectional` and
#: an edge with no mark at all; both were dropped without a word.
_KNOWN_MARKS = frozenset(
    {"fwd", "rev", "none", "terminal", "doubt_only", "routing_never"})


@dataclass(frozen=True)
class Expansion:
    """The reached set AND the honesty about its edges.

    **`truncated_at_depth` and `unfollowed` ride WITH the result**, not
    beside it: §5.5 makes hitting the bound a visible narrowing, so no
    call can produce the reached set without also producing the fact
    that it is short.

    **THE STRONGER CLAIM I FIRST WROTE HERE WAS FALSE AND A DOOR SAID
    SO:** "a caller cannot read `reached` without reading these" — a
    Python type cannot force that, and `Expansion.nodes` right below it
    was the counter-example. What the type CAN do is make the honesty
    inseparable from the answer, and that is what it does.
    """
    reached: tuple[Reached, ...]
    truncated_at_depth: bool
    unfollowed: tuple[str, ...] = field(default_factory=tuple)
    rules_applied: tuple[tuple[str, str], ...] = field(default_factory=tuple)
    #: EVERY ratified rule in force for this run, fired or not — the law
    #: that produced the set, as distinct from the outcome.
    rules_considered: tuple[tuple[str, str], ...] = field(default_factory=tuple)
    #: Seeds the RELEASE HAS NEVER HEARD OF. A door seeded a model's
    #: conjecture and a typo; both entered `reached` indistinguishable
    #: from real entities, and the typo expanded to nothing while the
    #: result said `truncated_at_depth=False` — a complete-looking
    #: assessment of a campus, which is the silent narrowing §5.5
    #: forbids. `route/resolve.py::_partition_known` already had this
    #: check, against this same gated view, for this same reason.
    unknown_seeds: tuple[str, ...] = field(default_factory=tuple)
    #: **THE MARGIN'S DEFAULT, WHEREVER IT WON — the founder's C5-9
    #: ruling.** *"§5.5's default wins at the margin: an unnamed
    #: adjacency is FOLLOWED and the trace records that it was included
    #: WITHOUT a named relation. Errs toward reaching a person."*
    #:
    #: The relations filter read `attrs->>'relation' = ANY(...)`, and
    #: `spine.graph_edges.attrs` is `jsonb NOT NULL DEFAULT '{}'` with
    #: no constraint requiring the key — so a lawful adjacency that
    #: names no relation compared FALSE against NULL and was dropped
    #: with nothing said. Not a marker, not an `unfollowed` entry: an
    #: absence, in the step that decides who is notified.
    #:
    #: Entities listed here were put in the set BY the default — the
    #: edge that reached them carried no RATIFIED relation name: NULL,
    #: the empty string, or a value outside the ontology's `relations`
    #: set (doubt-F1 widened the first cure, which stopped at SQL NULL —
    #: the empty/unratifiable value was the same nameless class, one
    #: value-domain over, silently dropped on the same line). Node-scoped
    #: and beside `unfollowed` because the fact is about the EDGE that
    #: included an entity, and populated whether or not a filter was in
    #: force: a record that spoke only under a narrowing would read
    #: "no unnamed adjacency was followed" on a run where one was.
    included_without_named_relation: tuple[str, ...] = field(
        default_factory=tuple)
    #: The release this ran against, so the object can say which law
    #: produced it rather than only which laws happened to fire.
    release_id: str = ""
    ontology_release: str = ""
    #: **THE BOUNDS THIS TRAVERSAL CONSUMED, in §5.6's own vocabulary.**
    #: §5.6 requires an assessment to seal *"the full Registry-threshold
    #: version set THE COMPUTATION CONSUMED (depth bound,
    #: doubt-expansion ceiling, magnitude seeds)"*, because *"a
    #: threshold retuned between approval and replay must break the
    #: digest, or byte-reproducibility is a fiction."*
    #:
    #: `max_depth`, `doubt` and `doubt_relations` were always PARAMETERS
    #: of `expand()` and never appeared in its RESULT — so an assessment
    #: could be sealed without recording the bounds that produced it,
    #: and a depth bound retuned from 3 to 2 would replay as a smaller
    #: audience with nothing in the sealed row to say why. **The step
    #: that consumes a threshold is the step that records it**, so the
    #: seal never has to enumerate what the steps knew.
    thresholds: dict = field(default_factory=dict)

    @property
    def nodes(self) -> tuple[str, ...]:
        return tuple(r.node for r in self.reached)


def expansion_rules(cur, ontology_release: str) -> dict[str, dict]:
    """Every ratified edge rule, keyed by edge type.

    Reads `graph.edge_expansion` — the DEFINER view — never
    `spine.ontology_types`. Returns the whole ratified `rule`, because
    the mark alone is not the rule: `declared_depends_on` carries
    `high_need_on_blocks`, `adjacent_to` carries its `relations`, and a
    caller that saw only `expands` would apply half a law.
    """
    if type(ontology_release) is not str:
        raise ValueError("ontology_release must be an exact str")
    cur.execute(
        "SELECT edge_type, expands, rule FROM graph.edge_expansion "
        "WHERE release_id = %s", (ontology_release,))
    # **THE SPREAD COMES FIRST, NOT LAST.** A door noted that spreading
    # raw `meta` over the projected `expands` let the base column win —
    # so if the view is ever hardened (a COALESCE, a CASE hiding
    # `routing_never` from criteria) the engine would silently bypass
    # the gate. The VIEW's column is the gated one and now wins.
    rules = {row[0]: {**(row[2] or {}), "expands": row[1]}
             for row in cur.fetchall()}
    unknown = sorted({t for t, r in rules.items()
                      if r.get("expands") not in _KNOWN_MARKS})
    if unknown:
        raise ValueError(
            f"ratified edge types {unknown} carry a mark this engine "
            "does not know how to honour (or no mark at all). Skipping "
            "them would apply a ratified law to nothing and report a "
            "complete assessment — the narrowing §5.5 forbids in every "
            "form. Teach the engine the mark, or correct the ontology")
    return rules


def _edges_of_level(cur, release_id, ontology_release, rules, frontier,
                    doubt_directions, *, lawful=(), asked=None) -> dict:
    """One breadth-first level's edges, in at most one read per direction.

    Keyed `(direction, edge_type, near node)`, each value the
    `(far node, relation)` rows in the order SQL gave them. The caller
    walks its own frontier and rules over these rows, so WHICH edge
    claims an entity is still decided there. `asked` is the relation
    filter on the doubt edges; `None` means no filter.
    """
    nodes = [here.node for here in frontier]
    margin = sorted(t for t, r in rules.items()
                    if r.get("expands") == _DOUBT_ONLY)
    level: dict[tuple[str, str, str], list[tuple]] = {}
    for direction, near, far in (("fwd", "src_node", "dst_node"),
                                 ("rev", "dst_node", "src_node")):
        types = sorted(t for t, r in rules.items()
                       if _FOLLOW.get(r.get("expands")) == direction)
        if direction in doubt_directions:
            types += margin
        if not types:
            continue
        rel_filter = ""
        params = [release_id, ontology_release, types, nodes]
        if asked is not None and direction in doubt_directions:
            # **THE DEFAULT WINS AT THE MARGIN (C5-9).** The
            # first limb is the ruling: `= ANY` is FALSE
            # against NULL, so an adjacency naming no
            # relation used to be dropped by a filter it was
            # never a candidate for. **AND THE RULING COVERS
            # THE WHOLE NAMELESS VALUE-DOMAIN (doubt-F1):**
            # the first cure stopped at SQL NULL, so an EMPTY
            # or UNRATIFIABLE value — names nothing the
            # ontology ever ruled — was still dropped
            # silently, on this same line. The middle limb
            # widens every value OUTSIDE the ontology's legal
            # set onto NULL's path. The last limb is
            # UNTOUCHED — a RATIFIED name the caller did not
            # ask for is still excluded, because the ruling
            # widens the nameless cases and not the filter.
            #
            # Certain edges share this read and are no part of the
            # margin, so the three limbs bind the doubt edges only.
            rel_filter = (" AND (NOT (edge_type = ANY(%s)) OR "
                          "(attrs->>'relation' IS NULL "
                          "OR NOT (attrs->>'relation' = ANY(%s))"
                          " OR attrs->>'relation' = ANY(%s)))")
            params += [margin, sorted(lawful), list(asked)]
        # **ORDER BY, because the trace is a PROOF.** A door
        # replayed the same call with index scans disabled and
        # got a different recorded REASON for the same person —
        # the reached set was identical, which is the worse
        # failure. `route/resolve.py` orders every edge query
        # for this reason; this one did not. The order is SQL's and is
        # never redone in Python, whose string order is not the
        # database collation's.
        cur.execute(
            f"SELECT edge_type, {near}, {far}, attrs->>'relation' "
            f"FROM graph.edges WHERE release_id = %s "
            f"AND ontology_release = %s AND edge_type = ANY(%s) "
            f"AND {near} = ANY(%s){rel_filter} ORDER BY {far}",
            params)
        for edge_type, node, other, relation in cur.fetchall():
            level.setdefault((direction, edge_type, node), []).append(
                (other, relation))
    return level


def _has_unreached_neighbours(cur, release_id, ontology_release, rules,
                              frontier, seen, doubt) -> list[str]:
    """Which frontier nodes actually have somewhere further to go.

    §5.5 makes hitting the bound a VISIBLE narrowing that carries the
    floor-4 clock. A marker raised where nothing was cut sends an
    operator to look at a complete assessment, and that clock escalates
    when unworked — so the claim is measured, not assumed.
    """
    left = []
    level = _edges_of_level(cur, release_id, ontology_release, rules,
                            frontier, ("fwd",) if doubt else ())
    for here in frontier:
        for edge_type, rule in sorted(rules.items()):
            mark = rule.get("expands")
            if mark in _FOLLOW:
                direction = _FOLLOW[mark]
            elif mark == _DOUBT_ONLY and doubt:
                direction = "fwd"
            else:
                continue
            if any(other not in seen for other, _ in
                   level.get((direction, edge_type, here.node), ())):
                left.append(here.node)
                break
    return sorted(set(left))


def expand(cur, *, tenant_id: str, release_id: str, ontology_release: str,
           seeds: list[str], max_depth: int, doubt: bool = False,
           doubt_relations: tuple[str, ...] | None = None) -> Expansion:
    """Breadth-first across the ratified edge rules, bounded and honest.

    `doubt` turns on §5.5 step 2's expansions at the margin — the
    `doubt_only` edges. It is a PARAMETER and not a default because the
    caller (step 2) decides from the staleness and issue-class axes;
    this function does not guess.

    `doubt_relations` narrows WHICH margin. §5.5's worked example is
    *"water intrusion: include floor below"*, and the ontology's
    `adjacent_to` rule carries `relations: [below, above, shares_wall,
    shares_chase, same_surface]`. **That key is the LEGAL SET, not a
    per-issue rule** — the issue-class → relations mapping ("water
    intrusion → below") exists nowhere in this repo, and inventing a
    registry for it here would be exactly the fabrication this campaign
    keeps paying for. So the caller passes the relations its (step 2,
    unbuilt) rule chose, and **this function validates them against the
    ontology's legal set and refuses an unratified one.** `None` means
    every relation follows — inclusion is the default at the margin.

    **AN EDGE THAT NAMES NO RELATION IS FOLLOWED WHATEVER THE FILTER
    SAYS (C5-9, his ruling):** *"§5.5's default wins at the margin: an
    unnamed adjacency is FOLLOWED and the trace records that it was
    included WITHOUT a named relation. Errs toward reaching a person."*
    A named relation the caller did NOT ask for is still excluded — the
    ruling widens the unnamed case, not the filter — and every entity
    the default let in is named in
    `Expansion.included_without_named_relation`.

    **DOUBT EDGES ARE TRAVERSED IN BOTH DIRECTIONS, STATED.** The first
    version walked them `fwd` by an undocumented guess, in the module
    that refused to guess a direction for `terminal`. An adjacency
    relates two spaces whichever way the row happens to be written, and
    §5.5 makes inclusion the default at the margin — so both, and the
    choice is on the record rather than in the code.

    `max_depth` is required and unbounded traversal is not offered: §5.5
    says the depth is bounded and that hitting the bound is VISIBLE.
    """
    # **THE TENANT IS A PARAMETER, NOT A SESSION ACCIDENT.** `graph.*`
    # belts on `spine.current_tenant()`, which is NULL when the GUC is
    # unset — so a forgotten `SET app.tenant_id` made every edge query
    # return zero rows and the result said `truncated_at_depth=False`.
    # A door measured exactly that. Canonicalize to an exact RFC-4122 str
    # strictly before `assert_session_tenant` (#3386) so a `str` subclass
    # spoofing `__str__` can never bypass tenancy, and enforce tenancy
    # strictly before secondary checks.
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    if type(max_depth) is not int:
        raise ValueError("max_depth must be an exact int")
    if max_depth < 0:
        raise ValueError("a negative depth is not a bound")
    if type(doubt) is not bool:
        raise ValueError("doubt must be an exact bool")
    if type(release_id) is not str:
        raise ValueError("release_id must be an exact str")
    if type(ontology_release) is not str:
        raise ValueError("ontology_release must be an exact str")
    seeds_type = type(seeds)
    if not (seeds_type is list or seeds_type is tuple
            or seeds_type is set or seeds_type is frozenset):
        raise ValueError(
            "seeds must be an exact list, tuple, set, or frozenset of str")
    raw_seeds = tuple(seeds)
    if not raw_seeds:
        raise ValueError(
            "no affected entities were given. An empty assessment that "
            "returns cleanly is the same silent zero an empty rule set "
            "would be — §5.5's `no_impact_beyond_repair` is an explicit "
            "RECORDED determination, never a default")
    if any(type(s) is not str for s in raw_seeds):
        raise ValueError("every seed must be an exact str")
    clean_seeds = (
        tuple(sorted(raw_seeds))
        if (seeds_type is set or seeds_type is frozenset)
        else raw_seeds
    )
    clean_doubt_relations: tuple[str, ...] | None
    if doubt_relations is None:
        clean_doubt_relations = None
    else:
        doubt_relations_type = type(doubt_relations)
        if not (doubt_relations_type is tuple or doubt_relations_type is list
                or doubt_relations_type is set
                or doubt_relations_type is frozenset):
            raise ValueError(
                "doubt_relations must be None or an exact tuple, list, set, "
                "or frozenset of str")
        clean_doubt_relations = tuple(doubt_relations)
        if any(type(r) is not str for r in clean_doubt_relations):
            raise ValueError("every doubt relation must be an exact str")
    cur.execute("SELECT 1 FROM graph.releases WHERE release_id = %s "
                "AND ontology_release = %s", (release_id, ontology_release))
    if cur.fetchone() is None:
        raise ValueError(
            f"release {release_id!r} on ontology {ontology_release!r} is "
            "not a graph release this tenant can see — expanding against "
            "it returns the seeds and looks like a complete assessment")
    rules = expansion_rules(cur, ontology_release)
    # The ontology's `relations` key is the LEGAL SET for a doubt edge —
    # computed whether or not a narrowing is in force, because it is ALSO
    # the line between "a ratified name" and "no name at all": an EDGE
    # value outside it (empty string, a word nobody ruled) is nameless the
    # way NULL is, and takes NULL's recorded path below (doubt-F1).
    lawful = {r for rule in rules.values()
              if rule.get("expands") == _DOUBT_ONLY
              for r in rule.get("relations", ())}
    if clean_doubt_relations is not None:
        # The CALLER's rule chooses from the legal set. A margin nobody
        # ratified is an audience widened by a rule that does not exist.
        unratified = sorted(set(clean_doubt_relations) - lawful)
        if unratified:
            raise ValueError(
                f"doubt relations {unratified} are not in the ontology's "
                f"ratified set {sorted(lawful)}")
    if not rules:
        raise ValueError(
            f"ontology release {ontology_release!r} ratifies no edge "
            "rules, so there is nothing lawful to traverse — expanding "
            "against an empty rule set would silently return the seeds "
            "and look like a complete assessment")

    # **THE SEED BOUNDARY.** `route/resolve.py::_partition_known` does
    # this against this same gated view: a name the release has never
    # heard of is either a model's conjecture (the `hypothesis`
    # quarantine `0033` exists to keep out of exactly this computation)
    # or a typo, and both expand to nothing while looking complete.
    cur.execute("SELECT node_id FROM graph.nodes WHERE release_id = %s "
                "AND node_id = ANY(%s)", (release_id, list(clean_seeds)))
    known = {r[0] for r in cur.fetchall()}
    unknown_seeds = tuple(sorted({s for s in clean_seeds if s not in known}))

    seen: dict[str, Reached] = {}
    for s in clean_seeds:  # dict-keyed, so a repeated seed is one frontier entry
        if s in known:
            seen.setdefault(s, Reached(node=s, depth=0, path=()))
    frontier = list(seen.values())
    applied: set[tuple[str, str]] = set()
    # **EVERY RULE CONSIDERED, not only those that happened to fire.** A
    # door noted `rules_applied` was empty on every silent-narrowing
    # case, so the object could not say which law produced it — only
    # which laws found an edge. The considered set is the law; the
    # applied set is the outcome, and a snapshot needs both.
    considered = tuple(sorted((t, r.get("expands")) for t, r in rules.items()))
    unfollowed: list[str] = []
    unnamed: list[str] = []
    truncated = False

    depth = 0
    while frontier:
        if depth >= max_depth:
            # THE BOUND, AND ITS HONESTY — **but only if something was
            # actually left.** A door found a LEAF frontier and a
            # fully-explored CYCLE both reported as truncations: a
            # complete assessment manufacturing an operator waiting-task
            # on the floor-4 stale-escalation clock. A false alarm on
            # that clock is not free, so the frontier is asked whether
            # anything lies beyond it before the marker is set.
            beyond = _has_unreached_neighbours(
                cur, release_id, ontology_release, rules, frontier, seen,
                doubt)
            if beyond:
                truncated = True
                unfollowed.extend(beyond)
            break
        depth += 1
        nxt: list[Reached] = []
        level = _edges_of_level(
            cur, release_id, ontology_release, rules, frontier,
            ("fwd", "rev") if doubt else (),
            lawful=lawful, asked=clean_doubt_relations)
        for here in frontier:
            # **CERTAIN EDGES FIRST.** A door found `adjacent_to` <
            # `contains` alphabetically, so a node reachable BOTH ways
            # was always claimed by the doubt edge and `seen` blocked
            # the certain path from ever correcting the flag or the
            # trace — an entity a ratified `contains` puts in the set
            # was presented as a cautious inclusion, which is exactly
            # the handle an operator narrowing would grip.
            for edge_type, rule in sorted(
                    rules.items(),
                    key=lambda kv: (kv[1].get("expands") == _DOUBT_ONLY,
                                    kv[0])):
                mark = rule.get("expands")
                if mark in _FOLLOW:
                    directions = (_FOLLOW[mark],)
                elif mark == _DOUBT_ONLY and doubt:
                    directions = ("fwd", "rev")  # see the docstring
                else:
                    # `none`; `routing_never`; `terminal`; and
                    # `doubt_only` with doubt off. `routing_never` marks
                    # the OWNERSHIP edges (route_to / backup_to /
                    # escalates_to / governed_by) — traversing those for
                    # IMPACT would make a manager an affected person.
                    # `terminal` is step 3's, per the note above.
                    continue
                for direction in directions:
                    for other, relation in level.get(
                            (direction, edge_type, here.node), ()):
                        applied.add((edge_type, mark))

                        if other in seen:
                            continue
                        # **RECORDED WHERE THE EDGE ACTUALLY DECIDED**,
                        # below the `seen` guard: certain edges are
                        # walked first, so an entity a ratified edge
                        # already claimed must not be presented as an
                        # inclusion the margin's default made. That is
                        # the defect a door cured for `under_doubt`, and
                        # it is the same handle an operator narrowing
                        # would grip.
                        if mark == _DOUBT_ONLY and (relation is None or
                                                    relation not in lawful):
                            # NULL, `''`, or a value the ontology never
                            # ruled — all NAMELESS (doubt-F1): the record
                            # speaks for every inclusion the margin's
                            # default made, filter or no filter.
                            unnamed.append(other)
                        step = Reached(
                            node=other, depth=depth,
                            # The EDGE as it is stored — src, type, dst —
                            # not the direction we happened to walk it. A
                            # door noted that a `rev` traversal recorded
                            # `depends_on:route` while the row reads
                            # `route --depends_on--> elevator`, so an
                            # auditor could not reconstruct the edge.
                            path=here.path + (
                                (here.node, edge_type, other) if direction == "fwd"
                                else (other, edge_type, here.node),),
                            under_doubt=here.under_doubt or mark == _DOUBT_ONLY)
                        seen[other] = step
                        nxt.append(step)
        frontier = nxt

    return Expansion(
        reached=tuple(sorted(seen.values(), key=lambda r: (r.depth, r.node))),
        truncated_at_depth=truncated,
        unfollowed=tuple(sorted(set(unfollowed))),
        included_without_named_relation=tuple(sorted(set(unnamed))),
        rules_applied=tuple(sorted(applied)),
        rules_considered=considered,
        unknown_seeds=unknown_seeds,
        release_id=release_id,
        ontology_release=ontology_release,
        thresholds={
            "depth_bound": max_depth,
            # The ceiling is BOTH halves: whether the margin was
            # expanded at all, and which ratified relations it was
            # narrowed to. `None` here means "every lawful relation",
            # which is a materially wider audience than a named list —
            # so the two cases must be distinguishable in the seal.
            # **THIS IS NOT §5.6's "DOUBT-EXPANSION CEILING", AND A DOOR
            # WAS RIGHT THAT FILING IT UNDER THAT NAME WAS WORSE THAN
            # LEAVING IT OUT.** The ratified ceiling is GROUNDWORK §7d
            # row 9 — *"Doubt-expansion ceiling (fraction of tenant
            # population) — 10%"* — and §5.6 states it as *"any
            # expansion whose resolved set exceeds a fraction of the
            # tenant's population requires ratification before send."*
            # Nothing in this engine measures an expansion against a
            # population; step 2, which would, is unbuilt.
            #
            # What this key holds is the doubt SWITCH and the relation
            # filter this traversal consumed — real bounds, worth
            # sealing, and not that ceiling. Under the law's name they
            # ALSO made the seal's referee dead code, because this dict
            # is always non-empty: the one threshold that most needed
            # to be refused as absent was the one silently satisfied.
            "doubt_expansion": {
                "doubt": doubt,
                "relations": (sorted(set(clean_doubt_relations))
                              if clean_doubt_relations is not None else None)}})
