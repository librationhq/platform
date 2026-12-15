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
from datetime import datetime
import json

from packages.spine import dual_control as _dual_control
from packages.spine.proof.verify import FORMAT_VERSION, MAX_DEPTH
from packages.spine.tenancy import assert_session_tenant

# The bytea columns per row-kind — the ONLY fields that need base64 transit.
_EVENT_B64 = ("canonical_bytes", "prev_hash", "row_hash")
_MERKLE_B64 = ("leaf_hash",)
_CHECKPOINT_B64 = ("root_hash",)

# Fail-closed denylist of pure infrastructure/audit/facility namespaces that do
# not directly carry person-data subjects (an unrecognized/new namespace is
# treated as person-bearing by default).
_NON_PERSON_INFRA_NAMESPACES = frozenset({
    "access",
    "anchor",
    "degrade",
    "restore",
    "dual_control",
    "understand",
    "route",
    "workorder",
    "assign",
})

# Person-bearing roster list keys counted across non-infrastructure event
# payloads (e.g. `correction.issued` carrying `harmed_recipients`).
_PERSON_ROSTER_KEYS = frozenset({
    "harmed_recipients",
    "recipients",
    "members",
    "people",
    "affected",
    "person_refs",
    "member_refs",
    "added_recipients",
    "removed_recipients",
})


def _count_payload_roster_subjects(payload: object) -> int:
    """Iteratively walk JSON-like payloads and sum `len(v)` across
    person-bearing roster list keys."""
    if not isinstance(payload, (dict, list, tuple)):
        return 0
    total = 0
    stack: list[object] = [payload]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            for key, val in node.items():
                if key in _PERSON_ROSTER_KEYS and isinstance(val, (list, tuple)):
                    total += len(val)
                    stack.append(val)
                elif isinstance(val, (dict, list, tuple)):
                    stack.append(val)
        elif isinstance(node, (list, tuple)):
            for item in node:
                if isinstance(item, (dict, list, tuple)):
                    stack.append(item)
    return total


def _collect_access_subjects(payload: object, out: set[str]) -> None:
    """Collect distinct non-empty subject IDs from `access.*` `payload['subjects']`."""
    if not isinstance(payload, dict):
        return
    subjects = payload.get("subjects")
    if subjects is None:
        return
    stack: list[object] = [subjects]
    while stack:
        node = stack.pop()
        if isinstance(node, str):
            if node != "":
                out.add(node)
        elif isinstance(node, int) and not isinstance(node, bool):
            out.add(str(node))
        elif isinstance(node, dict):
            for val in node.values():
                stack.append(val)
        elif isinstance(node, (list, tuple, set)):
            for item in node:
                stack.append(item)


def _export_subject_bound_breakdown(
    events: list[dict],
    snapshot_subject_sum: int,
) -> dict[str, int]:
    """Compute all six components of the tenant proof-bundle subject bound."""
    person_bearing_events = 0
    payload_roster_subjects = 0
    access_subjects: set[str] = set()
    for e in events:
        ns = str(e.get("literal") or "").split(".", 1)[0]
        payload = e.get("payload")
        if ns == "access":
            _collect_access_subjects(payload, access_subjects)
        elif ns not in _NON_PERSON_INFRA_NAMESPACES:
            person_bearing_events += 1
            payload_roster_subjects += _count_payload_roster_subjects(payload)
    distinct_cards = len(
        {e["card_id"] for e in events if e.get("card_id") is not None}
    )
    distinct_human_actors = len(
        {
            e["actor_ref"]
            for e in events
            if e.get("actor_type") == "human" and e.get("actor_ref")
        }
    )
    return {
        "snapshot_subject_sum": int(snapshot_subject_sum),
        "person_bearing_events": person_bearing_events,
        "payload_roster_subjects": payload_roster_subjects,
        "distinct_access_subjects": len(access_subjects),
        "distinct_cards": distinct_cards,
        "distinct_human_actors": distinct_human_actors,
    }


def _export_subject_bound(
    events: list[dict],
    snapshot_subject_sum: int,
) -> int:
    """Unified person-data subject bound used by BOTH `export_card()` and
    `export_bulk_with_dual_control()`."""
    parts = _export_subject_bound_breakdown(events, snapshot_subject_sum)
    return max(
        parts["snapshot_subject_sum"],
        parts["person_bearing_events"],
        parts["payload_roster_subjects"],
        parts["distinct_access_subjects"],
        parts["distinct_cards"],
        parts["distinct_human_actors"],
    )


def _enc(b: bytes | None) -> str | None:
    return None if b is None else base64.b64encode(b).decode("ascii")


def _dec(s: str | None) -> bytes | None:
    return None if s is None else base64.b64decode(s, validate=True)


