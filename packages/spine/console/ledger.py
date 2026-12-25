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
to report `0 breaks` about a chain a skeptic's verifier rejects; the one
shortcut, `_sealed_as_verifier`, answers only where the verifier must agree
and leaves it every other event). The MERKLE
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
import json
import re
import sys
import unicodedata
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from typing import Literal

import psycopg
from pydantic import BaseModel, ConfigDict

_ONE_DAY = timedelta(days=1)
_PgTransactionStatus = psycopg.pq.TransactionStatus
_TX_IDLE = _PgTransactionStatus.IDLE
_TX_INTRANS = _PgTransactionStatus.INTRANS

# THE VERIFIER'S OWN CANONICALIZER, IMPORTED RATHER THAN RE-TYPED. It is
# private by name and that is the point of naming it here: `store/fold.py`
# writes these bytes and `proof/verify.py` re-derives them, and if this file
# grew a third opinion the console could say "0 breaks" about a chain the
# skeptic's verifier fails (`_sealed_as_verifier` says why it is not one).
# The import direction is safe for the verifier's
# doctrine — it still imports nothing from a producer; a reader imports IT.
from packages.spine.proof.verify import (
    MAX_BYTES, MAX_DEPTH, MAX_NODES, _canonical)
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

#: The layers a DB-side walk can prove without a CA. Named in the payload so
#: the surface can state what "verified" covered instead of implying all of
#: it — `proof/verify.py` has five layers and this read reaches two.
CHECKED_LAYERS = ("canonical", "chain")

#: The two it does NOT reach, said out loud for the same reason.
UNCHECKED_LAYERS = ("merkle", "timestamp", "coverage")

# ── WHOSE ACT A LINE IS, AND WHETHER THIS READ NAMES THEM (#675) ─────────────
#
# Decided 2026-11-22 under the founder's standing delegation (fictional data;
# it widens a protection; undoable), recorded on issue #675: **a seat reads
# no member's reference off this ledger.** `report.received` is sealed with
# the reporter's reference verbatim (a texter's number, a web reporter's
# self-typed address, or `anonymous`), an un-anchored `appeal.opened` with
# the appellant's, and a contest or a ride-back answer with
# `reporter-of:<report id>` — a value equal across her acts on that card. The
# chain keeps them (what the sealed record carries is the founder's and is
# not touched here); this READ stops handing them out. A seat's own act
# still names the seat, and a machine's its ref.
#
# **THE RULE IS THE ACT'S KIND, NEVER THE LOOK OF THE VALUE.** A member can
# type anything as her reference, a seat's handle included, so nothing below
# reads the actor's ref. The kind is the literal's, classified HERE and only
# here; for the one literal a member and a seat both seal, it is the shape of
# the payload the PRODUCER wrote (its keys), which no member can type.
#
# **THE CLASSIFICATION IS HELD COMPLETE BY A TEST, AND THE READ FAILS
# CLOSED.** Every literal a human can seal sits in exactly one set below
# (`test_ledger_withholds_member_contact.py`, E1). The literals come from two
# kinds of producer, each held by its own test: PYTHON sites —
# `store/fold.py`'s `HUMAN_ACT_LITERALS` and `test_human_act_actor.py`'s
# `MIXED_ACTOR_LITERALS`, which that module's tooth two holds complete
# against every Python module naming the human actor type (it scans `*.py`
# only) — and the MIGRATIONS' SQL sites, pinned by file and literal in
# `test_ledger_withholds_member_contact.py`'s `SQL_HUMAN_ACTOR_SITES`, whose
# E4 fails when a migration names the human actor type, or stages an event,
# without that pin being updated. A human act under a literal in none of the
# sets is served `unclassified`, with no reference: the day a new member act
# lands unseated, this read withholds it rather than names her.
# (Kept in this module, not beside `HUMAN_ACT_LITERALS`: the fold's
# behaviour is not this change's, and the list of what a human can seal is
# split across that module and a test module.)

#: A MEMBER's own acts: the reporter's filing, the appellant's contest or
#: standing question, the reporter's No to the ride-back ask.
MEMBER_ACT_LITERALS = frozenset({
    "report.received",        # intake/intake.py — her filing, by every door
    "appeal.opened",          # appeal.py — her contest or standing question
    "verification.negative",  # ride_back.py — her No, by the ask's link
})

#: The ONE literal a member and a seat both seal, and the payload key that
#: marks the SEAT's shape. `verification.confirmed` is the reporter's Yes by
#: the ride-back ask's link (`ride_back.py::answer`: class, leaf, `ask_id`,
#: answer) AND a named operator's attestation (`verification.py::
#: attest_verification`: class, leaf, `reason_code`). Named a seat's act only
#: when the attestation's key is there and the ask's is not; any other shape
#: — her answer, or a shape neither producer writes — is withheld.
SPLIT_ACT_LITERALS = {
    "verification.confirmed": {"seat_key": "reason_code",
                               "member_key": "ask_id"},
}

