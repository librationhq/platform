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

from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone as _tz
import math
import uuid

_UTC = _tz.utc

from packages.spine.reasons import (
    has_visible_character,
    require_canonical_uuid,
)
from packages.spine.criteria.expand import Expansion, Reached, expansion_rules
from packages.spine.workorder.contract import is_name_shaped
from packages.spine.tenancy import assert_session_tenant, session_tenant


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
    as_of: object
    #: The membership's data is older than the caller's freshness
    #: threshold. §5.5 makes staleness ITS OWN DOUBT AXIS — stale data
    #: triggers inclusion-bias. **The bias itself is step 2's decision
    #: and step 2 is unbuilt**, so this marks and does not act.
    stale: bool = False
    #: §5.5 step 4: *"their holders are flagged `high_need` where the
    #: declaration says the failure blocks them"*. **Derived from the
    #: ontology's own `declared_depends_on` rule**, which carries
    #: `high_need_on_blocks` — never hardcoded here, and never inferred
    #: from the declaration's free-text relation, because **no ratified
    #: relation vocabulary for declarations exists** (measured) and
    #: guessing which phrasings "block" would decide a person's urgency
    #: by a rule nobody wrote.
    high_need: bool = False
    #: This person came from their OWN standing declaration (D-047),
    #: not from an institutional membership. §5.5 unions the two, and an
    #: operator narrowing the audience must be able to see which is
    #: which — a member who asked to be told is not the same fact as a
    #: registrar row.
    declared: bool = False
    #: The entity was reached through a doubt edge (§5.5 step 2's
    #: margin), carried through so a later step can tell a certain
    #: inclusion from a cautious one.
    under_doubt: bool = False
    #: **THE REFERENCE §5.6 REQUIRES A SNAPSHOT TO HOLD INSTEAD OF THE
    #: PERSON.** A sealed trace carries this row id, not the
    #: person↔place pair — so the person-content stays in the table
    #: D-023.1's shred clock can reach and the anti-locating guard
    #: already governs.
    membership_ref: str = ""


@dataclass(frozen=True)
class Audience:
    """The people, and every way this answer could be short."""
    recipients: tuple[Recipient, ...]
    #: §5.5: *"the criteria engine emits a `coverage_gap{class, since}`
    #: warning for any referenced class whose mirror is unpopulated — an
    #: empty class can never compute as a silent zero and seal as
    #: 'assessed'"*. DERIVED from the relation classes the schema
    #: ratifies, not from a list here.
    coverage_gap: tuple[tuple[str, object], ...] = field(default_factory=tuple)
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
    #: Entities with no exact-match membership whose ref differs from a
    #: mirrored one ONLY BY CASE. `0050`'s `[!-~]` law already makes
    #: whitespace impossible, but nothing gives `graph.nodes.node_id`
    #: and `spine.memberships.entity_ref` a SHARED normalization law, so
    #: a case-skewed mirror row degrades into "nobody lives there". A
    #: door found it; naming it turns a silent miss into a visible one
    #: **without inventing a normalization rule nobody ratified.**
    possible_ref_case_mismatch: tuple[str, ...] = field(default_factory=tuple)
    #: Member refs that differ from another reason's ONLY BY CASE.
    #: Nothing gives `memberships.member_ref` and
    #: `declared_dependencies.member_ref` a shared normalization law, so
    #: a registrar `AB1234` and the member's own declaration `ab1234`
    #: deduped to TWO people — one phantom — **in the function whose
    #: whole purpose is one person, one recipient**, inflating the count
    #: the >5%/>25 bands measure and splitting the `high_need` holder
    #: off from their membership row. Named, never folded: folding would
    #: silently change who is notified under a rule nobody ratified.
    possible_member_ref_case_mismatch: tuple[str, ...] = field(
        default_factory=tuple)
    #: §5.5 step 5's deduped recipient SET — ONE entry per person,
    #: carrying every reason. **`None` until `dedupe()` runs; an empty
    #: TUPLE means genuinely nobody.** A door found these two states
    #: byte-identical when the field defaulted to `()` — the silent zero
    #: §5.5 forbids, **in the one field this file says a sealed
    #: `recipient_count` must be derived from**, and the same defect
    #: this file had already cured one field up for
    #: `entities_without_people`. `spine.impact_snapshots` is
    #: INSERT-only with an ENABLE ALWAYS trigger, so a `recipient_count
    #: = 0` sealed for a campus with people in the blast radius would be
    #: immutable and unreproducible.
    #:
    #: `recipient_count` must be measured from HERE: `0006` gave that
    #: column no comment saying what it counts, and §5.5's bands say
    #: ">25 MEMBERS", not ">25 membership rows".
    people: "tuple[Person, ...] | None" = None
    #: Entities whose declarations were ALL revoked — the third case
    #: for step 4, which the sibling already had for step 3. "Nobody
    #: declared a dependency on this elevator" and "everyone who did has
    #: withdrawn" are different facts, and the second is worth seeing
    #: before an operator narrows.
    entities_whose_declarations_were_all_revoked: tuple[str, ...] = field(
        default_factory=tuple)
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
    #: **THE ONE STEP-1 FACT THAT IS A WIDENING, NOT A NARROWING** —
    #: the founder's C5-9 ruling. Entities the doubt margin included
    #: through an adjacency whose `attrs` names no relation, i.e. by
    #: §5.5's default rather than by the caller's chosen relations. It
    #: rides for the same reason its siblings do: an operator deciding
    #: whom to remove must be able to tell an entity a ratified
    #: relation reached from one the default let in, and after step 6
    #: the row can never be told anything again.
    included_without_named_relation: tuple[str, ...] = field(
        default_factory=tuple)
    #: §5.5 step 5's trace is *"edge path + membership source + RULE
    #: VERSIONS"*, and a door found the third missing: the releases and
    #: the rules that produced the reached set died at step 3, so step
    #: 6 could not have filled `impact_snapshots.criteria_version` or
    #: `graph_release_ref` — both `NOT NULL` — from the value it is
    #: handed. Carried now.
    #: **THE ASSESSMENT THIS AUDIENCE IS OF.** `resolve_people`
    #: requires a card precisely to bind the read to a card context
    #: (§5.5's anti-locating guard) — and a door found **the binding did
    #: not survive into the value**, so a caller could concatenate two
    #: assessments of two different incidents and dedupe them into one
    #: person-set with no guard at all. It survives now, and `dedupe()`
    #: refuses an audience that carries none.
    tenant_id: str = ""
    card_id: str = ""
    release_id: str = ""
    ontology_release: str = ""
    rules_applied: tuple = field(default_factory=tuple)
    #: Thresholds carried from the step that consumed them. **NOT
    #: every input that step consumed:** `window_start`, `window_end`
    #: and `now` decide who is in the set and every `stale` flag, and
    #: reach no seal — so the computation cannot be re-run from the
    #: sealed row. §5.6 makes digest VERIFICATION the durable proof
    #: property rather than re-running, so nothing claims otherwise;
    #: this said "every step consumed" until a door measured it.
    #: See `Expansion.thresholds` for why the seal must not enumerate
    #: these itself.
    thresholds: dict = field(default_factory=dict)


def _canonical_tenant_id(tenant_id: object) -> str:
    """Strictly canonicalize a PostgreSQL UUID ``tenant_id`` before SQL
    (#3175), never reflecting raw untrusted input in the refusal."""
    if type(tenant_id) is not str and type(tenant_id) is not uuid.UUID:
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced), "
            f"got {type(tenant_id).__name__}"
        )
    try:
        return require_canonical_uuid(tenant_id, field="tenant_id")
    except ValueError:
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _canonical_card_id(card_id: object) -> str:
    """Strictly canonicalize a PostgreSQL UUID ``card_id`` before SQL
    (#3175), refusing whitespace-padded / ``urn:uuid:`` / non-UUID values
    before any query and never reflecting raw untrusted input."""
    if card_id is None or (
        type(card_id) is str and not has_visible_character(card_id)
    ):
        raise ValueError(
            "§5.5: person-membership reads happen inside an ACTIVE CARD "
            "CONTEXT. This one has none"
        )
    if type(card_id) is not str and type(card_id) is not uuid.UUID:
        raise ValueError(
            "card_id is not a readable UUID, so this read has no card "
            "context — §5.5 makes reads outside one an anomaly "
            f"(got {type(card_id).__name__})"
        )
    try:
        return require_canonical_uuid(card_id, field="card_id")
    except ValueError:
        raise ValueError(
            "card_id is not a readable UUID, so this read has no card "
            "context — §5.5 makes reads outside one an anomaly"
        ) from None


def _require_aware_datetime(
    clock: object, *, name: str, exc_type: type[Exception] = TypeError
) -> datetime:
    """Require an exact timezone-aware ``datetime`` and re-materialize it
    onto stdlib UTC once (#3396) so subclass ``__le__``/``@property tzinfo``
    and hostile ``tzinfo.utcoffset()`` cannot flip across checks."""
    if type(clock) is not datetime:
        raise exc_type(
            f"{name} must be a timezone-AWARE datetime: a naive one "
            "is compared in whatever timezone the session carries, "
            "and the comparison silently changes answer"
        )
    tz = clock.tzinfo
    if tz is None:
        raise exc_type(
            f"{name} must be a timezone-AWARE datetime: a naive one "
            "is compared in whatever timezone the session carries, "
            "and the comparison silently changes answer"
        )
    try:
        offset = tz.utcoffset(clock)
    except Exception:
        raise exc_type(
            f"{name} must be a timezone-AWARE datetime: a naive one "
            "is compared in whatever timezone the session carries, "
            "and the comparison silently changes answer"
        ) from None
    if type(offset) is not timedelta or not (
        -timedelta(days=1) < offset < timedelta(days=1)
    ):
        raise exc_type(
            f"{name} must be a timezone-AWARE datetime: a naive one "
            "is compared in whatever timezone the session carries, "
            "and the comparison silently changes answer"
        )
    try:
        return (
            datetime(
                clock.year,
                clock.month,
                clock.day,
                clock.hour,
                clock.minute,
                clock.second,
                clock.microsecond,
                tzinfo=_UTC,
            )
            - offset
        )
    except OverflowError:
        raise exc_type(f"{name} overflows UTC datetime range") from None


