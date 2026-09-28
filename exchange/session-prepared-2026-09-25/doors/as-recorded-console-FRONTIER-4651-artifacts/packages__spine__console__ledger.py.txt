"""The card's SEALED LEDGER — the record read, and its chain's condition.

PILOT ARC A · phase 2 (DESIGN.md §5.7, "the sealed-record read surface").
The candidate's ledger header states `chain verified 19:42 · 41 entries ·
0 breaks` (L424) and §5.7 makes it law: **entry count and break count are
BOTH shown — "verified" without "0 breaks" is a soft claim.** This is the
read behind that header and behind the entries under it.

**THE CONSOLE READER ROLE CANNOT SEE THIS DATA, AND THAT IS A MEASUREMENT,
NOT A SHORTCUT.** `console/queue.py` reads under `SET LOCAL ROLE
spine_console_reader` because migration 0015 built that role as the shield.
Every `GRANT` to it in the whole migration tree, read at this tip:

    0015:86   USAGE ON SCHEMA spine, console
    0015:139  SELECT ON console.queue        (re-granted 0017:128)
    0020:50   SELECT ON console.intake_backlog
    0028:151  SELECT ON console.card_evidence
    0048:164  SELECT ON console.card_assignment  — DROPPED at 0049:78
    0017:70   REVOKE ALL ON spine.reports   FROM spine_console_reader
    0017:71   REVOKE ALL ON spine.cards     FROM spine_console_reader

Three live `console.` views today — card_assignment (0048:164 above) was
DROPPED at 0049:78, so it is three, not four — and **no base table at all**;
0017's own comment says
the reader "holds SELECT on this view and on NOTHING else". `spine.events`,
`spine.chain_state`, `spine.checkpoints` and `spine.card_merkle` are outside
its grants entirely, and minting a `console.ledger` DEFINER view is a
migration — `db/migrations` belongs to arc B and this arc may not touch it.

So this read does what `console/posture.py` did when it met the same wall,
for the same stated reason ("`spine_console_reader` … predates these switch
tables entirely, so it cannot read them at all"): **it runs as the connected
role with the tenant predicate written explicitly into every statement.**
The application connects as `postgres` — `rolsuper`/`rolbypassrls` — so RLS
does not bind on this path and the `WHERE tenant_id = %s` is the whole belt.
`test_console_ledger.py` holds the refusal as a live witness rather than as
this paragraph: it asserts the role is actually denied on `spine.events`, so
the day a migration grants it, that test goes RED and points here.

**THE WALK IS TENANT-WIDE AND THE LIST IS CARD-SCOPED, deliberately.** A
chain cannot prove a window of itself — `proof/verify.py`'s layer (b) refuses
an export that is not genesis-rooted, "a window that starts mid-chain cannot
prove its own prefix". So the condition in the header is computed over the
tenant's whole chain from seq 1, while the entries listed are the card's.
Two numbers with two scopes, each said in its own words rather than collapsed
into one that would be true of neither.

**WHAT `verified` MEANS HERE, EXACTLY** (DON'T 4 — no soft claims): the two
layers a database read can prove on its own, CANONICAL and CHAIN, and the
verifier's own code computes the first of them (`_canonical` is imported, not
re-typed — a third copy of a byte-exact hashing rule is how a console comes
to report `0 breaks` about a chain a skeptic's verifier rejects). The MERKLE
root and the RFC-3161 anchor are **not** checked here and this read says so
in `checked`: they need the export and a CA the reader pins out of band,
which is the export button sitting beside this header (§5.7).

**THE PAYLOAD'S KEYS TRAVEL; ITS VALUES DO NOT.** `spine.events.payload` is
`jsonb NOT NULL` with no shape constraint and no shield view over it, and
this surface is the operator console — the one place 0015 exists to keep
person-data out of. Keys are schema; values are whatever a literal's author
put there. Rendering the values is a person-data ruling and it is **flagged,
not taken**: see the report's law-ambiguity list.
"""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict

