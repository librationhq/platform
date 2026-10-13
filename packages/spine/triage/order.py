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

**AND A LANDED LEP CARD, SINCE 0129 (ruling 264, 2026-10-13).** A card
landed for low-confidence language — `understand.card_landed` on a card
carrying a `lep_low_confidence` report — counts as degraded and floors to
the LEP lane; a non-degraded LEP card that never landed is still NOT
hoisted (`test_lep_landing_floor`, F1 and F3).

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

from packages.spine.tenancy import assert_session_tenant
from packages.spine.intake.intake import PRIORITY_ORDER

#: THE RULE NOW LIVES IN ONE PLACE — `spine.card_triage_signals` and
#: `spine.triage_rank` (migration 0018). It used to live only here, and
#: `console.queue` grew a SECOND ranking that contradicted it: it hoisted
#: every LEP card unconditionally, which the paragraph above refuses in
#: so many words, and it had no notion of a refusal at all, so a refused
#: card sorted `normal` — into the quiet inbox §5.1a(iii) exists to
#: prevent, on the one surface the law is about.
#:
#: Copying the rule into the view would have made a third truth. So the
#: rule moved out and both became consumers. THE WITNESSES IN
#: `test_triage.py` ARE THE PROOF THE MOVE WAS FAITHFUL: they were
#: written against the behaviour, they are not touched by this change,
#: and they must stay green.
_ORDER_SQL = """
SELECT g.card_id, g.tier_rank, g.degraded, g.refused
FROM spine.card_triage_signals g
WHERE g.tenant_id = %s AND g.base = 'triage_review'
ORDER BY spine.triage_rank(g.tier_rank, g.degraded, g.refused),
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
    # **THE EXTRACTION MADE THE SESSION GUC LOAD-BEARING, AND SAID
    # NOTHING.** Before 0018 this read `FROM spine.cards WHERE tenant_id
    # = %s` as the application role — superuser, RLS bypassed — so the
    # PARAMETER alone chose the set. It now reads a DEFINER view owned by
    # a NOBYPASSRLS role, so the rows are also filtered by
    # `spine.current_tenant()`, a session GUC. A door measured what that
    # costs when the two disagree:
    #
    #     GUC=T2, triage_order(tenant_id=T1) -> 0 cards   (was 3)
    #     GUC unset, triage_order(tenant_id=T1) -> 0 cards
    #
    # 0018's header called the double filter "fail-closed". On the §5.1a
    # TRIAGE QUEUE, failing closed means an EMPTY SAFETY QUEUE — a
    # caller that forgot to set the context is shown no work at all, at
    # exactly the hour §5.1a(iv) exists for. That is worse than a
    # mis-sorted queue, and it would look like a quiet morning.
    #
    # `order.py`'s nineteen witnesses cannot see this: they set the GUC
    # once in `setUpClass` to the same tenant they pass as the parameter,
    # so they are structurally incapable of telling parameter-filtering
    # from GUC-filtering. `1b0dce6` called them "the proof the extraction
    # is faithful"; they are proof on every axis except the one it
    # changed. So the divergence is refused HERE, loudly, rather than
    # answered with silence.
    # **THIS CARRIED ITS OWN COPY OF THE LAW AND A DOOR FOUND IT.** With
    # the GUC UNSET this said "the session context is None" — verbatim
    # the message `packages/spine/tenancy.py` was built to replace,
    # because a message about a tenant called None does not tell an
    # operator which SETTING to fix. The reasoning above is unchanged
    # and still right; only the refusal is shared now, so there is ONE
    # of it. An empty triage queue still reads as a quiet morning.
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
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