def _snapshot_str_seq(value: object, *, field: str) -> tuple[str, ...]:
    vtype = type(value)
    if vtype is not tuple and vtype is not list:
        raise ValueError(
            f"{field} must be a tuple or list of exact strings, got {vtype.__name__}"
        )
    items = tuple(value)
    for item in items:
        if type(item) is not str:
            raise ValueError(
                f"{field} entries must be exact strings, got {type(item).__name__}"
            )
    return items


def _snapshot_entity_path(
    path: object,
) -> tuple[tuple[str | None, str, str | None], ...]:
    ptype = type(path)
    if ptype is not tuple and ptype is not list:
        raise ValueError(
            f"entity_path must be a tuple or list, got {ptype.__name__}"
        )
    edges = []
    for edge in path:
        etype = type(edge)
        if etype is not tuple and etype is not list:
            raise ValueError(
                f"entity_path edges must be tuples or lists, got {etype.__name__}"
            )
        edge_items = tuple(edge)
        if len(edge_items) != 3:
            raise ValueError(
                f"entity_path edges must have 3 elements, got {len(edge_items)}"
            )
        src, kind, dst = edge_items
        if src is not None and type(src) is not str:
            raise ValueError(
                f"entity_path edge src must be str or None, got {type(src).__name__}"
            )
        if type(kind) is not str:
            raise ValueError(
                f"entity_path edge type must be exact str, got {type(kind).__name__}"
            )
        if dst is not None and type(dst) is not str:
            raise ValueError(
                f"entity_path edge dst must be str or None, got {type(dst).__name__}"
            )
        edges.append((src, kind, dst))
    return tuple(edges)


def _require_complete_audience(audience: object) -> Audience:
    """Require an exact ``Audience`` with all dataclass attributes present
    (defeating ``object.__new__(Audience)`` / stripped ``__dict__``)."""
    if type(audience) is not Audience:
        raise ValueError(
            f"audience must be an exact Audience, got {type(audience).__name__}"
        )
    try:
        _ = (
            audience.recipients,
            audience.coverage_gap,
            audience.stale_sources,
            audience.freshness_threshold_seconds,
            audience.entities_without_people,
            audience.possible_ref_case_mismatch,
            audience.possible_member_ref_case_mismatch,
            audience.people,
            audience.entities_whose_declarations_were_all_revoked,
            audience.entities_whose_people_were_all_excluded,
            audience.truncated_at_depth,
            audience.unfollowed,
            audience.unknown_seeds,
            audience.included_without_named_relation,
            audience.tenant_id,
            audience.card_id,
            audience.release_id,
            audience.ontology_release,
            audience.rules_applied,
            audience.thresholds,
        )
    except AttributeError:
        raise ValueError("audience is missing required Audience fields") from None
    return audience


def _snapshot_reached(expansion: object) -> dict[str, Reached]:
    if type(expansion) is not Expansion:
        raise ValueError(
            f"expansion must be an exact Expansion, got {type(expansion).__name__}"
        )
    try:
        raw = expansion.reached
    except AttributeError:
        raise ValueError("expansion is missing required Expansion fields") from None
    rtype = type(raw)
    if rtype is not tuple and rtype is not list:
        raise ValueError(
            f"expansion.reached must be a tuple or list, got {rtype.__name__}"
        )
    reached: dict[str, Reached] = {}
    for r in raw:
        if type(r) is not Reached:
            raise ValueError(
                f"expansion.reached entries must be exact Reached, got {type(r).__name__}"
            )
        try:
            node = r.node
            _depth = r.depth
            path = r.path
            under_doubt = r.under_doubt
        except AttributeError:
            raise ValueError("Reached entry is missing required fields") from None
        if type(node) is not str:
            raise ValueError(
                f"Reached.node must be an exact str, got {type(node).__name__}"
            )
        if type(under_doubt) is not bool:
            raise ValueError(
                f"Reached.under_doubt must be an exact bool, got {type(under_doubt).__name__}"
            )
        step_path = _snapshot_entity_path(path)
        reached[node] = replace(r, path=step_path)
    return reached


def _snapshot_recipients(raw: object) -> tuple[Recipient, ...]:
    rtype = type(raw)
    if rtype is not tuple and rtype is not list:
        raise ValueError(
            f"recipients must be a tuple or list, got {rtype.__name__}"
        )
    items = tuple(raw)
    frozen: list[Recipient] = []
    for r in items:
        if type(r) is not Recipient:
            raise ValueError(
                f"recipients must contain exact Recipient instances, got {type(r).__name__}"
            )
        try:
            member_ref = r.member_ref
            entity_ref = r.entity_ref
            entity_path_raw = r.entity_path
            relation = r.relation
            source = r.source
            _as_of = r.as_of
            high_need = r.high_need
            under_doubt = r.under_doubt
            stale = r.stale
            declared = r.declared
            membership_ref = r.membership_ref
        except AttributeError:
            raise ValueError("Recipient entry is missing required fields") from None
        if type(member_ref) is not str:
            raise ValueError(
                f"Recipient.member_ref must be an exact str, got {type(member_ref).__name__}"
            )
        if type(entity_ref) is not str:
            raise ValueError(
                f"Recipient.entity_ref must be an exact str, got {type(entity_ref).__name__}"
            )
        if type(relation) is not str:
            raise ValueError(
                f"Recipient.relation must be an exact str, got {type(relation).__name__}"
            )
        if type(source) is not str:
            raise ValueError(
                f"Recipient.source must be an exact str, got {type(source).__name__}"
            )
        if (
            type(high_need) is not bool
            or type(under_doubt) is not bool
            or type(stale) is not bool
            or type(declared) is not bool
        ):
            raise ValueError("Recipient boolean flags must be exact bools")
        if membership_ref is not None and type(membership_ref) is not str:
            raise ValueError(
                "Recipient.membership_ref must be an exact str or None, got "
                f"{type(membership_ref).__name__}"
            )
        entity_path = _snapshot_entity_path(entity_path_raw)
        frozen.append(replace(r, entity_path=entity_path))
    return tuple(frozen)


def _copy_threshold_value(value: object, *, where: str, depth: int = 0):
    """Deep-copy exact JSON-primitive threshold containers into fresh objects
    so post-validation caller mutation cannot alter what is sealed (#3397)."""
    if depth > 4:
        raise ValueError(
            f"threshold {where!r} nests deeper than a threshold needs "
            f"to; this row is INSERT-only"
        )
    if value is None:
        return None
    vtype = type(value)
    if vtype is bool or vtype is int or vtype is str:
        return value
    if vtype is float:
        if not math.isfinite(value):
            raise ValueError(
                f"threshold {where!r} is a non-finite float, which this "
                "immutable jsonb row rejects"
            )
        return value
    if vtype is list or vtype is tuple:
        return [
            _copy_threshold_value(item, where=f"{where}[{i}]", depth=depth + 1)
            for i, item in enumerate(value)
        ]
    if vtype is dict:
        copied = {}
        for key, item in value.items():
            if type(key) is not str:
                raise ValueError(
                    f"threshold {where!r} has a {type(key).__name__} key, "
                    "which is not a shape this immutable row accepts"
                )
            copied[key] = _copy_threshold_value(
                item, where=f"{where}.{key}", depth=depth + 1
            )
        return copied
    raise ValueError(
        f"threshold {where!r} is a {vtype.__name__}, which is not "
        f"a shape this immutable row accepts"
    )


def assert_active_card(cur, tenant_id: str, card_id: str) -> None:
    """§5.5's anti-locating guard: person-membership reads happen inside
    an ACTIVE CARD CONTEXT.

    **THIS IS ONE FUNCTION BECAUSE I WROTE THE CHECK TWICE AND GOT IT
    WRONG THE SECOND TIME.** A door found `resolve_people` treating
    "active" as a non-empty string; I cured it there — and then wrote
    `union_declared_dependencies` **in the same file, one hundred lines
    down, with the identical defect**, on the table whose own migration
    argues it is GRAVER. A second door found that. **ONE REFEREE FOR
    ALL COPIES OF A LAW**, and a law worth curing is worth extracting.

    The card must EXIST, be THIS TENANT's, and not be a §5.9 TERMINAL —
    derived from the ratified set, so §5.9 adding one tightens both
    callers the same day.
    """
    from packages.spine.statespec.model import TERMINALS
    canonical_tenant_id = _canonical_tenant_id(tenant_id)
    canonical_card_id = _canonical_card_id(card_id)
    cur.execute(
        "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
        (canonical_tenant_id, canonical_card_id),
    )
    card = cur.fetchone()
    if card is None:
        raise ValueError(
            "card does not exist in this tenant, so this "
            "read has no card context at all — §5.5 makes reads outside "
            "one an access-logged anomaly")
    card_base = card[0]
    if type(card_base) is str and card_base in {b.value for b in TERMINALS}:
        raise ValueError(
            f"card is {card_base!r}, a §5.9 TERMINAL: who is "
            "affected is not a question a closed card asks, and §5.5 "
            "says these reads happen inside an ACTIVE card context")


def _relation_classes(cur) -> tuple[str, ...]:
    """The membership classes the SCHEMA ratifies, asked of the catalog.

    A literal list here would drift the day a class is ratified, and
    `coverage_gap` would then be silent about exactly the new class it
    exists to warn about.

    **BUT A DOOR SHOWED THE DERIVATION COULD GO SILENT TOO.** It is a
    regex over `pg_get_constraintdef`, and it measured three ways to
    break it invisibly: a class named outside `[a-z_]+` was DROPPED, an
    unrelated `AND` clause invented a PHANTOM class, and a retyped
    column returned `()` — **taking the whole warning offline while
    raising nothing.** The anti-silent-zero mechanism becoming a silent
    zero is the worst shape in this repo. So the SHAPE of the
    constraint is verified before it is trusted: anything this parser
    does not fully understand REFUSES.
    """
    import re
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
    return parse_relation_law(row[0])