def _export_card_inner(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    enforce_bulk_gate: bool,
    read_max_recipients: bool = True,
) -> tuple[dict, int]:
    with conn.cursor() as cur:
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
        # Check card existence and tenant checkpoints FIRST so nonexistent cards
        # or unanchored tenants ALWAYS raise ValueError (flat HTTP 404 on
        # console_api, preserving zero enumeration oracle even in bulk tenants).
        cur.execute(
            "SELECT event_id, tenant_id, seq, card_id, literal, actor_type, "
            "actor_ref, payload, canonical_bytes, prev_hash, row_hash "
            "FROM spine.events WHERE tenant_id = %s ORDER BY seq",
            (tenant_id,))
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
        if not any(e["card_id"] == str(card_id) for e in events):
            raise ValueError(
                f"card {card_id} has no events in tenant {tenant_id} — "
                "there is nothing to export")
        cur.execute("SELECT card_id, event_id, leaf_hash FROM "
                    "spine.card_merkle WHERE tenant_id = %s "
                    "ORDER BY card_id, event_id", (tenant_id,))
        card_merkle = [{"card_id": str(c), "event_id": str(e),
                        "leaf_hash": _enc(bytes(le))}
                       for c, e, le in cur.fetchall()]
        cur.execute("SELECT checkpoint_id, root_hash, tsa1_ref, seq_from, "
                    "seq_to FROM spine.checkpoints WHERE tenant_id = %s "
                    "ORDER BY issued_at, checkpoint_id", (tenant_id,))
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
        snapshot_subject_sum = 0
        if read_max_recipients or enforce_bulk_gate:
            # Because `export_card` exports the ENTIRE tenant's genesis-rooted
            # chain, `card_merkle`, and `checkpoints`, the bulk-audience check
            # MUST be tenant-wide: sum per-card MAX(recipient_count) across
            # ordinary snapshots (avoiding double-counting reassessments on one
            # card) PLUS SUM(recipient_count) across independent harm-correction
            # snapshots (each confession names a distinct harmed audience).
            cur.execute(
                "SELECT "
                "  COALESCE(("
                "    SELECT SUM(card_max) FROM ("
                "      SELECT MAX(recipient_count) AS card_max "
                "      FROM spine.impact_snapshots "
                "      WHERE tenant_id = %s AND NOT harm_correction "
                "      GROUP BY card_id"
                "    ) ordinary"
                "  ), 0) "
                "  + COALESCE(("
                "    SELECT SUM(recipient_count) "
                "    FROM spine.impact_snapshots "
                "    WHERE tenant_id = %s AND harm_correction"
                "  ), 0)",
                (tenant_id, tenant_id),
            )
            sum_row = cur.fetchone()
            snapshot_subject_sum = (
                int(sum_row[0]) if sum_row and sum_row[0] is not None else 0
            )
        if enforce_bulk_gate:
            # Always read blast_radius_cap (fail closed even when snapshot_subject_sum == 0)
            # and enforce the unified `_export_subject_bound`.
            cur.execute(
                "SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"
            )
            prow = cur.fetchone()
            if (
                prow is None
                or not isinstance(prow[0], dict)
                or not isinstance(prow[0].get("cap"), int)
                or isinstance(prow[0].get("cap"), bool)
                or int(prow[0]["cap"]) <= 0
            ):
                raise PermissionError(
                    "blast_radius_cap is missing or malformed — refusing unguarded bulk export"
                )
            cap = int(prow[0]["cap"])
            actual_bound = _export_subject_bound(events, snapshot_subject_sum)
            if actual_bound > cap:
                parts = _export_subject_bound_breakdown(events, snapshot_subject_sum)
                raise PermissionError(
                    f"tenant {tenant_id} export bound ({actual_bound} > cap {cap}; "
                    f"snapshot_subject_sum={parts['snapshot_subject_sum']}, "
                    f"person_bearing_events={parts['person_bearing_events']}, "
                    f"payload_roster_subjects={parts['payload_roster_subjects']}, "
                    f"distinct_access_subjects={parts['distinct_access_subjects']}, "
                    f"distinct_cards={parts['distinct_cards']}, "
                    f"distinct_human_actors={parts['distinct_human_actors']}) "
                    "requires two-human dual control via export_bulk_with_dual_control"
                )
    return (
        {"format_version": FORMAT_VERSION, "events": events,
         "card_merkle": card_merkle, "checkpoints": checkpoints},
        snapshot_subject_sum,
    )


def export_card_for_verification(conn, *, tenant_id: str, card_id: str) -> dict:
    """Internal proof-verification helper ONLY (never releases bytes externally).

    Used by `worker._terminal()` to verify the tenant's sealed chain before
    sealing terminal proof (`resolved_pending_proof -> resolved`). Skips the
    external bulk-export dual-control gate and `impact_snapshots`/`send_policy`
    queries so a campus that has lawfully executed a >cap notice is never
    deadlocked in `resolved_pending_proof`.
    """
    bundle, _snapshot_subject_sum = _export_card_inner(
        conn,
        tenant_id=tenant_id,
        card_id=card_id,
        enforce_bulk_gate=False,
        read_max_recipients=False,
    )
    return bundle


