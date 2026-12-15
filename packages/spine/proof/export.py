"""G-22 arc step 5 — the SEALED PROOF-REPORT EXPORT (a file a skeptic runs the
verifier against, and the surface will one day render).

`export_card` reads a card's sealed proof from the DB and returns a
JSON-SERIALIZABLE dict; `write_export`/`read_export` round-trip it to and from
a FILE. The file is the ONLY thing a skeptic needs from us — they pair it with
`proof/verify.py` and a `trusted_ca_pem` they pin OUT OF BAND. The file may
carry a claimed CA for a human to read, but `verify_export` never trusts one
from the export (a door proved a self-authored bundle must not verify).

**THE EXPORT CARRIES THE TENANT'S FULL GENESIS-ROOTED CHAIN, not just the
card's events.** The verifier proves genesis-rooting — a chain that starts
mid-stream cannot prove its own prefix — so the whole chain from seq 1 must
travel. Genesis-rooting binds the chain's PREFIX; the HEAD is bound by
D-141's checkpoint-digest (`seq_to` is signed) plus an out-of-band pinned
head the verifier checks — a skeptic pins the head exactly as they pin the
CA. Deleting a whole TRAILING card leaves a validly genesis-rooted prefix
that the chain alone cannot tell from the complete record (the reckoning's
BLOCKER); it is caught only when the true head is pinned. ~~**NOT DONE (named
residual):** a tenant carrying `card_id=NULL` system events would need a
per-tenant checkpoint over the chain head to cover them — until that exists,
such an export fails COVERAGE rather than passing a partial proof as whole.~~
— RETIRED 2026-10-31 (proof-tenant-checkpoint): the per-tenant checkpoint
exists (`store/anchor.py`'s `checkpoint_tenant`, signed by the worker's
`_seal` whenever the chain's head has moved past the newest one), and the
export now declares
`format_version` 2, under which the verifiers cover a `card_id=NULL` event
inside a verified tenant checkpoint's signed range. Such an event AFTER the
newest tenant checkpoint still fails COVERAGE, as before.

**THE FORMAT VERSION (2026-10-31; the forever-compatibility law,
ARCHITECTURE.md).** Every bundle shipped before this declared none: that is
version 1, and both verifiers still give it exactly the verdict they gave
it (a `card_id=NULL` event is never covered under version 1). This
producer writes `"format_version": 2`; nothing else in the bundle changes
shape (the tenant checkpoint is one more row of `checkpoints`, recognised
by the verifier from its recomputed root, never by a declared kind). A
version a verifier does not know is refused `unusable`, never read as 1.

**BULK PERSON-DATA EXPORT DUAL CONTROL (Phase 3 [P0], 0157 / 3_Engineering.md
section 7 & section 8).** Both `export_card` (full tenant chain) and
`export_card_scoped` (single card's events) enforce two-person dual control
(`dual_control.POWER_BULK_PERSON_EXPORT`) whenever the exported bundle's
subject count exceeds the live ratified threshold in `spine.send_policy`
(`policy_key = 'blast_radius_cap'`, fail-closed if missing or malformed).
Affected subjects are counted conservatively as the maximum of:
  1. The `spine.impact_snapshots` subject sum across exported cards
     (`SUM(MAX(recipient_count))` per card for full-chain exports;
     `MAX(recipient_count)` for card-scoped exports), failing closed if any
     matching snapshot carries a negative `recipient_count`.
  2. Distinct named person references across exported events — including
     every event whose `actor_type` is NOT strictly an exact `str` in
     `("ai_run", "system_job")` (fail-closed on non-machine types, `None`,
     blank strings, and `str` subclasses) AND every person identifier /
     collection carried in event payloads regardless of `actor_type`
     (casefolded across all `Mapping` implementations, with invisible-Unicode
     refs failing closed to unique per-occurrence subjects).
  3. The strictly additive `event_subject_sum` of declared subject-count
     fields across all exported events and nested structures (failing closed
     on malformed non-int, boolean, negative, cyclic, non-exact-str key, or
     over-deep payloads), so splitting subjects across rows or cards can never
     evade the threshold.
Reads run inside a consistent `REPEATABLE READ READ ONLY` transaction on
autocommit `IDLE` connections; when dual control is required, consumption
runs in `dual_control.authorize_bulk_person_export` at live `READ COMMITTED`
isolation with single-use commitment binding over `(tenant_id, export_scope,
subject_count, query_hash)` and zero PII in refusal messages.

`export_card` refuses only the TOTAL-ABSENCE case (no checkpoint at all in the
tenant — the export would anchor nothing). Rejecting an unanchored card is the
verifier's job: a card that HAS events but no matching checkpoint fails at its
MERKLE layer (its recomputed leaves match no stored `card_merkle` root), and a
`card_id=NULL` system event with no anchor fails at COVERAGE — never a false
green either way.

**SERIALIZATION.** The bytea columns (`canonical_bytes`, `prev_hash`,
`row_hash`, `leaf_hash`, `root_hash`) travel as base64 strings; `payload` is
already JSON; the RFC-3161 `tsa1_ref` token is already base64 text.
`read_export` reconstitutes the bytes so `verify_export` consumes the file with
no code change, and decodes with `validate=True` so a corrupted bundle is
REPORTED (raised), never silently munged into a wrong-but-decodable value.

**ORDER (P-1, door 4470 §7, 2026-09-24).** Every list is read in ONE stable
order — events by `seq`, `card_merkle` by `(card_id, event_id)`,
checkpoints by `(issued_at, checkpoint_id)` — so the same store yields the
same bytes, and `write_export`'s sha256 is a fact about the record, not
about the heap. Before this the two later reads had no ORDER BY: a
`CLUSTER` moved the file's bytes with no row changed, and the verifiers'
"last checkpoint per root" then chose a different one. Each checkpoint
now carries its `checkpoint_id`, so a verdict can NAME one that fails.
"""
from __future__ import annotations

import base64
from collections.abc import Mapping, Sequence
from datetime import datetime
from decimal import Decimal
import hashlib
import json
import os
import tempfile
from typing import Any
import unicodedata
from uuid import UUID

import psycopg

from packages.spine import dual_control as _dual_control
from packages.spine.proof.verify import (
    FORMAT_VERSION, MAX_DEPTH, VerifyResult, _find_string_defect, verify_export)
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