def parse_relation_law(definition: str) -> tuple[str, ...]:
    """The parse, split out as a PURE function of the constraint text.

    Not a refactor for tidiness: a sabotage of the refusal below
    SURVIVED, because no fixture could reshape a ratified constraint
    without mutating the live schema and poisoning every sibling test.
    **A sabotage is only a proof if a fixture exists that could show the
    defect** — so the defect is made reachable by hand-written text
    instead of by DDL.
    """
    import re
    if type(definition) is not str:
        raise ValueError(
            "relation law definition must be an exact str, got "
            f"{type(definition).__name__}"
        )
    # The exact shape this parser understands, and nothing else. A
    # reshaped constraint is LOUD now instead of empty.
    shape = re.fullmatch(
        r"CHECK \(\(relation = ANY \(ARRAY\[(?P<items>[^\]]+)\]\)\)\)",
        definition.strip())
    if shape is None:
        raise ValueError(
            "the memberships relation law is no longer a plain "
            f"`relation = ANY (ARRAY[...])`: {definition!r}. This parser "
            "would return a WRONG or EMPTY class set and `coverage_gap` "
            "would go quiet — the anti-silent-zero mechanism becoming a "
            "silent zero. Teach it the new shape deliberately")
    items = [i.strip() for i in shape.group("items").split(",")]
    classes = []
    for item in items:
        one = re.fullmatch(r"'([^']*)'::text", item)
        if one is None:
            raise ValueError(
                f"a member of the relation law is not a plain literal: "
                f"{item!r}. Dropping it would make `coverage_gap` silent "
                "about that class")
        classes.append(one.group(1))
    if not classes:
        raise ValueError("the relation law ratifies no class at all")
    return tuple(sorted(classes))


def resolve_people(cur, *, tenant_id: str, card_id: str, expansion,
                   window_start: datetime, window_end: datetime,
                   now: datetime, freshness_threshold: timedelta) -> Audience:
    """Entities → people, as-valid-in-the-window, with every gap named.

    `card_id` is required and unused by the query on purpose: it is the
    ACTIVE CARD CONTEXT §5.5's anti-locating guard demands this read
    happen inside. A signature that cannot be called without one is the
    half of that clause this repo can actually enforce today.
    """
    now = _require_aware_datetime(now, name="now", exc_type=TypeError)
    window_start = _require_aware_datetime(
        window_start, name="window_start", exc_type=TypeError
    )
    window_end = _require_aware_datetime(
        window_end, name="window_end", exc_type=TypeError
    )
    if window_end <= window_start:
        raise ValueError("an impact window runs forward")
    if type(freshness_threshold) is not timedelta:
        raise TypeError(
            "freshness_threshold must be an exact timedelta, got "
            f"{type(freshness_threshold).__name__}"
        )
    if freshness_threshold <= timedelta(0):
        raise ValueError(
            "a freshness threshold of zero or less makes every "
            "membership stale, which is inclusion-bias by accident "
            "rather than by a rule somebody chose")
    reached = _snapshot_reached(expansion)
    try:
        truncated_at_depth = expansion.truncated_at_depth
        raw_unfollowed = expansion.unfollowed
        raw_unknown_seeds = expansion.unknown_seeds
        raw_included_unnamed = expansion.included_without_named_relation
        release_id = expansion.release_id
        ontology_release = expansion.ontology_release
        raw_rules = expansion.rules_applied
        raw_exp_thresholds = expansion.thresholds
    except AttributeError:
        raise ValueError("expansion is missing required Expansion fields") from None
    if type(truncated_at_depth) is not bool:
        raise ValueError(
            "expansion.truncated_at_depth must be an exact bool, got "
            f"{type(truncated_at_depth).__name__}"
        )
    unfollowed = _snapshot_str_seq(raw_unfollowed, field="expansion.unfollowed")
    unknown_seeds = _snapshot_str_seq(
        raw_unknown_seeds, field="expansion.unknown_seeds"
    )
    included_without_named_relation = _snapshot_str_seq(
        raw_included_unnamed,
        field="expansion.included_without_named_relation",
    )
    if type(release_id) is not str:
        raise ValueError(
            "expansion.release_id must be an exact str, got "
            f"{type(release_id).__name__}"
        )
    if type(ontology_release) is not str:
        raise ValueError(
            "expansion.ontology_release must be an exact str, got "
            f"{type(ontology_release).__name__}"
        )
    rules_type = type(raw_rules)
    if rules_type is not tuple and rules_type is not list:
        raise ValueError(
            "expansion.rules_applied must be a tuple or list, got "
            f"{rules_type.__name__}"
        )
    rules_applied = tuple(
        _snapshot_str_seq(pair, field="expansion.rules_applied[]")
        for pair in raw_rules
    )
    if type(raw_exp_thresholds) is not dict:
        raise ValueError(
            "expansion.thresholds must be an exact dict, got "
            f"{type(raw_exp_thresholds).__name__}"
        )
    exp_thresholds: dict = {}
    for k, v in raw_exp_thresholds.items():
        if type(k) is not str:
            raise ValueError(
                f"expansion.thresholds key must be an exact str, got {type(k).__name__}"
            )
        exp_thresholds[k] = _copy_threshold_value(v, where=k)

    # **THE SIBLING I DID NOT SWEEP.** A door cured this axis in step 1
    # and I did not carry it here — where an empty result is NOBODY
    # NOTIFIED. Measured as a real NOSUPERUSER role: GUC unset → 0 rows,
    # GUC set → 1.
    if type(tenant_id) is not str and type(tenant_id) is not uuid.UUID:
        try:
            session_tenant(cur)
        except ValueError:
            raise
        except Exception:
            pass
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced), "
            f"got {type(tenant_id).__name__}"
        )
    assert_session_tenant(cur, tenant_id)
    tenant_id = _canonical_tenant_id(tenant_id)
    card_id = _canonical_card_id(card_id)
    assert_active_card(cur, tenant_id, card_id)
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
        "SELECT entity_ref, member_ref, relation, source, as_of, valid_from, "
        "membership_id "
        "FROM spine.memberships "
        "WHERE tenant_id = %s AND entity_ref = ANY(%s) "
        "  AND superseded_at IS NULL "
        "  AND valid_from <= %s "
        "  AND (valid_to IS NULL OR valid_to > %s) "
        "ORDER BY entity_ref, member_ref, relation, source, valid_from",
        (tenant_id, sorted(reached), window_end, window_start))
    rows = cur.fetchall()

    recipients, stale_sources, with_people = [], set(), set()
    for entity_ref, member_ref, relation, source, as_of, _vf, mid in rows:
        as_of_utc = _require_aware_datetime(as_of, name="as_of", exc_type=ValueError)
        stale = (now - as_of_utc) > freshness_threshold
        if stale:
            stale_sources.add(source)
        with_people.add(entity_ref)
        step = reached[entity_ref]
        recipients.append(Recipient(
            member_ref=member_ref, entity_ref=entity_ref,
            entity_path=step.path, relation=relation, source=source,
            as_of=as_of_utc, stale=stale, under_doubt=step.under_doubt,
            membership_ref=str(mid)))

    # **THE THIRD CASE, asked WITHOUT this assessment's predicates.**
    # Which entities have ANY membership row at all, live or not — the
    # only way to tell "nobody lives here" from "my window and my
    # supersession filter dropped everyone who does".
    cur.execute(
        "SELECT DISTINCT entity_ref FROM spine.memberships "
        "WHERE tenant_id = %s AND entity_ref = ANY(%s) ORDER BY 1",
        (tenant_id, sorted(reached)))
    has_any_row = {r[0] for r in cur.fetchall()}

    # ⑤ a ref that matches only when case is ignored — reported, never
    # silently joined on, because normalizing here would invent a law.
    missing = sorted(set(reached) - has_any_row)
    case_skew = ()
    if missing:
        cur.execute(
            "SELECT DISTINCT m.entity_ref FROM spine.memberships m "
            "WHERE m.tenant_id = %s AND lower(m.entity_ref) = ANY(%s) "
            "ORDER BY 1", (tenant_id, [e.lower() for e in missing]))
        skewed = {r[0].lower() for r in cur.fetchall()}
        case_skew = tuple(e for e in missing if e.lower() in skewed)

    # §5.5's coverage gap: a ratified class whose mirror is unpopulated
    # can never compute as a silent zero.
    classes = _relation_classes(cur)
    cur.execute(
        "SELECT DISTINCT relation FROM spine.memberships "
        "WHERE tenant_id = %s AND superseded_at IS NULL", (tenant_id,))
    populated = {r[0] for r in cur.fetchall()}
    cur.execute("SELECT min(mirrored_at) FROM spine.memberships "
                "WHERE tenant_id = %s", (tenant_id,))
    mirroring_began = cur.fetchone()[0]
    return Audience(
        recipients=tuple(recipients),
        coverage_gap=tuple((c, mirroring_began) for c in classes
                           if c not in populated),
        stale_sources=tuple(sorted(stale_sources)),
        freshness_threshold_seconds=int(freshness_threshold.total_seconds()),
        entities_without_people=tuple(missing),
        possible_ref_case_mismatch=case_skew,
        entities_whose_people_were_all_excluded=tuple(
            sorted((has_any_row - with_people))),
        # §5.5's visible narrowings from step 1, carried rather than
        # dropped at their first consumer.
        truncated_at_depth=truncated_at_depth,
        unfollowed=unfollowed,
        unknown_seeds=unknown_seeds,
        # C5-9's widening at the margin, carried for the same reason:
        # a door found step 1's honesty dying at its first consumer.
        included_without_named_relation=included_without_named_relation,
        tenant_id=str(tenant_id),
        card_id=str(card_id),
        release_id=release_id,
        ontology_release=ontology_release,
        rules_applied=rules_applied,
        # **NOT `getattr(..., {})`.** A narrower object that reached
        # here would silently seal an assessment with no bounds
        # recorded, which is the exact defect §5.6 names. Direct access
        # fails at the mistake instead of at the immutable row.
        thresholds=exp_thresholds)