def export_card(conn, *, tenant_id: str, card_id: str) -> dict:
    """Read the sealed proof for `card_id`'s tenant and return a
    JSON-serializable export (the FULL genesis-rooted chain + every card's
    Merkle leaves + every checkpoint). Raises ValueError if the card has no
    events, or the tenant has no checkpoint at all — we refuse to mint a proof
    that must fail rather than hand a skeptic a doomed bundle.

    Refuses with PermissionError when `_export_subject_bound(events,
    snapshot_subject_sum)` exceeds `blast_radius_cap` (or if `blast_radius_cap`
    is missing/malformed/non-positive): bulk exports must go through
    `export_bulk_with_dual_control`. Internal proof verification (which never
    releases bytes externally) uses `export_card_for_verification`."""
    bundle, _snapshot_subject_sum = _export_card_inner(
        conn,
        tenant_id=tenant_id,
        card_id=card_id,
        enforce_bulk_gate=True,
        read_max_recipients=True,
    )
    return bundle


def export_bulk_with_dual_control(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    request_id: str,
    export_scope: str,
    subject_count: int,
    query_hash: bytes | bytearray | memoryview | str,
    executed_by_ref: str,
    now: datetime,
) -> dict:
    """Export a tenant's sealed proof bundle only after verifying and atomically
    consuming a countersigned `bulk_person_export` two-human dual-control grant.

    Enforces:
      - `export_scope == f"card:{canonical_card_id}"` so a grant signed for
        card A can never export card B;
      - `subject_count >= _export_subject_bound(bundle["events"], snapshot_subject_sum)`
        inside the same PostgreSQL transaction so an under-declared
        `subject_count` fails closed and rolls back BOTH `state='consumed'`
        and `spine.event_staging`;
      - `_dual_control._assert_connection_contract(conn)` before any SQL, with
        consumption + export in ONE atomic transaction.
    """
    canonical_card_id = _dual_control.validate_request_id(card_id)
    target_ref, payload = _dual_control.build_bulk_person_export_payload(
        export_scope=export_scope,
        subject_count=subject_count,
        query_hash=query_hash,
    )
    expected_scope = f"card:{canonical_card_id}"
    if target_ref != expected_scope:
        raise ValueError(
            f"bulk_person_export export_scope must bind this exact card_id as {expected_scope!r}"
        )
    validated_executor = _dual_control.validate_target_ref(executed_by_ref)
    _dual_control._assert_connection_contract(conn)

    with conn.transaction():
        _dual_control._consume_dual_control_in_tx(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            power_kind=_dual_control.POWER_BULK_PERSON_EXPORT,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref=validated_executor,
            now=now,
            zone=None,
        )
        bundle, snapshot_subject_sum = _export_card_inner(
            conn,
            tenant_id=tenant_id,
            card_id=canonical_card_id,
            enforce_bulk_gate=False,
            read_max_recipients=True,
        )
        actual_bound = _export_subject_bound(bundle["events"], snapshot_subject_sum)
        if subject_count < actual_bound:
            parts = _export_subject_bound_breakdown(
                bundle["events"], snapshot_subject_sum
            )
            raise ValueError(
                f"authorized subject_count ({subject_count}) is less than "
                f"actual export bound ({actual_bound}; "
                f"snapshot_subject_sum={parts['snapshot_subject_sum']}, "
                f"person_bearing_events={parts['person_bearing_events']}, "
                f"payload_roster_subjects={parts['payload_roster_subjects']}, "
                f"distinct_access_subjects={parts['distinct_access_subjects']}, "
                f"distinct_cards={parts['distinct_cards']}, "
                f"distinct_human_actors={parts['distinct_human_actors']})"
            )
        return bundle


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


def export_card_scoped(conn, *, tenant_id: str, card_id: str) -> dict:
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
    predecessor's leaves, which this export does not follow)."""
    from packages.spine.store.anchor import tenant_root
    from packages.spine.store.merkle import leaf_hash, merkle_root
    full = export_card(conn, tenant_id=tenant_id, card_id=card_id)
    events = full["events"]
    card = str(card_id)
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
    for cp in sorted(full["checkpoints"], key=lambda c: -c["seq_to"]):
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
    # the card's own rows: from its first seq, over its root at their head
    mine = []
    for cp in full["checkpoints"]:
        leaves = [leaf_hash(_dec(e["row_hash"])) for e in own
                  if e["seq"] <= cp["seq_to"]]
        if (cp["seq_from"] == own[0]["seq"] and leaves
                and merkle_root(leaves) == _dec(cp["root_hash"])):
            mine.append(cp)
    for e in own:
        e["tenant_path"] = _tenant_path(hashes[:size], seqs.index(e["seq"]))
    return {"format_version": full["format_version"], "events": own,
            "card_merkle": [m for m in full["card_merkle"]
                            if m["card_id"] == card],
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
