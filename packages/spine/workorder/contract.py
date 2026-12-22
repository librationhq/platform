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

import copy
import re
import threading
import weakref
from collections.abc import Iterable, Mapping
from dataclasses import FrozenInstanceError, dataclass, field
from datetime import datetime
from types import MappingProxyType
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
    if type(value) is not str or _STAMP.match(value) is None:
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

_SEALED_LOCK = threading.Lock()
_SEALED_REGISTRY: dict[int, tuple[weakref.ref, type]] = {}


def _seal_instance(obj: object) -> None:
    obj_id = id(obj)
    obj_type = type(obj)

    def _drop(ref, _id=obj_id):
        with _SEALED_LOCK:
            entry = _SEALED_REGISTRY.get(_id)
            if entry is not None and entry[0] is ref:
                _SEALED_REGISTRY.pop(_id, None)

    wref = weakref.ref(obj, _drop)
    with _SEALED_LOCK:
        _SEALED_REGISTRY[obj_id] = (wref, obj_type)


def _is_initialized(obj: object) -> bool:
    with _SEALED_LOCK:
        entry = _SEALED_REGISTRY.get(id(obj))
    return entry is not None and entry[0]() is obj


def _is_sealed_instance(obj: object, expected_type: type) -> bool:
    if type(obj) is not expected_type:
        return False
    with _SEALED_LOCK:
        entry = _SEALED_REGISTRY.get(id(obj))
    return entry is not None and entry[0]() is obj and entry[1] is expected_type


def _guard_frozen_init(cls):
    """Wrap a frozen dataclass's generated ``__init__`` so re-calling
    ``__init__`` on an already-initialized instance raises
    ``FrozenInstanceError`` immediately before mutating any attribute,
    construction validates atomically before writing attributes to ``self``,
    and only completed constructions are sealed (#3694, #3621)."""
    orig_init = cls.__init__

    def __init__(self, *args, **kwargs):
        if _is_initialized(self):
            raise FrozenInstanceError(
                f"{type(self).__name__} is already initialized and immutable"
            )
        staging = object.__new__(type(self))
        orig_init(staging, *args, **kwargs)
        for name in self.__dataclass_fields__:
            object.__setattr__(self, name, object.__getattribute__(staging, name))
        _seal_instance(self)

    __init__.__name__ = orig_init.__name__
    __init__.__qualname__ = orig_init.__qualname__
    __init__.__module__ = orig_init.__module__
    __init__.__doc__ = orig_init.__doc__
    cls.__init__ = __init__
    return cls


@_guard_frozen_init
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
        if _is_initialized(self):
            raise FrozenInstanceError(
                f"{type(self).__name__} is already initialized and immutable"
            )
        for name in self.__dataclass_fields__:
            try:
                value = object.__getattribute__(self, name)
            except AttributeError as exc:
                raise ValueError(
                    f"a work-order packet is missing required field {name!r}"
                ) from exc
            if name == "received_at":
                if value is not None and not _is_stamp(value):
                    raise ValueError(
                        f"a work-order packet's received_at is not a "
                        f"timestamp: {value!r}")
                continue
            # **THE FIELDS WERE DERIVED AND THE CONTAINERS WERE
            # ENUMERATED**, which a rider walked straight through: this
            # read `str` or `tuple`, so a plain `list` of prose
            # constructed cleanly and reached `packet_sha256`. `tuple`
            # is as much an enumeration as the three field names it
            # replaced. Every container is validated AND materialized into
            # exact plain built-in immutable/copied types so subclass
            # smuggling (`StealthPiiTuple`, `StealthPiiDict`, `EvilMatchStr`)
            # and post-construction list/dict mutation cannot smuggle prose
            # past the shield (#3270).
            clean = _sanitize_packet_value(value, field_name=name)
            for item in _every_string(clean):
                if not is_name_shaped(item):
                    raise ValueError(
                        f"a work-order packet's {name} carries something "
                        f"that is not a name: {item!r}. Every field that "
                        "crosses a wire holds a name, a number or a "
                        "timestamp — never prose. (For `locations` the "
                        "real shield is MEMBERSHIP: a place the ratified "
                        "release contains. This is the belt.)")
            if clean is not value:
                object.__setattr__(self, name, clean)
        if type(self) is not RedactedPacketView:
            _seal_instance(self)