#: A SEAT's own acts — a witnessed operator, a dispatcher, an assignee, the
#: on-call: every other literal a human can seal, Python's and the
#: migrations', including those a machine may also seal (a machine's line is
#: `machine`, by its actor type).
SEAT_ACT_LITERALS = frozenset({
    "access.export_generated", "access.member_view",
    "appeal.answered", "assign.acknowledged", "assign.acknowledged_on_behalf",
    "assign.assigned", "assign.reassigned", "card.reopened",
    "claim.ratified", "claim.reratified", "correction.issued",
    "degrade.entered", "degrade.exited",
    "emergency_handoff.artifact_ratified",
    "emergency_handoff.artifact_revoked", "notice.approved",
    "notice.rejected", "notice.resolved", "notice.withdrawn",
    "page.acknowledged", "page.manual_fallback_recorded",
    "protect.obligation_discharged", "quarantine.readmitted",
    "redirect.contact_attempted", "redirect.handoff_confirmed",
    "report.dispositioned", "restore_reach.resolved",
    "verification.class_selected",
    # (2026-11-22, issue #651) a seat's take-over of an appeal, in the
    # taker's own name; the machine's own route is `machine` by its type
    "appeal.routed",
    # the five a human OR a machine may seal (MIXED_ACTOR_LITERALS)
    "delivery.endpoint_suppressed", "notice.expired", "route.resolved",
    "workorder.closed", "workorder.linked",
    # sealed by MIGRATION 0127's SQL, not Python (the round-one check's F1):
    # the worker's (`system_job`) for every operation but two, and a SEAT's
    # for those two — `owner_claimed`, whose actor is `spine.eh_actor`, the
    # active operator the witnessed session declares (`triage/handoff.py::
    # _actor`), and `human_confirmed`, which copies the `_actor` of the
    # seat's own `redirect.handoff_confirmed`. No member value reaches either.
    "redirect.handoff_progress",
    # (2026-11-25, issue #528) a shield seat's act on a record request
    # (`record_requests.py`): its answer, its pass to the backup, its bulk
    # answer to a flood, each in the witnessed seat's own name. The person
    # who asked seals nothing: she has no account and no contact on file.
    # The seal is CARD-LESS, so neither read here lists it on any card (the
    # list is the card's rows); the export, which carries the whole chain,
    # names the seat, as it names every seat's act.
    "access.door_answered",
    # (issue #854) an authorized campus seat placing/lifting a legal hold or
    # pausing/resuming a retention clock (`retention.py`). The worker's own
    # pause/resume seals declare `system_job` and read as `machine` by type.
    "retention.hold_placed", "retention.hold_lifted",
    "retention.clock_paused", "retention.clock_resumed",
    # Phase 3 [P0] dual_control.py (0157): two-human dual-control
    # authorization lifecycle acts (`initiated`, `countersigned`, `refused`,
    # `revoked`, `consumed`), card-less under 0136's card_scope. Seat's own
    # acts (or machine worker on consume); carries no member PII.
    "access.holder_registered",
})

#: 0002's CHECK vocabulary for `spine.events.actor_type`, less the person:
#: the two MACHINE words. Spelled as the machines rather than as the person
#: so this READ is not counted as a site that seals a human actor
#: (`test_human_act_actor.py`'s tooth two scans for that constant). A type
#: outside the vocabulary cannot be stored; were one read, it is not a
#: machine, and falls through to the literal's classification.
MACHINE_ACTOR_TYPES = ("ai_run", "system_job")

#: The wire's words for whose act a line is. `seat` and `machine` lines carry
#: their ref; `member` and `unclassified` lines carry none.
ACTOR_KINDS = ("seat", "member", "machine", "unclassified")


def actor_kind(literal: str, actor_type: str, payload) -> str:
    """Whose act this sealed line is — from the literal, the actor TYPE (a
    column the producer's code sets) and, for the split literal, the
    payload's keys. Never from the actor's ref: it is not an argument."""
    if literal in MEMBER_ACT_LITERALS:
        return "member"
    if actor_type in MACHINE_ACTOR_TYPES:
        return "machine"
    split = SPLIT_ACT_LITERALS.get(literal)
    if split is not None:
        keys = payload if isinstance(payload, dict) else {}
        return ("seat" if split["seat_key"] in keys
                and split["member_key"] not in keys else "member")
    if literal in SEAT_ACT_LITERALS:
        return "seat"
    return "unclassified"


def serves_actor_ref(kind: str) -> bool:
    """Only a seat's and a machine's line is named on this read."""
    return kind in ("seat", "machine")

_TENANT_EVENTS = """
SELECT statement_timestamp() AS observed_at,
       event_id, tenant_id, seq, card_id, literal, actor_type, actor_ref,
       payload, canonical_bytes, prev_hash, row_hash, recorded_at
FROM spine.events
WHERE tenant_id = %(t)s"""

_EVENTS = _TENANT_EVENTS + """ AND seq >= %(start)s
ORDER BY seq
FETCH FIRST %(page)s ROWS WITH TIES
"""

_UNNUMBERED_EVENTS = _TENANT_EVENTS + " AND seq IS NULL"

#: Rows of the chain a ledger read asks for at a time. 500 hold about 2 MB for
#: each reader. 1,000 hold twice that and spare 40 of 80 statements on a chain
#: of 40,000; 100 spare 1 MB and ask five times as often.
_PAGE = 500

_READER_GUCS = """
SELECT current_setting('app.reader_seat', true),
       current_setting('app.operator_ref', true),
       current_setting('app.reader_operator_id', true),
       current_setting('app.operator_id', true)
"""

#: No row: there is no such card here. A row says whom an elevated card
#: implicates; NULL or empty, and the card is withheld from nobody.
_ELEVATED_IMPLICATED = """
SELECT CASE WHEN EXISTS (
           SELECT 1
           FROM spine.reports r
           WHERE r.tenant_id = %(t)s
             AND r.card_id = c.card_id
             AND r.shield_level = 'elevated'
       ) THEN c.implicated_refs END AS implicated_refs
FROM spine.cards c
WHERE c.tenant_id = %(t)s
  AND c.card_id = %(card_id)s
"""

_TENANT_OPERATORS = """
SELECT operator_id, handle
FROM spine.operators
WHERE tenant_id = %(t)s
"""