# THE VERIFIER'S OWN CANONICALIZER, IMPORTED RATHER THAN RE-TYPED. It is
# private by name and that is the point of naming it here: `store/fold.py`
# writes these bytes and `proof/verify.py` re-derives them, and if this file
# grew a third opinion the console could say "0 breaks" about a chain the
# skeptic's verifier fails. The import direction is safe for the verifier's
# doctrine — it still imports nothing from a producer; a reader imports IT.
from packages.spine.proof.verify import _canonical
from packages.spine.tenancy import assert_session_tenant

#: The layers a DB-side walk can prove without a CA. Named in the payload so
#: the surface can state what "verified" covered instead of implying all of
#: it — `proof/verify.py` has five layers and this read reaches two.
CHECKED_LAYERS = ("canonical", "chain")

#: The two it does NOT reach, said out loud for the same reason.
UNCHECKED_LAYERS = ("merkle", "timestamp", "coverage")

_EVENTS = """
SELECT event_id, tenant_id, seq, card_id, literal, actor_type, actor_ref,
       payload, canonical_bytes, prev_hash, row_hash, recorded_at
FROM spine.events
WHERE tenant_id = %(t)s
ORDER BY seq
"""
# ponytail: the whole tenant chain, in memory, per ledger read. That is the
# genesis-rooting law's price and it is the honest one at T0 (a campus has
# hundreds of events, not millions). The upgrade path is the one
# `proof/export.py` already names as its own residual — a Merkle consistency
# proof that lets a window prove its prefix — and the day that exists, this
# walk starts at the last verified checkpoint instead of at seq 1.


class LedgerEntry(BaseModel):
    """One sealed event, as the ledger renders it (§5.7).

    `extra="forbid"` — this crosses the API boundary, and a field that
    arrives without passing through this docstring is a claim nobody read.
    """

    model_config = ConfigDict(extra="forbid")

    event_id: str
    seq: int
    #: The machine-minted literal (`notice.approved`). MONO on the surface —
    #: §3.1's rule is "ask who authored this string", and the machine did.
    literal: str
    #: `human` · `ai_run` · `system_job` (0002's CHECK). The surface needs
    #: this to pick a VOICE: §5.7 renders every entry's `who` as "act of
    #: *name*", and a human's name is Switzer while a machine's ref is mono.
    #: Collapsing the two into one string here would make that undecidable
    #: one layer up.
    actor_type: str
    actor_ref: str
    #: THE SHAPE OF THE PAYLOAD, NEVER ITS CONTENTS — see the module
    #: docstring. Sorted so two reads of one event render identically.
    payload_keys: list[str]
    recorded_at: datetime


class ChainCondition(BaseModel):
    """§5.7's header, and every number in it carries its basis (DON'T 5)."""

    model_config = ConfigDict(extra="forbid")

    #: Events walked — THE TENANT'S WHOLE CHAIN from seq 1, not this card's
    #: rows. The candidate's "41 entries" is the chain's length.
    entries: int
    #: Failures found by the walk. **`breaks > 0` is the one place on this
    #: console licensed to render alarm-red** (§2.3: "truth-of-breakage
    #: ONLY"; §7.3: a refusal is not breakage and never takes alarm).
    breaks: int
    #: The FIRST failure, in words, so the surface never shows a bare count
    #: (DON'T 5). `None` when the walk is clean.
    first_break: str | None
    #: When the walk ran. The header's time is the time the claim was MADE —
    #: a "verified" with no clock on it is a claim about an unnamed moment.
    at: datetime
    #: What `verified` covered, and what it did not. Both, always.
    checked: list[str]
    unchecked: list[str]


class CardLedger(BaseModel):
    model_config = ConfigDict(extra="forbid")

    card_id: str
    entries: list[LedgerEntry]
    chain: ChainCondition