def union_declared_dependencies(cur, *, tenant_id: str, card_id: str,
                                expansion, audience: Audience,
                                ontology_release: str) -> Audience:
    """§5.5 step 4 — *"Union declared dependencies (their holders are
    flagged `high_need` where the declaration says the failure blocks
    them)"*.

    **WHAT THIS IS NOT.** It does not dedupe (step 5 — a person reached
    BOTH by a membership and by their own declaration appears twice, and
    a door already pinned that duplicate); it seals nothing (step 6).

    **A REVOKED DECLARATION DOES NOT NOTIFY.** E10.6 makes the
    declaration the member's own to see and revoke, and `0054` makes the
    revocation something the system cannot undo. Revocation is checked
    here as a live filter, not as a nicety.

    **`target_kind` IS DELIBERATELY NOT IN THE WHERE CLAUSE, AND THAT
    DECISION IS RECORDED HERE RATHER THAN LEFT TO BE INFERRED.** It is
    `0006`'s four-value type domain (`asset|route|space|service`), and
    the ontology's entity types are a different, larger vocabulary —
    joining them would need a mapping **nobody ratified**. A door
    checked whether ignoring it can notify the wrong person and found it
    **cannot today**: `spine.graph_nodes`' primary key makes one ref one
    entity within a release, so a declaration on `service X` and a space
    reached as `X` cannot both exist. The residual is honest and small:
    a declaration asserting a kind the release contradicts is accepted
    as a hit, and that is a transparency defect, not a mis-notification.

    **`high_need` IS READ FROM THE ONTOLOGY, NOT DECIDED HERE.** §5.5
    says holders are flagged where *the declaration says the failure
    blocks them*, and the ratified `declared_depends_on` rule carries
    `high_need_on_blocks`. The declaration's own `relation` is FREE TEXT
    — D-047's examples are illustrations and **no ratified relation
    vocabulary exists** — so inferring "blocks" from a member's phrasing
    would decide their urgency by a rule nobody wrote.
    """
    reached = _snapshot_reached(expansion)
    audience = _require_complete_audience(audience)
    if type(ontology_release) is not str:
        raise ValueError(
            "ontology_release must be an exact str, got "
            f"{type(ontology_release).__name__}"
        )
    try:
        pinned = expansion.ontology_release
    except AttributeError:
        raise ValueError("expansion is missing required Expansion fields") from None
    if type(pinned) is not str:
        raise ValueError(
            "expansion.ontology_release must be an exact str, got "
            f"{type(pinned).__name__}"
        )
    prior_recipients = _snapshot_recipients(audience.recipients)
    prior_ref_mismatch = _snapshot_str_seq(
        audience.possible_ref_case_mismatch,
        field="audience.possible_ref_case_mismatch",
    )

    if type(tenant_id) is not str and type(tenant_id) is not uuid.UUID:
        try:
            session_tenant(cur)
        except ValueError:
            raise
        except Exception:
            pass
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced), "
            f"got {type(tenant_id).__name__}"
        )
    assert_session_tenant(cur, tenant_id)
    tenant_id = _canonical_tenant_id(tenant_id)
    card_id = _canonical_card_id(card_id)
    assert_active_card(cur, tenant_id, card_id)
    if not reached:
        raise ValueError(
            "the expansion reached nothing, so no declaration can be "
            "unioned — an empty union returned cleanly is a silent zero")

    # **§5.5 PINS THE RELEASE PER ASSESSMENT.** A door ran step 4 under
    # one ontology while the expansion had pinned another — so step 1
    # and step 4 could lawfully disagree about which law was in force,
    # and every holder's `high_need` would come from the unpinned one.
    if pinned and pinned != ontology_release:
        raise ValueError(
            f"the expansion pinned ontology {pinned!r} and this union "
            f"was handed {ontology_release!r}: §5.5 pins the release for "
            "the whole assessment, and `high_need` would come from a "
            "law the reached set was never computed under")
    rules = expansion_rules(cur, ontology_release)
    if type(rules) is not dict:
        raise ValueError(
            "expansion_rules must return an exact dict, got "
            f"{type(rules).__name__}"
        )
    rule = rules.get("declared_depends_on")
    if type(rule) is not dict:
        raise ValueError(
            f"ontology {ontology_release!r} ratifies no "
            "`declared_depends_on` rule, so §5.5 step 4's `high_need` "
            "flag has no law behind it and every holder would be "
            "silently flagged NOT high-need")
    if "high_need_on_blocks" not in rule:
        raise ValueError(
            "the ratified `declared_depends_on` rule carries no "
            "`high_need_on_blocks` key, so every holder would be "
            "silently flagged NOT high-need — a person's urgency "
            "downgraded by a MISSING dict key. `ontology_types.meta` is "
            "`jsonb NOT NULL DEFAULT '{}'` with no key constraint, so a "
            "release may lawfully ratify the rule without it")
    blocks = rule["high_need_on_blocks"]
    if type(blocks) is not bool:
        raise ValueError(
            "the ratified `declared_depends_on` rule's `high_need_on_blocks` "
            f"must be an exact bool, got {type(blocks).__name__}"
        )

    cur.execute(
        "SELECT target_ref, member_ref, relation, placed_at, target_kind, "
        "dep_id FROM "
        "spine.declared_dependencies "
        "WHERE tenant_id = %s AND target_ref = ANY(%s) "
        "  AND revoked_at IS NULL "
        # **`target_kind` IS IN THE SORT.** It is in `0056`'s live-uniqueness
        # key and was the one key column absent here, so two live
        # declarations differing only in kind TIED — and unlike step
        # 3's tie (proved unobservable, the rows being byte-identical)
        # these differ in `placed_at → as_of`, so their order in
        # `Person.reasons` was the planner's. The trace is sealed
        # immutable; a proof whose order is a plan is not replayable.
        "ORDER BY target_ref, member_ref, target_kind, relation",
        (tenant_id, sorted(reached)))
    added = []
    hit = set()
    for target_ref, member_ref, relation, placed_at, _kind, dep in cur.fetchall():
        placed_at_utc = _require_aware_datetime(
            placed_at, name="placed_at", exc_type=ValueError
        )
        hit.add(target_ref)
        step = reached[target_ref]
        added.append(Recipient(
            member_ref=member_ref, entity_ref=target_ref,
            entity_path=step.path, relation=relation,
            source="member.declaration",
            # **`placed_at` IS the declaration's currency stamp**
            # and was being thrown away for a hardcoded `None`.
            # `stale` stays False, and that is a STATED reading:
            # a member's own standing statement does not age out
            # of truth the way a batch SIS mirror does — **only
            # they revoke it** (E10.6). A freshness threshold
            # here would expire a person's own request on a clock
            # nobody told them about.
            as_of=placed_at_utc,
            stale=False, high_need=blocks, declared=True,
            membership_ref=str(dep),
            under_doubt=step.under_doubt))
    # **THE SAME SILENT MISS THE SIBLING ALREADY REPORTS.** Nothing
    # gives `graph.nodes.node_id` and `declared_dependencies.target_ref`
    # a shared normalization law, so a case-skewed declaration dropped a
    # member who ASKED to be told — with zero signal — on the very class
    # §5.5 flags `high_need`. Reported, never joined case-insensitively.
    unmatched = sorted(set(reached) - hit)
    # ④ which of those have declarations that were ALL revoked, asked
    # WITHOUT the revocation predicate — the same shape step 3 uses.
    all_revoked = ()
    if unmatched:
        cur.execute(
            "SELECT DISTINCT target_ref FROM spine.declared_dependencies "
            "WHERE tenant_id = %s AND target_ref = ANY(%s) ORDER BY 1",
            (tenant_id, unmatched))
        all_revoked = tuple(r[0] for r in cur.fetchall())
    skew = ()
    if unmatched:
        cur.execute(
            "SELECT DISTINCT target_ref FROM spine.declared_dependencies "
            "WHERE tenant_id = %s AND revoked_at IS NULL "
            "  AND lower(target_ref) = ANY(%s) ORDER BY 1",
            (tenant_id, [e.lower() for e in unmatched]))
        skewed = {r[0].lower() for r in cur.fetchall()}
        skew = tuple(e for e in unmatched if e.lower() in skewed)
    return replace(
        audience,
        # **A MUTATION OF THE REASONS INVALIDATES THE DEDUPED SET.** A
        # door ran `dedupe()` and then this `replace()` and `people`
        # stayed silently STALE — missing exactly the declaration
        # holder, the `high_need` class §5.5 calls the people most at
        # risk. `None` again means "not computed", which the type now
        # distinguishes from "nobody".
        people=None,
        recipients=prior_recipients + tuple(added),
        possible_ref_case_mismatch=tuple(
            sorted(set(prior_ref_mismatch) | set(skew))),
        entities_whose_declarations_were_all_revoked=all_revoked)

@dataclass(frozen=True)
class Person:
    """§5.5 step 5's recipient: ONE PERSON, carrying EVERY reason.

    A door pinned the duplicate this exists to fix — the same member
    reached by a membership AND by their own declaration was two
    recipients — and both `0051` and `0056` cite why it matters:
    **§5.5's magnitude-anomaly bands (>5% of the audience, or >25
    members) are counted against exactly this data**, so a duplicate
    inflates the number an operator is asked to ratify.

    **EVERY reason is kept, not the first one found.** §5.5 step 5 says
    each recipient carries an inclusion-reason trace; a merge that
    dropped the second trace would answer *"why was I notified?"* with
    half the truth — and the half it kept would depend on iteration
    order.
    """
    member_ref: str
    #: **OR across the reasons.** §5.5 attaches `high_need` to the
    #: people most at risk; a person flagged by ANY reason is flagged.
    #: Anything else would let an ordinary membership row erase a flag
    #: a declaration carried. **Said precisely, because a door caught
    #: the looser wording:** the flag does NOT come from the member
    #: saying the failure blocks them — step 4 reads ONE release-wide
    #: ontology boolean (`high_need_on_blocks`) and applies it to every
    #: declaration, and step 4's own docstring is explicit that
    #: inferring it from a member's free-text phrasing would decide
    #: their urgency by a rule nobody wrote.
    high_need: bool
    #: **AND across the reasons — PER-AXIS, not a conjunction with
    #: `stale`.** See `corroborated_by_one_reason`. A person reached
    #: CERTAINLY by one
    #: path and at the margin by another is a CERTAIN inclusion — the
    #: doubt flag is a handle an operator narrowing would grip, and
    #: leaving it set on someone a ratified edge reached would hand
    #: them a reason to remove a person who plainly belongs.
    under_doubt: bool
    #: **AND, for the same shape:** "this person is here only on stale
    #: data" is the operator-meaningful signal. One fresh corroborating
    #: source means their presence is not a staleness artefact.
    stale: bool
    #: **OR.** `Recipient`'s own docstring says an operator narrowing
    #: must be able to see *"a member who asked to be told is not the
    #: same fact as a registrar row"* — and this was the one flag of
    #: four not promoted, so a surface built on `Person`'s fields could
    #: not see it.
    declared: bool
    #: **THE CONJUNCTION, NAMED — because the two flags above are
    #: PER-AXIS and reading them TOGETHER fabricates a claim.** A door
    #: built: reason A reached CERTAINLY on 9-month-stale housing
    #: (`under_doubt=False, stale=True`); reason B a FRESH registrar row
    #: whose entity came in through a doubt edge (`under_doubt=True,
    #: stale=False`). Each AND is individually TRUE — *some* reason was
    #: certain, *some* reason was fresh — but together they read
    #: *"certainly here, on fresh data"*, **which no single reason
    #: supports.** §5.5 does not treat these as orthogonal: *"membership
    #: staleness is itself a doubt axis."*
    #:
    #: So the conjunction is computed rather than inferred: TRUE only
    #: when ONE reason is clean on BOTH axes. The two flags stay
    #: per-axis and now say so; an operator reading a sealed trace can
    #: tell "corroborated by a single clean path" from "assembled from
    #: two partial ones".
    corroborated_by_one_reason: bool
    reasons: tuple[Recipient, ...]


