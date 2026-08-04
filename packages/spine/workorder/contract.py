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
from dataclasses import dataclass, field
from typing import Protocol

CONTRACT_VERSION = "contract/v1"

#: **A PATTERN IS THE WRONG TOOL, AND A RIDER PROVED IT.** The first
#: version of this shield matched `^[a-z0-9][a-z0-9._-]{0,63}$` and
#: called itself structural. A rider composed a real packet carrying
#: `rowan-hale-said-the-west-door-was-propped-open-at-2am` — 53
#: characters of lowercase prose with hyphens for spaces — plus
#: `555-0164` and `rowan.hale`. **The cure had narrowed the ALPHABET,
#: not the class.** Any alphabet large enough to spell a node id is
#: large enough to spell a sentence.
#:
#: So the real shield is not shape at all: **a location is a place the
#: ratified release CONTAINS** (see `store.compose_packet`), which is a
#: membership question the graph answers, not a guess a regex makes.
#:
#: What remains here is a BELT, and its law is the one the release
#: itself now enforces on `spine.graph_nodes.node_id` (migration 0043):
#: a name has no whitespace and is bounded. One law, two enforcement
#: points — and the database's makes this one unreachable in practice.
#: **`\Z`, NOT `$` — a rider found the two enforcement points were not
#: one law.** Python's `$` matches before a trailing newline, so
#: `"asset-x\n"` passed here and was refused by Postgres's `~ '^\S{1,64}$'`.
#: One law stated twice must be stated identically, or it is two laws
#: that agree by luck.
_NAME = re.compile(r"^\S{1,64}\Z")
#: `received_at` is a timestamp, not a name: PostgreSQL renders it with
#: a space (`2026-08-04 04:00:00+00`), so it gets its own shape rather
#: than an exemption. An exempted field is where the next leak lives.
#: **THE EXACT SHAPE THE COMPOSER EMITS**, not a loose class of
#: characters a timestamp might contain. A permissive class is how the
#: first version admitted four DateStyles' worth of renderings and then
#: refused the one thing we actually produce.
_STAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\Z")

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

        A `tuple[str, ...]` cannot refuse prose by its annotation. So
        the refusal lives here, at construction: every location must be
        ref-shaped or the packet cannot be built at all. Now the
        composer's discipline is not what protects the reporter — the
        type is, exactly as the docstring always claimed."""
        # **EVERY NAMING FIELD, not just `locations`.** A rider
        # constructed a packet whose `priority` held a reporter's
        # sentence and whose `graph_release` held an email address:
        # the shield guarded one field of eight, BY NAME, which is the
        # enumeration shape this very slice was refused for elsewhere.
        for field_name in ("card_id", "priority", "graph_release"):
            value = getattr(self, field_name)
            if value is not None and not _NAME.match(value):
                raise ValueError(
                    f"a work-order packet's {field_name} is not a name: "
                    f"{value!r}. Every field that crosses a wire carries "
                    "a name, a number, or a timestamp — never prose.")
        for loc in self.locations:
            if not _NAME.match(loc):
                raise ValueError(
                    f"a work-order packet location is not a name: "
                    f"{loc!r}. Locations are places the ratified release "
                    "CONTAINS — membership is the shield; this is only "
                    "the belt. An unrecognised token is counted in "
                    "`unresolved_count`, never carried.")
        if self.received_at is not None and not _STAMP.match(self.received_at):
            raise ValueError(
                f"a work-order packet's received_at is not a timestamp: "
                f"{self.received_at!r}")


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
    """
    cause: str
    packet_sha256: str | None = None
    idempotency_key: str | None = None


@dataclass(frozen=True)
class PollResult:
    """Poll-to-track's answer shape. THEIR record wins work-order
    fields; the CARD owns impact, notification and verification —
    `CONFLICT_MATRIX` is that law as data, and a foreign `closed`
    advances the resolve track to `work_done` ONLY (§5.4), in the
    assignment slice, not here."""
    their_ref: str
    status: str
    assignee: str | None = None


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


def is_name_shaped(token: str) -> bool:
    """The BELT's predicate — bounded, whitespace-free — shared by this
    module's type, by `store.record_manual_entry`, and by migrations
    `0043`/`0044`'s CHECKs, so one law is stated once.

    **It was briefly dead with a docstring claiming callers it did not
    have** — the species `0043` deleted `retry_count` for, in the
    commit that deleted it. It has callers now, named above.

    It is deliberately NOT the shield: shape cannot tell a node id from
    a sentence in the same alphabet. Membership can, and that lives in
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