@_guard_frozen_init
@dataclass(frozen=True)
class CreateRequest:
    idempotency_key: str
    packet: RedactedPacketView
    contract_version: str = CONTRACT_VERSION

    def __post_init__(self):
        if _is_initialized(self):
            raise FrozenInstanceError(
                f"{type(self).__name__} is already initialized and immutable"
            )
        try:
            packet = object.__getattribute__(self, "packet")
        except AttributeError as exc:
            raise ValueError("CreateRequest is missing required field 'packet'") from exc
        _verify_redacted_packet(packet)


@_guard_frozen_init
@dataclass(frozen=True)
class Created:
    """The wire crossed and THEIR system answered with its id — the
    record of record (§5.3). For the own-store backend, our store IS
    their system and the row's id is the answer."""
    their_ref: str


@_guard_frozen_init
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


@_guard_frozen_init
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
CONFLICT_MATRIX = MappingProxyType({
    "status":   "theirs",
    "assignee": "theirs",
    "close":    "theirs",
    "cancel":   "theirs",
    "impact":       "card",
    "notification": "card",
    "verification": "card",
})


class WorkOrderPort(Protocol):
    """The one interface. Two Phase-1 implementations: `store.OwnStore`
    (real — our store is the system of record) and `stub.StubbedVendor`
    (built to the contract, wire stubbed, can never return Created)."""

    def create(self, request: CreateRequest) -> Created | Refused: ...

    def poll(self, their_ref: str) -> PollResult: ...


class _FrozenMapping(Mapping):
    """Deeply immutable mapping backed by `types.MappingProxyType` whose
    `__deepcopy__` materializes a plain `dict` so `dataclasses.asdict()` and
    `json.dumps()` serialize cleanly while post-construction mutation raises
    `TypeError` (#3270)."""

    __slots__ = ("_proxy", "__weakref__")

    def __init__(self, data: dict):
        if type(self) is not _FrozenMapping:
            raise TypeError("_FrozenMapping cannot be subclassed")
        if _is_initialized(self):
            raise TypeError("_FrozenMapping is already initialized and immutable")
        try:
            object.__getattribute__(self, "_proxy")
        except AttributeError:
            pass
        else:
            raise TypeError("_FrozenMapping is already initialized and immutable")
        proxy = MappingProxyType(dict(data))
        object.__setattr__(self, "_proxy", proxy)
        _seal_instance(self)

    def __getitem__(self, key):
        return object.__getattribute__(self, "_proxy")[key]

    def __iter__(self):
        return iter(object.__getattribute__(self, "_proxy"))

    def __len__(self):
        return len(object.__getattribute__(self, "_proxy"))

    def __repr__(self):
        return repr(dict(object.__getattribute__(self, "_proxy")))

    def __eq__(self, other):
        proxy = object.__getattribute__(self, "_proxy")
        if type(other) is _FrozenMapping:
            if not _is_sealed_instance(other, _FrozenMapping):
                return False
            return proxy == object.__getattribute__(other, "_proxy")
        if type(other) is dict:
            return dict(proxy) == other
        return NotImplemented

    def __setattr__(self, name, value):
        raise AttributeError("_FrozenMapping is immutable")

    def __delattr__(self, name):
        raise AttributeError("_FrozenMapping is immutable")

    def __deepcopy__(self, memo):
        proxy = object.__getattribute__(self, "_proxy")
        return {
            copy.deepcopy(k, memo): copy.deepcopy(v, memo)
            for k, v in proxy.items()
        }


def _sanitize_mapping_items(items, *, field_name: str) -> _FrozenMapping:
    out: dict[str, object] = {}
    for k, v in items:
        if type(k) is not str:
            raise ValueError(
                f"a work-order packet's {field_name} mapping carries a "
                f"non-str key ({type(k).__name__})")
        out[k] = _sanitize_packet_value(v, field_name=field_name)
    return _FrozenMapping(out)