def _walk(rows) -> tuple[int, list[str]]:
    """Re-derive CANONICAL and CHAIN over the tenant's events in seq order.

    Returns `(walked, breaks)` — every break in words, never a bare count.
    This is `proof/verify.py` layers (a) and (b) with one difference that
    matters: the verifier STOPS at the first failure (a skeptic needs the
    name of the first broken guarantee), and this KEEPS WALKING. A ledger
    that reported "1 break" on a chain with nine would be a smaller truth
    told confidently on the one surface whose whole job is that the record
    can be doubted.
    """
    breaks: list[str] = []
    prev = b""
    for i, r in enumerate(rows):
        envelope = {
            "tenant_id": str(r["tenant_id"]), "seq": r["seq"],
            "card_id": str(r["card_id"]) if r["card_id"] is not None else None,
            "literal": r["literal"],
            "actor": {"type": r["actor_type"], "ref": r["actor_ref"]},
            "payload": r["payload"],
        }
        canonical = bytes(r["canonical_bytes"])
        if _canonical(envelope) != canonical:
            breaks.append(f"seq {r['seq']}: the sealed bytes do not reflect "
                          f"the event's own columns (canonical)")
        got_prev = bytes(r["prev_hash"]) if r["prev_hash"] is not None else b""
        if got_prev != prev:
            breaks.append(
                f"seq {r['seq']}: prev_hash is not the prior row's row_hash"
                + (" — the chain does not start at genesis" if i == 0 else ""))
        if hashlib.sha256(prev + canonical).digest() != bytes(r["row_hash"]):
            breaks.append(f"seq {r['seq']}: row_hash is not "
                          f"sha256(prev ‖ canonical)")
        # WALK ON THE STORED HASH, NOT THE RECOMPUTED ONE. A tampered row
        # would otherwise be reported once and then re-root the walk, so
        # every honest row after it reads as broken too — a break count that
        # inflates with distance from the tamper is a number an operator
        # cannot act on.
        prev = bytes(r["row_hash"])
    return len(rows), breaks