def dedupe_recipients(recipients) -> tuple[Person, ...]:
    """Step 5, as a PURE function of the rows — no database, no card,
    no session.

    Pure on purpose: two doors ago a defect could not be reached because
    the only way to provoke it was to mutate ratified state. **A law
    that can be exercised on hand-built values is a law whose sabotage
    is cheap**, and this one decides how many people an operator is told
    about.

    Order is by `member_ref`, and each person's reasons keep the order
    they arrived in — the traces are a PROOF, and a proof whose order
    depends on a dict's iteration is not replayable.
    """
    items = _snapshot_recipients(recipients)
    by_person: dict[str, list[Recipient]] = {}
    for r in items:
        by_person.setdefault(r.member_ref, []).append(r)
    people = []
    for member_ref in sorted(by_person):
        rs = tuple(by_person[member_ref])
        people.append(Person(
            member_ref=member_ref,
            high_need=any(r.high_need for r in rs),
            under_doubt=all(r.under_doubt for r in rs),
            stale=all(r.stale for r in rs),
            declared=any(r.declared for r in rs),
            corroborated_by_one_reason=any(
                not r.under_doubt and not r.stale for r in rs),
            reasons=rs))
    return tuple(people)


def dedupe(audience: Audience) -> Audience:
    """§5.5 step 5 on a whole audience. The raw `recipients` stay — they
    are the reasons — and `people` is the recipient SET the magnitude
    bands are measured against."""
    audience = _require_complete_audience(audience)
    card_id = audience.card_id
    tenant_id = audience.tenant_id
    if type(card_id) is not str or type(tenant_id) is not str:
        raise ValueError(
            "this audience's card_id and tenant_id must be exact strings"
        )
    # **THE BINDING MUST BE PRESENT.** An audience with no card is
    # either hand-assembled or spliced from two assessments, and this
    # function's whole purpose is to say how many PEOPLE one incident
    # affects. `dedupe_recipients` stays pure — rows in, people out —
    # so the law lives here, where the assessment is.
    if not has_visible_character(card_id) or not has_visible_character(tenant_id):
        raise ValueError(
            "this audience names no card and no tenant, so it is not an "
            "assessment of one incident: §5.5 binds a person-membership "
            "read to an active card context, and a deduped count "
            "spliced from two cards would tell an operator how many "
            "people a campus has, not how many this failure reached")
    recipients = _snapshot_recipients(audience.recipients)
    people = dedupe_recipients(recipients)
    # The member-ref skew, computed HERE rather than left as a field
    # nobody writes: a registrar `AB1234` and the member's own `ab1234`
    # dedupe to TWO people, one phantom, in the function whose whole
    # purpose is one person one recipient. Named, never folded.
    by_lower: dict[str, set[str]] = {}
    for person in people:
        by_lower.setdefault(person.member_ref.lower(), set()).add(
            person.member_ref)
    skew = tuple(sorted(
        ref for refs in by_lower.values() if len(refs) > 1 for ref in refs))
    return replace(audience, recipients=recipients, people=people,
                   possible_member_ref_case_mismatch=skew)

#: §5.6, verbatim: *"the full Registry-threshold version set the
#: computation consumed (**depth bound, doubt-expansion ceiling,
#: magnitude seeds**)"*. This is the LAW's list — the one place an
#: enumeration belongs, because it is a quotation and not a summary.
SEC_5_6_THRESHOLDS = ("depth_bound", "doubt_expansion_ceiling",
                      "magnitude_seeds")

def not_consumed(*, ratified: str, why: str) -> dict:
    """A threshold §5.6 names that THIS computation did not consume,
    recorded so the immutable row says which and why.

    **THE FIRST VERSION OF THIS SAID "no magnitude-seed registry exists
    in this repo", AND THAT WAS FALSE.** A door measured it against
    GROUNDWORK §7d — the Registry seed table the founder ratified
    wholesale in D-048, whose own header says these are *"LIVING
    values: changes are sealed, versioned, founder-signed, and — where
    a value guards a floor — re-touch the approval machinery per
    W3-5"*, which is the exact cure §5.6's threshold sentence cites.
    Row 6 is the magnitude guard and row 9 is the doubt-expansion
    ceiling. They are ratified law, not prose.

    That falsehood was headed for `spine.impact_snapshots`, which is
    INSERT-only under an `ENABLE ALWAYS` trigger — **every row would
    have carried an untrue statement about the repo that could never be
    corrected**, and `0059`'s column comment repeated it as permanent
    guidance to the one reader it addresses. So an absence now CITES
    the ratified value it is not consuming. `understand/pipeline.py`
    already carries this convention, from a door that made the same
    correction there: a number is LAW-QUOTED or INVENTED, and calling a
    quoted one absent is flattery in the other direction."""
    return {"consumed": False, "ratified_value": ratified, "why": why}


#: GROUNDWORK §7d row 6 (D-048), against §5.5/B-2.
#: 2026-10-01 (RA-1, D-7): the `why` is amended going forward. It read
#: ~~"the B-2 living-audience guard that would consume it is §5.5 machinery
#: and is unbuilt; this computation measures no audience against those
#: bands"~~ — true until `notify/living_audience.py` consumed row 6 on a
#: standing notice. Rows sealed before carry the old words, and keep them.
NO_MAGNITUDE_SEEDS = not_consumed(
    ratified="GROUNDWORK §7d row 6 — living-audience magnitude guard, "
             ">5% or >25 members parks (ratified wholesale, D-048)",
    why="the B-2 living-audience guard consumes it after approval, on a "
        "standing notice (notify/living_audience.py), never inside this "
        "computation; this computation measures no audience against "
        "those bands")

#: GROUNDWORK §7d row 9 (D-048), against §5.6.
NO_DOUBT_EXPANSION_CEILING = not_consumed(
    ratified="GROUNDWORK §7d row 9 — doubt-expansion ceiling, 10% of "
             "tenant population (ratified wholesale, D-048)",
    why="nothing in this engine measures an expansion against a tenant "
        "population; §5.6 states the ceiling as a check on the RESOLVED "
        "SET before send, and that machinery is unbuilt")


def _assert_no_free_prose(where: str, value, depth: int = 0) -> None:
    """Every leaf is a number, a bool, null, or a NAME-SHAPED token.

    **§5.6 binds the SNAPSHOT, not one column**, and content sealed into
    `threshold_versions` has no reference indirection — D-023.1's shred
    clock can never reach it, so a member exercising E10.6 revocation
    would stay in the row forever. `criteria_version` goes through
    `is_name_shaped` in this same INSERT for exactly that reason; this
    is the law its neighbours in the same statement were missing.

    **WHAT THE ALPHABET DOES, STATED HONESTLY — because I claimed more
    than it does and a door caught it against the predicate's OWN
    docstring:** *"Deliberately NOT the shield: shape cannot tell a node
    id from a sentence in the same alphabet."* `[!-~]{1,64}` refuses
    WHITESPACE and bounds LENGTH. It does not refuse a sentence —
    `shape_cannot_tell_a_node_id_from_a_sentence` passes, and so does
    `AB1234`, which is exactly the shape of a `member_ref`.

    So this bounds free prose and refuses the obvious paste. It does NOT
    make the column shred-safe by construction, and `0063` names that
    residual rather than letting this comment imply it away."""
    if type(where) is not str:
        raise ValueError(
            f"threshold path must be an exact str, got {type(where).__name__}"
        )
    if depth > 4:
        raise ValueError(
            f"threshold {where!r} nests deeper than a threshold needs "
            f"to; this row is INSERT-only")
    if value is None:
        return
    vtype = type(value)
    if vtype is bool or vtype is int:
        return
    if vtype is float:
        if not math.isfinite(value):
            raise ValueError(
                f"threshold {where!r} is a non-finite float, which this "
                "immutable jsonb row rejects")
        return
    if vtype is str:
        if not is_name_shaped(value):
            raise ValueError(
                f"threshold {where!r} holds free text; "
                f"a value sealed here can never shred (§5.6, D-023.1), "
                f"so it must be a name-shaped token")
        return
    if vtype is list or vtype is tuple:
        for i, item in enumerate(value):
            _assert_no_free_prose(f"{where}[{i}]", item, depth + 1)
        return
    if vtype is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise ValueError(
                    f"threshold {where!r} has a {type(key).__name__} key, "
                    "which is not a shape this immutable row accepts")
            _assert_no_free_prose(f"{where}.{key}", key, depth + 1)
            _assert_no_free_prose(f"{where}.{key}", item, depth + 1)
        return
    raise ValueError(
        f"threshold {where!r} is a {vtype.__name__}, which is not "
        f"a shape this immutable row accepts")