def _validate_materialized_packet_value(value, *, field_name: str) -> None:
    if value is None:
        return
    val_type = type(value)
    if val_type is bool or val_type is int:
        return
    if val_type is str:
        if not _NAME.match(value):
            raise ValueError(
                f"a work-order packet's {field_name} carries something "
                f"that is not a name: {value!r}")
        return
    if val_type is tuple:
        for item in tuple.__iter__(value):
            _validate_materialized_packet_value(item, field_name=field_name)
        return
    if val_type is _FrozenMapping:
        if not _is_sealed_instance(value, _FrozenMapping):
            raise ValueError(
                f"a work-order packet's {field_name} carries an uninitialized "
                "_FrozenMapping")
        try:
            proxy = object.__getattribute__(value, "_proxy")
        except AttributeError as exc:
            raise ValueError(
                f"a work-order packet's {field_name} carries a hollow "
                "_FrozenMapping") from exc
        if type(proxy) is not MappingProxyType:
            raise ValueError(
                f"a work-order packet's {field_name} carries a corrupted "
                "_FrozenMapping")
        for k, v in proxy.items():
            if type(k) is not str or not _NAME.match(k):
                raise ValueError(
                    f"a work-order packet's {field_name} mapping carries "
                    f"an invalid key ({type(k).__name__})")
            _validate_materialized_packet_value(v, field_name=field_name)
        return
    raise ValueError(
        f"a work-order packet's {field_name} carries unmaterialized or "
        f"unsupported type ({val_type.__name__})")


def _verify_redacted_packet(packet: object) -> RedactedPacketView:
    """Verify ``packet`` is a sealed, exact ``RedactedPacketView`` whose every
    dataclass field is present and still satisfies the shield and
    type-materialization invariants (#3621)."""
    if type(packet) is not RedactedPacketView:
        raise ValueError(
            "packet must be an exact RedactedPacketView, not a subclass or "
            "unrecognized type")
    if not _is_sealed_instance(packet, RedactedPacketView):
        raise ValueError(
            "packet was not constructed through RedactedPacketView.__init__")
    for name in RedactedPacketView.__dataclass_fields__:
        try:
            value = object.__getattribute__(packet, name)
        except AttributeError as exc:
            raise ValueError(
                f"a work-order packet is missing required field {name!r}"
            ) from exc
        if name == "received_at":
            if value is not None and not _is_stamp(value):
                desc = repr(value) if type(value) is str else type(value).__name__
                raise ValueError(
                    f"a work-order packet's received_at is not a "
                    f"timestamp: {desc}")
            continue
        _validate_materialized_packet_value(value, field_name=name)
    return packet