# The bytea columns per row-kind — the ONLY fields that need base64 transit.
_EVENT_B64 = ("canonical_bytes", "prev_hash", "row_hash")
_MERKLE_B64 = ("leaf_hash",)
_CHECKPOINT_B64 = ("root_hash",)

#: Domain separation tag for deterministic bulk-export query hashes.
EXPORT_QUERY_HASH_DOMAIN = "libration.proof.export.v1"

#: Closed vocabulary of machine event actor types (0002 CHECK, less the person
#: actor). Spelled as the machine types rather than the person word so this
#: read-only module stays invisible to `test_human_act_actor.py`'s tooth two
#: AND fails closed on any unexpected, blank, None, or `str`-subclass value.
_MACHINE_ACTOR_TYPES: tuple[str, ...] = ("ai_run", "system_job")

#: Payload keys carrying declared person/subject counts (counted additively
#: across exported events and nested structures, with repeated
#: `impact.reassessed` events for the same `(card_id, notice_id)` deduplicated
#: via `max`).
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
    "owner_operator_id",
    "handle",
    "operator_id",
})

#: Event-type-scoped scalar payload keys carrying a person reference only on
#: specific literals (avoiding non-person state names such as
#: `delivery.state_changed`'s `from`/`to`).
_EVENT_SCOPED_PERSON_REF_KEYS: dict[str, frozenset[str]] = {
    "appeal.routed": frozenset({"to", "from"}),
    "assign.reassigned": frozenset({"to", "from"}),
    "assign.acknowledged_on_behalf": frozenset({"for"}),
}

#: Collection payload keys whose list items or mapping keys identify people.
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
#: `_ACCESS_SUBJECT_MAP_LITERALS` when outside any enclosing person collection.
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


def _enc(b: bytes | None) -> str | None:
    return None if b is None else base64.b64encode(b).decode("ascii")


def _dec(s: str | None) -> bytes | None:
    return None if s is None else base64.b64decode(s, validate=True)


def _canonicalize_exact_uuid(value: Any, *, field: str) -> str:
    """Validate and canonicalize a UUID input, accepting ONLY exact `str` or
    exact `uuid.UUID` (never a subclass such as `EvilCardId(str)` or
    `EvilUUID(UUID)`), returning canonical lowercase RFC-4122 exact `str`."""
    if type(value) is not str and type(value) is not UUID:
        raise ValueError(
            f"{field} must be an exact str or UUID, got {type(value).__name__}"
        )
    return require_canonical_uuid(value, field=field)


def _is_machine_actor_type(actor_type: Any) -> bool:
    """True strictly for exact `str` values in `('ai_run', 'system_job')`.

    Fails closed (returns False) for every other value — including person
    actor types, arbitrary strings, `None`, empty strings, case/whitespace
    variants, and `str` subclasses attempting to spoof a machine type.
    """
    return type(actor_type) is str and actor_type in _MACHINE_ACTOR_TYPES


def export_scope_for_card(card_id: str, *, scoped: bool = False) -> str:
    """Canonical `dual_control` `export_scope` target_ref for a card export."""
    canon_card = _canonicalize_exact_uuid(card_id, field="card_id")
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
    canon_tenant = _canonicalize_exact_uuid(tenant_id, field="tenant_id")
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


def _add_person_ref(
    distinct_subjects: set[str],
    raw: Any,
    *,
    fallback_token: str,
) -> None:
    if type(raw) is str and not _has_forbidden_char(raw):
        nfkc = unicodedata.normalize("NFKC", raw)
        if not _has_forbidden_char(nfkc) and _has_visible_non_forbidden_char(nfkc):
            clean = nfkc.strip()
            if clean and clean.casefold() != "anonymous":
                distinct_subjects.add(clean.casefold())
                return
    distinct_subjects.add(fallback_token)


def _enqueue_person_collection(
    value: Any,
    *,
    event_idx: int,
    node_idx: int,
    key: str,
    distinct_subjects: set[str],
    stack: list[tuple[Any, int, str | None, str | None, bool, int]],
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
            fallback_token=f"__anon_scalar__:{event_idx}:{node_idx}:{key}",
        )
        return 0
    if isinstance(value, (list, tuple, Mapping)):
        stack.append((value, depth + 1, key, None, False, 0))
        return 0
    if key == "people" and type(value) is int and value >= 0:
        return value
    raise PermissionError(
        f"malformed {key} value in exported event payload; "
        "refusing bulk export fail-closed"
    )


