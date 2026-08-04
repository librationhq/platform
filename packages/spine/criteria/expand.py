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

#: The marks that CONTINUE a traversal, and the direction each follows.
#: Derived from the ratified vocabulary rather than chosen here: `fwd`
#: follows src→dst, `rev` follows dst→src.
_FOLLOW = {"fwd": "fwd", "rev": "rev"}

#: `terminal` marks the five PERSON-ATTACHING edges — `member_of`,
#: `occupies`, `uses_route`, `uses_service`, `declared_depends_on`.
#:
#: **STEP 1 DOES NOT TRAVERSE THEM, AND THAT IS AN INTERPRETIVE CHOICE
#: I AM STATING RATHER THAN GUESSING.** §5.5 step 1 expands *entities*
#: across typed dependency edges; step 3 resolves *entities → people*.
#: These five are the edges that leave the entity graph and arrive at a
#: person, so they are step 3's business. The alternative was to guess a
#: DIRECTION the ontology does not state: all five are written
#: person→thing (`member occupies space`), so reaching a person from a
#: space means traversing them in REVERSE — an inference about semantics
#: the mark itself never makes. Guessing it here would put a person in
#: the entity set through a rule nobody ratified. If the founder means
#: step 1 to traverse them, the ontology should carry the direction.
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
    path: tuple[str, ...]
    under_doubt: bool = False


@dataclass(frozen=True)
class Expansion:
    """The reached set AND the honesty about its edges.

    **`truncated_at_depth` and `unfollowed` ride WITH the result**, not
    beside it: §5.5 makes hitting the bound a visible narrowing, and a
    caller that can read `reached` without reading these would be the
    silent miss the law names.
    """
    reached: tuple[Reached, ...]
    truncated_at_depth: bool
    unfollowed: tuple[str, ...] = field(default_factory=tuple)
    rules_applied: tuple[tuple[str, str], ...] = field(default_factory=tuple)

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
    cur.execute(
        "SELECT edge_type, expands, rule FROM graph.edge_expansion "
        "WHERE release_id = %s", (ontology_release,))
    return {row[0]: {"expands": row[1], **(row[2] or {})}
            for row in cur.fetchall()}


def expand(cur, *, release_id: str, ontology_release: str,
           seeds: list[str], max_depth: int, doubt: bool = False
           ) -> Expansion:
    """Breadth-first across the ratified edge rules, bounded and honest.

    `doubt` turns on §5.5 step 2's expansions at the margin — the
    `doubt_only` edges. It is a PARAMETER and not a default because the
    caller (step 2) decides from the staleness and issue-class axes;
    this function does not guess.

    `max_depth` is required and unbounded traversal is not offered: §5.5
    says the depth is bounded and that hitting the bound is VISIBLE.
    """
    if max_depth < 0:
        raise ValueError("a negative depth is not a bound")
    rules = expansion_rules(cur, ontology_release)
    if not rules:
        raise ValueError(
            f"ontology release {ontology_release!r} ratifies no edge "
            "rules, so there is nothing lawful to traverse — expanding "
            "against an empty rule set would silently return the seeds "
            "and look like a complete assessment")

    seen: dict[str, Reached] = {}
    for s in seeds:
        seen.setdefault(s, Reached(node=s, depth=0, path=()))
    frontier = [seen[s] for s in seeds if seen[s].depth == 0]
    applied: set[tuple[str, str]] = set()
    unfollowed: list[str] = []
    truncated = False

    depth = 0
    while frontier:
        if depth >= max_depth:
            # THE BOUND, AND ITS HONESTY. The frontier that would have
            # been followed is reported, not dropped.
            if frontier:
                truncated = True
                unfollowed.extend(sorted({f.node for f in frontier}))
            break
        depth += 1
        nxt: list[Reached] = []
        for here in frontier:
            for edge_type, rule in sorted(rules.items()):
                mark = rule.get("expands")
                if mark in _FOLLOW:
                    direction = _FOLLOW[mark]
                elif mark == _DOUBT_ONLY and doubt:
                    direction = "fwd"
                else:
                    # `none`; `routing_never`; `terminal`; and
                    # `doubt_only` with doubt off. `routing_never` marks
                    # the OWNERSHIP edges (route_to / backup_to /
                    # escalates_to / governed_by) — traversing those for
                    # IMPACT would make a manager an affected person.
                    # `terminal` is step 3's, per the note above.
                    continue
                near, far = (("src_node", "dst_node") if direction == "fwd"
                             else ("dst_node", "src_node"))
                cur.execute(
                    f"SELECT {far} FROM graph.edges WHERE release_id = %s "
                    f"AND ontology_release = %s AND edge_type = %s "
                    f"AND {near} = %s",
                    (release_id, ontology_release, edge_type, here.node))
                for (other,) in cur.fetchall():
                    applied.add((edge_type, mark))
                    if other in seen:
                        continue
                    step = Reached(
                        node=other, depth=depth,
                        path=here.path + (f"{edge_type}:{here.node}",),
                        under_doubt=here.under_doubt or mark == _DOUBT_ONLY)
                    seen[other] = step
                    nxt.append(step)
        frontier = nxt

    return Expansion(
        reached=tuple(sorted(seen.values(), key=lambda r: (r.depth, r.node))),
        truncated_at_depth=truncated,
        unfollowed=tuple(sorted(set(unfollowed))),
        rules_applied=tuple(sorted(applied)))
