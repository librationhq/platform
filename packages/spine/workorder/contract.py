"""§5.3's adapter CONTRACT — `contract/v1`. One typed port, and every
implementation answers it, so proof never forks (the §5.3 sentence:
campuses with no CMMS use our own store, *same projection interface*).

**THE SHIELD IS A TYPE, NOT A FILTER.** `RedactedPacketView` is the only
thing a create may carry across any wire, and it structurally lacks
reporter identity and raw-report content: no field exists that could
hold them. §5.3: "What the campus CMMS receives is the issue, the
location, the evidence summary, the priority — never who reported it."
A filter forgets; a type that cannot express the secret does not.

**ABSENT IS SAID, NOT INVENTED.** U7's packet field list (D-047,
descended from Goal §4.4) names fields this phase cannot compose —
issue description from the U-pipeline, recommended first action,
missing information, affected people from §5.5. They appear in
`absent_fields`, by name, so the packet says what it does not know
instead of quietly narrowing the D-047 list. The route seal today
carries neither `issue_class` nor `intake_priority` (a standing named
debt), so the issue class is genuinely unrecoverable from the record —
absent, stated.

**A REFUSAL IS NEVER A FAKE SUCCESS.** `Refused` carries a typed cause.
The vendor adapter's wire is STUBBED in Phase 1 and its `create` can
only ever return `Refused(wire_stubbed)` — recording the packet sha and
key that WOULD have crossed. Presumed is never shown as confirmed, at
the wire exactly as everywhere else.
"""
from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol

CONTRACT_VERSION = "contract/v1"

#: **A PATTERN IS THE WRONG TOOL FOR THE SHIELD, AND A RIDER PROVED IT
#: TWICE.** The first version matched `^[a-z0-9][a-z0-9._-]{0,63}$` and called
#: itself structural; a rider crossed 53 characters of lowercase prose
#: with hyphens for spaces. **Any alphabet big enough to spell a node
#: id is big enough to spell a sentence.** The shield is therefore not
#: shape at all — a location is a place the ratified release CONTAINS
#: (`store.compose_packet`), a membership question the graph answers.
#:
#: What remains here is a BELT against control characters and prose in
#: identifier positions, and it is stated as an EXPLICIT CODEPOINT
#: RANGE because `\S` is not one law.
#:
#: **`\S` MEANT TWO DIFFERENT THINGS IN THE TWO HALVES OF THE LAW
#: WRITTEN TO MAKE THEM ONE.** Postgres reads `[^[:space:]]`; Python
#: reads a Unicode property. They disagree on FS/GS/RS/US (U+001C-1F),
#: NEL (U+0085), NBSP (U+00A0) and NNBSP (U+202F) — so the registry
#: admitted an id Python then refused, and composition died uncaught on
#: a release that could never be removed (the registry is INSERT-only
#: at rest). NBSP is what a paste from a document produces.
#:
#: `[!-~]` is U+0021 through U+007E. No locale, no Unicode table, no
#: regex dialect can read it differently — and migration `0045` states
#: it character-for-character. Widening it is one edit in two places,
#: together, because that is what "one law" means.
_NAME = re.compile(r"^[!-~]{1,64}\Z")
#: `received_at` gets its own law rather than an exemption — an
#: exempted field is where the next leak lives.
#:
#: **AND THE REASON IS THE OPPOSITE OF WHAT THIS COMMENT USED TO SAY.**
#: It claimed `_NAME` "refuses the `T` and the `Z`". It does not:
#: `[!-~]` is U+0021–U+007E and contains both, so `is_name_shaped` says
#: yes to `'2026-08-04T04:00:00Z'` — and equally to `'banana'` and to a
#: five-digit year. A name law is too WEAK here, not too strong. A
#: justification that is false in its own direction is worse than none,
#: because it retires the question.
#:
#: Explicit `[0-9]`, never `\d`: a rider built a packet whose timestamp
#: was in Arabic-Indic digits, which `\d` admits. This is a SHAPE law;
#: the RANGE law (a real-world clock) lives on `spine.reports` in
#: migration `0045`, where the value is made.
_STAMP = re.compile(
    r"\A[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z", re.ASCII
)