_INTRANS_LEDGER_SNAPSHOT = """
WITH reader_gucs AS (
    SELECT current_setting('app.reader_seat', true) AS g1,
           current_setting('app.operator_ref', true) AS g2,
           current_setting('app.reader_operator_id', true) AS g3,
           current_setting('app.operator_id', true) AS g4
),
elevated_implicated AS (
    SELECT c.implicated_refs
    FROM spine.cards c
    WHERE c.tenant_id = %(t)s
      AND c.card_id = %(card_id)s
      AND c.implicated_refs IS NOT NULL
      AND cardinality(c.implicated_refs) > 0
      AND EXISTS (
          SELECT 1
          FROM spine.reports r
          WHERE r.tenant_id = %(t)s
            AND r.card_id = c.card_id
            AND r.shield_level = 'elevated'
      )
),
tenant_operators AS (
    SELECT COALESCE(
        jsonb_agg(jsonb_build_array(operator_id::text, handle)),
        '[]'::jsonb
    ) AS operators
    FROM spine.operators
    WHERE tenant_id = %(t)s
      AND EXISTS (SELECT 1 FROM elevated_implicated)
)
SELECT 0 AS row_kind,
       ARRAY[g.g1, g.g2, g.g3, g.g4] AS reader_gucs,
       (SELECT implicated_refs FROM elevated_implicated LIMIT 1) AS implicated_refs,
       o.operators AS operators,
       NULL::timestamptz AS observed_at,
       NULL::uuid AS event_id,
       NULL::uuid AS tenant_id,
       NULL::bigint AS seq,
       NULL::uuid AS card_id,
       NULL::text AS literal,
       NULL::text AS actor_type,
       NULL::text AS actor_ref,
       NULL::jsonb AS payload,
       NULL::bytea AS canonical_bytes,
       NULL::bytea AS prev_hash,
       NULL::bytea AS row_hash,
       NULL::timestamptz AS recorded_at
FROM reader_gucs g
CROSS JOIN tenant_operators o
UNION ALL
SELECT 1 AS row_kind,
       NULL::text[] AS reader_gucs,
       NULL::text[] AS implicated_refs,
       NULL::jsonb AS operators,
       statement_timestamp() AS observed_at,
       event_id, tenant_id, seq, card_id, literal, actor_type, actor_ref,
       payload, canonical_bytes, prev_hash, row_hash, recorded_at
FROM spine.events
WHERE tenant_id = %(t)s
ORDER BY row_kind, seq
"""

_STRICT_UUID_RE = re.compile(
    r"^(?:[0-9a-f]{32}|"
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$"
)


def _is_stripped_seat_char(ch: str) -> bool:
    """True for code points stripped before and after NFKC in W6-3 seat
    canonicalization: all Unicode C* (Cc, Cf, Cs, Co, Cn), all Z* (Zs, Zl,
    Zp), all Python `str.isspace()` whitespace, all non-Cf Unicode
    `Default_Ignorable_Code_Point` ranges, and invisible blank/filler code
    points (`U+2800`, `U+13441`, `U+13442`, `U+16FE4`, `U+1BC9D`, `U+1D159`)."""
    if str.isspace(ch):
        return True
    if unicodedata.category(ch)[0] in ("C", "Z"):
        return True
    cp = ord(ch)
    return (
        cp in (
            0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x2800, 0x3164, 0xFFA0,
            0x13441, 0x13442, 0x16FE4, 0x1BC9D, 0x1D159,
        )
        or 0x180B <= cp <= 0x180F
        or 0xFE00 <= cp <= 0xFE0F
        or 0xE0100 <= cp <= 0xE01EF
    )


def _canonical_seat_ref_parts(raw: object) -> tuple[str, str, bool] | None:
    """Return ``(folded_canon, exact_case_canon, is_uuid)`` for W6-3 seat
    canonicalization, or ``None`` when ``raw`` carries no canonicalizable claim.

    - Uses exact ``type(raw) is uuid.UUID`` / ``type(raw) is str`` checks and
      unbound base accessors (``uuid.UUID.int.__get__``,
      ``str.__getitem__(raw, slice(None))``, ``str.casefold``,
      ``str.startswith``) so adversarial ``str`` / ``uuid.UUID`` subclasses
      cannot spoof ``__iter__``, ``casefold``, ``strip``, ``__str__``, or
      ``hex`` (#3167).
    - Strips all Unicode ``C*``, ``Z*``, ``str.isspace()``, and non-``Cf``
      ``Default_Ignorable_Code_Point`` characters BEFORE and AFTER NFKC.
    - Iteratively peels arbitrary-depth symmetric or asymmetric ``{`` / ``}``
      braces and ``urn:uuid:`` / ``uuid:`` / ``urn:`` prefixes in O(N) time
      (index-based, zero recursion) and normalizes to lowercase dashed UUID
      ONLY when the unwrapped core matches ``_STRICT_UUID_RE``.
    """
    if type(raw) is uuid.UUID:
        u = uuid.UUID.__str__(raw)
        return (u, u, True)
    if isinstance(raw, uuid.UUID):
        try:
            raw_int = uuid.UUID.int.__get__(raw, uuid.UUID)
        except AttributeError:
            return None
        if type(raw_int) is int and 0 <= raw_int < (1 << 128):
            u = uuid.UUID.__str__(uuid.UUID(int=raw_int))
            return (u, u, True)
        return None
    if type(raw) is str:
        exact = raw
    elif isinstance(raw, str):
        exact = str.__getitem__(raw, slice(None))
    else:
        return None

    s = "".join(ch for ch in exact if not _is_stripped_seat_char(ch))
    s = unicodedata.normalize("NFKC", s)
    s = "".join(ch for ch in s if not _is_stripped_seat_char(ch))
    if not s:
        return None
    exact_case = s
    base = str.casefold(s)

    start = 0
    end = len(base)
    while start < end:
        progressed = False
        while start < end and base[start] in ("{", "}"):
            start += 1
            progressed = True
        while start < end and base[end - 1] in ("{", "}"):
            end -= 1
            progressed = True
        if str.startswith(base, "urn:uuid:", start, end):
            start += 9
            progressed = True
        elif str.startswith(base, "uuid:", start, end):
            start += 5
            progressed = True
        elif str.startswith(base, "urn:", start, end):
            start += 4
            progressed = True
        if not progressed:
            break
    candidate = base[start:end]
    if _STRICT_UUID_RE.match(candidate):
        u = str(uuid.UUID(candidate))
        return (u, u, True)
    return (base, exact_case, False)