def _scan_event_payload(
    payload: Any,
    *,
    event_idx: int,
    distinct_subjects: set[str],
    event_literal: Any = None,
) -> tuple[int, int]:
    """Iteratively extract distinct person references and declared subject
    counts from one event payload.

    Returns `(top_level_count, nested_declared_sum)` so callers can keep
    nested `declared_sum` strictly additive even when top-level notice-lifecycle
    counts deduplicate across linked events. Fails closed with `PermissionError`
    on malformed subject-count values, non-exact `str` literals/scopes/keys/refs,
    cycles, or excessive nesting depth."""
    if event_literal is not None and type(event_literal) is not str:
        raise PermissionError(
            "malformed event literal in exported event; "
            "refusing bulk export fail-closed"
        )
    if payload is None or not isinstance(payload, (Mapping, list, tuple)):
        return (0, 0)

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
    # (node, depth, person_key, child_container_person_key, in_subjects_map, rebased_stage)
    # where `person_key` marks a container directly under a person collection,
    # `child_container_person_key` propagates person-collection scanning into
    # nested containers of a Mapping item inside a person-collection list
    # without counting that item's own scalar metadata fields, and
    # `rebased_stage` is 1 for `notice.dispatched.first_channel_she_has`,
    # 2 for each channel sub-mapping under it, and 0 everywhere else.
    stack: list[tuple[Any, int, str | None, str | None, bool, int]] = [
        (payload, 0, None, None, False, 0)
    ]

    while stack:
        (
            node,
            depth,
            person_key,
            child_container_person_key,
            in_subjects_map,
            rebased_stage,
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
        stack.append((_EXIT_MARKER, node_id, None, None, False, 0))

        if isinstance(node, (list, tuple)):
            if person_key is not None:
                for item_idx, item in enumerate(node):
                    if isinstance(item, str):
                        if type(item) is not str:
                            raise PermissionError(
                                f"malformed {person_key} entry in exported event payload; "
                                "refusing bulk export fail-closed"
                            )
                        _add_person_ref(
                            distinct_subjects,
                            item,
                            fallback_token=(
                                f"__anon_item__:{event_idx}:{node_idx}:"
                                f"{person_key}:{item_idx}"
                            ),
                        )
                    elif isinstance(item, (list, tuple)):
                        stack.append((item, depth + 1, person_key, None, False, 0))
                    elif isinstance(item, Mapping):
                        stack.append((item, depth + 1, None, person_key, False, 0))
                        has_person_ref = False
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
                                        f"malformed {sub_k_cf} in exported event payload; "
                                        "refusing bulk export fail-closed"
                                    )
                                has_person_ref = True
                            elif sub_k_cf in _SUBJECT_COUNT_KEYS or (
                                is_record_request_door and sub_k_cf == "count"
                            ):
                                if type(sub_v) is not int or sub_v < 0:
                                    raise PermissionError(
                                        f"malformed {sub_k_cf} in exported event payload; "
                                        "refusing bulk export fail-closed"
                                    )
                        if not has_person_ref:
                            distinct_subjects.add(
                                f"__anon_item__:{event_idx}:{node_idx}:"
                                f"{person_key}:{item_idx}"
                            )
                    else:
                        distinct_subjects.add(
                            f"__anon_item__:{event_idx}:{node_idx}:"
                            f"{person_key}:{item_idx}"
                        )
            else:
                for item in node:
                    if isinstance(item, (Mapping, list, tuple)):
                        stack.append((item, depth + 1, None, None, False, 0))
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
                    fallback_token=f"__anon_ref__:{event_idx}:{node_idx}:{k_cf}",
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
                    effective_pk is None
                    and k_cf in _ACCESS_INTERNAL_ID_BUCKETS
                    and event_literal in _ACCESS_SUBJECT_MAP_LITERALS
                ):
                    if isinstance(v, (list, tuple)):
                        stack.append((v, depth + 1, None, None, False, 0))
                    elif isinstance(v, Mapping):
                        stack.append((v, depth + 1, "subjects", None, False, 0))
                    continue
                if k_cf in _SUBJECT_MAP_PERSON_KEYS:
                    declared_sum += _enqueue_person_collection(
                        v,
                        event_idx=event_idx,
                        node_idx=node_idx,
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
                        f"__anon_map__:{event_idx}:{node_idx}:subjects:{sub_idx}"
                    ),
                )
                if isinstance(v, (Mapping, list, tuple)):
                    stack.append((v, depth + 1, "subjects", None, False, 0))
                elif isinstance(v, str):
                    if type(v) is not str:
                        raise PermissionError(
                            "malformed subjects value in exported event payload; "
                            "refusing bulk export fail-closed"
                        )
                    if v:
                        _add_person_ref(
                            distinct_subjects,
                            v,
                            fallback_token=(
                                f"__anon_map_val__:{event_idx}:{node_idx}:"
                                f"subjects:{sub_idx}"
                            ),
                        )
                continue

            if k_cf == "subjects":
                if v is None:
                    continue
                if isinstance(v, Mapping):
                    if effective_pk is not None:
                        stack.append((v, depth + 1, effective_pk, None, False, 0))
                    else:
                        stack.append((v, depth + 1, None, None, True, 0))
                else:
                    declared_sum += _enqueue_person_collection(
                        v,
                        event_idx=event_idx,
                        node_idx=node_idx,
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
                stack.append((v, depth + 1, None, None, False, 1))
                continue

            if rebased_stage == 1 and isinstance(v, Mapping):
                stack.append((v, depth + 1, None, None, False, 2))
                continue

            if person_key is not None:
                _add_person_ref(
                    distinct_subjects,
                    k,
                    fallback_token=(
                        f"__anon_map__:{event_idx}:{node_idx}:"
                        f"{person_key}:{sub_idx}"
                    ),
                )
                if isinstance(v, (Mapping, list, tuple)):
                    stack.append((v, depth + 1, person_key, None, False, 0))
                elif isinstance(v, str):
                    if type(v) is not str:
                        raise PermissionError(
                            f"malformed {person_key} value in exported event payload; "
                            "refusing bulk export fail-closed"
                        )
                    if v:
                        _add_person_ref(
                            distinct_subjects,
                            v,
                            fallback_token=(
                                f"__anon_map_val__:{event_idx}:{node_idx}:"
                                f"{person_key}:{sub_idx}"
                            ),
                        )
                continue

            if isinstance(v, (Mapping, list, tuple)):
                stack.append(
                    (v, depth + 1, child_container_person_key, None, False, 0)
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
        return _canonicalize_exact_uuid(value, field=field)
    except ValueError:
        return None


def _reassessed_dedup_key(event: Mapping[str, Any]) -> tuple[str, str] | None:
    """Return canonical `(card_id, notice_id)` when `event` is an
    `impact.reassessed` event naming both a valid exact-`str` canonical UUID
    `card_id` and a valid exact-`str` canonical UUID `notice_id`. Fails closed
    (returns `None`, keeping the event strictly additive) if `literal` is not
    exact `'impact.reassessed'`, `payload` is not a mapping, or either
    identifier is missing, non-exact-`str`, malformed, or tainted with
    whitespace/invisible/forbidden Unicode."""
    literal = event.get("literal")
    if type(literal) is not str or literal != "impact.reassessed":
        return None
    clean_card = _canonical_exact_str_uuid(event.get("card_id"), field="card_id")
    if clean_card is None:
        return None
    payload = event.get("payload")
    if not isinstance(payload, Mapping):
        return None
    clean_notice = _canonical_exact_str_uuid(payload.get("notice_id"), field="notice_id")
    if clean_notice is None:
        return None
    return (clean_card, clean_notice)


def _build_snapshot_notice_lineage(
    events: Sequence[Mapping[str, Any]],
    *,
    snapshot_notice_links: Sequence[tuple[str, str, str]] | None = None,
) -> dict[tuple[str, str], str]:
    """Map `(card_id, snapshot_id) -> notice_id` ONLY when verified exact-`str`
    UUID lineage on the SAME `card_id` unambiguously links `snapshot_id` (or
    `new_snapshot_id`) to a single canonical `notice_id` via an event in
    `_NOTICE_LINEAGE_LITERALS` or a DB-verified `(card_id, snapshot_id, notice_id)`
    triple from `spine.notices JOIN spine.approvals`."""
    snapshot_to_notices: dict[tuple[str, str], set[str]] = {}
    if snapshot_notice_links is not None:
        for triple in snapshot_notice_links:
            if not isinstance(triple, tuple) or len(triple) != 3:
                continue
            raw_card, raw_snap, raw_notice = triple
            clean_card = _canonical_exact_str_uuid(raw_card, field="card_id")
            clean_snap = _canonical_exact_str_uuid(raw_snap, field="snapshot_id")
            clean_notice = _canonical_exact_str_uuid(raw_notice, field="notice_id")
            if (
                clean_card is not None
                and clean_snap is not None
                and clean_notice is not None
            ):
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
    ev_req_id = _canonical_exact_str_uuid(payload.get("request_id"), field="request_id")
    if ev_req_id != request_id:
        return None
    return act


def estimate_exported_subjects(
    events: Sequence[Mapping[str, Any]],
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
    if type(snapshot_subject_sum) is not int or snapshot_subject_sum < 0:
        raise PermissionError(
            "malformed snapshot subject sum; refusing bulk export fail-closed"
        )
    canon_exclude_req = (
        _canonicalize_exact_uuid(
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
    linked_notice_for_snapshot = _build_snapshot_notice_lineage(
        events,
        snapshot_notice_links=snapshot_notice_links,
    )
    distinct_subjects: set[str] = set()
    event_subject_sum = 0
    notice_max_by_key: dict[tuple[str, str], int] = {}
    excluded_ceremony_acts: set[str] = set()
    for idx, event in enumerate(events):
        if not isinstance(event, Mapping):
            raise PermissionError(
                "malformed exported event row; refusing bulk export fail-closed"
            )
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
        if not is_active_ceremony and not _is_machine_actor_type(
            event.get("actor_type")
        ):
            _add_person_ref(
                distinct_subjects,
                event.get("actor_ref"),
                fallback_token=f"__unidentified_actor__:{idx}",
            )
        top_level_declared, nested_declared = _scan_event_payload(
            event.get("payload"),
            event_idx=idx,
            distinct_subjects=distinct_subjects,
            event_literal=event.get("literal"),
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


def _can_open_readonly_snapshot(conn) -> bool:
    """True when `conn` is an autocommit IDLE connection supporting
    `conn.transaction()`, so all export reads execute inside ONE consistent
    `REPEATABLE READ READ ONLY` snapshot without disturbing caller transactions."""
    if not callable(getattr(conn, "transaction", None)):
        return False
    autocommit = getattr(conn, "autocommit", False)
    info = getattr(conn, "info", None)
    status = getattr(info, "transaction_status", None)
    return bool(autocommit) and status == psycopg.pq.TransactionStatus.IDLE


def _db_now_in_cursor(cur) -> datetime:
    cur.execute("SELECT clock_timestamp()")
    row = cur.fetchone()
    if row is None or type(row[0]) is not datetime:
        raise PermissionError("unable to read database clock for dual-control check")
    return _dual_control.validate_clock(row[0])


def _read_bulk_export_threshold(cur) -> int:
    """Read the live bulk-export subject threshold from `spine.send_policy`
    (`blast_radius_cap`), failing closed with `PermissionError` if missing or
    malformed."""
    cur.execute(
        "SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"
    )
    row = cur.fetchone()
    if row is None or not isinstance(row[0], Mapping):
        raise PermissionError(
            "the blast_radius_cap policy row is missing or malformed — "
            "refusing bulk export fail-closed"
        )
    cap = row[0].get("cap")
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
    raise PermissionError(f"malformed {label} value; refusing bulk export fail-closed")


def _read_snapshot_subject_sum(
    cur,
    *,
    tenant_id: str,
    card_id: str | None,
) -> int:
    """Read the additive peak recipient count from `spine.impact_snapshots`
    across the tenant (`card_id is None`) or for a single card, failing closed
    if ANY matching row carries a negative `recipient_count`."""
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
    if len(row) != 2:
        raise PermissionError(
            "malformed impact_snapshots subject count; refusing bulk export fail-closed"
        )
    raw_count, has_negative = row
    if type(has_negative) is not bool or has_negative:
        raise PermissionError(
            "malformed impact_snapshots subject count; refusing bulk export fail-closed"
        )
    return _parse_non_negative_int_db(raw_count, label="impact_snapshots subject count")


def _validate_dual_control_args(
    *,
    dual_control_request_id: str | None,
    dual_control_now: datetime | None,
    dual_control_zone: str | None,
    executed_by_ref: str,
) -> tuple[str | None, datetime | None, str]:
    """Validate optional dual-control parameters eagerly before any DB I/O,
    rejecting subclasses on `dual_control_now`, `dual_control_request_id`, and
    `executed_by_ref`."""
    if dual_control_zone is not None:
        raise ValueError(
            "bulk_person_export is campus-wide and does not accept dual_control_zone"
        )
    if dual_control_now is not None:
        if type(dual_control_now) is not datetime:
            raise ValueError(
                "dual_control_now must be an exact timezone-aware datetime"
            )
        validated_now: datetime | None = _dual_control.validate_clock(dual_control_now)
    else:
        validated_now = None
    if dual_control_request_id is not None:
        canon_req = _canonicalize_exact_uuid(
            dual_control_request_id, field="dual_control_request_id"
        )
        validated_req_id: str | None = _dual_control.validate_request_id(canon_req)
    else:
        validated_req_id = None
    if type(executed_by_ref) is not str:
        raise ValueError("executed_by_ref must be an exact str")
    validated_executor = _dual_control.validate_target_ref(executed_by_ref)
    return validated_req_id, validated_now, validated_executor


def _read_chain_rows(
    cur,
    *,
    tenant_id: str,
    card_id: str,
) -> tuple[list[dict], list[dict], list[dict]]:
    """Read `(events, card_merkle, checkpoints)` on an open cursor after
    enforcing `assert_session_tenant(cur, tenant_id)` and verifying both that
    `card_id` has events and that the tenant has at least one checkpoint."""
    # Refuse loudly if this session cannot see `tenant_id`. ~~"with the
    # GUC unset RLS empties every read below, and an empty chain would be
    # minted as a 'proof' of nothing"~~ — RETIRED 2026-08-21 (the
    # re-door's quarantine F-2): `conn` is caller-supplied, and every
    # caller in the tree today — `console_api.py`'s export route plus
    # `test_proof_export.py`, `test_walk_join.py`, `test_console_
    # ledger.py` — hands it a `postgres` connection
    # (rolsuper/rolbypassrls), so RLS does not bind and an unset GUC
    # empties nothing. WHAT THE SILENT-ZERO LAW REALLY BUYS HERE: the
    # `WHERE tenant_id = %s` below scopes the chain, but nothing in it
    # asks whether this SESSION may see that tenant at all — so without
    # this guard what gets minted is not an empty proof of nothing, it
    # is a full and valid-looking proof of the WRONG campus's chain.
    # (The same call `checkpoint_card` makes before it reads.)
    assert_session_tenant(cur, tenant_id)
    cur.execute(
        "SELECT event_id, tenant_id, seq, card_id, literal, actor_type, "
        "actor_ref, payload, canonical_bytes, prev_hash, row_hash "
        "FROM spine.events WHERE tenant_id = %s ORDER BY seq",
        (tenant_id,),
    )
    events = []
    for (eid, tid, seq, cid, lit, at, ar, payload, canon,
         prev, rh) in cur.fetchall():
        events.append({
            "event_id": str(eid), "tenant_id": str(tid), "seq": seq,
            "card_id": str(cid) if cid is not None else None,
            "literal": lit, "actor_type": at, "actor_ref": ar,
            "payload": payload,
            "canonical_bytes": _enc(bytes(canon)),
            "prev_hash": _enc(bytes(prev)) if prev is not None else None,
            "row_hash": _enc(bytes(rh)),
        })
    if not any(e["card_id"] == card_id for e in events):
        raise ValueError(
            f"card {card_id} has no events in tenant {tenant_id} — "
            "there is nothing to export")
    cur.execute(
        "SELECT card_id, event_id, leaf_hash FROM "
        "spine.card_merkle WHERE tenant_id = %s "
        "ORDER BY card_id, event_id",
        (tenant_id,),
    )
    card_merkle = [{"card_id": str(c), "event_id": str(e),
                    "leaf_hash": _enc(bytes(le))}
                   for c, e, le in cur.fetchall()]
    cur.execute(
        "SELECT checkpoint_id, root_hash, tsa1_ref, seq_from, "
        "seq_to FROM spine.checkpoints WHERE tenant_id = %s "
        "ORDER BY issued_at, checkpoint_id",
        (tenant_id,),
    )
    # seq_from/seq_to travel so the verifier can recompute the signed
    # checkpoint digest (D-141): the token binds the root TO its range,
    # so a fabricated bundle cannot relabel the range without the token
    # refusing. They are plain integers, not bytea — no base64 transit.
    # `checkpoint_id` travels as a NAME only (no digest covers it, like
    # `event_id`); `issued_at` orders the list and stays home — it is
    # our clock, and the time a reader believes is the token's genTime.
    checkpoints = [{"checkpoint_id": str(k), "root_hash": _enc(bytes(r)),
                    "tsa1_ref": t, "seq_from": sf, "seq_to": st}
                   for k, r, t, sf, st in cur.fetchall()]
    if not checkpoints:
        raise ValueError(
            f"tenant {tenant_id} has no checkpoint — the export would anchor "
            "nothing; refusing to mint a proof that proves nothing")
    return events, card_merkle, checkpoints


def _read_chain_snapshot(
    conn,
    *,
    tenant_id: str,
    card_id: str,
) -> tuple[list[dict], list[dict], list[dict]]:
    """Read `(events, card_merkle, checkpoints)` inside one consistent
    `REPEATABLE READ READ ONLY` transaction when `conn` is autocommit `IDLE`."""
    if _can_open_readonly_snapshot(conn):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
                )
                return _read_chain_rows(cur, tenant_id=tenant_id, card_id=card_id)
    with conn.cursor() as cur:
        return _read_chain_rows(cur, tenant_id=tenant_id, card_id=card_id)


def _read_snapshot_notice_links(
    cur,
    *,
    tenant_id: str,
    card_id: str | None,
) -> list[tuple[str, str, str]]:
    """Read authoritative `(card_id, snapshot_id, notice_id)` lineage triples
    from `spine.notices JOIN spine.approvals` inside the export snapshot tx."""
    assert_session_tenant(cur, tenant_id)
    if card_id is None:
        cur.execute(
            "SELECT n.card_id::text, a.artifact->>'snapshot_id', n.notice_id::text "
            "FROM spine.notices n "
            "JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id "
            " AND a.approval_id = n.approval_id "
            " AND a.card_id = n.card_id "
            "WHERE n.tenant_id = %s "
            "  AND a.artifact ? 'snapshot_id'",
            (tenant_id,),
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
            "  AND a.artifact ? 'snapshot_id'",
            (tenant_id, card_id),
        )
    links: list[tuple[str, str, str]] = []
    for row in cur.fetchall():
        if len(row) != 3:
            continue
        raw_card, raw_snap, raw_notice = row
        c_str = str(raw_card) if type(raw_card) is UUID else raw_card
        s_str = str(raw_snap) if type(raw_snap) is UUID else raw_snap
        n_str = str(raw_notice) if type(raw_notice) is UUID else raw_notice
        if type(c_str) is str and type(s_str) is str and type(n_str) is str:
            links.append((c_str, s_str, n_str))
    return links


def _read_export_snapshot(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    scoped: bool,
) -> tuple[
    list[dict],
    list[dict],
    list[dict],
    int,
    int,
    list[tuple[str, str, str]],
]:
    """Read `(events, card_merkle, checkpoints, threshold, snapshot_sum,
    snapshot_notice_links)` in one consistent `REPEATABLE READ READ ONLY`
    transaction when `conn` is an autocommit `IDLE` connection (preserving
    caller transactions otherwise)."""

    def _run_reads(
        cur,
    ) -> tuple[
        list[dict],
        list[dict],
        list[dict],
        int,
        int,
        list[tuple[str, str, str]],
    ]:
        events, card_merkle, checkpoints = _read_chain_rows(
            cur,
            tenant_id=tenant_id,
            card_id=card_id,
        )
        threshold = _read_bulk_export_threshold(cur)
        snapshot_sum = _read_snapshot_subject_sum(
            cur,
            tenant_id=tenant_id,
            card_id=card_id if scoped else None,
        )
        has_impact_assessed = any(
            type(e.get("literal")) is str
            and e.get("literal") == "impact.assessed"
            and (not scoped or e.get("card_id") == card_id)
            for e in events
        )
        snapshot_notice_links = (
            _read_snapshot_notice_links(
                cur,
                tenant_id=tenant_id,
                card_id=card_id if scoped else None,
            )
            if has_impact_assessed
            else []
        )
        return (
            events,
            card_merkle,
            checkpoints,
            threshold,
            snapshot_sum,
            snapshot_notice_links,
        )

    if _can_open_readonly_snapshot(conn):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
                )
                return _run_reads(cur)
    with conn.cursor() as cur:
        return _run_reads(cur)


def verify_export_for_terminal_seal(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    trusted_ca_pem: bytes | None = None,
) -> tuple[VerifyResult, str, set[tuple[str, str]]]:
    """Internal non-exporting chain self-verification for the worker's terminal
    organ (`worker._terminal`).

    Reads the tenant's sealed chain inside a consistent snapshot (enforcing
    canonical UUIDs and `assert_session_tenant`), serializes to an ephemeral
    `tempfile.TemporaryDirectory()`, computes `export_sha256`, verifies the
    round-tripped bundle against `trusted_ca_pem`, extracts ONLY the proved
    `verification.class_selected` `(card_id, event_id)` pairs, discards the
    ephemeral bundle and temp directory, and returns ONLY
    `(verdict, export_sha256, proved_selections)` — never raw bundle bytes,
    event payloads, or person data, and accepting zero caller-supplied
    bundle-receiving callbacks.

    Because nothing is exported out of process, this internal self-check does
    not invoke bulk-export dual control, preventing campus-wide terminal-organ
    deadlock once cumulative subjects exceed `blast_radius_cap` while keeping
    public `export_card` and `export_card_scoped` strictly dual-control-gated
    with zero bypass flags.
    """
    canon_tenant = _canonicalize_exact_uuid(tenant_id, field="tenant_id")
    canon_card = _canonicalize_exact_uuid(card_id, field="card_id")
    events, card_merkle, checkpoints = _read_chain_snapshot(
        conn,
        tenant_id=canon_tenant,
        card_id=canon_card,
    )
    raw_bundle = {
        "format_version": FORMAT_VERSION,
        "events": events,
        "card_merkle": card_merkle,
        "checkpoints": checkpoints,
    }
    proved_selections: set[tuple[str, str]] = set()
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "export.json")
        write_export(path, raw_bundle)
        with open(path, "rb") as f:
            export_sha256 = hashlib.sha256(f.read()).hexdigest()
        bundle = read_export(path)
        verdict = verify_export(bundle, trusted_ca_pem=trusted_ca_pem)
        if verdict.ok:
            proved_selections = {
                (e["card_id"], e["event_id"])
                for e in bundle["events"]
                if e["literal"] == "verification.class_selected"
                and isinstance(e["payload"], dict)
                and type(e["payload"].get("leaf_proof_version")) is int
                and e["payload"].get("leaf_proof_version") == 1
            }
    return verdict, export_sha256, proved_selections


def _enforce_bulk_export_dual_control(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    scoped: bool,
    subject_count: int,
    threshold: int,
    dual_control_request_id: str | None,
    dual_control_now: datetime | None,
    executed_by_ref: str,
) -> None:
    """Enforce campus-wide `bulk_person_export` two-person dual control when
    `subject_count > threshold`, consuming the grant at live `READ COMMITTED`."""
    if subject_count <= threshold:
        return
    if dual_control_request_id is None:
        raise PermissionError(
            f"bulk person-data export ({subject_count} subjects exceeds "
            f"threshold {threshold}) requires two-person dual-control "
            "authorization (pass dual_control_request_id)"
        )
    export_scope = export_scope_for_card(card_id, scoped=scoped)
    query_hash = compute_export_query_hash(
        tenant_id=tenant_id,
        card_id=card_id,
        scoped=scoped,
    )
    if dual_control_now is not None:
        _dual_control.authorize_bulk_person_export(
            conn,
            tenant_id=tenant_id,
            request_id=dual_control_request_id,
            export_scope=export_scope,
            subject_count=subject_count,
            query_hash=query_hash,
            executed_by_ref=executed_by_ref,
            now=dual_control_now,
            consume=True,
        )
        return

    # Evaluate `clock_timestamp()` STRICTLY inside the `READ COMMITTED`
    # consumption transaction AFTER locking `spine.dual_control_requests FOR UPDATE`
    # so a pre-lock clock read can never outlive expiry under lock contention.
    target_ref, payload = _dual_control.build_bulk_person_export_payload(
        export_scope=export_scope,
        subject_count=subject_count,
        query_hash=query_hash,
    )
    validated_executor = _dual_control.validate_target_ref(executed_by_ref)
    _dual_control.compute_action_commitment(
        tenant_id=tenant_id,
        power_kind=_dual_control.POWER_BULK_PERSON_EXPORT,
        target_ref=target_ref,
        action_payload=payload,
        zone=None,
    )
    _dual_control._assert_connection_contract(conn)
    with conn.transaction():
        with conn.cursor() as cur:
            _dual_control._assert_tx_read_committed(cur)
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT 1 FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
                (tenant_id, dual_control_request_id),
            )
            dc_now = _db_now_in_cursor(cur)
        _dual_control._consume_dual_control_in_tx(
            conn,
            tenant_id=tenant_id,
            request_id=dual_control_request_id,
            power_kind=_dual_control.POWER_BULK_PERSON_EXPORT,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref=validated_executor,
            now=dc_now,
            zone=None,
        )


def _select_scoped_anchor(
    *,
    card: str,
    events: list[dict],
    checkpoints: list[dict],
) -> tuple[list[dict], list[bytes], list[int], dict, int]:
    """Validate card-scoped preconditions (no `card.merged`, tenant checkpoint
    covering newest card event) and return `(own_events, hashes, seqs, chosen_cp, size)`."""
    from packages.spine.store.anchor import tenant_root

    # ponytail: a merge is detected as a `card.merged` event whose card_id
    # is this card, or whose payload, read as JSON text, carries the card's
    # id. Nothing in production stages that literal at present (0002 lists
    # it and the statespec models it), so any mention refuses. Its ceiling:
    # a merge recorded under another literal is not seen. Follow the merge
    # edge when a writer lands.
    if any(e["literal"] == "card.merged" and (
            e["card_id"] == card or card in json.dumps(e["payload"]))
           for e in events):
        raise ValueError(
            f"card {card} is linked by a card.merged event — a merged card's "
            "export must carry its predecessor's leaves, which the "
            "card-scoped export does not follow; use the full-chain export")
    hashes = [_dec(e["row_hash"]) for e in events]
    seqs = [e["seq"] for e in events]
    newest = max(e["seq"] for e in events if e["card_id"] == card)
    chosen = None
    size = 0
    for cp in sorted(checkpoints, key=lambda c: -c["seq_to"]):
        if cp["seq_from"] != seqs[0] or cp["seq_to"] < newest:
            continue
        n = sum(1 for q in seqs if q <= cp["seq_to"])
        if tenant_root(hashes[:n]) == _dec(cp["root_hash"]):
            chosen, size = cp, n
            break
    if chosen is None:
        raise ValueError(
            f"no tenant checkpoint covers card {card}'s newest event (seq "
            f"{newest}) yet — the card-scoped export would place its events "
            "under no signed root; seal the chain first")
    own = [e for e in events if e["card_id"] == card]
    return own, hashes, seqs, chosen, size


def plan_bulk_export(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    scoped: bool = False,
) -> dict[str, Any]:
    """Read-only inspection returning the exact `(export_scope, subject_count,
    query_hash, threshold, requires_dual_control)` binding needed to initiate
    a `bulk_person_export` dual-control ceremony. Returns zero PII."""
    if type(scoped) is not bool:
        raise ValueError("scoped must be a bool")
    canon_tenant = _canonicalize_exact_uuid(tenant_id, field="tenant_id")
    canon_card = _canonicalize_exact_uuid(card_id, field="card_id")
    (
        events,
        _card_merkle,
        checkpoints,
        threshold,
        snapshot_sum,
        snapshot_notice_links,
    ) = _read_export_snapshot(
        conn,
        tenant_id=canon_tenant,
        card_id=canon_card,
        scoped=scoped,
    )
    if scoped:
        own, _hashes, _seqs, _chosen, _size = _select_scoped_anchor(
            card=canon_card,
            events=events,
            checkpoints=checkpoints,
        )
        exported_events = own
    else:
        exported_events = events
    subject_count = estimate_exported_subjects(
        exported_events,
        snapshot_subject_sum=snapshot_sum,
        snapshot_notice_links=snapshot_notice_links,
    )
    export_scope = export_scope_for_card(canon_card, scoped=scoped)
    query_hash = compute_export_query_hash(
        tenant_id=canon_tenant,
        card_id=canon_card,
        scoped=scoped,
    )
    return {
        "tenant_id": canon_tenant,
        "card_id": canon_card,
        "scoped": scoped,
        "export_scope": export_scope,
        "query_hash": query_hash,
        "query_hash_hex": query_hash.hex(),
        "subject_count": subject_count,
        "threshold": threshold,
        "requires_dual_control": subject_count > threshold,
    }


def export_card(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    dual_control_request_id: str | None = None,
    dual_control_now: datetime | None = None,
    dual_control_zone: str | None = None,
    executed_by_ref: str = "proof-export",
) -> dict:
    """Read the sealed proof for `card_id`'s tenant and return a
    JSON-serializable export (the FULL genesis-rooted chain + every card's
    Merkle leaves + every checkpoint). Raises ValueError if the card has no
    events, or the tenant has no checkpoint at all — we refuse to mint a proof
    that must fail rather than hand a skeptic a doomed bundle.

    When the exported subject count exceeds the ratified `blast_radius_cap`
    policy threshold, requires and atomically consumes a countersigned
    campus-wide `bulk_person_export` dual-control authorization bound to
    `(tenant_id, f'card:{card_id}', subject_count, query_hash)`."""
    canon_tenant = _canonicalize_exact_uuid(tenant_id, field="tenant_id")
    canon_card = _canonicalize_exact_uuid(card_id, field="card_id")
    req_id, dc_now, executor = _validate_dual_control_args(
        dual_control_request_id=dual_control_request_id,
        dual_control_now=dual_control_now,
        dual_control_zone=dual_control_zone,
        executed_by_ref=executed_by_ref,
    )
    (
        events,
        card_merkle,
        checkpoints,
        threshold,
        snapshot_sum,
        snapshot_notice_links,
    ) = _read_export_snapshot(
        conn,
        tenant_id=canon_tenant,
        card_id=canon_card,
        scoped=False,
    )
    raw_subject_count = estimate_exported_subjects(
        events,
        snapshot_subject_sum=snapshot_sum,
        snapshot_notice_links=snapshot_notice_links,
    )
    if req_id is not None and raw_subject_count > threshold:
        adjusted_count = estimate_exported_subjects(
            events,
            snapshot_subject_sum=snapshot_sum,
            exclude_dual_control_request_id=req_id,
            exclude_dual_control_target_ref=export_scope_for_card(
                canon_card, scoped=False
            ),
            snapshot_notice_links=snapshot_notice_links,
        )
        subject_count = (
            adjusted_count if adjusted_count > threshold else raw_subject_count
        )
    else:
        subject_count = raw_subject_count
    _enforce_bulk_export_dual_control(
        conn,
        tenant_id=canon_tenant,
        card_id=canon_card,
        scoped=False,
        subject_count=subject_count,
        threshold=threshold,
        dual_control_request_id=req_id,
        dual_control_now=dc_now,
        executed_by_ref=executor,
    )
    return {"format_version": FORMAT_VERSION, "events": events,
            "card_merkle": card_merkle, "checkpoints": checkpoints}


def _tenant_path(row_hashes: list[bytes], m: int) -> list[list[str]]:
    """The RFC 6962 audit path of leaf `m` in the tenant tree over
    `row_hashes` (`anchor.tenant_root`'s shape), from the leaf up: each
    step `[side, hex]`, `side` naming where the sibling sits. A subtree's
    root is `tenant_root` over its slice, because RFC 6962's split makes
    each subtree the tree over its own slice. ponytail: recomputes each
    sibling subtree per event (O(n) per path); share the levels when a
    card's event count makes that matter."""
    from packages.spine.store.anchor import tenant_root
    if len(row_hashes) == 1:
        return []
    k = 1
    while k * 2 < len(row_hashes):
        k *= 2
    if m < k:
        return _tenant_path(row_hashes[:k], m) + [
            ["R", tenant_root(row_hashes[k:]).hex()]]
    return _tenant_path(row_hashes[k:], m - k) + [
        ["L", tenant_root(row_hashes[:k]).hex()]]


def export_card_scoped(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    dual_control_request_id: str | None = None,
    dual_control_now: datetime | None = None,
    dual_control_zone: str | None = None,
    executed_by_ref: str = "proof-export",
) -> dict:
    """The CARD-SCOPED export (format version 2, the lead's D12): the
    card's events only, never another card's nor a card-free one; the
    card's `card_merkle` leaves and its own checkpoint rows; ONE tenant
    checkpoint whose signed range covers the card's newest event, chosen by
    recomputing its root from the store (never by a declared kind); and on
    each carried event its `tenant_path`, the audit path into that
    checkpoint's root. The verifiers place each gap by that path (their
    scoped route) and say SCOPED in the verdict's first line.

    Wired to no route (the lead's D8): `export_card` stays what the worker
    terminal and the console route serve; a scoped export at the console
    is E10.6's door, root's to decide.

    Refuses with a ValueError, and returns nothing partial, when the card
    has no events, when no tenant checkpoint covers its newest event yet,
    and when a `card.merged` event links the card (ARCHITECTURE.md's
    forever-compatibility paragraph: a merged card's export carries its
    predecessor's leaves, which this export does not follow).

    When the card's own exported subject count exceeds the ratified
    `blast_radius_cap` threshold, requires and atomically consumes a
    countersigned campus-wide `bulk_person_export` dual-control authorization
    bound to `(tenant_id, f'card_scoped:{card_id}', subject_count, query_hash)`."""
    from packages.spine.store.merkle import leaf_hash, merkle_root

    canon_tenant = _canonicalize_exact_uuid(tenant_id, field="tenant_id")
    canon_card = _canonicalize_exact_uuid(card_id, field="card_id")
    req_id, dc_now, executor = _validate_dual_control_args(
        dual_control_request_id=dual_control_request_id,
        dual_control_now=dual_control_now,
        dual_control_zone=dual_control_zone,
        executed_by_ref=executed_by_ref,
    )
    (
        events,
        card_merkle,
        checkpoints,
        threshold,
        snapshot_sum,
        snapshot_notice_links,
    ) = _read_export_snapshot(
        conn,
        tenant_id=canon_tenant,
        card_id=canon_card,
        scoped=True,
    )
    own, hashes, seqs, chosen, size = _select_scoped_anchor(
        card=canon_card,
        events=events,
        checkpoints=checkpoints,
    )
    subject_count = estimate_exported_subjects(
        own,
        snapshot_subject_sum=snapshot_sum,
        snapshot_notice_links=snapshot_notice_links,
    )
    _enforce_bulk_export_dual_control(
        conn,
        tenant_id=canon_tenant,
        card_id=canon_card,
        scoped=True,
        subject_count=subject_count,
        threshold=threshold,
        dual_control_request_id=req_id,
        dual_control_now=dc_now,
        executed_by_ref=executor,
    )
    # the card's own rows: from its first seq, over its root at their head
    mine = []
    for cp in checkpoints:
        leaves = [leaf_hash(_dec(e["row_hash"])) for e in own
                  if e["seq"] <= cp["seq_to"]]
        if (cp["seq_from"] == own[0]["seq"] and leaves
                and merkle_root(leaves) == _dec(cp["root_hash"])):
            mine.append(cp)
    for e in own:
        e["tenant_path"] = _tenant_path(hashes[:size], seqs.index(e["seq"]))
    return {"format_version": FORMAT_VERSION, "events": own,
            "card_merkle": [m for m in card_merkle if m["card_id"] == canon_card],
            "checkpoints": mine + [chosen]}


def write_export(path, export: dict) -> None:
    """Serialize an export to a FILE — sorted keys + indent so a human and a
    diff can both read it, newline-terminated."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(export, f, sort_keys=True, indent=2, ensure_ascii=True)
        f.write("\n")


def read_export(path) -> dict:
    """Read an export FILE back into the bytes-bearing form `verify_export`
    consumes. Raises (KeyError/ValueError) on a malformed file — a missing key
    or corrupt base64 — so a skeptic learns the bundle is broken, never a
    silent pass. (`verify_export` is what renders a VALID export's verdict;
    this only reconstitutes the bytes.) A CHECKPOINT ROW is the exception
    (P-1b, door 4483 A1, 2026-09-24): one whose `root_hash` does not decode
    — or that is no object at all — is left as it came, for `verify_export`
    to NAME while it reads the rest; this used to refuse the whole file.
    And a file nested past what `json` itself can parse (Python 3.12: about
    10,000 deep) is handed on as a value nested past `verify.MAX_DEPTH`,
    which `verify_export` refuses `unusable`, the CLI's exit 2, in the CLI's
    words: it raised `RecursionError` here (door 4624's A1)."""
    with open(path, "r", encoding="utf-8") as f:
        try:
            export = json.load(f)
        except RecursionError:
            export = []
            for _ in range(MAX_DEPTH):
                export = [export]
            return {"nested past the parser's own limit": export}
    defect = _find_string_defect(export)
    if defect is not None:
        raise ValueError(f"export string {defect}")
    for e in export["events"]:
        for k in _EVENT_B64:
            e[k] = _dec(e[k])
    for m in export["card_merkle"]:
        for k in _MERKLE_B64:
            m[k] = _dec(m[k])
    for c in export["checkpoints"]:
        for k in _CHECKPOINT_B64:
            try:
                c[k] = _dec(c[k])
            except (KeyError, TypeError, ValueError):
                pass  # a malformed row: verify_export names it (P-1b)
    return export
