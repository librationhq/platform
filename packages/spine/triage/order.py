"""§5.1a(iv)'s LEP triage floor — the queue an operator works, ordered.

THE LAW: "under an open breaker … triage orders tripwire-hits first —
and floors LEP-tier and low-confidence-language intake to
tripwire-adjacent triage priority (cures W3-6): **a subtly-worded report
in an under-resourced language, model down, must not sort to the back of
the queue at exactly the hour the model that would catch it is gone**."

WHY THE HARM EXISTS, which is what says where the cure goes: with the
model down there are no U-step signals to sort a triage queue by — no
urgency, no classification. The sort falls back to arrival time, and the
2:14 AM report sorts behind everything earlier. The tripwire and the LEP
heuristic are the only two signals that are MODEL-FREE by design
(§5.1a's floor sits *beneath* the model), which is exactly why they are
the ones that can still order a queue when the model is gone.

**DEGRADED IS READ FROM THE RECORD, NEVER FROM `health.is_open`.**
Breaker state is transient. A floor computed from live health evaporates
the moment the provider recovers — which is precisely the moment the
queue still holds every card the outage produced, unsorted. So the
question asked here is "was THIS card's understanding degraded by an
open breaker", and the answer is the `understand.pipeline_degraded`
event the pipeline already seals with its real cause list.

**AND THAT READ IS OPERATIONAL, NOT A PROOF CLAIM.** It queries
`spine.event_staging`, not the hash-chained `spine.events`, and the
distinction is deliberate: `fold_staging` marks rows `folded = true`
rather than deleting them, so staging carries every event forever and
the answer is available the instant the pipeline seals it. Nothing in
the pipeline path calls the fold, so reading the chain instead would
leave the queue mis-ordered until some batch ran — reintroducing the
exact harm this module exists to prevent. The folded chain remains the
record; ordering a work queue is not a claim about what happened.

**THE FLOOR IS CONDITIONED ON DEGRADATION — EXCEPT THE TRIPWIRE LANE,
AND THAT IS A REVERSAL, RECORDED.** This paragraph used to decline
unconditional tier-sorting by name: "inventing extra safety is still
inventing". Then a door measured what conditioning cost — a gas-leak
card, tripwire hit, understood CLEANLY with nothing degraded, reaching
triage on a hedged U2, was pinned to rank `normal` behind six cards that
had merely lost a connection. The decision is reversed for rank 1 ONLY:
a TRIPWIRE tier sorts first whatever else is true. The rest of the old
reasoning still holds and still applies — a non-degraded LEP card is NOT
hoisted, because putting an ordinary LEP report ahead of a genuinely
urgent English one is exactly the invention that paragraph refused.
(The commit that made this change quoted the concession clause above as
its warrant, which read the paragraph backwards: the sentence after it
declined the move. Saying so here is the point of an append-only
record.)

**TWO CLAUSES, TWO TRIGGER SETS.** §5.1a(iii) floors a model's own
REFUSAL — "safety refusals correlate with exactly the most alarming
content" — to tripwire-first priority, with no breaker required.
§5.1a(iv) floors LEP-tier intake during an OUTAGE, and an outage is any
cause meaning the model did not answer. Collapsing them cost the
leading edge of every outage: with only `breaker_open` triggering, the
first four LEP cards of a dead-provider run sealed `transport_error`
before the breaker's sample floor was reached, and a door measured them
sorting BEHIND the later ones — 4 of 8 unfloored.

A CARD, NOT A REPORT: the tier is the strongest tier among the card's
reports (`min` over the law-order position). That is not de-duplication
— it is the rule. A merged card carrying one LEP report keeps the floor.
"""
from __future__ import annotations

from packages.spine.intake.intake import PRIORITY_ORDER

#: The law order, as a literal array in the SQL rather than a parameter
#: — the same shape `_CLAIM_SQL` and 0008's expression index already
#: use, so a future index on this expression can match it.
_LAW = "ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[]"