def _canonical_seat_ref(raw: object) -> str | None:
    """Canonicalize a seat handle or UUID ref for W6-3 comparison."""
    parts = _canonical_seat_ref_parts(raw)
    return parts[0] if parts is not None else None


def _tx_status_label(tx_status: object) -> str:
    if type(tx_status) is _PgTransactionStatus:
        return tx_status.name
    if tx_status is None:
        return "None"
    return f"invalid({type(tx_status).__name__})"


@contextmanager
def _read_snapshot(conn):
    """Run all ledger queries inside ONE atomic MVCC snapshot.

    - `IDLE`: enters a `REPEATABLE READ READ ONLY` transaction and yields
      `(cur, True)` (transaction-wide single snapshot).
    - `INTRANS`: joins the caller's open transaction and yields `(cur, False)`
      so callers fold W6-3 and `spine.events` into ONE CTE SQL statement
      (single MVCC snapshot even under `READ COMMITTED`).
    - Any other status (`INERROR`, `UNKNOWN`, `ACTIVE`, closed, missing, or
      non-`TransactionStatus` spoof): fails closed with `RuntimeError`.
    """
    if getattr(conn, "closed", None) is True:
        raise RuntimeError("ledger read refused: connection is closed")
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if type(tx_status) is _PgTransactionStatus and tx_status is _TX_IDLE:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
                )
                yield cur, True
    elif type(tx_status) is _PgTransactionStatus and tx_status is _TX_INTRANS:
        with conn.cursor() as cur:
            yield cur, False
    else:
        raise RuntimeError(
            "ledger read refused: connection transaction_status is "
            f"{_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
        )


def _collect_caller_claims(
    reader_seat: object,
    operator_id: object,
    guc_vals,
) -> tuple[list[tuple[str, str, bool]], bool]:
    """Parse explicit caller identity args and the four W6-3 session GUCs.

    Returns ``(parts, has_unparseable_claim)`` where ``has_unparseable_claim``
    is ``True`` if an explicit non-``None`` caller argument or a non-empty GUC
    failed to canonicalize to a seat ref (so elevated cards fail closed).
    """
    parts: list[tuple[str, str, bool]] = []
    has_unparseable = False
    for raw in (reader_seat, operator_id):
        if raw is None:
            continue
        parsed = _canonical_seat_ref_parts(raw)
        if parsed is None:
            has_unparseable = True
        else:
            parts.append(parsed)
    for raw in guc_vals:
        if raw is None or (type(raw) is str and raw == ""):
            continue
        parsed = _canonical_seat_ref_parts(raw)
        if parsed is None:
            has_unparseable = True
        else:
            parts.append(parsed)
    return parts, has_unparseable


def _handle_matches_operator(
    raw_exact: str,
    raw_folded: str,
    op_exact: str,
    op_folded: str,
    exact_op_handles: set[str],
) -> bool:
    """Match a handle claim against a single case-sensitive ``spine.operators``
    row without fusing distinct case-colliding operator rows (#3167).

    Exact case always matches. A case-variant (``raw_folded == op_folded``
    with ``raw_exact != op_exact``) matches fail-closed UNLESS ``raw_exact``
    is itself an exact handle of another operator row in ``spine.operators``.
    """
    if raw_exact == op_exact:
        return True
    if raw_folded != op_folded:
        return False
    return raw_exact not in exact_op_handles