def _is_stamp(value: str) -> bool:
    """A REAL UTC INSTANT, in the exact ASCII shape the composer emits.

    Both belts are required: `_STAMP` enforces an exact 20-character ASCII
    `YYYY-MM-DDTHH:MM:SSZ` shape (explicit `[0-9]`, uppercase `T`/`Z`,
    `\\A`/`\\Z` anchors so trailing newlines never pass), because Python's
    `datetime.strptime` compiles Unicode `\\d`, case-insensitive literals
    (admitting lowercase `t`), and space-padded single-digit day/hour
    (`" 4"`). `datetime.strptime` then validates that the date and clock
    exist on the Gregorian calendar."""
    if not isinstance(value, str) or _STAMP.match(value) is None:
        return False
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


#: The D-047 fields this phase cannot compose, named so the packet
#: carries its own gaps. A field leaves this tuple by being COMPOSED,
#: never by being forgotten.
UNCOMPOSABLE_V1 = ("issue_description", "recommended_first_action",
                   "missing_information", "affected_people")


@dataclass(frozen=True)
class RedactedPacketView:
    """What may cross a work-order wire. Nothing else may.

    Every field is issue/location/priority-shaped. There is no reporter
    field, no content field, no narrative field — the byte witnesses in
    `test_workorder.py` prove the composed bytes carry neither a
    reporter_ref nor report content, and the elevated form is the
    structurally MINIMAL one (§5.3 tightening, W6-2/W7-2: locations +
    priority only; counts and provenance withheld because on an
    elevated card even metadata narrates)."""
    card_id: str
    locations: tuple[str, ...]
    priority: str | None
    received_at: str | None
    report_count: int | None
    graph_release: str | None
    elevated: bool
    #: How many named entities the release did not contain — ALL of
    #: them, ref-shaped or not, because shape stopped being the test.
    #: A COUNT, because a count cannot carry a name: the operator
    #: learns "something we could not recognise was reported" and the
    #: something never crosses.
    #:
    #: **ON AN ELEVATED CARD THIS IS CLAMPED TO 0-OR-1.** `report_count`
    #: is withheld there because "even metadata narrates", and a
    #: precise tally of what a report named is the same kind of
    #: metadata. So the elevated packet says WHETHER anything was
    #: unrecognised, never how much — a rider caught this widening
    #: silently while its sibling stayed withheld.
    unresolved_count: int = 0
    absent_fields: tuple[str, ...] = UNCOMPOSABLE_V1

    def __post_init__(self):
        """**THE SHIELD, ENFORCED BY THE TYPE — a door's P1.**

        The claim above ("no field exists that could hold [reporter
        identity or raw content]") was FALSE for `locations`. Routing's
        `unknown_entities` is whatever the caller named that failed to
        resolve — the least-trusted, most-likely-to-be-raw-text tokens
        in the system — and the composer poured it straight into
        `locations`. The door proved it: an unknown entity reading
        `"call 555-0142 Mallory the reporter said"` crossed the wire
        intact, through the very field the byte-witness certifies, on a
        path the witness never took.

        A `tuple[str, ...]` cannot refuse prose by its annotation, so
        the refusal lives here, at construction — the composer's
        discipline is not what protects the reporter.

        **BUT SHAPE IS THE BELT, NOT THE SHIELD**, and saying so is the
        point: `store.compose_packet` carries only places the ratified
        release CONTAINS, because any alphabet that spells a node id
        spells a sentence. What this refuses is control characters,
        whitespace and prose in identifier positions — one law with
        migration `0045`, stated as an explicit codepoint range so no
        two regex engines can read it differently."""
        # **DERIVED FROM THE DATACLASS, NEVER ENUMERATED.** The first
        # version guarded `locations` alone; the second widened the
        # enumeration to three named fields — and a rider walked in
        # through the fourth (`absent_fields`, same annotation as
        # `locations`, unguarded) while the comment two lines up called
        # enumeration-by-name "the shape this very slice was refused
        # for elsewhere". **Widening an enumeration is not leaving it.**
        #
        # So every string-bearing field this type HAS is checked,
        # including one added next year by someone who never read this.
        # `received_at` carries its own law by name because it is the
        # one field that is a timestamp rather than an identifier —
        # named, not exempted.
        for name in self.__dataclass_fields__:
            value = getattr(self, name)
            if name == "received_at":
                if value is not None and not _is_stamp(value):
                    raise ValueError(
                        f"a work-order packet's received_at is not a "
                        f"timestamp: {value!r}")
                continue
            if name == "card_id":
                if not isinstance(value, str):
                    raise ValueError(
                        f"a work-order packet's card_id must be a str, "
                        f"got {type(value).__name__}")
            elif name in ("priority", "graph_release"):
                if value is not None and not isinstance(value, str):
                    raise ValueError(
                        f"a work-order packet's {name} must be a str or "
                        f"None, got {type(value).__name__}")
            elif name == "report_count":
                if value is not None:
                    if isinstance(value, bool) or not isinstance(value, int):
                        raise ValueError(
                            f"a work-order packet's report_count must be a "
                            f"non-negative int or None, got "
                            f"{type(value).__name__}")
                    if value < 0:
                        raise ValueError(
                            f"a work-order packet's report_count must be "
                            f"non-negative, got {value}")
            elif name == "unresolved_count":
                if isinstance(value, bool) or not isinstance(value, int):
                    raise ValueError(
                        f"a work-order packet's unresolved_count must be a "
                        f"non-negative int, got {type(value).__name__}")
                if value < 0:
                    raise ValueError(
                        f"a work-order packet's unresolved_count must be "
                        f"non-negative, got {value}")
            elif name == "elevated":
                if not isinstance(value, bool):
                    raise ValueError(
                        f"a work-order packet's elevated must be a bool, "
                        f"got {type(value).__name__}")
            elif name == "absent_fields":
                if not isinstance(value, tuple) or not all(
                        isinstance(el, str) for el in value):
                    raise ValueError(
                        f"a work-order packet's absent_fields must be a "
                        f"tuple of str, got {type(value).__name__}")
            elif name == "locations":
                if isinstance(value, tuple):
                    if not all(isinstance(el, str) for el in value):
                        raise ValueError(
                            "a work-order packet's locations elements "
                            "must all be str")
                elif isinstance(value, list):
                    # Freeze list inputs (accepted by FLOOR witness
                    # `test_workorder.py`) before checking elements so
                    # neither subclass overrides nor post-construction
                    # caller mutation can smuggle prose past the shield.
                    frozen = tuple(value)
                    if not all(isinstance(el, str) for el in frozen):
                        raise ValueError(
                            "a work-order packet's locations elements "
                            "must all be str")
                    value = frozen
                    object.__setattr__(self, "locations", value)
                elif isinstance(value, dict):
                    # FLOOR witness `test_workorder.py` constructs
                    # `locations={"a": "asset-a"}` as a two-sided positive
                    # control for `_every_string`'s Mapping walk; copy
                    # before checking flat str->str entries to prevent
                    # external caller aliasing mutation.
                    copied = dict(value)
                    if not all(isinstance(k, str) and isinstance(v, str)
                               for k, v in copied.items()):
                        raise ValueError(
                            "a work-order packet's locations mapping "
                            "entries must all be str")
                    value = copied
                    object.__setattr__(self, "locations", value)
                else:
                    raise ValueError(
                        f"a work-order packet's locations must be a "
                        f"tuple of str, got {type(value).__name__}")
            # **THE FIELDS WERE DERIVED AND THE CONTAINERS WERE
            # ENUMERATED**, which a rider walked straight through: this
            # read `str` or `tuple`, so a plain `list` of prose
            # constructed cleanly and reached `packet_sha256`. `tuple`
            # is as much an enumeration as the three field names it
            # replaced. Anything holding strings is walked now, at any
            # depth (bounded against cycles and runaway nesting).
            try:
                strings = list(_every_string(value))
            except ValueError as exc:
                raise ValueError(
                    f"a work-order packet's {name} is invalid: {exc}"
                ) from exc
            for item in strings:
                if not is_name_shaped(item):
                    raise ValueError(
                        f"a work-order packet's {name} carries something "
                        f"that is not a name: {item!r}. Every field that "
                        "crosses a wire holds a name, a number or a "
                        "timestamp — never prose. (For `locations` the "
                        "real shield is MEMBERSHIP: a place the ratified "
                        "release contains. This is the belt.)")


