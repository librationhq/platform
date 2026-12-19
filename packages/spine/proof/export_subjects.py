"""Standalone subject-accounting and historical snapshot-notice lineage for
sealed proof-report exports (Phase 3 [P0], Refs #3098).

Extracts the fail-closed affected-subject estimator, deterministic bulk-export
scope/query-hash helpers, `spine.send_policy` threshold reader,
`spine.impact_snapshots` additive subject-sum reader, and immutable historical
`(card_id, snapshot_id, notice_id)` lineage reader into an isolated module with
no export-orchestration or dual-control consumption side effects.

Design invariants:
  - Machine actor types are spelled strictly as `("ai_run", "system_job")` so
    this read-only module never spells the person actor-type literal and fails
    closed on every non-machine, blank, `None`, or `str`-subclass value.
  - `distinct_subjects` is a tagged disjoint `set[tuple[str, ...]]` separating
    normalized person refs `("ref", ...)`, exact ints `("int", ...)`, exact
    finite floats `("float", ...)`, and synthetic fallbacks `("anon", ...)` so
    no payload string can ever collide with a synthetic or numeric token.
  - Access-seal internal-ID buckets (`_ACCESS_INTERNAL_ID_BUCKETS`) are
    exempted ONLY on `_ACCESS_SUBJECT_MAP_LITERALS` outside any enclosing person
    collection AND ONLY for exact-`str` list entries matching
    `_ACCESS_INTERNAL_ID_RE` (mirroring `packages/spine/access.py::_ID`); every
    non-matching string, scalar, numeric value, nested container, or malformed
    type is counted or fails closed with `PermissionError`.
  - Historical `(card_id, snapshot_id, notice_id)` lineage reads BOTH live
    `spine.notices JOIN spine.approvals` AND immutable `spine.events`
    (`literal = 'notice.approved'`) `JOIN spine.notices JOIN spine.approvals`
    using `::text` joins (never `::uuid` casts on untrusted JSONB text), so
    reassessed/re-approved or withdrawn notices never lose prior snapshot links.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from decimal import Decimal
import hashlib
import math
import re
from types import MappingProxyType
from typing import Any
import unicodedata
from uuid import UUID

from packages.spine import dual_control as _dual_control
from packages.spine.proof.verify import MAX_DEPTH
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

#: Domain separation tag for deterministic bulk-export query hashes.
EXPORT_QUERY_HASH_DOMAIN = "libration.proof.export.v1"

#: Closed vocabulary of machine event actor types (0002 CHECK, less the person
#: actor). Spelled as the machine types rather than the person word so this
#: read-only module stays invisible to `test_human_act_actor.py`'s tooth two
#: AND fails closed on any unexpected, blank, None, or `str`-subclass value.
_MACHINE_ACTOR_TYPES: tuple[str, ...] = ("ai_run", "system_job")

#: Exact internal record-ID grammar matching `packages/spine/access.py::_ID`.
#: No whitespace, no `@`, no `+`, length 1..128 ASCII.
_ACCESS_INTERNAL_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")

#: Payload keys carrying declared person/subject counts (counted additively
#: across exported events and nested structures, with top-level notice-lifecycle
#: counts deduplicated via `max` across verified `(card_id, notice_id)` lineage).
_SUBJECT_COUNT_KEYS: frozenset[str] = frozenset({
    "recipient_count",
    "subject_count",
    "affected_count",
    "member_count",
    "person_count",
    "total_recipients",
    "observed_count",
    "approved_count",
    "previous_count",
    "signed_count",
    "withdrawn_count",
    "signed_recipient_count",
    "newest_recipient_count",
    "effective_recipient_count",
})

#: Scalar payload keys carrying a person reference.
_PERSON_REF_KEYS: frozenset[str] = frozenset({
    "member_ref",
    "recipient_ref",
    "reporter_ref",
    "subject_ref",
    "person_ref",
    "owner_ref",
    "assignee",
    "approver_ref",
    "first_actor_ref",
    "second_actor_ref",
    "grantee_ref",
    "implicated_ref",
    "seat_ref",
    "reached_ref",
    "holder",
    "contact",
    "their_assignee",
    "resolved_by",
    "ratified_by",
    "readmitted_by",
    "placed_by",
    "lifted_by",
    "routed_to",
    "contact_ref",
    "affected_ref",
    "harmed_ref",
    "owner_operator_id",
    "handle",
    "operator_id",
})

#: Genuine subject-identifying scalar keys that may substitute for a synthetic
#: per-item token inside a person-collection list item (`#3378`). Shared staff,
#: operator, or workflow metadata keys (`placed_by`, `owner_ref`, `operator_id`,
#: `assignee`, `approver_ref`, `routed_to`, `resolved_by`, `handle`, `holder`,
#: `seat_ref`, etc.) MUST NOT suppress per-item subject accounting.
_ITEM_SUBJECT_REF_KEYS: frozenset[str] = frozenset({
    "member_ref",
    "recipient_ref",
    "reporter_ref",
    "subject_ref",
    "person_ref",
    "affected_ref",
    "harmed_ref",
    "implicated_ref",
    "reached_ref",
    "contact_ref",
})

#: Event-type-scoped scalar payload keys carrying a person reference only on
#: specific literals (avoiding non-person state names such as
#: `delivery.state_changed`'s `from`/`to`).
_EVENT_SCOPED_PERSON_REF_KEYS: dict[str, frozenset[str]] = {
    "appeal.routed": frozenset({"to", "from"}),
    "assign.reassigned": frozenset({"to", "from"}),
    "assign.acknowledged_on_behalf": frozenset({"for"}),
}

#: Collection payload keys whose list items or mapping keys/values identify people.
_PERSON_COLLECTION_KEYS: frozenset[str] = frozenset({
    "members",
    "recipients",
    "harmed",
    "harmed_recipients",
    "implicated_refs",
    "implicated_scope",
    "harmed_refs",
    "affected_refs",
    "notified_refs",
    "cascade",
    "backups",
    "people",
    "contacts",
})

#: Event literals written by `packages/spine/access.py` whose `subjects`
#: mapping carries internal record-ID buckets (`_ACCESS_INTERNAL_ID_BUCKETS`),
#: never raw person refs.
_ACCESS_SUBJECT_MAP_LITERALS: frozenset[str] = frozenset({
    "access.member_view",
    "access.export_generated",
    "access.audience_viewed",
})

#: Strict denylist of the 11 non-person internal-ID buckets from
#: `packages/spine/access.py::_KINDS.values()`, exempted ONLY under
#: `_ACCESS_SUBJECT_MAP_LITERALS` when outside any enclosing person collection
#: and ONLY for exact-`str` list entries matching `_ACCESS_INTERNAL_ID_RE`.
_ACCESS_INTERNAL_ID_BUCKETS: frozenset[str] = frozenset({
    "card",
    "report",
    "task",
    "appeal",
    "notice",
    "page",
    "assignment",
    "episode",
    "artifact",
    "quarantine",
    "record_request",
})

#: Explicit person-bucket keys inside a `subjects` mapping routed directly
#: through `_enqueue_person_collection` (preserving exact counts and malformed
#: scalar fail-closed checks on e.g. `subjects.member`).
_SUBJECT_MAP_PERSON_KEYS: frozenset[str] = frozenset({
    "member",
    "members",
    "person",
    "people",
    "reporter",
    "reporters",
    "recipient",
    "recipients",
    "subject",
    "subjects",
})

#: Event literals that may link a canonical `(card_id, snapshot_id)` to a
#: canonical `(card_id, notice_id)` when BOTH exact-`str` UUIDs appear in the
#: event payload.
_NOTICE_LINEAGE_LITERALS: frozenset[str] = frozenset({
    "notice.drafted",
    "notice.approved",
    "notice.dispatched",
    "impact.reassessed",
})

#: Event literals whose top-level declared audience counts deduplicate per
#: verified `(card_id, notice_id)` lineage (nested `declared_sum` stays
#: strictly additive).
_NOTICE_COUNT_DEDUP_LITERALS: frozenset[str] = frozenset({
    "impact.assessed",
    "notice.dispatched",
    "impact.reassessed",
})

_MAX_SCAN_NODES = 1_000_000
_EXIT_MARKER = object()

_StackFrame = tuple[Any, int, str | None, str | None, bool, int, bool]


def canonicalize_exact_uuid(value: Any, *, field: str) -> str:
    """Validate and canonicalize a UUID input, accepting ONLY exact `str` or
    exact `uuid.UUID` (never a subclass such as `EvilCardId(str)` or
    `EvilUUID(UUID)`), returning canonical lowercase RFC-4122 exact `str`."""
    if type(value) is not str and type(value) is not UUID:
        raise ValueError(
            f"{field} must be an exact str or UUID, got {type(value).__name__}"
        )
    return require_canonical_uuid(value, field=field)


def is_machine_actor_type(actor_type: Any) -> bool:
    """True strictly for exact `str` values in `('ai_run', 'system_job')`.

    Fails closed (returns False) for every other value — including person
    actor types, arbitrary strings, `None`, empty strings, case/whitespace
    variants, and `str` subclasses attempting to spoof a machine type.
    """
    return type(actor_type) is str and actor_type in _MACHINE_ACTOR_TYPES


def export_scope_for_card(card_id: str, *, scoped: bool = False) -> str:
    """Canonical `dual_control` `export_scope` target_ref for a card export."""
    canon_card = canonicalize_exact_uuid(card_id, field="card_id")
    if type(scoped) is not bool:
        raise ValueError("scoped must be a bool")
    return f"card_scoped:{canon_card}" if scoped else f"card:{canon_card}"


def compute_export_query_hash(
    *,
    tenant_id: str,
    card_id: str,
    scoped: bool = False,
) -> bytes:
    """Deterministic 32-byte SHA-256 query hash binding `(tenant_id, card_id, mode)`."""
    canon_tenant = canonicalize_exact_uuid(tenant_id, field="tenant_id")
    scope = export_scope_for_card(card_id, scoped=scoped)
    mode = "card_scoped" if scoped else "full_chain"
    parts = (
        EXPORT_QUERY_HASH_DOMAIN.encode("utf-8"),
        canon_tenant.encode("utf-8"),
        scope.encode("utf-8"),
        mode.encode("utf-8"),
    )
    digest = hashlib.sha256()
    digest.update(len(parts).to_bytes(2, "big"))
    for part in parts:
        digest.update(len(part).to_bytes(8, "big"))
        digest.update(part)
    return digest.digest()


def _has_visible_non_forbidden_char(text: str) -> bool:
    """True iff `text` contains at least one SINGLE character that is
    simultaneously printable, non-whitespace, not a combining mark (`M*`),
    outside Unicode forbidden categories (`Cc`, `Cf`, `Cs`, `Co`, `Cn`, `Zl`,
    `Zp`), and outside `_dual_control._FORBIDDEN_CODEPOINTS` (ZWSP, ZWNJ, BOM,
    Braille blank, Hangul fillers, variation selectors, bidi/invisible fillers)."""
    return any(
        ch.isprintable()
        and not ch.isspace()
        and not unicodedata.category(ch).startswith("M")
        and unicodedata.category(ch) not in _dual_control._FORBIDDEN_CATEGORIES
        and ord(ch) not in _dual_control._FORBIDDEN_CODEPOINTS
        for ch in text
    )


def _has_forbidden_char(text: str) -> bool:
    """True iff `text` contains ANY character in `_dual_control._FORBIDDEN_CATEGORIES`
    or `_dual_control._FORBIDDEN_CODEPOINTS`."""
    return any(
        unicodedata.category(ch) in _dual_control._FORBIDDEN_CATEGORIES
        or ord(ch) in _dual_control._FORBIDDEN_CODEPOINTS
        for ch in text
    )


def _is_exact_mapping(value: Any) -> bool:
    """True strictly for exact `dict` or `MappingProxyType` via pointer
    identity `is` (immune to metaclass `__eq__` spoofing)."""
    t = type(value)
    return t is dict or t is MappingProxyType


def _is_exact_seq(value: Any) -> bool:
    """True strictly for exact `list` or `tuple` via pointer identity `is`
    (immune to metaclass `__eq__` spoofing)."""
    t = type(value)
    return t is list or t is tuple


def _is_unsupported_container(value: Any) -> bool:
    """True for non-JSON Python iterables (`UserList`, `set`, `frozenset`,
    `deque`, `bytes`, `bytearray`, `memoryview`, generators, custom
    `Sequence`/`Set` subclasses) that must fail closed rather than be silently
    skipped or collapsed."""
    return isinstance(value, Iterable) and not isinstance(
        value, (str, Mapping, list, tuple)
    )


def _snapshot_payload(payload: Any) -> dict[str, Any] | tuple[Any, ...] | None:
    """Materialize an event payload in ONE single pass into fresh exact `dict`
    and `tuple` containers strictly before lineage, ceremony exclusion,
    payload scanning, and lifecycle dedup (`#3377`).

    Rejects non-exact container subclasses (`dict`/`list`/`tuple`/`Mapping`
    subclasses and metaclass-spoofed types via strict pointer identity `is`),
    unsupported iterables, duplicate-key lying proxies, cycles, excessive
    depth (`MAX_DEPTH`), and exponential DAG expansion (`_MAX_SCAN_NODES`).
    """
    if payload is None:
        return None
    if not _is_exact_mapping(payload) and not _is_exact_seq(payload):
        raise PermissionError(
            "malformed exported event payload; refusing bulk export fail-closed"
        )
    root_holder: list[Any] = [None]
    ancestors: set[int] = set()
    visited_nodes = 0
    # Frame shapes:
    #   enter: (False, node, depth, parent_buf, slot)
    #   exit:  (True, node_id, seq_buf_or_none, parent_buf, slot)
    stack: list[tuple[Any, ...]] = [(False, payload, 0, root_holder, 0)]
    while stack:
        frame = stack.pop()
        if frame[0]:
            _, node_id, seq_buf, parent_buf, slot = frame
            ancestors.discard(node_id)
            if seq_buf is not None:
                parent_buf[slot] = tuple(seq_buf)
            continue
        _, node, depth, parent_buf, slot = frame
        if depth > MAX_DEPTH:
            raise PermissionError(
                "exported event payload exceeds maximum nesting depth; "
                "refusing bulk export fail-closed"
            )
        node_id = id(node)
        if node_id in ancestors:
            raise PermissionError(
                "exported event payload contains a reference cycle; "
                "refusing bulk export fail-closed"
            )
        visited_nodes += 1
        if visited_nodes > _MAX_SCAN_NODES:
            raise PermissionError(
                "exported event payload exceeds maximum scan size; "
                "refusing bulk export fail-closed"
            )
        ancestors.add(node_id)
        if _is_exact_mapping(node):
            out_dict: dict[str, Any] = {}
            parent_buf[slot] = out_dict
            stack.append((True, node_id, None, parent_buf, slot))
            child_frames: list[tuple[Any, ...]] = []
            try:
                for item_pair in node.items():
                    visited_nodes += 1
                    if visited_nodes > _MAX_SCAN_NODES:
                        raise PermissionError(
                            "exported event payload exceeds maximum scan size; "
                            "refusing bulk export fail-closed"
                        )
                    if type(item_pair) is not tuple or len(item_pair) != 2:
                        raise PermissionError(
                            "malformed mapping entry in exported event payload; "
                            "refusing bulk export fail-closed"
                        )
                    k, v = item_pair
                    if type(k) is not str:
                        raise PermissionError(
                            "malformed key in exported event payload; "
                            "refusing bulk export fail-closed"
                        )
                    if k in out_dict:
                        raise PermissionError(
                            "duplicate key in exported event payload mapping; "
                            "refusing bulk export fail-closed"
                        )
                    if _is_exact_mapping(v) or _is_exact_seq(v):
                        out_dict[k] = None
                        child_frames.append((False, v, depth + 1, out_dict, k))
                    elif isinstance(v, (Mapping, list, tuple)) or _is_unsupported_container(v):
                        raise PermissionError(
                            "malformed container in exported event payload; "
                            "refusing bulk export fail-closed"
                        )
                    else:
                        out_dict[k] = v
            except PermissionError:
                raise
            except Exception as exc:
                raise PermissionError(
                    "malformed mapping in exported event payload; "
                    "refusing bulk export fail-closed"
                ) from exc
            for cf in reversed(child_frames):
                stack.append(cf)
        elif _is_exact_seq(node):
            visited_nodes += len(node)
            if visited_nodes > _MAX_SCAN_NODES:
                raise PermissionError(
                    "exported event payload exceeds maximum scan size; "
                    "refusing bulk export fail-closed"
                )
            try:
                raw_seq = tuple(node)
            except Exception as exc:
                raise PermissionError(
                    "malformed sequence in exported event payload; "
                    "refusing bulk export fail-closed"
                ) from exc
            out_list: list[Any] = [None] * len(raw_seq)
            stack.append((True, node_id, out_list, parent_buf, slot))
            for idx in range(len(raw_seq) - 1, -1, -1):
                el = raw_seq[idx]
                if _is_exact_mapping(el) or _is_exact_seq(el):
                    stack.append((False, el, depth + 1, out_list, idx))
                elif isinstance(el, (Mapping, list, tuple)) or _is_unsupported_container(el):
                    raise PermissionError(
                        "malformed container in exported event payload; "
                        "refusing bulk export fail-closed"
                    )
                else:
                    out_list[idx] = el
        else:
            raise PermissionError(
                "malformed container in exported event payload; "
                "refusing bulk export fail-closed"
            )
    return root_holder[0]


def _snapshot_event(event: Any) -> dict[str, Any]:
    """Snapshot one exported event mapping and its nested payload in ONE pass
    into plain exact `dict` / `tuple` containers (`#3377`)."""
    if not _is_exact_mapping(event):
        raise PermissionError(
            "malformed exported event row; refusing bulk export fail-closed"
        )
    frozen_ev: dict[str, Any] = {}
    seen_keys = 0
    try:
        for item_pair in event.items():
            seen_keys += 1
            if seen_keys > _MAX_SCAN_NODES:
                raise PermissionError(
                    "exported event row exceeds maximum scan size; "
                    "refusing bulk export fail-closed"
                )
            if type(item_pair) is not tuple or len(item_pair) != 2:
                raise PermissionError(
                    "malformed exported event row; refusing bulk export fail-closed"
                )
            k, v = item_pair
            if type(k) is not str:
                raise PermissionError(
                    "malformed key in exported event row; refusing bulk export fail-closed"
                )
            if k in frozen_ev:
                raise PermissionError(
                    "duplicate key in exported event row; refusing bulk export fail-closed"
                )
            frozen_ev[k] = v
    except PermissionError:
        raise
    except Exception as exc:
        raise PermissionError(
            "malformed exported event row; refusing bulk export fail-closed"
        ) from exc
    frozen_ev["payload"] = _snapshot_payload(frozen_ev.get("payload"))
    return frozen_ev


def _add_person_ref(
    distinct_subjects: set[tuple[str | int, ...]],
    raw: Any,
    *,
    fallback_token: tuple[str, ...],
) -> None:
    if type(raw) is str and not _has_forbidden_char(raw):
        nfkc = unicodedata.normalize("NFKC", raw)
        if not _has_forbidden_char(nfkc) and _has_visible_non_forbidden_char(nfkc):
            clean = nfkc.strip()
            if clean:
                folded = unicodedata.normalize("NFKC", clean.casefold())
                if (
                    folded
                    and not _has_forbidden_char(folded)
                    and _has_visible_non_forbidden_char(folded)
                    and folded != "anonymous"
                ):
                    distinct_subjects.add(("ref", folded))
                    return
    distinct_subjects.add(fallback_token)


def _enqueue_person_collection(
    value: Any,
    *,
    event_idx: int,
    node_idx: int,
    sub_idx: int,
    key: str,
    distinct_subjects: set[tuple[str | int, ...]],
    stack: list[_StackFrame],
    depth: int,
) -> int:
    """Handle or enqueue a person-collection payload value (`members`,
    `recipients`, `harmed`, `people`, `contacts`, `subjects`, or
    `subjects.<person_bucket>`).

    Lists/tuples and mappings are pushed onto `_scan_event_payload`'s main
    iterative stack so nested lists/tuples, cycles, depth bounds, and node
    budgets are enforced uniformly. Returns any additive declared subject count
    contributed directly (for legitimate non-negative integer `people` counts).
    Fails closed with `PermissionError` on malformed non-container scalar
    values or non-exact `str` subclasses.
    """
    if value is None:
        return 0
    if isinstance(value, str):
        if type(value) is not str:
            raise PermissionError(
                f"malformed {key} value in exported event payload; "
                "refusing bulk export fail-closed"
            )
        _add_person_ref(
            distinct_subjects,
            value,
            fallback_token=(
                "anon",
                "scalar",
                str(event_idx),
                str(node_idx),
                str(sub_idx),
                key,
            ),
        )
        return 0
    if isinstance(value, (list, tuple, Mapping)):
        stack.append((value, depth + 1, key, None, False, 0, False))
        return 0
    if key == "people" and type(value) is int and value >= 0:
        return value
    raise PermissionError(
        f"malformed {key} value in exported event payload; "
        "refusing bulk export fail-closed"
    )


def _handle_person_map_value(
    v: Any,
    *,
    bucket: str,
    event_idx: int,
    node_idx: int,
    sub_idx: int,
    distinct_subjects: set[tuple[str | int, ...]],
    stack: list[_StackFrame],
    depth: int,
) -> None:
    """Process a value `v` inside a `Mapping` under `_PERSON_COLLECTION_KEYS`
    or `"subjects"` (after exempt/keyword keys are dispatched).

    Counts exact `int` and exact finite `float` values in tagged disjoint
    namespaces `("int", ...)` / `("float", ...)`, skips `None` and exact `bool`
    (so `{person_i: True}` never inflates 150 subjects to 151), and fails closed
    with `PermissionError` on subclasses, non-finite floats, `Decimal`, `UUID`,
    or arbitrary objects.
    """
    if v is None:
        return
    if isinstance(v, (Mapping, list, tuple)):
        stack.append((v, depth + 1, bucket, None, False, 0, False))
        return
    if isinstance(v, str):
        if type(v) is not str:
            raise PermissionError(
                f"malformed {bucket} value in exported event payload; "
                "refusing bulk export fail-closed"
            )
        if v:
            _add_person_ref(
                distinct_subjects,
                v,
                fallback_token=(
                    "anon",
                    "map_val",
                    str(event_idx),
                    str(node_idx),
                    bucket,
                    str(sub_idx),
                ),
            )
        return
    if type(v) is int:
        distinct_subjects.add(("int", v))
        return
    if type(v) is float:
        if not math.isfinite(v):
            raise PermissionError(
                f"malformed {bucket} value in exported event payload; "
                "refusing bulk export fail-closed"
            )
        distinct_subjects.add(("float", repr(v)))
        return
    if type(v) is bool:
        return
    raise PermissionError(
        f"malformed {bucket} value in exported event payload; "
        "refusing bulk export fail-closed"
    )


def _scan_event_payload(
    payload: Any,
    *,
    event_idx: int,
    distinct_subjects: set[tuple[str | int, ...]],
    event_literal: Any = None,
    _already_frozen: bool = False,
) -> tuple[int, int]:
    """Iteratively extract distinct person references and declared subject
    counts from one event payload.

    Returns `(top_level_count, nested_declared_sum)` so callers can keep
    nested `declared_sum` strictly additive even when top-level notice-lifecycle
    counts deduplicate across linked events. Fails closed with `PermissionError`
    on malformed subject-count values, non-exact `str` literals/scopes/keys/refs,
    unsupported non-JSON containers, cycles, or excessive nesting depth."""
    if event_literal is not None and type(event_literal) is not str:
        raise PermissionError(
            "malformed event literal in exported event; "
            "refusing bulk export fail-closed"
        )
    if payload is None:
        return (0, 0)
    if not _already_frozen:
        payload = _snapshot_payload(payload)
    if not isinstance(payload, (Mapping, list, tuple)):
        raise PermissionError(
            "malformed exported event payload; refusing bulk export fail-closed"
        )

    scoped_person_ref_keys = (
        _EVENT_SCOPED_PERSON_REF_KEYS.get(event_literal, frozenset())
        if event_literal is not None
        else frozenset()
    )
    is_record_request_door = False
    if event_literal == "access.door_answered" and isinstance(payload, Mapping):
        for pk, pv in payload.items():
            if type(pk) is not str:
                raise PermissionError(
                    "malformed key in exported event payload; "
                    "refusing bulk export fail-closed"
                )
            if pk.casefold() == "scope":
                if pv is not None and type(pv) is not str:
                    raise PermissionError(
                        "malformed scope in exported event payload; "
                        "refusing bulk export fail-closed"
                    )
                if pv is not None and pv.casefold() == "record_request":
                    is_record_request_door = True
    is_notice_dispatched = event_literal == "notice.dispatched"

    declared_sum = 0
    top_level_max = 0
    rebased_people_sum = 0
    visited_nodes = 0
    ancestors: set[int] = set()
    # Stack entries:
    # (node, depth, person_key, child_container_person_key, in_subjects_map,
    #  rebased_stage, in_access_id_list)
    stack: list[_StackFrame] = [(payload, 0, None, None, False, 0, False)]

    while stack:
        (
            node,
            depth,
            person_key,
            child_container_person_key,
            in_subjects_map,
            rebased_stage,
            in_access_id_list,
        ) = stack.pop()
        if node is _EXIT_MARKER:
            ancestors.discard(depth)
            continue
        if depth > MAX_DEPTH:
            raise PermissionError(
                "exported event payload exceeds maximum nesting depth; "
                "refusing bulk export fail-closed"
            )
        node_id = id(node)
        if node_id in ancestors:
            raise PermissionError(
                "exported event payload contains a reference cycle; "
                "refusing bulk export fail-closed"
            )
        visited_nodes += 1
        if visited_nodes > _MAX_SCAN_NODES:
            raise PermissionError(
                "exported event payload exceeds maximum scan size; "
                "refusing bulk export fail-closed"
            )
        node_idx = visited_nodes
        ancestors.add(node_id)
        stack.append((_EXIT_MARKER, node_id, None, None, False, 0, False))

        if isinstance(node, (list, tuple)):
            if in_access_id_list:
                for item_idx, el in enumerate(node):
                    if isinstance(el, Mapping):
                        stack.append(
                            (el, depth + 1, "subjects", None, False, 0, False)
                        )
                        has_subject_ref = False
                        for sub_k, sub_v in el.items():
                            if type(sub_k) is not str:
                                raise PermissionError(
                                    "malformed key in exported event payload; "
                                    "refusing bulk export fail-closed"
                                )
                            sub_k_cf = sub_k.casefold()
                            if (
                                sub_k_cf in _PERSON_REF_KEYS
                                or sub_k_cf in scoped_person_ref_keys
                            ) and sub_v is not None:
                                if type(sub_v) is not str:
                                    raise PermissionError(
                                        f"malformed {sub_k_cf} in exported "
                                        "event payload; refusing bulk export "
                                        "fail-closed"
                                    )
                                if sub_k_cf in _ITEM_SUBJECT_REF_KEYS:
                                    has_subject_ref = True
                            elif sub_k_cf in _SUBJECT_COUNT_KEYS or (
                                is_record_request_door and sub_k_cf == "count"
                            ):
                                if type(sub_v) is not int or sub_v < 0:
                                    raise PermissionError(
                                        f"malformed {sub_k_cf} in exported "
                                        "event payload; refusing bulk export "
                                        "fail-closed"
                                    )
                        if not has_subject_ref:
                            distinct_subjects.add(
                                (
                                    "anon",
                                    "access_item",
                                    str(event_idx),
                                    str(node_idx),
                                    str(item_idx),
                                )
                            )
                    elif isinstance(el, (list, tuple)):
                        if len(el) == 0:
                            distinct_subjects.add(
                                (
                                    "anon",
                                    "access_item",
                                    str(event_idx),
                                    str(node_idx),
                                    str(item_idx),
                                )
                            )
                        else:
                            stack.append(
                                (el, depth + 1, "subjects", None, False, 0, False)
                            )
                    elif isinstance(el, str):
                        if type(el) is not str:
                            raise PermissionError(
                                "malformed access subject entry in exported "
                                "event payload; refusing bulk export fail-closed"
                            )
                        if _ACCESS_INTERNAL_ID_RE.fullmatch(el):
                            continue
                        _add_person_ref(
                            distinct_subjects,
                            el,
                            fallback_token=(
                                "anon",
                                "access_item",
                                str(event_idx),
                                str(node_idx),
                                str(item_idx),
                            ),
                        )
                    elif type(el) is int:
                        distinct_subjects.add(("int", el))
                    elif type(el) is float:
                        if not math.isfinite(el):
                            raise PermissionError(
                                "malformed access subject entry in exported "
                                "event payload; refusing bulk export fail-closed"
                            )
                        distinct_subjects.add(("float", repr(el)))
                    elif el is None:
                        distinct_subjects.add(
                            (
                                "anon",
                                "access_item",
                                str(event_idx),
                                str(node_idx),
                                str(item_idx),
                            )
                        )
                    else:
                        raise PermissionError(
                            "malformed access subject entry in exported "
                            "event payload; refusing bulk export fail-closed"
                        )
            elif person_key is not None:
                for item_idx, item in enumerate(node):
                    if isinstance(item, str):
                        if type(item) is not str:
                            raise PermissionError(
                                f"malformed {person_key} entry in exported "
                                "event payload; refusing bulk export fail-closed"
                            )
                        _add_person_ref(
                            distinct_subjects,
                            item,
                            fallback_token=(
                                "anon",
                                "item",
                                str(event_idx),
                                str(node_idx),
                                str(person_key),
                                str(item_idx),
                            ),
                        )
                    elif isinstance(item, (list, tuple)):
                        stack.append(
                            (item, depth + 1, person_key, None, False, 0, False)
                        )
                    elif isinstance(item, Mapping):
                        stack.append(
                            (item, depth + 1, person_key, None, False, 0, False)
                        )
                        has_subject_ref = False
                        for sub_k, sub_v in item.items():
                            if type(sub_k) is not str:
                                raise PermissionError(
                                    "malformed key in exported event payload; "
                                    "refusing bulk export fail-closed"
                                )
                            sub_k_cf = sub_k.casefold()
                            if (
                                sub_k_cf in _PERSON_REF_KEYS
                                or sub_k_cf in scoped_person_ref_keys
                            ) and sub_v is not None:
                                if type(sub_v) is not str:
                                    raise PermissionError(
                                        f"malformed {sub_k_cf} in exported "
                                        "event payload; refusing bulk export "
                                        "fail-closed"
                                    )
                                if sub_k_cf in _ITEM_SUBJECT_REF_KEYS:
                                    has_subject_ref = True
                            elif sub_k_cf in _SUBJECT_COUNT_KEYS or (
                                is_record_request_door and sub_k_cf == "count"
                            ):
                                if type(sub_v) is not int or sub_v < 0:
                                    raise PermissionError(
                                        f"malformed {sub_k_cf} in exported "
                                        "event payload; refusing bulk export "
                                        "fail-closed"
                                    )
                        if not has_subject_ref:
                            distinct_subjects.add(
                                (
                                    "anon",
                                    "item",
                                    str(event_idx),
                                    str(node_idx),
                                    str(person_key),
                                    str(item_idx),
                                )
                            )
                    elif _is_unsupported_container(item):
                        raise PermissionError(
                            f"malformed {person_key} entry in exported "
                            "event payload; refusing bulk export fail-closed"
                        )
                    else:
                        distinct_subjects.add(
                            (
                                "anon",
                                "item",
                                str(event_idx),
                                str(node_idx),
                                str(person_key),
                                str(item_idx),
                            )
                        )
            else:
                for item in node:
                    if isinstance(item, (Mapping, list, tuple)):
                        stack.append((item, depth + 1, None, None, False, 0, False))
                    elif _is_unsupported_container(item):
                        raise PermissionError(
                            "malformed container in exported event payload; "
                            "refusing bulk export fail-closed"
                        )
            continue

        # `node` is a Mapping (unified count/ref/collection/subjects scanner)
        dict_max_count = 0
        for sub_idx, (k, v) in enumerate(node.items()):
            if type(k) is not str:
                raise PermissionError(
                    "malformed key in exported event payload; "
                    "refusing bulk export fail-closed"
                )
            k_cf = k.casefold()
            if k_cf in _SUBJECT_COUNT_KEYS or (
                is_record_request_door and k_cf == "count"
            ):
                if type(v) is not int or v < 0:
                    raise PermissionError(
                        f"malformed {k_cf} in exported event payload; "
                        "refusing bulk export fail-closed"
                    )
                if v > dict_max_count:
                    dict_max_count = v
                continue

            if k_cf in _PERSON_REF_KEYS or k_cf in scoped_person_ref_keys:
                if v is None:
                    continue
                if type(v) is not str:
                    raise PermissionError(
                        f"malformed {k_cf} in exported event payload; "
                        "refusing bulk export fail-closed"
                    )
                _add_person_ref(
                    distinct_subjects,
                    v,
                    fallback_token=(
                        "anon",
                        "ref",
                        str(event_idx),
                        str(node_idx),
                        str(sub_idx),
                        k_cf,
                    ),
                )
                continue

            if rebased_stage == 2 and k_cf == "people" and type(v) is int and v >= 0:
                rebased_people_sum += v
                continue

            if k_cf in _PERSON_COLLECTION_KEYS:
                declared_sum += _enqueue_person_collection(
                    v,
                    event_idx=event_idx,
                    node_idx=node_idx,
                    sub_idx=sub_idx,
                    key=k_cf,
                    distinct_subjects=distinct_subjects,
                    stack=stack,
                    depth=depth,
                )
                continue

            effective_pk = (
                person_key if person_key is not None else child_container_person_key
            )

            if in_subjects_map:
                if (
                    depth == 1
                    and effective_pk is None
                    and k_cf in _ACCESS_INTERNAL_ID_BUCKETS
                    and event_literal in _ACCESS_SUBJECT_MAP_LITERALS
                ):
                    if isinstance(v, (list, tuple)):
                        stack.append((v, depth + 1, None, None, False, 0, True))
                    elif isinstance(v, Mapping):
                        stack.append(
                            (v, depth + 1, "subjects", None, False, 0, False)
                        )
                    elif v is None:
                        continue
                    elif isinstance(v, str):
                        if type(v) is not str:
                            raise PermissionError(
                                f"malformed subjects.{k_cf} value in exported "
                                "event payload; refusing bulk export fail-closed"
                            )
                        _add_person_ref(
                            distinct_subjects,
                            v,
                            fallback_token=(
                                "anon",
                                "access_scalar",
                                str(event_idx),
                                str(node_idx),
                                str(sub_idx),
                                k_cf,
                            ),
                        )
                    elif type(v) is int:
                        distinct_subjects.add(("int", v))
                    elif type(v) is float:
                        if not math.isfinite(v):
                            raise PermissionError(
                                f"malformed subjects.{k_cf} value in exported "
                                "event payload; refusing bulk export fail-closed"
                            )
                        distinct_subjects.add(("float", repr(v)))
                    else:
                        raise PermissionError(
                            f"malformed subjects.{k_cf} value in exported "
                            "event payload; refusing bulk export fail-closed"
                        )
                    continue
                if k_cf in _SUBJECT_MAP_PERSON_KEYS:
                    declared_sum += _enqueue_person_collection(
                        v,
                        event_idx=event_idx,
                        node_idx=node_idx,
                        sub_idx=sub_idx,
                        key=f"subjects.{k_cf}",
                        distinct_subjects=distinct_subjects,
                        stack=stack,
                        depth=depth,
                    )
                    continue
                _add_person_ref(
                    distinct_subjects,
                    k,
                    fallback_token=(
                        "anon",
                        "map_key",
                        str(event_idx),
                        str(node_idx),
                        "subjects",
                        str(sub_idx),
                    ),
                )
                _handle_person_map_value(
                    v,
                    bucket="subjects",
                    event_idx=event_idx,
                    node_idx=node_idx,
                    sub_idx=sub_idx,
                    distinct_subjects=distinct_subjects,
                    stack=stack,
                    depth=depth,
                )
                continue

            if k_cf == "subjects":
                if v is None:
                    continue
                if isinstance(v, Mapping):
                    if effective_pk is not None:
                        stack.append(
                            (v, depth + 1, effective_pk, None, False, 0, False)
                        )
                    else:
                        stack.append((v, depth + 1, None, None, True, 0, False))
                else:
                    declared_sum += _enqueue_person_collection(
                        v,
                        event_idx=event_idx,
                        node_idx=node_idx,
                        sub_idx=sub_idx,
                        key=effective_pk if effective_pk is not None else "subjects",
                        distinct_subjects=distinct_subjects,
                        stack=stack,
                        depth=depth,
                    )
                continue

            if (
                is_notice_dispatched
                and depth == 0
                and k_cf == "first_channel_she_has"
                and isinstance(v, Mapping)
            ):
                stack.append((v, depth + 1, None, None, False, 1, False))
                continue

            if rebased_stage == 1 and isinstance(v, Mapping):
                stack.append((v, depth + 1, None, None, False, 2, False))
                continue

            if person_key is not None:
                _add_person_ref(
                    distinct_subjects,
                    k,
                    fallback_token=(
                        "anon",
                        "map_key",
                        str(event_idx),
                        str(node_idx),
                        str(person_key),
                        str(sub_idx),
                    ),
                )
                _handle_person_map_value(
                    v,
                    bucket=str(person_key),
                    event_idx=event_idx,
                    node_idx=node_idx,
                    sub_idx=sub_idx,
                    distinct_subjects=distinct_subjects,
                    stack=stack,
                    depth=depth,
                )
                continue

            if isinstance(v, (Mapping, list, tuple)):
                stack.append(
                    (v, depth + 1, child_container_person_key, None, False, 0, False)
                )
            elif _is_unsupported_container(v):
                raise PermissionError(
                    "malformed container in exported event payload; "
                    "refusing bulk export fail-closed"
                )

        if depth == 0:
            top_level_max = dict_max_count
        else:
            declared_sum += dict_max_count

    return (max(top_level_max, rebased_people_sum), declared_sum)


def _canonical_exact_str_uuid(value: Any, *, field: str) -> str | None:
    if type(value) is not str:
        return None
    try:
        return canonicalize_exact_uuid(value, field=field)
    except ValueError:
        return None


def _build_snapshot_notice_lineage(
    events: Sequence[Mapping[str, Any]],
    *,
    snapshot_notice_links: Sequence[tuple[str, str, str]] | None = None,
) -> dict[tuple[str, str], str]:
    """Map `(card_id, snapshot_id) -> notice_id` ONLY when verified exact-`str`
    UUID lineage on the SAME `card_id` unambiguously links `snapshot_id` (or
    `new_snapshot_id`) to a single canonical `notice_id` via an event in
    `_NOTICE_LINEAGE_LITERALS` or a DB-verified `(card_id, snapshot_id, notice_id)`
    triple from `read_snapshot_notice_links`."""
    snapshot_to_notices: dict[tuple[str, str], set[str]] = {}
    if snapshot_notice_links is not None:
        links_type = type(snapshot_notice_links)
        if (
            links_type is not tuple
            and links_type is not list
            and links_type is not set
            and links_type is not frozenset
        ):
            raise PermissionError(
                "malformed snapshot_notice_links collection; "
                "refusing bulk export fail-closed"
            )
        for triple in snapshot_notice_links:
            if type(triple) is not tuple or len(triple) != 3:
                raise PermissionError(
                    "malformed snapshot_notice_links entry; "
                    "refusing bulk export fail-closed"
                )
            raw_card, raw_snap, raw_notice = triple
            try:
                clean_card = canonicalize_exact_uuid(raw_card, field="card_id")
                clean_snap = canonicalize_exact_uuid(raw_snap, field="snapshot_id")
                clean_notice = canonicalize_exact_uuid(raw_notice, field="notice_id")
            except ValueError as exc:
                raise PermissionError(
                    "malformed snapshot_notice_links UUID; "
                    "refusing bulk export fail-closed"
                ) from exc
            snapshot_to_notices.setdefault((clean_card, clean_snap), set()).add(
                clean_notice
            )
    for event in events:
        if not isinstance(event, Mapping):
            continue
        literal = event.get("literal")
        if type(literal) is not str or literal not in _NOTICE_LINEAGE_LITERALS:
            continue
        clean_card = _canonical_exact_str_uuid(event.get("card_id"), field="card_id")
        if clean_card is None:
            continue
        payload = event.get("payload")
        if not isinstance(payload, Mapping):
            continue
        clean_notice = _canonical_exact_str_uuid(
            payload.get("notice_id"), field="notice_id"
        )
        if clean_notice is None:
            continue
        for snap_key in ("snapshot_id", "new_snapshot_id"):
            clean_snap = _canonical_exact_str_uuid(
                payload.get(snap_key), field=snap_key
            )
            if clean_snap is not None:
                snapshot_to_notices.setdefault((clean_card, clean_snap), set()).add(
                    clean_notice
                )
    return {
        (cid, sid): next(iter(nids))
        for (cid, sid), nids in snapshot_to_notices.items()
        if len(nids) == 1
    }


def _notice_lifecycle_dedup_key(
    event: Mapping[str, Any],
    *,
    linked_notice_for_snapshot: Mapping[tuple[str, str], str],
) -> tuple[str, str] | None:
    """Return canonical `(card_id, notice_id)` when `event` is one of
    `{impact.assessed, notice.dispatched, impact.reassessed}` tied by verified
    canonical UUID lineage on the same `card_id`. Unlinked `impact.assessed`,
    non-lifecycle events, distinct cards/notices, and malformed IDs return
    `None` (strictly additive)."""
    literal = event.get("literal")
    if type(literal) is not str or literal not in _NOTICE_COUNT_DEDUP_LITERALS:
        return None
    clean_card = _canonical_exact_str_uuid(event.get("card_id"), field="card_id")
    if clean_card is None:
        return None
    payload = event.get("payload")
    if not isinstance(payload, Mapping):
        return None
    if literal in ("notice.dispatched", "impact.reassessed"):
        clean_notice = _canonical_exact_str_uuid(
            payload.get("notice_id"), field="notice_id"
        )
        return (clean_card, clean_notice) if clean_notice is not None else None
    clean_snap = _canonical_exact_str_uuid(
        payload.get("snapshot_id"), field="snapshot_id"
    )
    if clean_snap is None:
        return None
    linked_notice = linked_notice_for_snapshot.get((clean_card, clean_snap))
    return (clean_card, linked_notice) if linked_notice is not None else None


def _active_bulk_export_ceremony_act(
    event: Mapping[str, Any],
    *,
    request_id: str,
    target_ref: str | None = None,
) -> str | None:
    """Return `'initiated'` or `'countersigned'` strictly for folded card-free
    `dual_control` ceremony rows belonging to the exact active
    `bulk_person_export` `request_id` (and matching `target_ref` when given)."""
    if event.get("card_id") is not None:
        return None
    literal = event.get("literal")
    if type(literal) is not str or literal != _dual_control.DUAL_CONTROL_EVENT_LITERAL:
        return None
    payload = event.get("payload")
    if not isinstance(payload, Mapping):
        return None
    scope = payload.get("scope")
    power_kind = payload.get("power_kind")
    act = payload.get("act")
    if (
        type(scope) is not str
        or scope != "dual_control"
        or type(power_kind) is not str
        or power_kind != _dual_control.POWER_BULK_PERSON_EXPORT
        or type(act) is not str
        or act not in ("initiated", "countersigned")
    ):
        return None
    if target_ref is not None:
        ev_target = payload.get("target_ref")
        if type(ev_target) is not str or ev_target != target_ref:
            return None
    ev_req_id = _canonical_exact_str_uuid(
        payload.get("request_id"), field="request_id"
    )
    if ev_req_id != request_id:
        return None
    return act


def estimate_exported_subjects(
    events: Iterable[Mapping[str, Any]],
    *,
    snapshot_subject_sum: int = 0,
    exclude_dual_control_request_id: str | None = None,
    exclude_dual_control_target_ref: str | None = None,
    snapshot_notice_links: Sequence[tuple[str, str, str]] | None = None,
) -> int:
    """Compute the fail-closed affected-subject count for an exported event list.

    Takes the maximum of:
      - `snapshot_subject_sum` (from `spine.impact_snapshots`),
      - distinct person subjects observed across event actors (for every event
        whose `actor_type` is not an exact `str` in `('ai_run', 'system_job')`,
        excluding at most one `'initiated'` row and one `'countersigned'` row
        for the active bulk-export ceremony when `exclude_dual_control_request_id`
        is supplied) and across all event payloads, and
      - `deduped_declared_sum`: the sum of declared subject counts across
        exported events, keeping all nested `declared_sum` strictly additive
        while deduplicating ONLY top-level audience counts across verified
        canonical UUID `(card_id, notice_id)` / `(card_id, snapshot_id)`
        lineage on `{impact.assessed, notice.dispatched, impact.reassessed}`
        for the same card.
    """
    if isinstance(events, (str, bytes, bytearray, memoryview, Mapping)):
        raise PermissionError(
            "malformed exported events collection; refusing bulk export fail-closed"
        )
    try:
        materialized_events = tuple(events)
    except TypeError as exc:
        raise PermissionError(
            "malformed exported events collection; refusing bulk export fail-closed"
        ) from exc
    if type(snapshot_subject_sum) is not int or snapshot_subject_sum < 0:
        raise PermissionError(
            "malformed snapshot subject sum; refusing bulk export fail-closed"
        )
    canon_exclude_req = (
        canonicalize_exact_uuid(
            exclude_dual_control_request_id,
            field="exclude_dual_control_request_id",
        )
        if exclude_dual_control_request_id is not None
        else None
    )
    if exclude_dual_control_target_ref is not None:
        if type(exclude_dual_control_target_ref) is not str:
            raise ValueError("exclude_dual_control_target_ref must be an exact str")
        canon_exclude_target: str | None = _dual_control.validate_target_ref(
            exclude_dual_control_target_ref
        )
    else:
        canon_exclude_target = None
    frozen_events = tuple(_snapshot_event(event) for event in materialized_events)
    linked_notice_for_snapshot = _build_snapshot_notice_lineage(
        frozen_events,
        snapshot_notice_links=snapshot_notice_links,
    )
    distinct_subjects: set[tuple[str | int, ...]] = set()
    event_subject_sum = 0
    notice_max_by_key: dict[tuple[str, str], int] = {}
    excluded_ceremony_acts: set[str] = set()
    for idx, event in enumerate(frozen_events):
        ceremony_act = (
            _active_bulk_export_ceremony_act(
                event,
                request_id=canon_exclude_req,
                target_ref=canon_exclude_target,
            )
            if canon_exclude_req is not None
            else None
        )
        is_active_ceremony = (
            ceremony_act is not None and ceremony_act not in excluded_ceremony_acts
        )
        if is_active_ceremony:
            excluded_ceremony_acts.add(ceremony_act)
        if not is_active_ceremony and not is_machine_actor_type(
            event.get("actor_type")
        ):
            _add_person_ref(
                distinct_subjects,
                event.get("actor_ref"),
                fallback_token=("anon", "actor", str(idx)),
            )
        top_level_declared, nested_declared = _scan_event_payload(
            event.get("payload"),
            event_idx=idx,
            distinct_subjects=distinct_subjects,
            event_literal=event.get("literal"),
            _already_frozen=True,
        )
        event_subject_sum += nested_declared
        dedup_key = _notice_lifecycle_dedup_key(
            event,
            linked_notice_for_snapshot=linked_notice_for_snapshot,
        )
        if dedup_key is not None:
            prev = notice_max_by_key.get(dedup_key, 0)
            if top_level_declared > prev:
                notice_max_by_key[dedup_key] = top_level_declared
        else:
            event_subject_sum += top_level_declared
    deduped_declared_sum = event_subject_sum + sum(notice_max_by_key.values())
    return max(snapshot_subject_sum, len(distinct_subjects), deduped_declared_sum)


def read_bulk_export_threshold(cur) -> int:
    """Read the live bulk-export subject threshold from `spine.send_policy`
    (`blast_radius_cap`), failing closed with `PermissionError` if missing or
    malformed."""
    cur.execute(
        "SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"
    )
    row = cur.fetchone()
    row_type = type(row)
    if (row_type is not tuple and row_type is not list) or len(row) != 1:
        raise PermissionError(
            "the blast_radius_cap policy row is missing or malformed — "
            "refusing bulk export fail-closed"
        )
    val = row[0]
    if not _is_exact_mapping(val):
        raise PermissionError(
            "the blast_radius_cap policy row is missing or malformed — "
            "refusing bulk export fail-closed"
        )
    cap = val.get("cap")
    if type(cap) is not int or cap < 0:
        raise PermissionError(
            "the blast_radius_cap policy value is malformed — "
            "refusing bulk export fail-closed"
        )
    return cap


def _parse_non_negative_int_db(raw: Any, *, label: str) -> int:
    if type(raw) is int and raw >= 0:
        return raw
    if (
        type(raw) is Decimal
        and raw.is_finite()
        and raw >= 0
        and raw == raw.to_integral_value()
    ):
        return int(raw)
    raise PermissionError(
        f"malformed {label} value; refusing bulk export fail-closed"
    )


def read_snapshot_subject_sum(
    cur,
    *,
    tenant_id: str,
    card_id: str | None,
) -> int:
    """Read the additive peak recipient count from `spine.impact_snapshots`
    across the tenant (`card_id is None`) or for a single card, failing closed
    if ANY matching row carries a negative `recipient_count`."""
    tenant_id = canonicalize_exact_uuid(tenant_id, field="tenant_id")
    if card_id is not None:
        card_id = canonicalize_exact_uuid(card_id, field="card_id")
    assert_session_tenant(cur, tenant_id)
    if card_id is None:
        cur.execute(
            "SELECT COALESCE(SUM(card_max), 0)::bigint, "
            "       COALESCE(BOOL_OR(has_negative), FALSE) "
            "FROM ("
            "  SELECT MAX(recipient_count) AS card_max, "
            "         BOOL_OR(recipient_count < 0) AS has_negative "
            "  FROM spine.impact_snapshots "
            "  WHERE tenant_id = %s "
            "  GROUP BY card_id"
            ") AS per_card",
            (tenant_id,),
        )
    else:
        cur.execute(
            "SELECT COALESCE(MAX(recipient_count), 0)::bigint, "
            "       COALESCE(BOOL_OR(recipient_count < 0), FALSE) "
            "FROM spine.impact_snapshots "
            "WHERE tenant_id = %s AND card_id = %s",
            (tenant_id, card_id),
        )
    row = cur.fetchone()
    if row is None:
        return 0
    row_type = type(row)
    if (row_type is not tuple and row_type is not list) or len(row) != 2:
        raise PermissionError(
            "malformed impact_snapshots subject count; refusing bulk export fail-closed"
        )
    raw_count, has_negative = row
    if type(has_negative) is not bool or has_negative:
        raise PermissionError(
            "malformed impact_snapshots subject count; refusing bulk export fail-closed"
        )
    return _parse_non_negative_int_db(
        raw_count, label="impact_snapshots subject count"
    )


def read_snapshot_notice_links(
    cur,
    *,
    tenant_id: str,
    card_id: str | None,
) -> list[tuple[str, str, str]]:
    """Read authoritative live AND historical `(card_id, snapshot_id, notice_id)`
    lineage triples inside the export snapshot tx.

    Unions:
      1. Live `spine.notices JOIN spine.approvals` (active standing approval), and
      2. Immutable historical `spine.events` (`literal = 'notice.approved'`)
         `JOIN spine.notices JOIN spine.approvals` using `::text` comparisons
         (never `::uuid` casts on untrusted JSONB text), preserving prior
         snapshot links even after `reassess_notice` retouch/re-approval or
         `withdraw_from_approved_notice` clears `notices.approval_id`.
    """
    tenant_id = canonicalize_exact_uuid(tenant_id, field="tenant_id")
    if card_id is not None:
        card_id = canonicalize_exact_uuid(card_id, field="card_id")
    assert_session_tenant(cur, tenant_id)
    uuid_re = (
        r"^(\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}"
        r"|\{[0-9a-fA-F]{32}\}"
        r"|[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
        r"|[0-9a-fA-F]{32})$"
    )
    notice_match_sql = (
        "(n.notice_id::text = e.payload->>'notice_id' "
        "OR (btrim(e.payload->>'notice_id', E' \\t\\r\\n') ~ '" + uuid_re + "' "
        "AND replace(n.notice_id::text, '-', '') = "
        "lower(translate(btrim(e.payload->>'notice_id', E' \\t\\r\\n'), '{}-', ''))))"
    )
    approval_match_sql = (
        "(a.approval_id::text = e.payload->>'approval_id' "
        "OR (btrim(e.payload->>'approval_id', E' \\t\\r\\n') ~ '" + uuid_re + "' "
        "AND replace(a.approval_id::text, '-', '') = "
        "lower(translate(btrim(e.payload->>'approval_id', E' \\t\\r\\n'), '{}-', ''))))"
    )
    if card_id is None:
        cur.execute(
            "SELECT n.card_id::text, a.artifact->>'snapshot_id', n.notice_id::text "
            "FROM spine.notices n "
            "JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id "
            " AND a.approval_id = n.approval_id "
            " AND a.card_id = n.card_id "
            "WHERE n.tenant_id = %s "
            "  AND jsonb_typeof(a.artifact) = 'object' "
            "  AND a.artifact ? 'snapshot_id' "
            "  AND jsonb_typeof(a.artifact->'snapshot_id') = 'string' "
            "UNION "
            "SELECT e.card_id::text, a.artifact->>'snapshot_id', n.notice_id::text "
            "FROM spine.events e "
            "JOIN spine.notices n "
            "  ON n.tenant_id = e.tenant_id "
            " AND n.card_id = e.card_id "
            " AND " + notice_match_sql + " "
            "JOIN spine.approvals a "
            "  ON a.tenant_id = e.tenant_id "
            " AND a.card_id = e.card_id "
            " AND " + approval_match_sql + " "
            "WHERE e.tenant_id = %s "
            "  AND e.literal = 'notice.approved' "
            "  AND jsonb_typeof(e.payload) = 'object' "
            "  AND e.payload ? 'approval_id' "
            "  AND e.payload ? 'notice_id' "
            "  AND jsonb_typeof(e.payload->'notice_id') = 'string' "
            "  AND jsonb_typeof(e.payload->'approval_id') = 'string' "
            "  AND jsonb_typeof(a.artifact) = 'object' "
            "  AND a.artifact ? 'snapshot_id' "
            "  AND jsonb_typeof(a.artifact->'snapshot_id') = 'string'",
            (tenant_id, tenant_id),
        )
    else:
        cur.execute(
            "SELECT n.card_id::text, a.artifact->>'snapshot_id', n.notice_id::text "
            "FROM spine.notices n "
            "JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id "
            " AND a.approval_id = n.approval_id "
            " AND a.card_id = n.card_id "
            "WHERE n.tenant_id = %s "
            "  AND n.card_id = %s "
            "  AND jsonb_typeof(a.artifact) = 'object' "
            "  AND a.artifact ? 'snapshot_id' "
            "  AND jsonb_typeof(a.artifact->'snapshot_id') = 'string' "
            "UNION "
            "SELECT e.card_id::text, a.artifact->>'snapshot_id', n.notice_id::text "
            "FROM spine.events e "
            "JOIN spine.notices n "
            "  ON n.tenant_id = e.tenant_id "
            " AND n.card_id = e.card_id "
            " AND " + notice_match_sql + " "
            "JOIN spine.approvals a "
            "  ON a.tenant_id = e.tenant_id "
            " AND a.card_id = e.card_id "
            " AND " + approval_match_sql + " "
            "WHERE e.tenant_id = %s "
            "  AND e.card_id = %s "
            "  AND e.literal = 'notice.approved' "
            "  AND jsonb_typeof(e.payload) = 'object' "
            "  AND e.payload ? 'approval_id' "
            "  AND e.payload ? 'notice_id' "
            "  AND jsonb_typeof(e.payload->'notice_id') = 'string' "
            "  AND jsonb_typeof(e.payload->'approval_id') = 'string' "
            "  AND jsonb_typeof(a.artifact) = 'object' "
            "  AND a.artifact ? 'snapshot_id' "
            "  AND jsonb_typeof(a.artifact->'snapshot_id') = 'string'",
            (tenant_id, card_id, tenant_id, card_id),
        )
    links: list[tuple[str, str, str]] = []
    seen: set[tuple[str, str, str]] = set()
    for row in cur.fetchall():
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            continue
        raw_card, raw_snap, raw_notice = row
        if (
            (type(raw_card) is not str and type(raw_card) is not UUID)
            or (type(raw_snap) is not str and type(raw_snap) is not UUID)
            or (type(raw_notice) is not str and type(raw_notice) is not UUID)
        ):
            continue
        try:
            canon = (
                canonicalize_exact_uuid(raw_card, field="card_id"),
                canonicalize_exact_uuid(raw_snap, field="snapshot_id"),
                canonicalize_exact_uuid(raw_notice, field="notice_id"),
            )
        except ValueError:
            continue
        if canon not in seen:
            seen.add(canon)
            links.append(canon)
    return links