def _check_implicated_claims(
    *,
    caller_parts: list[tuple[str, str, bool]],
    has_unparseable_caller: bool,
    implicated_refs,
    operators_iter,
) -> None:
    if not implicated_refs:
        return
    if has_unparseable_caller:
        raise LookupError("card_not_found")
    if not caller_parts:
        return

    impl_parts = [
        parsed
        for ref in implicated_refs
        if (parsed := _canonical_seat_ref_parts(ref)) is not None
    ]
    # Fail CLOSED (#3167): an elevated card carrying non-empty implicated_refs
    # whose elements all canonicalize to None (e.g. ['\u200b', '   ']) must
    # never fail open.
    if not impl_parts:
        raise LookupError("card_not_found")

    caller_uuids = {folded for folded, _exact, is_uuid in caller_parts if is_uuid}
    impl_uuids = {folded for folded, _exact, is_uuid in impl_parts if is_uuid}
    if caller_uuids & impl_uuids:
        raise LookupError("card_not_found")

    caller_handles = [
        (exact, folded) for folded, exact, is_uuid in caller_parts if not is_uuid
    ]
    impl_handles = [
        (exact, folded) for folded, exact, is_uuid in impl_parts if not is_uuid
    ]
    caller_exact_handles = {exact for exact, _folded in caller_handles}
    impl_exact_handles = {exact for exact, _folded in impl_handles}
    if caller_exact_handles & impl_exact_handles:
        raise LookupError("card_not_found")

    parsed_ops: list[tuple[frozenset[str], str | None, str | None]] = []
    exact_op_handles: set[str] = set()
    for op_id, op_handle in operators_iter():
        id_parts = _canonical_seat_ref_parts(op_id)
        h_parts = _canonical_seat_ref_parts(op_handle)
        op_uuid = id_parts[0] if (id_parts is not None and id_parts[2]) else None
        op_handle_uuid = (
            h_parts[0] if (h_parts is not None and h_parts[2]) else None
        )
        op_uuids = frozenset(
            u for u in (op_uuid, op_handle_uuid) if u is not None
        )
        op_exact = (
            h_parts[1] if (h_parts is not None and not h_parts[2]) else None
        )
        op_folded = (
            h_parts[0] if (h_parts is not None and not h_parts[2]) else None
        )
        if op_exact is not None:
            exact_op_handles.add(op_exact)
        if op_uuids or op_exact is not None:
            parsed_ops.append((op_uuids, op_exact, op_folded))

    # Direct case-folded handle match (fail-closed unless BOTH exact strings
    # name distinct case-sensitive operator rows in spine.operators).
    for ce, cf in caller_handles:
        for ie, if_ in impl_handles:
            if cf == if_ and not (ce in exact_op_handles and ie in exact_op_handles):
                raise LookupError("card_not_found")

    # Per-operator-row matching (#3167): evaluate whether the SAME operator row
    # matches BOTH caller and implicated_refs so two distinct case-sensitive
    # rows like (OP_A, 'Alice') and (OP_B, 'alice') never fuse via casefold,
    # while UUID-shaped handles (lawful under 0092) alias op_id <-> handle in
    # both directions across dashed / 32-hex / braced / urn:uuid: spellings.
    for op_uuids, op_exact, op_folded in parsed_ops:
        caller_hits = (
            bool(op_uuids & caller_uuids)
            or (
                op_exact is not None
                and op_folded is not None
                and any(
                    _handle_matches_operator(ce, cf, op_exact, op_folded, exact_op_handles)
                    for ce, cf in caller_handles
                )
            )
        )
        if not caller_hits:
            continue
        impl_hits = (
            bool(op_uuids & impl_uuids)
            or (
                op_exact is not None
                and op_folded is not None
                and any(
                    _handle_matches_operator(ie, if_, op_exact, op_folded, exact_op_handles)
                    for ie, if_ in impl_handles
                )
            )
        )
        if impl_hits:
            raise LookupError("card_not_found")


def actor_is_implicated_cur(
    cur,
    *,
    tenant_id: str,
    actor_ref: object,
    implicated_refs,
    fail_closed_on_empty: bool = False,
) -> bool:
    """Shared Floor-2 W6-3 implication check for store & route callers.

    - Uses exact ``type(implicated_refs) in (list, tuple, set, frozenset)``
      (defeats ``FalsyList`` / custom container subclasses) and materializes
      ``refs = tuple(implicated_refs)`` once (defeats ``FlipList`` double
      iteration).
    - When ``fail_closed_on_empty=True`` (elevated cards), ``None`` or empty
      ``implicated_refs`` fails closed (returns ``True``), matching
      ``paging._cards_implicate_seat_sql``, ``appeal.py``, and ``retention.py``.
    - Fails closed if ``actor_ref`` fails canonicalization or if ANY element of
      non-empty ``refs`` is ``None`` or fails ``_canonical_seat_ref_parts``.
    - Delegates to ``_check_implicated_claims`` for Unicode 16.0 NFKC +
      casefold + invisible-character stripping, tenant-scoped
      ``spine.operators`` UUID alias matching, and distinct case-sensitive
      operator row non-fusion.
    """
    actor_parts = _canonical_seat_ref_parts(actor_ref)
    if actor_parts is None:
        return True
    if implicated_refs is None:
        return fail_closed_on_empty
    if type(implicated_refs) not in (list, tuple, set, frozenset):
        return True
    refs = tuple(implicated_refs)
    if not refs:
        return fail_closed_on_empty
    for ref in refs:
        if _canonical_seat_ref_parts(ref) is None:
            return True

    def _fetch_ops():
        cur.execute(
            "SELECT operator_id::text, handle FROM spine.operators "
            "WHERE tenant_id = %s",
            (tenant_id,),
        )
        return cur.fetchall()

    try:
        _check_implicated_claims(
            caller_parts=[actor_parts],
            has_unparseable_caller=False,
            implicated_refs=refs,
            operators_iter=_fetch_ops,
        )
    except LookupError:
        return True
    return False


def _assert_not_implicated_elevated(
    cur,
    *,
    tenant_id: str,
    card_id: uuid.UUID,
    reader_seat: str | None,
    operator_id: str | None,
) -> None:
    """Enforce Floor-2 W6-3 existence-scoping for elevated cards (#2353, #3167).

    Fails closed (raises `LookupError("card_not_found")`, collapsing onto the
    flat 404 miss before any event or cutoff check) whenever ANY explicit
    identity (`reader_seat`, `operator_id`) or ANY of the four W6-3 session
    GUCs (`app.reader_seat`, `app.operator_ref`, `app.reader_operator_id`,
    `app.operator_id`) matches `spine.cards.implicated_refs` on an elevated
    card — directly or via tenant-scoped `spine.operators` handle <-> UUID
    alias matching inside the same read snapshot.

    A card that is not there is refused here too, after the same statements
    as one that is withheld: a refusal must not tell the two apart by its
    time. (A card's row is written before its first event and never deleted.)
    """
    cur.execute(_READER_GUCS)
    guc_row = cur.fetchone() or ()
    caller_parts, has_unparseable_caller = _collect_caller_claims(
        reader_seat, operator_id, guc_row
    )
    if not caller_parts and not has_unparseable_caller:
        return
    cur.execute(_ELEVATED_IMPLICATED, {"t": tenant_id, "card_id": str(card_id)})
    row = cur.fetchone()
    if row is not None and not row[0]:
        return
    cur.execute(_TENANT_OPERATORS, {"t": tenant_id})
    operators = cur.fetchall()
    if row is None:
        raise LookupError("card_not_found")
    _check_implicated_claims(
        caller_parts=caller_parts,
        has_unparseable_caller=has_unparseable_caller,
        implicated_refs=row[0],
        operators_iter=lambda: operators,
    )