@dataclass(frozen=True)
class CreateRequest:
    idempotency_key: str
    packet: RedactedPacketView
    contract_version: str = CONTRACT_VERSION


@dataclass(frozen=True)
class Created:
    """The wire crossed and THEIR system answered with its id — the
    record of record (§5.3). For the own-store backend, our store IS
    their system and the row's id is the answer."""
    their_ref: str


@dataclass(frozen=True)
class Refused:
    """The wire did not convey. `cause` is a closed vocabulary:

    * ``wire_stubbed`` — Phase 1's vendor adapter: no wire exists; the
      packet sha + key that WOULD have crossed ride the refusal so the
      outage seal can record them.
    * ``in_flight`` — the per-card create LEASE refused a second
      writer (§5.3, cures B-15).
    * ``their_ref_not_a_name`` — a port answered with something that is
      not an identifier a wire can poll on. **A foreign system is the
      less trusted side, not the more**, and its bad answer is an
      operational outcome: the row lands `push_failed`, the outage
      seals with its cause, and the manual path opens — rather than an
      exception leaving the card's lease held and the record silent.
    """
    cause: str
    packet_sha256: str | None = None
    idempotency_key: str | None = None


@dataclass(frozen=True)
class PollResult:
    """Poll-to-track's answer shape. THEIR record wins work-order
    fields; the CARD owns impact, notification and verification —
    `CONFLICT_MATRIX` is that law as data, and a foreign `closed`
    advances the resolve track to `work_done` ONLY (§5.4), ~~in the
    assignment slice, not here~~ **through `store.record_poll`, riding
    the `workorder.closed` seal (arc 3, 2026-09-02), and by
    `assign/store.py::acknowledge` when their close came first (arc
    3b, the same day)**."""
    their_ref: str
    status: str
    assignee: str | None = None