def read_ledger(conn, *, tenant_id: str, card_id: str) -> CardLedger:
    """One card's sealed entries, and the condition of the chain under them.

    Raises `LookupError` when this card has no events in this tenant. The
    caller turns that into ONE flat refusal (`console_api.py`): a card that
    does not exist, a card in another campus, and a card nothing has sealed
    yet must be indistinguishable from outside, or the route is an
    enumeration oracle for an unauthenticated caller.
    """
    # AS A UUID, NOT AS A STRING THE CALLER HAPPENED TO TYPE. `tenancy.py`
    # carries the same normalisation for the same measured reason — "a door
    # passed an upper-case UUID and got a SPURIOUS refusal while PostgreSQL
    # matched the row fine". Here that refusal would be the flat 404, i.e. an
    # operator told their card does not exist because of its capitalisation.
    # A malformed id lands in the same refusal rather than a 500.
    try:
        wanted = uuid.UUID(str(card_id))
    except (ValueError, AttributeError, TypeError):
        raise LookupError(card_id) from None
    with conn.cursor() as cur:
        # A SET from spine.events, a FORCE-RLS table. ~~"with the GUC unset
        # RLS returns EMPTY"~~ — RETIRED 2026-08-21 (the re-door's quarantine
        # F-2, whose class this is): the app connects as `postgres`
        # (rolsuper/rolbypassrls) and RLS does not bind on this path, which
        # this module's own header states twenty lines up. What can happen:
        # nothing below refuses a tenant this SESSION may not see, so a card's
        # whole sealed chain reported as "nothing sealed yet" about the wrong
        # campus is the zero-rows-as-good-news this guard really stops. The
        # explicit tenant_id predicate scopes the query; this guard proves the
        # SESSION may see that tenant at all, and refuses loudly (naming
        # app.tenant_id) rather than reading empty.
        assert_session_tenant(cur, tenant_id)
        cur.execute(_EVENTS, {"t": tenant_id})
        cols = [d.name for d in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    mine = [r for r in rows if r["card_id"] == wanted]
    if not mine:
        raise LookupError(card_id)
    walked, breaks = _walk(rows)
    return CardLedger(
        # THE CANONICAL FORM, not the caller's spelling — the surface builds
        # the export link from this, and echoing back what was typed would
        # carry a caller's capitalisation into the proof's filename.
        card_id=str(wanted),
        entries=[LedgerEntry(
            event_id=str(r["event_id"]), seq=r["seq"], literal=r["literal"],
            actor_type=r["actor_type"], actor_ref=r["actor_ref"],
            payload_keys=sorted(r["payload"]), recorded_at=r["recorded_at"])
            for r in mine],
        chain=ChainCondition(
            entries=walked, breaks=len(breaks),
            first_break=breaks[0] if breaks else None,
            at=datetime.now(timezone.utc),
            checked=list(CHECKED_LAYERS), unchecked=list(UNCHECKED_LAYERS)))


class AsRecordedLedger(BaseModel):
    """Stored timestamp selection, never a reconstruction of knowledge at T.

    recorded_at is the fold transaction's timestamp, not its commit time;
    the event's canonical bytes and public export do not bind that field.
    The current tenant chain is checked independently of the selection.
    """
    model_config = ConfigDict(extra="forbid")

    card_id: str
    recorded_before: datetime
    observed_at: datetime
    basis: str
    selection: str
    entries: list[LedgerEntry]
    chain_at_read: ChainCondition
    chain_scope: str
    not_established: list[str]


_AS_RECORDED_EVENTS = """
SELECT statement_timestamp() AS observed_at,
       event_id, tenant_id, seq, card_id, literal, actor_type, actor_ref,
       payload, canonical_bytes, prev_hash, row_hash, recorded_at
FROM spine.events
WHERE tenant_id = %(t)s
ORDER BY seq
"""


def read_ledger_as_recorded(conn, *, tenant_id: str, card_id: str,
                            recorded_before: datetime) -> AsRecordedLedger:
    """Read one SQL snapshot; inclusive stored time, presentation by sequence.

    A card with sealed events but none in the selection is readable and empty.
    Missing/foreign/unsealed cards share LookupError. No current card, graph,
    membership or pending-staging read supplies an invented historical answer.
    Like the incumbent, this walks the whole tenant chain in memory; no
    bounded-prefix or performance claim follows from the timestamp filter.
    """
    if (not isinstance(recorded_before, datetime)
            or recorded_before.tzinfo is None
            or recorded_before.utcoffset() is None):
        raise ValueError("recorded_before requires a timezone-aware timestamp")
    cutoff = recorded_before.astimezone(timezone.utc)
    try:
        wanted = uuid.UUID(str(card_id))
    except (ValueError, AttributeError, TypeError):
        raise LookupError(card_id) from None
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # One SELECT supplies presence, selection, chain and observation clock.
        # No second read can mix a newer committed tail into the same answer.
        cur.execute(_AS_RECORDED_EVENTS, {"t": tenant_id})
        cols = [d.name for d in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    mine = [r for r in rows if r["card_id"] == wanted]
    if not mine:
        raise LookupError(card_id)
    observed = rows[0]["observed_at"].astimezone(timezone.utc)
    selected = [r for r in mine if r["recorded_at"] <= cutoff]
    walked, breaks = _walk(rows)
    return AsRecordedLedger(
        card_id=str(wanted), recorded_before=cutoff, observed_at=observed,
        basis="stored sealed-event recorded_at",
        selection="matching sealed entries" if selected else "no matching sealed entries",
        entries=[LedgerEntry(
            event_id=str(r["event_id"]), seq=r["seq"], literal=r["literal"],
            actor_type=r["actor_type"], actor_ref=r["actor_ref"],
            payload_keys=sorted(r["payload"]), recorded_at=r["recorded_at"])
            for r in selected],
        chain_at_read=ChainCondition(
            entries=walked, breaks=len(breaks),
            first_break=breaks[0] if breaks else None, at=observed,
            checked=list(CHECKED_LAYERS), unchecked=list(UNCHECKED_LAYERS)),
        chain_scope="tenant chain at read time; not a historical prefix proof",
        not_established=[
            "commit-time visibility", "pending or unsealed facts",
            "graph or membership history", "past or current card state",
            "externally authenticated event time"])