def _fetch_intrans_atomic_snapshot(
    cur,
    *,
    tenant_id: str,
    card_id: uuid.UUID,
    reader_seat: str | None,
    operator_id: str | None,
) -> list[dict]:
    """Execute W6-3 check + `spine.events` read in ONE single CTE statement so
    even an `INTRANS` `READ COMMITTED` caller evaluates both against ONE MVCC
    snapshot (#2531)."""
    cur.execute(
        _INTRANS_LEDGER_SNAPSHOT, {"t": tenant_id, "card_id": str(card_id)}
    )
    cols = [d.name for d in cur.description]
    raw_rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    if not raw_rows or raw_rows[0].get("row_kind") != 0:
        raise RuntimeError(
            "ledger read refused: atomic snapshot returned no guard row"
        )
    guard = raw_rows[0]
    guc_vals = guard.get("reader_gucs") or ()
    caller_parts, has_unparseable_caller = _collect_caller_claims(
        reader_seat, operator_id, guc_vals
    )
    _check_implicated_claims(
        caller_parts=caller_parts,
        has_unparseable_caller=has_unparseable_caller,
        implicated_refs=guard.get("implicated_refs"),
        operators_iter=lambda: (guard.get("operators") or ()),
    )
    return [r for r in raw_rows[1:] if r.get("row_kind") == 1]

def _event_pages(cur, tenant_id: str):
    """Every event of the tenant in seq order, `_PAGE` rows at a time.

    ONLY INSIDE `_read_snapshot`'s OWN TRANSACTION, which is REPEATABLE READ:
    there the pages are one state of the chain, whatever is sealed between
    them. A caller's open transaction may be READ COMMITTED and keeps its one
    statement. `observed_at` is each page's own clock; an answer has one, its
    first row's. WITH TIES, and the rows without a number last: UNIQUE and NOT
    NULL allow neither a second row under one number nor a row with none, and
    a forger who dropped them must not hide a row that way."""
    start = -2**63  # the least bigint: no row lies before the first page
    while True:
        cur.execute(_EVENTS, {"t": tenant_id, "start": start, "page": _PAGE})
        cols = [d.name for d in cur.description]
        page = [dict(zip(cols, r)) for r in cur.fetchall()]
        if page and min(page[0]["seq"], page[-1]["seq"]) < start:
            raise RuntimeError(
                "ledger read refused: a page of events did not move forward")
        yield from page
        if len(page) < _PAGE:
            break
        start = page[-1]["seq"] + 1
    cur.execute(_UNNUMBERED_EVENTS, {"t": tenant_id})
    yield from (dict(zip(cols, r)) for r in cur.fetchall())


# ponytail: the whole tenant chain, read and walked per ledger read, and held
# in memory where one statement must answer (a caller's open transaction).
# That is the genesis-rooting law's price and it is the honest one at T0 (a
# campus has hundreds of events, not millions). The upgrade path is the one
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
    #: The sealed actor's ref for a SEAT's or a MACHINE's act; `None` for a
    #: member's act and for an unclassified human act (#675, `actor_kind`).
    #: Never a digest, a length or a stand-in: anything per-person here
    #: would let a seat link one member's acts to each other.
    actor_ref: str | None
    #: Whose act this is: `seat` · `member` · `machine` · `unclassified`
    #: (`ACTOR_KINDS`), by `actor_kind()` — the act's kind, never the look of
    #: the ref.
    actor_kind: Literal["seat", "member", "machine", "unclassified"]
    #: THE SHAPE OF THE PAYLOAD, NEVER ITS CONTENTS — see the module
    #: docstring. Sorted so two reads of one event render identically.
    payload_keys: list[str]
    recorded_at: datetime


def _entry(r) -> LedgerEntry:
    """One sealed row as a ledger line — the ONE construction both reads use,
    so neither route can serve a member's ref the other withholds. The chain
    walk reads the stored rows, never these lines."""
    kind = actor_kind(r["literal"], r["actor_type"], r["payload"])
    return LedgerEntry(
        event_id=str(r["event_id"]), seq=r["seq"], literal=r["literal"],
        actor_type=r["actor_type"],
        actor_ref=r["actor_ref"] if serves_actor_ref(kind) else None,
        actor_kind=kind, payload_keys=sorted(r["payload"]),
        recorded_at=r["recorded_at"])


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


def _as_bytes(raw: object) -> bytes | None:
    """Convert a stored ``bytea`` column to ``bytes``, or ``None`` if absent
    or not bytes-like (never turning an int into zero bytes or raising)."""
    if isinstance(raw, (bytes, bytearray, memoryview)):
        try:
            return bytes(raw)
        except (ValueError, TypeError):
            return None
    return None