#: **THE STATUS VOCABULARY IS OURS, AND THE ADAPTER TRANSLATES INTO
#: IT.** §5.3's divergence cases are "canceled/merged/reassigned WOs",
#: and a vendor spells those a dozen ways. Guessing a foreign system's
#: words would be a hand-picked list of someone else's vocabulary —
#: so each adapter maps its vendor's status into this closed set, and
#: nothing here ever pattern-matches a CMMS's spelling.
FOREIGN_STATUS = ("in_progress", "closed", "canceled", "merged",
                  "reassigned")

#: The states a poll may lawfully depart FROM. `closed` is terminal —
#: §5.3's lifecycle ends there and names no arc out — and the
#: pre-crossing states have no foreign record to poll at all.
POLLABLE_STATES = ("linked", "status_synced")

#: What `record_poll` answers with. Three of these four are OUTCOMES,
#: not states: naming them stops a caller inferring a state machine
#: from a return value.
POLL_OUTCOMES = ("status_synced", "closed", "conflict_detected",
                 "unchanged")

#: The three §5.3 names outright: a work order that was CANCELED,
#: MERGED into another, or REASSIGNED elsewhere has diverged from the
#: card that believes it is being worked. Divergence raises an operator
#: task and seals `workorder.conflict_detected` — it never silently
#: syncs, because the card's own tracks are ours (see CONFLICT_MATRIX)
#: and a foreign system deciding them is the thing this refuses.
DIVERGENT_STATUS = ("canceled", "merged", "reassigned")

#: §5.3's conflict matrix as data: which side owns which fields when
#: poll-to-track finds both moved. Their record wins WO fields; ours
#: wins the card's tracks. Divergence outside this map seals
#: `workorder.conflict_detected` and raises an operator task.
CONFLICT_MATRIX = {
    "status":   "theirs",
    "assignee": "theirs",
    "close":    "theirs",
    "cancel":   "theirs",
    "impact":       "card",
    "notification": "card",
    "verification": "card",
}


class WorkOrderPort(Protocol):
    """The one interface. Two Phase-1 implementations: `store.OwnStore`
    (real — our store is the system of record) and `stub.StubbedVendor`
    (built to the contract, wire stubbed, can never return Created)."""

    def create(self, request: CreateRequest) -> Created | Refused: ...

    def poll(self, their_ref: str) -> PollResult: ...


_MAX_WALK_DEPTH = 64
_MAX_WALK_NODES = 100_000