def _assert_lawful_threshold(name: str, value) -> None:
    """The law over EVERY value sealed into `threshold_versions`.

    **THE FIRST VERSION GUARDED ONE CHANNEL; THE SECOND GUARDED THREE
    NAMES.** A door named the pattern across three rounds: *"the guard
    was widened to cover the case I demonstrated and stopped at exactly
    the boundary of my demonstration."* It proved a bypass on
    `magnitude_seeds`, so I covered `magnitude_seeds` and its two named
    siblings — leaving free content reachable through every other key,
    **including three the engine writes itself** (`doubt_expansion`,
    `ontology_release`, `rules_applied`) and **including registry keys
    that the version it had ALREADY REFUSED did check.** That narrowing
    was a regression: the second cure in two rounds that weakened the
    code.

    So the law is total — it runs over the merged dict, key by key, and
    states the general property instead of a whitelist. The ONE prose
    exception is a declared absence's citation, because a citation has
    to be readable: bounded, and named as the residual it is."""
    if type(name) is not str:
        raise ValueError(
            f"threshold name must be an exact str, got {type(name).__name__}"
        )
    vtype = type(value)
    # **A THING THAT LOOKS LIKE A DECLARATION MUST BE ONE.** A door
    # found `{"ratified_value": "AB1234"}` crashing the volume sum with
    # `KeyError`; guarding that sum with `.get` stopped the crash and
    # made it SEAL instead, because a dict of name-shaped leaves is
    # lawful content. Neither is right: a value carrying `consumed` or
    # `ratified_value` is CLAIMING to be a declared absence, and a
    # half-declaration in an uncorrectable row is the ambiguity
    # `not_consumed()` exists to remove. Refused as what it is.
    if (vtype is dict
            and {"consumed", "ratified_value", "why"} & set(value)
            and set(value) != {"consumed", "ratified_value", "why"}):
        raise ValueError(
            f"threshold {name!r} carries some of a `not_consumed()` "
            f"declaration's fields and not all of them; "
            f"a half-declaration cannot be read as "
            f"either a value or an absence, and this row is immutable")
    if (vtype is dict
            and set(value) == {"consumed", "ratified_value", "why"}):
        # **A DECLARED ABSENCE MUST ACTUALLY DECLARE SOMETHING.** A door
        # sealed `why` as a nested list, sealed an "absence" claiming
        # `consumed: True`, and sealed `not_consumed(ratified="",
        # why="")` — an absence citing nothing, which is the exact
        # falsehood that made the first door refuse this piece.
        if (value["consumed"] is False
                and all(type(value[k]) is str
                        and has_visible_character(value[k])
                        and len(value[k]) <= 500
                        for k in ("ratified_value", "why"))):
            return
        raise ValueError(
            f"threshold {name!r} is shaped like a `not_consumed()` "
            f"declaration but does not declare anything: it must say "
            f"consumed=False and cite the ratified value it is not "
            f"consuming")
    # **A BARE BOOLEAN IS NOT A THRESHOLD, and admitting `bool` as a
    # universal leaf re-opened a case the previous version refused.**
    # `bool` has to be lawful NESTED (`doubt_expansion["doubt"]`), but
    # at top level it means `magnitude_seeds: true` seals as an absence
    # that says nothing about itself — the exact defect `not_consumed()`
    # exists to prevent, closed for `0` and `False` one round earlier
    # and reachable again through `True`. **Third cure in three rounds
    # that weakened something; the general property is that a threshold
    # is a QUANTITY or a DECLARATION, never a bare flag.**
    if vtype is bool:
        raise ValueError(
            f"threshold {name!r} is a bare boolean; a threshold is a "
            f"quantity or a `not_consumed()` declaration, and `true` "
            f"here would seal as an absence that says nothing about "
            f"itself in a row that cannot be corrected")
    _assert_no_free_prose(name, value)


def _as_of_utc(recipient) -> str:
    """**A MISSING `as_of` USED TO DIGEST AS `""`.** That is a
    substitution, not a reading: two recipients whose freshness is
    unknown digested identically to each other AND to any future
    recipient with the same gap, so the digest could not tell "we did
    not know when this was true" from "these are the same evidence".
    §5.6 wants the recipient set byte-reproducible; a silent placeholder
    makes an unreproducible row look reproducible.

    **AND A NAIVE DATETIME IS REFUSED TOO, which a door caught.** A
    naive `datetime` HAS `astimezone`, and `naive.astimezone(UTC)`
    interprets it in the HOST's local zone — the same timezone defect
    one layer below the one this digest was cured for, under a comment
    claiming no session setting could move it. Not reachable from the
    database (`spine.memberships.as_of` and
    `spine.declared_dependencies.placed_at` are both `timestamptz`),
    only from a hand-built `Recipient` — which is what every test and
    every future caller is. The sibling clock validation in
    `resolve_people` already checks `tzinfo` explicitly; this is the
    copy of that law that did not."""
    if type(recipient) is not Recipient:
        raise ValueError(
            f"recipient must be an exact Recipient, got {type(recipient).__name__}"
        )
    try:
        as_of = recipient.as_of
    except AttributeError:
        raise ValueError(
            "recipient carries no usable `as_of` (missing attribute); "
            "§5.6 seals the evidence a set was computed from and this row "
            "is immutable"
        ) from None
    try:
        utc_as_of = _require_aware_datetime(
            as_of, name="as_of", exc_type=ValueError
        )
    except ValueError:
        raise ValueError(
            f"recipient carries no usable `as_of` ({type(as_of).__name__}); "
            "§5.6 seals the evidence a set was computed from and this row "
            "is immutable"
        ) from None
    return utc_as_of.isoformat()