#: `_canonical`'s own last step, without the copy and the checks before it.
_dump = json.JSONEncoder(sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True, allow_nan=False).encode
#: A NUL or a UTF-16 surrogate as `_dump` writes it. An emoji is written as
#: two surrogates, so it matches too and takes the full check.
_REFUSED_CHAR = re.compile(rb"\\u(?:0000|d[89a-f])").search
#: No event this short can pass the verifier's two size limits: every value
#: it counts takes a byte or more, and it counts at most two bytes for one.
_SURELY_SMALL = min(MAX_NODES, MAX_BYTES // 2)


def _sealed_as_verifier(envelope: dict, canonical: bytes) -> bool:
    """Whether the verifier's `_canonical(envelope)` is `canonical`, the
    stored bytes. A refusal is a no.

    `_canonical` copies the event, checks every part of the copy and dumps
    it; the copy and the checks are most of the work. They decide only
    whether it REFUSES: when it does not, its bytes are `_dump`'s. So an
    event whose dump IS the stored bytes needs no more, if those bytes show
    that no refusal was possible:
      * a NUL or a surrogate: `_REFUSED_CHAR`;
      * more than MAX_DEPTH containers deep: each writes one `{` or `[`;
      * too many values or bytes: `_SURELY_SMALL`;
      * NaN, an infinity, a cycle, a type JSON lacks, an integer past
        Python's print limit: `_dump` refuses these itself. With that limit
        off (0) the verifier has a cap of its own, and every event asks it;
      * a subclass, or a key that is no string: not in the bytes, and not in
        a row. The columns are the driver's own and a payload is what
        `json.loads` returned.
    EVERYTHING ELSE, a mismatch included, is `_canonical`'s to judge: this
    can spare its work, never overrule it. `test_ledger_walk_work.py` holds
    each line, and goes red when the verifier's rule changes."""
    if (len(canonical) <= _SURELY_SMALL
            and canonical.count(b"{") + canonical.count(b"[") <= MAX_DEPTH
            and _REFUSED_CHAR(canonical) is None
            and sys.get_int_max_str_digits() != 0):
        try:
            if _dump(envelope).encode() == canonical:
                return True
        except (ValueError, TypeError, RecursionError):
            pass
    try:
        return _canonical(envelope) == canonical
    except (ValueError, TypeError, RecursionError):
        return False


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
    prev: bytes | None = b""
    walked = 0
    for walked, r in enumerate(rows, 1):
        envelope = {
            "tenant_id": str(r["tenant_id"]), "seq": r["seq"],
            "card_id": str(r["card_id"]) if r["card_id"] is not None else None,
            "literal": r["literal"],
            "actor": {"type": r["actor_type"], "ref": r["actor_ref"]},
            "payload": r["payload"],
        }
        canonical = _as_bytes(r["canonical_bytes"])
        if canonical is None or not _sealed_as_verifier(envelope, canonical):
            breaks.append(f"seq {r['seq']}: the sealed bytes do not reflect "
                          f"the event's own columns (canonical)")
        if walked == 1:
            # Genesis MUST store SQL NULL (``None``), never non-NULL empty ``b''``.
            if r["prev_hash"] is not None:
                breaks.append(
                    f"seq {r['seq']}: prev_hash is not the prior row's row_hash"
                    " — the chain does not start at genesis")
        else:
            got_prev = _as_bytes(r["prev_hash"])
            if prev is None or got_prev is None or got_prev != prev:
                breaks.append(
                    f"seq {r['seq']}: prev_hash is not the prior row's row_hash")
        row_hash = _as_bytes(r["row_hash"])
        if (
            prev is None
            or canonical is None
            or row_hash is None
            or hashlib.sha256(prev + canonical).digest() != row_hash
        ):
            breaks.append(f"seq {r['seq']}: row_hash is not "
                          f"sha256(prev ‖ canonical)")
        # WALK ON THE STORED HASH, NOT THE RECOMPUTED ONE. A tampered row
        # would otherwise be reported once and then re-root the walk, so
        # every honest row after it reads as broken too — a break count that
        # inflates with distance from the tamper is a number an operator
        # cannot act on.
        prev = row_hash
    return walked, breaks


def read_ledger(conn, *, tenant_id: str, card_id: str,
                reader_seat: str | None = None,
                operator_id: str | None = None) -> CardLedger:
    """One card's sealed entries, and the condition of the chain under them.

    Raises `LookupError` when this card has no events in this tenant or when
    W6-3 existence-scoping withholds an elevated card from an implicated seat.
    The caller turns that into ONE flat refusal (`console_api.py`): a card that
    does not exist, a card in another campus, a card nothing has sealed yet,
    and an elevated card implicating the caller must be indistinguishable from
    outside, or the route is an enumeration oracle. Their time must not tell
    either: the first two and the last ask the same of the database and read
    no event. The third is found by the walk, and only by a reader from whom
    that card is not withheld.
    """
    with _read_snapshot(conn) as (cur, single_tx_snapshot):
        # PROVE THE SESSION MAY SEE THIS TENANT BEFORE VALIDATING `card_id` OR
        # READING ANY ROW (#3168). Checking `card_id` first would turn an
        # unset/mismatched session tenant or bad connection state into a 404
        # (`LookupError`) instead of failing closed on connection/tenancy.
        assert_session_tenant(cur, tenant_id)
        if type(tenant_id) is not str and type(tenant_id) is not uuid.UUID:
            raise ValueError(
                "tenant_id must be a valid UUID "
                "(hyphenated, 32-hex, or braced)"
            )
        try:
            tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
        except ValueError:
            raise ValueError(
                "tenant_id must be a valid UUID "
                "(hyphenated, 32-hex, or braced)"
            ) from None
        # STRICT POSTGRESQL UUID FORMS ONLY (#3168) — rejects `urn:uuid:`,
        # asymmetric braces, misplaced hyphens, whitespace, subclasses, and
        # arbitrary objects. Never reflects raw `card_id` into `LookupError`.
        if type(card_id) is not str and type(card_id) is not uuid.UUID:
            raise LookupError("card_not_found")
        try:
            wanted = uuid.UUID(require_canonical_uuid(card_id, field="card_id"))
        except ValueError:
            raise LookupError("card_not_found") from None
        if single_tx_snapshot:
            _assert_not_implicated_elevated(
                cur, tenant_id=tenant_id, card_id=wanted,
                reader_seat=reader_seat, operator_id=operator_id)
            rows = _event_pages(cur, tenant_id)
        else:
            rows = _fetch_intrans_atomic_snapshot(
                cur, tenant_id=tenant_id, card_id=wanted,
                reader_seat=reader_seat, operator_id=operator_id)
        entries: list[LedgerEntry] = []

        def passing():
            """Each row to the walk; this card's lines are kept."""
            for r in rows:
                if r["card_id"] == wanted:
                    entries.append(_entry(r))
                yield r

        walked, breaks = _walk(passing())
    if not entries:
        raise LookupError("card_not_found")
    return CardLedger(
        # THE CANONICAL FORM, not the caller's spelling — the surface builds
        # the export link from this, and echoing back what was typed would
        # carry a caller's capitalisation into the proof's filename.
        card_id=str(wanted),
        entries=entries,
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


def read_ledger_as_recorded(conn, *, tenant_id: str, card_id: str,
                            recorded_before: datetime,
                            reader_seat: str | None = None,
                            operator_id: str | None = None) -> AsRecordedLedger:
    """Read one SQL snapshot; inclusive stored time, presentation by sequence.

    A card with sealed events but none in the selection is readable and empty.
    Missing/foreign/unsealed cards and elevated cards implicating the caller
    share LookupError (checked before evaluating `recorded_before`, closing
    the pre-birth existence oracle). No current card, graph, membership or
    pending-staging read supplies an invented historical answer.
    The whole tenant chain is walked whatever the cutoff; no bounded-prefix
    or performance claim follows from the timestamp filter.
    """
    with _read_snapshot(conn) as (cur, single_tx_snapshot):
        assert_session_tenant(cur, tenant_id)
        if type(tenant_id) is not str and type(tenant_id) is not uuid.UUID:
            raise ValueError(
                "tenant_id must be a valid UUID "
                "(hyphenated, 32-hex, or braced)"
            )
        try:
            tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
        except ValueError:
            raise ValueError(
                "tenant_id must be a valid UUID "
                "(hyphenated, 32-hex, or braced)"
            ) from None
        if type(recorded_before) is not datetime or recorded_before.tzinfo is None:
            raise ValueError("recorded_before requires a timezone-aware timestamp")
        try:
            offset = recorded_before.utcoffset()
        except (TypeError, ValueError, OverflowError):
            raise ValueError(
                "recorded_before requires a timezone-aware timestamp"
            ) from None
        if type(offset) is not timedelta or not (-_ONE_DAY < offset < _ONE_DAY):
            raise ValueError("recorded_before requires a timezone-aware timestamp")
        try:
            cutoff = (
                datetime(
                    recorded_before.year,
                    recorded_before.month,
                    recorded_before.day,
                    recorded_before.hour,
                    recorded_before.minute,
                    recorded_before.second,
                    recorded_before.microsecond,
                    tzinfo=timezone.utc,
                )
                - offset
            )
        except OverflowError:
            raise ValueError("recorded_before overflows UTC datetime range") from None
        if type(card_id) is not str and type(card_id) is not uuid.UUID:
            raise LookupError("card_not_found")
        try:
            wanted = uuid.UUID(require_canonical_uuid(card_id, field="card_id"))
        except ValueError:
            raise LookupError("card_not_found") from None
        if single_tx_snapshot:
            _assert_not_implicated_elevated(
                cur, tenant_id=tenant_id, card_id=wanted,
                reader_seat=reader_seat, operator_id=operator_id)
            # Several SELECTs, one snapshot, taken before the first of them:
            # presence, selection and chain are one state, and no later page
            # can mix a newer committed tail into the same answer. The
            # observation clock is the first page's.
            rows = _event_pages(cur, tenant_id)
        else:
            rows = _fetch_intrans_atomic_snapshot(
                cur, tenant_id=tenant_id, card_id=wanted,
                reader_seat=reader_seat, operator_id=operator_id)
        present, observed = False, None
        entries: list[LedgerEntry] = []

        def passing():
            """Each row to the walk; this card's selected lines are kept, and
            that it has a row at all is noted whatever the cutoff."""
            nonlocal present, observed
            for r in rows:
                if observed is None:
                    observed = r["observed_at"].astimezone(timezone.utc)
                if r["card_id"] == wanted:
                    present = True
                    if r["recorded_at"] <= cutoff:
                        entries.append(_entry(r))
                yield r

        walked, breaks = _walk(passing())
    if not present:
        raise LookupError("card_not_found")
    return AsRecordedLedger(
        card_id=str(wanted), recorded_before=cutoff, observed_at=observed,
        basis="stored sealed-event recorded_at",
        selection="matching sealed entries" if entries else "no matching sealed entries",
        entries=entries,
        chain_at_read=ChainCondition(
            entries=walked, breaks=len(breaks),
            first_break=breaks[0] if breaks else None, at=observed,
            checked=list(CHECKED_LAYERS), unchecked=list(UNCHECKED_LAYERS)),
        chain_scope="tenant chain at read time; not a historical prefix proof",
        not_established=[
            "commit-time visibility", "pending or unsealed facts",
            "graph or membership history", "past or current card state",
            "externally authenticated event time"])