def _every_string(value):
    """Every string reachable inside a packet field, bounded against cycles,
    excessive nesting depth, and exponential DAG blowup.

    **THIS HAD A TYPE LIST AND A RIDER WALKED A `dict` THROUGH IT** —
    in the cure written for the same defect one type over. `tuple` had
    become `(tuple, list, set, frozenset)`, which is widening an
    enumeration, not leaving it, under a comment claiming "anything
    holding strings is walked now, at any depth".

    So there is no list. A string yields; a mapping recurses through
    its keys AND its values; anything else iterable recurses; anything
    else is not a string container. **Adding `dict` to the tuple would
    have been the fourth instance of this class in six rounds** — the
    reviewer who found it said so, and the shape of the cure is the
    whole point.

    Active-ancestor tracking refuses cyclic containers with `ValueError`
    while still admitting shared non-cyclic DAG references,
    `_MAX_WALK_DEPTH` refuses excessive nesting before Python's
    recursion limit can be hit, and `_MAX_WALK_NODES` bounds total
    traversal work against exponential DAG bombs."""
    nodes_visited = 0

    def _walk(node, depth: int, active: set[int]):
        nonlocal nodes_visited
        nodes_visited += 1
        if nodes_visited > _MAX_WALK_NODES:
            raise ValueError(
                f"container walk exceeds maximum of {_MAX_WALK_NODES} nodes")
        if isinstance(node, (str, bytes, bytearray, memoryview)):
            if isinstance(node, str):
                yield node
            return
        if isinstance(node, Mapping):
            if depth >= _MAX_WALK_DEPTH:
                raise ValueError(
                    f"container nesting exceeds maximum depth of "
                    f"{_MAX_WALK_DEPTH}")
            node_id = id(node)
            if node_id in active:
                raise ValueError("cyclic container is not allowed")
            active.add(node_id)
            try:
                for key, item in node.items():
                    yield from _walk(key, depth + 1, active)
                    yield from _walk(item, depth + 1, active)
            finally:
                active.remove(node_id)
            return
        if isinstance(node, Iterable):
            if depth >= _MAX_WALK_DEPTH:
                raise ValueError(
                    f"container nesting exceeds maximum depth of "
                    f"{_MAX_WALK_DEPTH}")
            node_id = id(node)
            if node_id in active:
                raise ValueError("cyclic container is not allowed")
            active.add(node_id)
            try:
                for item in node:
                    yield from _walk(item, depth + 1, active)
            finally:
                active.remove(node_id)

    yield from _walk(value, 0, set())


def is_name_shaped(token: str) -> bool:
    """The BELT's predicate: printable ASCII, bounded, no space.

    **ITS DOCSTRING NAMED ITS OWN CALLERS, AND WAS WRONG FOUR TIMES:**
    dead entirely; then claiming a caller that was calling `_NAME.match`
    directly; then missing `record_poll`, added by the very commit that
    wrote "a docstring must be checked against the import graph"; then
    missing `criteria.people.seal_assessment`.

    **THE ROSTER IS GONE FROM HERE, because the roster was never the
    defect — the ONE-SIDED test behind it was.** Every version asserted
    that each NAMED caller calls this predicate, which cannot fail when
    a caller appears. `test_workorder.py` now derives the caller set
    from the import graph across the package and compares it as a SET,
    so a new call site fails loudly and there is exactly one place to
    update.

    Migration `0045` states the same range character-for-character.
    Deliberately NOT the shield: shape cannot tell a node id from a
    sentence in the same alphabet. Membership can, and that lives in
    `store.compose_packet`."""
    return bool(_NAME.match(token))


def idempotency_key(tenant_id: str, card_id: str, generation: int = 0) -> str:
    """Derived from (tenant, card, contract version, GENERATION) and
    never from packet bytes — a recomposed packet cannot mint a second
    correlation key and race its own sibling (the design's predicted
    mistake #4, made unrepresentable instead of guarded).

    **THE GENERATION EXISTS BECAUSE A SABOTAGE SURVIVED.** With the key
    derived from (tenant, card, version) alone, its global UNIQUE was a
    second lease — dropping the lease index left the race witness green
    — and, worse, it outlived `closed`: a card could never lawfully
    open a SECOND work order, so the lease's release was dead letter.
    The generation is the count of the card's CLOSED work orders, read
    in the same transaction as the insert: stable within a lifecycle
    (every retry of THIS create collapses at the vendor), unique across
    lifecycles (a re-draft after close is a NEW correlation, which is
    what a vendor must see)."""
    return f"{tenant_id}:{card_id}:{CONTRACT_VERSION}:g{generation}"
