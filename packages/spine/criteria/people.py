"""§5.5 step 3 — resolve reached entities to PEOPLE, through memberships
valid in the impact window.

**WHAT THIS IS NOT.** It does not union declared dependencies (step 4,
which owns `declared_depends_on` and its `high_need_on_blocks` flag), it
does not dedupe into a final recipient set (step 5), and it seals
nothing (step 6). `spine.impact_snapshots` is untouched.

**IT READS `spine.memberships` DIRECTLY, AND THAT IS THE LAW, NOT A
LAPSE.** `expand.py` is forbidden the `spine` base tables because the
graph's epistemic-class gate lives in `graph.*` DEFINER views. The
mirror has the opposite shape: `0051` forbids **any relation anywhere**
from depending on it at any depth, precisely so that the only path is
the criteria engine's typed joins — *this* module. A view here would
break the law; a direct read is the law.

**AN ACTIVE CARD IS A REQUIRED PARAMETER.** §5.5's anti-locating guard
has three clauses and this repo had built one: *"person-membership reads
outside an active card context are access-logged anomalies (§7.4)"* was
absent everywhere. **`card_id` is now required by the signature**, so
this reader cannot run outside a card context at all — the strongest
half. **THE OTHER HALF IS STILL MISSING AND IS SAID HERE RATHER THAN
IMPLIED: there is no access log and no anomaly surface in this
schema** (measured: no `spine.*` table named for access, audit or
anomaly exists), so a read that happens by some other path is logged
nowhere. Building an anomaly log to satisfy a sentence would be
inventing a surface ahead of the §7.4 work that owns it.

**NOTHING HERE IS A REGISTRY I INVENTED.** Measured before building:
there is no freshness-threshold registry and no doubt-rule registry
anywhere in this repo — and `spine.impact_snapshots.threshold_versions`
shows the ratified shape, which is that thresholds are **recorded per
assessment**, not looked up. So the caller supplies the freshness
threshold and this function records it in the result.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from packages.spine.tenancy import assert_session_tenant


@dataclass(frozen=True)
class Recipient:
    """A person the assessment reaches, and the whole reason why.

    §5.5 step 5: *"each recipient carrying an inclusion-reason trace
    (edge path + membership source + rule versions)"*. All three halves
    are here — the entity path that reached their place, the membership
    that attached them to it, and the source that asserted it — because
    a recipient who cannot say why they were notified is a recipient
    nobody can defend.
    """
    member_ref: str
    entity_ref: str
    entity_path: tuple[tuple[str, str, str], ...]
    relation: str
    source: str
    as_of: datetime
    #: The membership's data is older than the caller's freshness
    #: threshold. §5.5 makes staleness ITS OWN DOUBT AXIS — stale data
    #: triggers inclusion-bias. **The bias itself is step 2's decision
    #: and step 2 is unbuilt**, so this marks and does not act.
    stale: bool = False
    #: The entity was reached through a doubt edge (§5.5 step 2's
    #: margin), carried through so a later step can tell a certain
    #: inclusion from a cautious one.
    under_doubt: bool = False


@dataclass(frozen=True)
class Audience:
    """The people, and every way this answer could be short."""
    recipients: tuple[Recipient, ...]
    #: §5.5: *"the criteria engine emits a `coverage_gap{class, since}`
    #: warning for any referenced class whose mirror is unpopulated — an
    #: empty class can never compute as a silent zero and seal as
    #: 'assessed'"*. DERIVED from the relation classes the schema
    #: ratifies, not from a list here.
    coverage_gap: tuple[str, ...] = field(default_factory=tuple)
    #: Sources with AT LEAST ONE assertion past the caller's threshold.
    #: **The docstring used to say "freshest" and the code has always
    #: said "any"** — a door measured a source with one 9-day row and
    #: one 1-hour row reported stale. `any` is the inclusion-biased
    #: reading and §5.5 wants inclusion at the margin, so the CODE is
    #: right and the word was wrong; step 2 is unbuilt and will consume
    #: this, so it is corrected before it has a reader.
    stale_sources: tuple[str, ...] = field(default_factory=tuple)
    freshness_threshold_seconds: int = 0
    #: Entities with NO membership row at all — a hallway has no
    #: residents. **This is now asked WITHOUT the window and
    #: supersession predicates**, because a door proved the first
    #: version stated a FALSEHOOD: `with_people` was built only from
    #: rows the WHERE clause returned, so an entity mid-SIS-re-mirror
    #: (old belief superseded, replacement not yet landed) reported
    #: byte-identically to a broom closet. The field built to
    #: distinguish *asked-and-empty* from *never-asked* could not
    #: distinguish *asked, people ARE there, my predicate dropped them*.
    entities_without_people: tuple[str, ...] = field(default_factory=tuple)
    #: Entities that DO have membership rows, every one of which this
    #: assessment's predicates excluded — the third case, which has no
    #: business hiding inside either of the other two. §5.5: narrowing
    #: without an operator act is forbidden HERE IN EVERY FORM.
    entities_whose_people_were_all_excluded: tuple[str, ...] = field(
        default_factory=tuple)
    #: §5.5 makes hitting step 1's depth bound a VISIBLE narrowing
    #: carrying the floor-4 clock, and `unknown_seeds` are entities the
    #: release never heard of. **Both reached step 3 and DIED THERE** —
    #: a door found the inseparability property piece 2 was built for
    #: broken by its first caller. They ride through now.
    truncated_at_depth: bool = False
    unfollowed: tuple[str, ...] = field(default_factory=tuple)
    unknown_seeds: tuple[str, ...] = field(default_factory=tuple)


def _relation_classes(cur) -> tuple[str, ...]:
    """The membership classes the SCHEMA ratifies, asked of the catalog.

    A literal list here would drift the day a class is ratified, and
    `coverage_gap` would then be silent about exactly the new class it
    exists to warn about.
    """
    cur.execute(
        "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
        "WHERE conrelid = 'spine.memberships'::regclass "
        "AND conname = 'memberships_relation_is_a_named_sis_relation'")
    row = cur.fetchone()
    if row is None:
        raise ValueError(
            "the memberships relation law is missing from the catalog, so "
            "the ratified class set cannot be derived and `coverage_gap` "
            "would be silent about every class")
    import re
    return tuple(sorted(re.findall(r"'([a-z_]+)'::text", row[0])))


def resolve_people(cur, *, tenant_id: str, card_id: str, expansion,
                   window_start: datetime, window_end: datetime,
                   now: datetime, freshness_threshold: timedelta) -> Audience:
    """Entities → people, as-valid-in-the-window, with every gap named.

    `card_id` is required and unused by the query on purpose: it is the
    ACTIVE CARD CONTEXT §5.5's anti-locating guard demands this read
    happen inside. A signature that cannot be called without one is the
    half of that clause this repo can actually enforce today.
    """
    if window_end <= window_start:
        raise ValueError("an impact window runs forward")
    for name, clock in (("now", now), ("window_start", window_start),
                        ("window_end", window_end)):
        if not isinstance(clock, datetime) or clock.tzinfo is None:
            raise TypeError(
                f"{name} must be a timezone-AWARE datetime: a naive one "
                "is compared in whatever timezone the session carries, "
                "and the comparison silently changes answer")
    if freshness_threshold <= timedelta(0):
        raise ValueError(
            "a freshness threshold of zero or less makes every "
            "membership stale, which is inclusion-bias by accident "
            "rather than by a rule somebody chose")
    if not card_id:
        raise ValueError(
            "§5.5: person-membership reads happen inside an ACTIVE CARD "
            "CONTEXT. This one has none")

    # **THE SIBLING I DID NOT SWEEP.** A door cured this axis in step 1
    # and I did not carry it here — where an empty result is NOBODY
    # NOTIFIED. Measured as a real NOSUPERUSER role: GUC unset → 0 rows,
    # GUC set → 1.
    assert_session_tenant(cur, tenant_id)
    reached = {r.node: r for r in expansion.reached}
    if not reached:
        raise ValueError(
            "the expansion reached nothing, so there is no entity to "
            "resolve people through — an empty audience returned "
            "cleanly is the silent zero §5.5 forbids")

    # ORDERED, because the trace is a PROOF: a door replayed a sibling
    # query with index scans disabled and got a different recorded
    # REASON for the same person. **`valid_from` IS IN THE SORT** — it
    # is in `0051`'s natural key and was missing here, so two legal
    # in-window rows for the same person/place/relation/source (
    # consecutive housing terms; a re-mirror with a corrected start)
    # tied on the WHOLE key and their order was planner-dependent. The
    # instability this comment claims to have cured was still reachable
    # through the ordinary SIS shape.
    cur.execute(
        "SELECT entity_ref, member_ref, relation, source, as_of, valid_from "
        "FROM spine.memberships "
        "WHERE tenant_id = %s AND entity_ref = ANY(%s) "
        "  AND superseded_at IS NULL "
        "  AND valid_from <= %s "
        "  AND (valid_to IS NULL OR valid_to > %s) "
        "ORDER BY entity_ref, member_ref, relation, source, valid_from",
        (tenant_id, sorted(reached), window_end, window_start))
    rows = cur.fetchall()

    recipients, stale_sources, with_people = [], set(), set()
    for entity_ref, member_ref, relation, source, as_of, _vf in rows:
        stale = (now - as_of) > freshness_threshold
        if stale:
            stale_sources.add(source)
        with_people.add(entity_ref)
        step = reached[entity_ref]
        recipients.append(Recipient(
            member_ref=member_ref, entity_ref=entity_ref,
            entity_path=step.path, relation=relation, source=source,
            as_of=as_of, stale=stale, under_doubt=step.under_doubt))

    # **THE THIRD CASE, asked WITHOUT this assessment's predicates.**
    # Which entities have ANY membership row at all, live or not — the
    # only way to tell "nobody lives here" from "my window and my
    # supersession filter dropped everyone who does".
    cur.execute(
        "SELECT DISTINCT entity_ref FROM spine.memberships "
        "WHERE tenant_id = %s AND entity_ref = ANY(%s) ORDER BY 1",
        (tenant_id, sorted(reached)))
    has_any_row = {r[0] for r in cur.fetchall()}

    # §5.5's coverage gap: a ratified class whose mirror is unpopulated
    # can never compute as a silent zero.
    classes = _relation_classes(cur)
    cur.execute(
        "SELECT DISTINCT relation FROM spine.memberships "
        "WHERE tenant_id = %s AND superseded_at IS NULL", (tenant_id,))
    populated = {r[0] for r in cur.fetchall()}
    return Audience(
        recipients=tuple(recipients),
        coverage_gap=tuple(c for c in classes if c not in populated),
        stale_sources=tuple(sorted(stale_sources)),
        freshness_threshold_seconds=int(freshness_threshold.total_seconds()),
        entities_without_people=tuple(sorted(set(reached) - has_any_row)),
        entities_whose_people_were_all_excluded=tuple(
            sorted((has_any_row - with_people))),
        # §5.5's visible narrowings from step 1, carried rather than
        # dropped at their first consumer.
        truncated_at_depth=bool(getattr(expansion, "truncated_at_depth", False)),
        unfollowed=tuple(getattr(expansion, "unfollowed", ())),
        unknown_seeds=tuple(getattr(expansion, "unknown_seeds", ())))
