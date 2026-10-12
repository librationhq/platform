"""AC-9 — WHAT DID THE SYSTEM KNOW ABOUT CARD X AT TIME T?

GROUNDWORK's AC-9 asks it "mechanically" and ARCHITECTURE §6.6 names the
two clocks: valid time, *what was true at T* (here: when a fact took effect
on the campus), and system time, *what did the system know at T* (here: when
the sealed store recorded it). This module answers the second over the
sealed event stream (`spine.events`, 0002) and never over a mutable
projection: `as_of` replays the card's sealed events, keeps those RECORDED
AT OR BEFORE T, and returns each field's standing fact as of an effective
instant, with the `(release id, source event id)` pairs that justify it.

`card_events` is the read; `as_of` is pure over its rows, so the AC-9
harness (`tests/test_ac9_bitemporal.py`) can hold it against an independent
reference model. **`as_of` trusts the rows it is handed:** tenant safety
lives in `card_events` (the session guard, the `tenant_id` predicate, the
table's forced row-level security — which the shipped bypassing role does
not meet, leaving the predicate the one guard against another campus's card
id), and a future caller that builds rows another way inherits none of it.
**No route or console read exists, deliberately:**
ARCHITECTURE names none, and rendering payload VALUES on the operator console
is a person-data question `console/ledger.py` flags and does not take. The
sibling read there, `read_ledger_as_recorded`, lists entries by stored time
and says it reconstructs no state; this is the state.

**THE RULES, each the maker's reading of canon, door-checked:**

  * **System time is `recorded_at`**, the database's stamp (ruling 132: the
    database's clock); the fold never supplies it. A fact is known at T iff
    `recorded_at <= T`. The filter is that predicate, NEVER "every seq up to
    the last one stamped before T": `recorded_at` is the fold transaction's
    START, read before the chain lock, so under concurrent folds a later seq
    can carry an earlier stamp (residual E-30, PR-145). That is also why an
    answer at T is FINAL only once every fold that began at or before T has
    committed; this read does not wait for that and does not claim it.
  * **Valid time is the payload's `effective_at`** (ISO-8601 with an offset)
    when a producer seals one, else `recorded_at`. No producer seals it
    today, so on today's records the effective axis IS the recorded axis;
    a late-arriving fact (a work-order status, a provider receipt) owes the
    key when its producer is built. `effective_at` defaults to T.
  * **A field's standing fact** is, among the known facts of that field with
    effective instant `<=` the asked one and not retracted, the one with the
    greatest `(effective instant, seq)`: a later effective time wins
    (backfill and late arrival land in their place on the valid axis), and
    on equal effective times the later SEALED ORDER wins (a supersession, a
    same-timestamp tie).
  * **A correction retracts, it never edits** (`notify/correction.py`): a
    known `correction.issued` removes the event its `corrects_event_id`
    names. The justification then carries every known correction that
    retracted a fact which would otherwise outrank the answer, so the proof
    says why the answer is not that fact. If every candidate is retracted
    the field reads `literal=None, value=None`, justified by the corrections.
  * **The release is the one the fact itself sealed** (`graph_release`);
    `None` when it cites none, as a correction does. Nothing is inferred.

**WHAT THIS DOES NOT ESTABLISH:** commit visibility at T (E-30, above);
pending or quarantined staging; graph or membership valid-time history;
a correction OF a correction (it retracts only what it names: a correction
naming another correction changes no field); and an earlier state checked
by the published CLI, which judges checkpoints over a card's current root
(`test_journey_5_verifier_establishes.py`).
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import NamedTuple

from packages.spine.tenancy import assert_session_tenant

#: literal -> the card field it asserts.
# ponytail: one proof-bearing domain, routing (one outcome per card, every
# fact cites its graph release). The sealed lane's 4 proof-bearing domains
# are SEALED — PENDING; each lands as rows here, never as a second fold.
FIELDS = {"route.resolved": "routing", "route.exception": "routing"}

CORRECTION = "correction.issued"


class Known(NamedTuple):
    """One field's answer: the standing fact and its proof."""

    #: the standing fact's literal, or None when every candidate was retracted
    literal: str | None
    #: the standing fact's payload as sealed
    value: dict | None
    #: (release id, event id): the standing fact first, then the corrections
    #: that retracted an outranking fact, in sealed order
    justified_by: tuple[tuple[str | None, str], ...]


_CARD_EVENTS = """
SELECT event_id, seq, literal, payload, recorded_at
FROM spine.events
WHERE tenant_id = %s AND card_id = %s
ORDER BY seq
"""


def card_events(conn, *, tenant_id: str, card_id: str) -> list[dict]:
    """The card's sealed events. `LookupError` when this tenant has none for
    it, so a mistyped card is refused rather than answered "nothing known"."""
    try:
        wanted = uuid.UUID(str(card_id))
    except (ValueError, AttributeError, TypeError):
        raise LookupError(card_id) from None
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(_CARD_EVENTS, (tenant_id, wanted))
        cols = [d.name for d in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    if not rows:
        raise LookupError(card_id)
    return rows


def _effective(e: dict) -> datetime:
    stated = e["payload"].get("effective_at")
    return e["recorded_at"] if stated is None else datetime.fromisoformat(stated)


def _proof(e: dict) -> tuple[str | None, str]:
    return e["payload"].get("graph_release"), str(e["event_id"])


def as_of(events: list[dict], *, recorded_at: datetime,
          effective_at: datetime | None = None) -> dict[str, Known]:
    """What was known at `recorded_at` about each field, effective at
    `effective_at` (default: `recorded_at`). Pure over `card_events` rows."""
    effective_at = recorded_at if effective_at is None else effective_at
    known = sorted((e for e in events if e["recorded_at"] <= recorded_at),
                   key=lambda e: e["seq"])
    retracted_by: dict[str, list[dict]] = {}
    for e in known:
        if e["literal"] == CORRECTION:
            target = str(uuid.UUID(str(e["payload"]["corrects_event_id"])))
            retracted_by.setdefault(target, []).append(e)
    answers = {}
    for field in sorted(set(FIELDS.values())):
        ranked = sorted(
            (e for e in known
             if FIELDS.get(e["literal"]) == field
             and _effective(e) <= effective_at),
            key=lambda e: (_effective(e), e["seq"]), reverse=True)
        if not ranked:
            continue
        winner, why = None, []
        for e in ranked:
            if str(e["event_id"]) not in retracted_by:
                winner = e
                break
            why.extend(retracted_by[str(e["event_id"])])
        proof = ([_proof(winner)] if winner else []) + [
            _proof(c) for c in sorted(why, key=lambda c: c["seq"])]
        answers[field] = Known(
            literal=winner["literal"] if winner else None,
            value=winner["payload"] if winner else None,
            justified_by=tuple(proof))
    return answers