def _sanitize_packet_value(value, *, field_name: str):
    """Validate types and materialize a `RedactedPacketView` field value into
    exact plain built-in immutable types (immutable `tuple` for sequences,
    `_FrozenMapping` backed by `MappingProxyType` for mappings, exact
    `str`/`int`/`bool`/`None`), rejecting every subclass (`StealthPiiTuple`,
    `StealthPiiDict`, `str`/`int`/`bool` subclasses) (#3270). Shape checking
    of every materialized `str` runs via `is_name_shaped` directly in
    `RedactedPacketView.__post_init__`."""
    if value is None:
        return None
    val_type = type(value)
    if val_type is bool or val_type is int or val_type is str:
        return value
    if isinstance(value, (str, bytes, bytearray, memoryview, bool, int)):
        raise ValueError(
            f"a work-order packet's {field_name} carries a forbidden "
            f"type or subclass ({val_type.__name__})")
    if isinstance(value, tuple):
        if val_type is not tuple:
            raise ValueError(
                f"a work-order packet's {field_name} carries a tuple "
                f"subclass ({val_type.__name__})")
        return tuple(
            _sanitize_packet_value(item, field_name=field_name)
            for item in tuple.__iter__(value)
        )
    if isinstance(value, list):
        if val_type is not list:
            raise ValueError(
                f"a work-order packet's {field_name} carries a list "
                f"subclass ({val_type.__name__})")
        return tuple(
            _sanitize_packet_value(item, field_name=field_name)
            for item in list.__iter__(value)
        )
    if isinstance(value, dict):
        if val_type is not dict:
            raise ValueError(
                f"a work-order packet's {field_name} carries a dict "
                f"subclass ({val_type.__name__})")
        return _sanitize_mapping_items(dict.items(value), field_name=field_name)
    if isinstance(value, set):
        if val_type is not set:
            raise ValueError(
                f"a work-order packet's {field_name} carries a set "
                f"subclass ({val_type.__name__})")
        return tuple(
            _sanitize_packet_value(item, field_name=field_name)
            for item in set.__iter__(value)
        )
    if isinstance(value, frozenset):
        if val_type is not frozenset:
            raise ValueError(
                f"a work-order packet's {field_name} carries a frozenset "
                f"subclass ({val_type.__name__})")
        return tuple(
            _sanitize_packet_value(item, field_name=field_name)
            for item in frozenset.__iter__(value)
        )
    if isinstance(value, Mapping):
        if val_type is _FrozenMapping and not _is_sealed_instance(value, _FrozenMapping):
            raise ValueError(
                f"a work-order packet's {field_name} carries an uninitialized "
                "_FrozenMapping")
        return _sanitize_mapping_items(value.items(), field_name=field_name)
    if isinstance(value, Iterable):
        return tuple(
            _sanitize_packet_value(item, field_name=field_name)
            for item in value
        )
    raise ValueError(
        f"a work-order packet's {field_name} carries unsupported type "
        f"{val_type.__name__}")


def _every_string(value):
    """Every string reachable inside a packet field, at any depth.

    **THIS HAD A TYPE LIST AND A RIDER WALKED A `dict` THROUGH IT** —
    in the cure written for the same defect one type over. `tuple` had
    become `(tuple, list, set, frozenset)`, which is widening an
    enumeration, not leaving it, under a comment claiming "anything
    holding strings is walked now, at any depth".

    So there is no list. A string yields its underlying C Unicode buffer;
    built-in containers (`dict`, `tuple`, `list`, `set`, `frozenset`) walk
    via their unbound base iterators so `StealthPiiTuple`/`StealthPiiDict`
    subclasses cannot hide elements (#3270); any other mapping recurses
    through its keys AND its values; anything else iterable recurses;
    anything else is not a string container."""
    if isinstance(value, (str, bytes)):
        if isinstance(value, str):
            yield str.__getitem__(value, slice(None))
        return
    if isinstance(value, dict):
        for key, item in dict.items(value):
            yield from _every_string(key)
            yield from _every_string(item)
        return
    if isinstance(value, tuple):
        for item in tuple.__iter__(value):
            yield from _every_string(item)
        return
    if isinstance(value, list):
        for item in list.__iter__(value):
            yield from _every_string(item)
        return
    if isinstance(value, set):
        for item in set.__iter__(value):
            yield from _every_string(item)
        return
    if isinstance(value, frozenset):
        for item in frozenset.__iter__(value):
            yield from _every_string(item)
        return
    if isinstance(value, Mapping):
        for key, item in value.items():
            yield from _every_string(key)
            yield from _every_string(item)
        return
    if isinstance(value, Iterable):
        for item in value:
            yield from _every_string(item)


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
    if type(token) is not str:
        return False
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
    if type(tenant_id) is not str or not _NAME.match(tenant_id) or ":" in tenant_id:
        raise ValueError(
            "tenant_id must be a non-empty name-shaped exact str without ':'"
        )
    if type(card_id) is not str or not _NAME.match(card_id) or ":" in card_id:
        raise ValueError(
            "card_id must be a non-empty name-shaped exact str without ':'"
        )
    if type(generation) is not int or generation < 0:
        raise ValueError("generation must be a non-negative exact int")
    return f"{tenant_id}:{card_id}:{CONTRACT_VERSION}:g{generation}"