_ORDER_SQL = f"""
WITH q AS (
  SELECT c.card_id, c.created_at,
         coalesce(
             (SELECT min(array_position({_LAW},
                                        coalesce(r.intake_priority, 'normal')))
              FROM spine.reports r
              WHERE r.tenant_id = c.tenant_id AND r.card_id = c.card_id),
             array_position({_LAW}, 'normal')) AS tier_rank,
         EXISTS (SELECT 1 FROM spine.event_staging s
                 WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id
                   AND s.literal = 'understand.pipeline_degraded'
                   -- `@>` rather than `?`: the containment operator says
                   -- the same thing about a jsonb array and does not
                   -- collide with a driver's placeholder syntax.
                   --
                   -- TWO TRIGGERS, TWO CLAUSES OF THE LAW. §5.1a(iv) is
                   -- the open-breaker floor. §5.1a(iii) is separate and
                   -- UNCONDITIONED: "a `stop_reason: refusal` … routes
                   -- TOWARD the emergency screen (reporter-facing 911
                   -- redirect + **tripwire-first triage priority**),
                   -- never to a quiet inbox — safety refusals correlate
                   -- with exactly the most alarming content." An
                   -- arrival-ordered queue IS a quiet inbox. A door
                   -- caught me declining that clause by way of a test
                   -- docstring rather than by a decision.
                   -- §5.1a(iv)'s OUTAGE set: every cause that means the
                   -- model did not answer. `invalid_output` and
                   -- `low_confidence` are excluded BY NAME — the model
                   -- answered, just badly, which is not an outage.
                   AND (s.payload->'cause' @> '"breaker_open"'
                        OR ((s.payload->'cause' @> '"transport_error"'
                             OR s.payload->'cause' @> '"first_progress"'
                             OR s.payload->'cause' @> '"hard_timeout"'
                             OR s.payload->'cause' @> '"not_dispatched"')
                            -- AN OUTAGE, NOT A HICCUP. `pipeline_degraded`
                            -- is sealed if ANY of eight steps abstains,
                            -- with `cause` the union over all of them —
                            -- so one transient slow step, ordinary
                            -- against a 4s budget on eight concurrent
                            -- calls, floored the whole card. A door
                            -- measured it hoisting an LEP card past a
                            -- clean English one that arrived first,
                            -- which is precisely the invention the
                            -- paragraph above refuses. The harm §5.1a(iv)
                            -- names is a card left WITHOUT SIGNALS TO
                            -- SORT BY, so the floor asks for that: U1
                            -- gated (nothing ran at all) or half the DAG
                            -- gone. `breaker_open` needs no such test —
                            -- an open circuit IS the outage.
                            AND (s.payload->>'gated_at_u1' = 'true'
                                 OR jsonb_array_length(
                                        s.payload->'steps_degraded') >= 4))
                       )) AS degraded,
         EXISTS (SELECT 1 FROM spine.event_staging s2
                 WHERE s2.tenant_id = c.tenant_id AND s2.card_id = c.card_id
                   AND s2.literal = 'understand.pipeline_degraded'
                   AND s2.payload->'cause' @> '"refusal"') AS refused
  FROM spine.cards c
  WHERE c.tenant_id = %s AND c.base = 'triage_review')
SELECT card_id, tier_rank, degraded, refused FROM q
-- A TRIPWIRE TIER SORTS FIRST WHATEVER ELSE IS TRUE. This read
-- `CASE WHEN degraded THEN tier_rank ELSE 'normal'`, which DISCARDED a
-- non-degraded card's own tripwire tier: a door measured an understood
-- gas-leak card — tripwire hit, `pipeline_completed`, nothing degraded,
-- routed to triage on a hedged U2 — pinned to rank `normal`. This
-- module's own docstring already conceded that a tripwire hit sorting
-- first is never wrong.
--
-- AND A REFUSAL RANKS TRIPWIRE-FIRST — the law's own words — not at its
-- own tier. §5.1a(iii) asks for "tripwire-first triage priority" for a
-- report THE TRIPWIRE DIDN'T CATCH, so by construction that card's tier
-- is not `tripwire_lexicon`, and ranking it by its own tier left it
-- exactly where it was: a stalking report the tripwire missed sat 6th
-- of 6, `floored=True` and unmoved. Rank 1 is what "tripwire-FIRST"
-- means; the LEP lane's rank 2 is what the law elsewhere calls
-- "tripwire-ADJACENT", and an earlier comment here used the second
-- phrase for the first thing.
ORDER BY CASE WHEN tier_rank = 1 THEN 1
              WHEN refused THEN 1
              WHEN degraded THEN tier_rank
              ELSE array_position({_LAW}, 'normal') END,
         created_at, card_id
LIMIT %s
"""


def triage_order(conn, *, tenant_id: str, limit: int = 100) -> list[dict]:
    """Cards in `triage_review`, in §5.1a(iv)'s order.

    Returns dicts carrying the tier and whether the floor applied, so a
    caller (and an operator) can see WHY a card sits where it does. A
    queue that reorders itself without saying why is not something a
    person can trust at 2 AM.
    """
    with conn.cursor() as cur:
        cur.execute(_ORDER_SQL, (tenant_id, limit))
        return [{"card_id": str(card_id),
                 "tier": PRIORITY_ORDER[rank - 1],   # array_position is 1-based
                 # BOTH clauses, and reported so the operator can see
                 # WHY: a door found `refused` computed and never
                 # selected, so a card hoisted by §5.1a(iii) came back
                 # `floored=False`.
                 "floored": bool(degraded or refused)}
                for card_id, rank, degraded, refused in cur.fetchall()]