def seal_assessment(conn, *, audience: Audience, criteria_version: str,
                    registry_thresholds: dict,
                    harm_correction: bool = False, seeds=None) -> str:
    """§5.5 step 6 — *"Snapshot everything — criteria version, graph
    release, memberships-as-of — into `impact.assessed`."*

    **`harm_correction` IS THE LINEAGE THIS SEAL BELONGS TO (0086), AND
    IT IS A FACT ABOUT THE ROW, NOT A BEHAVIOUR OF THIS FUNCTION.**
    `False` is an ordinary §5.5 assessment answering *"who is affected?"*;
    `True` is a CONFESSION's audience answering *"who did we harm?"* —
    named by a human in `correction.issued`, minted by
    `notify/confession.py`, and never computed by a graph walk. Nothing
    else in this function changes: the digest, the traces, the threshold
    referee and every refusal are identical either way, because the two
    are the same KIND of evidence about different QUESTIONS.

    It has to be sealed HERE rather than derived later because this row is
    INSERT-only under an `ENABLE ALWAYS` trigger and this call is the last
    moment anything about it can be said. Every "the card's newest
    snapshot" read now filters on it, so an assessment can never bind a
    confession's audience and a confession is never stranded by an
    assessment sealing beside it.

    **THE LAST STEP, AND THE ONLY IRREVERSIBLE ONE.**
    `spine.impact_snapshots` is INSERT-only with an `ENABLE ALWAYS`
    trigger covering `UPDATE`, `DELETE` **and** `TRUNCATE`, so every
    refusal below exists because the alternative is a wrong record that
    cannot be corrected — the number an operator is asked to ratify,
    forever.

    **IT REFUSES AN UN-DEDUPED AUDIENCE.** `people` is `None` until
    step 5 runs, and `0057` makes `recipient_count` mean PEOPLE — §5.5's
    bands say *">25 MEMBERS"*. Sealing `len(recipients)` would count one
    person twice for having two reasons, which is exactly the duplicate
    a door pinned.

    **`criteria_version` COMES FROM THE CALLER, VALIDATED.** Measured:
    **no ratified criteria-version registry exists in this repo** — the
    same finding as the absent doubt-rule registry — so inventing a
    versioning scheme here would be a vocabulary nobody ratified.

    **`seeds` ARE THE §5.5 STEP-1 ENTITIES THIS AUDIENCE EXPANDED FROM
    (0129; RA-1, 2026-10-01)**, recorded so the living-audience comparison
    observes a standing notice under the SAME seeds instead of guessing
    them. `None` records none — a confession, or a hand-built audience —
    and the comparison refuses such a snapshot by name.
    2026-10-29, a dated line: not 0129; on `main` the seeds column is added by
    migration 0139.

    One transaction: the snapshot row and its seal land together or
    neither does (§5.7, the idiom `route/apply.py` established).
    """
    import hashlib
    import json
    audience = _require_complete_audience(audience)
    # Snapshot every field of `audience` once into immutable locals (#3397)
    # so neither a subclass @property nor post-validation mutation can split
    # tenant_id, recipient_count, graph_release_ref, or seeds across statements.
    raw_people = audience.people
    raw_tenant_id = audience.tenant_id
    raw_card_id = audience.card_id
    release_id = audience.release_id
    raw_recipients = audience.recipients
    raw_thresholds = audience.thresholds
    freshness_threshold_seconds = audience.freshness_threshold_seconds
    ontology_release = audience.ontology_release
    raw_rules_applied = audience.rules_applied
    truncated_at_depth = audience.truncated_at_depth
    raw_unfollowed = audience.unfollowed
    raw_unknown_seeds = audience.unknown_seeds
    raw_included_without_named_relation = audience.included_without_named_relation
    raw_coverage_gap = audience.coverage_gap
    raw_stale_sources = audience.stale_sources
    raw_entities_without_people = audience.entities_without_people
    raw_entities_excluded = audience.entities_whose_people_were_all_excluded
    raw_entities_revoked = audience.entities_whose_declarations_were_all_revoked
    raw_ref_mismatch = audience.possible_ref_case_mismatch
    raw_member_mismatch = audience.possible_member_ref_case_mismatch

    if raw_people is None:
        raise ValueError(
            "this audience has not been deduped, so `recipient_count` "
            "would count REASONS and not PEOPLE — §5.5's magnitude bands "
            "say '>25 MEMBERS', and this row is sealed immutable")
    people_type = type(raw_people)
    if people_type is not tuple and people_type is not list:
        raise ValueError(
            "audience.people must be a tuple or list of exact Person, got "
            f"{people_type.__name__}"
        )
    people = tuple(raw_people)
    snapshotted_people: list[tuple[Person, tuple[Recipient, ...], list[str]]] = []
    for p in people:
        if type(p) is not Person:
            raise ValueError(
                f"audience.people entries must be exact Person, got {type(p).__name__}"
            )
        try:
            p_member_ref = p.member_ref
            p_high_need = p.high_need
            p_under_doubt = p.under_doubt
            p_stale = p.stale
            p_declared = p.declared
            p_corroborated = p.corroborated_by_one_reason
            p_raw_reasons = p.reasons
        except AttributeError:
            raise ValueError("Person entry is missing required fields") from None
        if type(p_member_ref) is not str or not has_visible_character(p_member_ref):
            raise ValueError(
                "Person.member_ref must be a visible exact str, got "
                f"{type(p_member_ref).__name__}"
            )
        if (
            type(p_high_need) is not bool
            or type(p_under_doubt) is not bool
            or type(p_stale) is not bool
            or type(p_declared) is not bool
            or type(p_corroborated) is not bool
        ):
            raise ValueError("Person boolean flags must be exact bools")
        p_reasons = _snapshot_recipients(p_raw_reasons)
        edge_types = sorted({
            edge[1]
            for r in p_reasons
            for edge in r.entity_path
        })
        snapshotted_people.append((p, p_reasons, edge_types))
    recipient_count = len(snapshotted_people)

    if raw_tenant_id is None or (type(raw_tenant_id) is str and not raw_tenant_id):
        raise ValueError("an assessment names its tenant")
    raw_tenant_type = type(raw_tenant_id)
    if raw_tenant_type is not str and raw_tenant_type is not uuid.UUID:
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        )
    if type(criteria_version) is not str or not is_name_shaped(criteria_version):
        raise ValueError(
            "criteria_version is not a bounded "
            "printable-ASCII name. No registry ratifies these, so the "
            "shape is the only law there is")
    if type(release_id) is not str or not has_visible_character(release_id):
        raise ValueError(
            "the graph release is missing, so the snapshot cannot say "
            "which graph produced this audience — §5.5 PINS the release "
            "per assessment and `graph_release_ref` is NOT NULL")
    if type(harm_correction) is not bool:
        raise ValueError(
            f"harm_correction must be an exact bool, got {type(harm_correction).__name__}"
        )
    # THE SEEDS ARE HELD TO THE SAME NAME SHAPE AS EVERYTHING ELSE THIS
    # INSERT-ONLY ROW SEALS, and checked HERE, inline: a helper would be a
    # new `is_name_shaped` caller, and `test_workorder`'s shield census
    # derives and pins that set (the RA-1 errata's A7).
    sealed_seeds: tuple[str, ...] | None
    if seeds is None:
        sealed_seeds = None
    else:
        seeds_type = type(seeds)
        if seeds_type is not list and seeds_type is not tuple:
            raise ValueError(
                "seeds must be a non-empty list of name-shaped entity refs — "
                "they are sealed into a row that can never be corrected")
        sealed_seeds = tuple(seeds)
        if not sealed_seeds or not all(
            type(s) is str and is_name_shaped(s) for s in sealed_seeds
        ):
            raise ValueError(
                "seeds must be a non-empty list of name-shaped entity refs — "
                "they are sealed into a row that can never be corrected")

    recipients = _snapshot_recipients(raw_recipients)

    # **THE DIGEST COMMITS TO THE MEMBERSHIP EVIDENCE**, sorted so the
    # same evidence digests the same however the rows arrived. Declared
    # reasons are out by decision — see `0057`'s comment.
    # **EVERY REASON, AND IN UTC.** Two defects a door measured:
    #
    # ① DECLARED REASONS WERE EXCLUDED, so a one-identity swap under
    #    constant count produced a BYTE-IDENTICAL digest — and §5.6's
    #    negative AC is exactly *"a one-identity swap under constant
    #    count and sample must fail approval verification"*. It failed
    #    for the declaration holders: the `high_need` class §5.5 calls
    #    the people most at risk. `0057`'s comment scoped the column to
    #    memberships because the column is NAMED that; **the duty §5.6
    #    gives it is binding the recipient SET**, and `0058` corrects
    #    the comment rather than leaving the narrower claim sealed.
    #
    # ② `as_of` is `timestamptz` and psycopg renders it in the SESSION
    #    timezone, so the same evidence digested three different ways
    #    under UTC / America\u002fNew_York / Asia\u002fKolkata — measured.
    #    Nothing in this repo pins `TimeZone`, and the snapshot records
    #    none, so a verifier on a differently-configured session would
    #    conclude a truthful audience had been tampered with. Normalized
    #    to UTC, which no session setting can move.
    # ③ `notify/token.py::snapshot_commitment()` intentionally omits
    #    `inclusion_traces` and commits to `memberships_digest` instead.
    #    Every safety- and audit-critical field on `Recipient` —
    #    `membership_ref`, `high_need`, `under_doubt`, `stale`, and the
    #    ordered `entity_path` — rides in the canonical sorted tuple so
    #    downgrading `high_need`, swapping the `membership_ref` resolved by
    #    `_signed_audience`, flipping doubt/staleness flags, or altering
    #    the graph trace breaks the digest while tie-breaking remains
    #    deterministic across input orderings (#2528).
    material = sorted(
        (
            (
                r.member_ref,
                r.entity_ref,
                r.relation,
                r.source,
                r.declared,
                _as_of_utc(r),
                r.membership_ref,
                r.high_need,
                r.under_doubt,
                r.stale,
                _snapshot_entity_path(r.entity_path),
            )
            for r in recipients
        ),
        key=lambda row: json.dumps(row, separators=(",", ":")),
    )
    digest = hashlib.sha256(
        json.dumps(material, separators=(",", ":")).encode()).digest()

    # **§5.6, VERBATIM: the snapshots "hold REFERENCES, NOT INLINE
    # PERSON-DATA", and "a sealed snapshot is not a back-door
    # person-locator (the §5.5 anti-locating guard extends to snapshot
    # reads)". THE FIRST VERSION OF THIS WROTE THE PAIR INLINE** —
    # `member_ref` beside `entity_ref` beside the whole entity path — a
    # door rebuilt the forbidden where-will-this-person-be map from the
    # column with one ordinary CREATE VIEW, and `0051`'s
    # transitive-closure witness stayed GREEN because it is scoped to
    # `spine.memberships` and cannot see here.
    #
    # **AND THE ROW IS INSERT-ONLY WITH AN `ENABLE ALWAYS` TRIGGER**, so
    # that map could never be redacted: §5.6 says the referenced
    # person-content "rides the membership class clock (D-023.1) and
    # SHREDS on it", and inline data cannot shred. A member exercising
    # E10.6 revocation would stay located forever.
    #
    # So the trace carries **row references and the shape of the
    # reasoning, and no person and no place**. Answering "why was I
    # notified?" requires joining to the mirror — which is exactly the
    # design: the reference survives, the person-content shreds, and the
    # join goes through the guarded table.
    traces = [
        {"reason_refs": [r.membership_ref for r in p_reasons],
         "reason_count": len(p_reasons),
         "high_need": p.high_need, "under_doubt": p.under_doubt,
         "stale": p.stale, "declared": p.declared,
         "corroborated_by_one_reason": p.corroborated_by_one_reason,
         "edge_types": edge_types}
        for p, p_reasons, edge_types in snapshotted_people]
    traces_json = json.dumps(traces)

    # **THE SEAL DOES NOT DECIDE WHAT A THRESHOLD IS.** It seals what
    # the steps recorded, adds what it alone knows, and then
    # REFEREES the result against §5.6's literal list. The enumeration
    # below is of the LAW's names, not of the implementation's — a new
    # threshold consumed by a step arrives here without an edit, while a
    # threshold the LAW names and nobody supplies is refused.
    if type(raw_thresholds) is not dict:
        raise ValueError(
            "audience.thresholds must be an exact dict, got "
            f"{type(raw_thresholds).__name__}"
        )
    if type(registry_thresholds) is not dict:
        raise ValueError(
            "registry_thresholds must be an exact dict, got "
            f"{type(registry_thresholds).__name__}"
        )
    if type(freshness_threshold_seconds) is not int:
        raise ValueError(
            "audience.freshness_threshold_seconds must be an exact int, got "
            f"{type(freshness_threshold_seconds).__name__}"
        )
    if type(ontology_release) is not str:
        raise ValueError(
            "audience.ontology_release must be an exact str, got "
            f"{type(ontology_release).__name__}"
        )
    rules_type = type(raw_rules_applied)
    if rules_type is not tuple and rules_type is not list:
        raise ValueError(
            "audience.rules_applied must be a tuple or list, got "
            f"{rules_type.__name__}"
        )
    rules_applied_list = [
        list(_snapshot_str_seq(x, field="audience.rules_applied[]"))
        for x in raw_rules_applied
    ]
    thresholds: dict = {}
    for k, v in raw_thresholds.items():
        if type(k) is not str:
            raise ValueError(
                f"audience.thresholds key must be an exact str, got {type(k).__name__}"
            )
        thresholds[k] = _copy_threshold_value(v, where=k)
    # **THE TYPED FIELD WINS, AND A CURE OF MINE HAD IT BACKWARDS.**
    # A door found the comment here promising "adds only what it alone
    # knows" while the code called `update()`, and I switched to
    # `setdefault()` — which measured, STRICTLY WEAKENED the code. No
    # step writes any of these three into `.thresholds` (`expand()`
    # writes `depth_bound` and `doubt_expansion` and nothing else), so
    # `setdefault` protected a value that does not exist and its only
    # reachable effect was to let a caller-supplied dict entry SHADOW
    # the typed field the step actually wrote. Under `update()` the
    # true value won. The right fix was always the one-word comment.
    #
    # `ontology_release` is the release `union_declared_dependencies`
    # refuses to let drift — sealing a false one means `high_need`
    # "would come from a law the reached set was never computed under".
    for key, value in (
            ("freshness_threshold_seconds", freshness_threshold_seconds),
            ("ontology_release", ontology_release),
            ("rules_applied", rules_applied_list)):
        thresholds[key] = value
    # **THE REGISTRY-SIDE THRESHOLDS ARE THE CALLER'S TO SUPPLY**, each
    # a consumed value or a `not_consumed()` that cites the ratified one
    # it is not using. They cannot be defaulted here: a default would be
    # this function inventing a threshold nobody consumed, sealed into a
    # row nobody can correct.
    for key in registry_thresholds:
        if type(key) is not str:
            raise ValueError(
                f"registry_thresholds key must be an exact str, got {type(key).__name__}"
            )
    for key in sorted(registry_thresholds):
        if key in thresholds:
            raise ValueError(
                f"{key} was recorded by a step AND supplied by the "
                f"caller; the seal will not choose between them")
        thresholds[key] = _copy_threshold_value(
            registry_thresholds[key], where=key
        )

    # **EVERY KEY, EVERY VALUE, BOTH CHANNELS.** Three rounds of
    # narrowing reached here — channel-scoped, then three-name-scoped —
    # and a door named the pattern: *"the guard was widened to cover the
    # case I demonstrated and stopped at exactly the boundary of my
    # demonstration."* `Audience.thresholds` is a public dict copied in
    # wholesale, and three of the values the engine writes ITSELF sat
    # outside the whitelist. A guard belongs on the content, and on all
    # of it — which is also what `0062` can then state as true.
    for name in sorted(thresholds):
        _assert_no_free_prose("<key>", name)
        _assert_lawful_threshold(name, thresholds[name])

    # **NOT `is None`.** A door's mutant defaulted the magnitude
    # absence to `{}` and this referee accepted it — an empty mapping
    # reads as 'no seeds' and is indistinguishable from a value the
    # caller forgot to compute. §5.6 wants the set the computation
    # CONSUMED, so an absence has to say so about itself; that is what
    # `NO_MAGNITUDE_SEEDS` is for. `depth_bound` is exempt from the
    # emptiness rule alone: `0` is a lawful bound (seeds only) and a
    # falsy one.
    # **EXEMPT BY NAME, NOT BY TYPE.** The comment said "`depth_bound`
    # alone"; `isinstance(x, int)` exempted every name — and
    # `isinstance(False, int)` is True in Python, so a door sealed
    # `magnitude_seeds: 0` and `magnitude_seeds: False` as absences that
    # say nothing about themselves, in a row that cannot be corrected.
    # That is the exact distinction `not_consumed()` exists to make.
    missing = [n for n in SEC_5_6_THRESHOLDS
               if thresholds.get(n) is None
               or (not thresholds[n]
                   and not (n == "depth_bound"
                            and type(thresholds[n]) is int))]
    if missing:
        raise ValueError(
            f"§5.6 requires the full threshold set the computation "
            f"consumed and {missing} is absent or empty: a threshold "
            f"retuned between approval and replay must be detectable, "
            f"and this "
            f"row is sealed immutable")

    # **THE 500-CHARACTER CAP WAS PER FIELD, AND READ AS A BOUND ON
    # QUANTITY.** A door sealed 50 lawful declarations — 48,522
    # characters of caller prose in one immutable row — every field
    # inside its cap. Same species as the depth bound: an engineering
    # limit on what an uncorrectable row can be made to hold, not a
    # ratified threshold, and stated as such.
    # **`.get`, NOT `[...]` — a door hit `KeyError` here.** A dict
    # carrying `ratified_value` without `why` passes the content law
    # legitimately (name-shaped key, name-shaped leaf, not the
    # three-key absence set), and this sum then indexed a key that was
    # not there. It failed CLOSED and before the transaction, so
    # nothing sealed — but every other refusal in this function is a
    # `ValueError`, and a caller writing `except ValueError` around the
    # seal would crash instead of handling a refusal. `assert_active_card`
    # was cured of exactly this shape.
    prose = sum(len(v.get(k, "")) for v in thresholds.values()
                if type(v) is dict and "ratified_value" in v
                for k in ("ratified_value", "why")
                if type(v.get(k)) is str)
    # **AND THE THIRD LIMB, BECAUSE THE ROW BOUND DID NOT BOUND THE
    # ROW.** A door sealed 309,764 characters — six times the volume
    # that motivated this guard — as 5,000 name-shaped leaves inside
    # ONE key: neither a key it counted nor a citation it summed.
    # `0063` ③ says joined prose is "unbounded in count across keys
    # except by the row bound", so rather than correct that sentence
    # with a sixth migration in a chain whose own defect rate is not
    # converging, **the code is made to match the claim.** The
    # serialized length is what actually lands in the column.
    thresholds_json = json.dumps(thresholds)
    serialized = len(thresholds_json)
    if len(thresholds) > 32 or prose > 4000 or serialized > 16_000:
        raise ValueError(
            f"this assessment carries {len(thresholds)} thresholds, "
            f"{prose} characters of citation prose and {serialized} "
            f"serialized bytes; §5.6 names three thresholds and this "
            f"row is INSERT-only, so the bound is on the ROW and not "
            f"only on each field. These are INVENTED engineering "
            f"limits, not ratified Registry values.")

    if type(truncated_at_depth) is not bool:
        raise ValueError(
            "audience.truncated_at_depth must be an exact bool, got "
            f"{type(truncated_at_depth).__name__}"
        )
    unfollowed = _snapshot_str_seq(raw_unfollowed, field="audience.unfollowed")
    unknown_seeds = _snapshot_str_seq(
        raw_unknown_seeds, field="audience.unknown_seeds"
    )
    included_without_named_relation = _snapshot_str_seq(
        raw_included_without_named_relation,
        field="audience.included_without_named_relation",
    )
    cg_type = type(raw_coverage_gap)
    if cg_type is not tuple and cg_type is not list:
        raise ValueError(
            "audience.coverage_gap must be a tuple or list, got "
            f"{cg_type.__name__}"
        )
    coverage_gap_classes = []
    for entry in raw_coverage_gap:
        et = type(entry)
        if et is not tuple and et is not list or len(entry) != 2:
            raise ValueError("audience.coverage_gap entries must be 2-tuples")
        cls_name = entry[0]
        if type(cls_name) is not str:
            raise ValueError(
                "audience.coverage_gap class must be an exact str, got "
                f"{type(cls_name).__name__}"
            )
        coverage_gap_classes.append(cls_name)
    stale_sources = _snapshot_str_seq(
        raw_stale_sources, field="audience.stale_sources"
    )
    entities_without_people = _snapshot_str_seq(
        raw_entities_without_people, field="audience.entities_without_people"
    )
    entities_excluded = _snapshot_str_seq(
        raw_entities_excluded,
        field="audience.entities_whose_people_were_all_excluded",
    )
    entities_revoked = _snapshot_str_seq(
        raw_entities_revoked,
        field="audience.entities_whose_declarations_were_all_revoked",
    )
    ref_mismatch = _snapshot_str_seq(
        raw_ref_mismatch, field="audience.possible_ref_case_mismatch"
    )
    member_mismatch = _snapshot_str_seq(
        raw_member_mismatch, field="audience.possible_member_ref_case_mismatch"
    )

    closed = getattr(conn, "closed", False)
    if not (
        (type(closed) is bool and closed is False)
        or (type(closed) is int and closed == 0)
    ):
        raise ValueError("connection is closed")
    broken = getattr(conn, "broken", False)
    if not (
        (type(broken) is bool and broken is False)
        or (type(broken) is int and broken == 0)
    ):
        raise ValueError("connection is broken")
    info = getattr(conn, "info", None)
    if info is not None:
        from psycopg.pq import TransactionStatus
        st = getattr(info, "transaction_status", None)
        if type(st) is TransactionStatus and (
            st is not TransactionStatus.IDLE
            and st is not TransactionStatus.INTRANS
        ):
            raise ValueError(
                f"connection is in invalid transaction state ({st.name})"
            )

    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, raw_tenant_id)
            canonical_tenant_id = _canonical_tenant_id(raw_tenant_id)
            canonical_card_id = _canonical_card_id(raw_card_id)
            # **THE THIRD RECURRENCE OF THE SAME DEFECT, IN THE ONLY
            # IRREVERSIBLE STEP.** `assert_active_card` exists because I
            # wrote this check twice and got it wrong the second time —
            # and then wrote it a THIRD time here as `if not card_id`, a
            # non-empty-string test, while its own docstring says ONE
            # REFEREE FOR ALL COPIES OF A LAW. A door sealed a permanent
            # record onto a `closed_not_campus` card.
            assert_active_card(cur, canonical_tenant_id, canonical_card_id)
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                # `threshold_versions` is `jsonb`, and **POSTGRES
                # canonicalizes the key order, not this code** — a
                # `sort_keys=True` here was inert decoration that
                # credited Python for the column type's guarantee, and
                # a sabotage removing it survived because nothing it
                # claimed was true. Measured: jsonb stores
                # `{"z","a","mm"}` as `a, z, mm` — LENGTH-first, then
                # bytewise, which is neither insertion nor lexicographic
                # order. A verifier must hash a canonical form it
                # defines itself and never assume either.
                "threshold_versions, recipient_count, inclusion_traces, "
                # 0086's LINEAGE marker, sealed with the row because the
                # row can never be told anything afterwards.
                "harm_correction, seeds) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) "
                "RETURNING snapshot_id",
                (canonical_tenant_id, canonical_card_id, criteria_version,
                 release_id, digest, thresholds_json,
                 recipient_count, traces_json,
                 harm_correction,
                 None if sealed_seeds is None else list(sealed_seeds)))
            snapshot_id = str(cur.fetchone()[0])
            # **EVERY WAY THE ANSWER IS SHORT RIDES IN THE SEAL.** §5.5
            # makes each of these a VISIBLE narrowing; a seal that
            # recorded only the count would make them un-auditable the
            # moment the row is immutable.
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'impact.assessed',%s)",
                (canonical_tenant_id, canonical_card_id, json.dumps({
                    "snapshot_id": snapshot_id,
                    "recipient_count": recipient_count,
                    "criteria_version": criteria_version,
                    "graph_release_ref": release_id,
                    "truncated_at_depth": truncated_at_depth,
                    "unfollowed": list(unfollowed),
                    "unknown_seeds": list(unknown_seeds),
                    # **NOT A NARROWING — the one entry here that says
                    # the answer is WIDE.** C5-9: the margin's default
                    # won, so an entity nobody's chosen relation named
                    # is in the set. An operator ratifying a narrowing
                    # needs to see it, and this row is INSERT-only.
                    "included_without_named_relation":
                        list(included_without_named_relation),
                    "coverage_gap": list(coverage_gap_classes),
                    "stale_sources": list(stale_sources),
                    "entities_without_people":
                        list(entities_without_people),
                    "entities_whose_people_were_all_excluded":
                        list(entities_excluded),
                    "entities_whose_declarations_were_all_revoked":
                        list(entities_revoked),
                    "possible_ref_case_mismatch":
                        list(ref_mismatch),
                    "possible_member_ref_case_mismatch":
                        list(member_mismatch),
                    "_actor": {"type": "system_job", "ref": "criteria.assess"},
                })))
    return snapshot_id
