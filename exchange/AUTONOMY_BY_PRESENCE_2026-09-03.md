# Autonomy by presence — the hand's reasoning and recommendations for the founder, 2026-09-03

*Written at the founder's request under C3 of the letter interview: "what I have is just a rough idea, but I want you to reason deeply and let me know how we can make a practical platform around this idea … I'm not giving you my final input." This is a memo for a conversation, not a ruling. Nothing here changes the build until he rules; the forks are listed at the end.*

## 1. His idea, restated exactly, and the objection it answers

His idea: the machine is MORE restrained when a named human is at the desk (say 9 a.m. to 6 p.m.) and MORE autonomous when no one is there to approve; it does not wait for a third person who is not there; but escalation to a human being remains, always. The objection it answers is C3's: that a human key on every gravest act makes the machine's safety exactly as good as its least attentive operator at 3 a.m. The idea's answer is that the key-holder is not a constant; the machine's leash reads off who is actually present and what the act costs if wrong, so that at 3 a.m. the machine does not stand still behind an empty chair.

The record already holds most of the pieces, each ruled separately:
- Book II 1.4's fourth guarantee, *stale-silence escalation*: approval delay cannot become a quiet veto; guidance blocked beyond the policy SLA forces a visible, logged escalation. The M2 stale wall FIRED on that rule (Book V, per `evals/records/door-m2-the-clock-2026-08-27.md`).
- Book IV F-P11 (D-080, *whose legs at 3 a.m.*): the pilot campus's existing duty structure owns the console in their hours; the founder is the named escalation.
- Engineering E8.14: *stakes, not difficulty, sets the leash*; E19.5: the queue is never idle and the human is a checkpoint, not a bottleneck; E11.2: worst-night drills, degrading toward human review, never toward silent failure.
- The Vision: judgments are made *within the authority and bounds we publish*; every judgment of a person is appealable to a named human; guidance to the affected is never disabled (*no silent suffering*); nothing stands between a person and 911; and *presumed is never shown as confirmed*.

What the record does NOT hold is the joint: a published authority that varies with presence, a way to measure presence, and the organ that reviews what the machine did alone. That joint is this memo.

## 2. The first principle: presence is measured, never assumed

A schedule says someone should be there. It does not say someone is. If the machine reads its leash off the calendar, it will wait at 2 p.m. on a holiday behind a chair that is empty, and act alone at 7 p.m. while the operator is still at the desk. Both are the same error the covenant names first: a presumed state shown as confirmed. So the leash reads off CONFIRMED presence, which the machine can measure:

- **ATTENDED**: a named operator has taken the watch (an explicit act on the console) and is answering within the acknowledgment SLA. Presence is proven by acks, continuously; a watch with no ack for longer than the SLA decays out of ATTENDED on its own.
- **REACHABLE**: no one is at the desk, but a named on-call human is seated for this hour and has answered a page within the page deadline the last time one was sent. The machine acts provisionally and the human ratifies or overrules within the window.
- **UNATTENDED**: no one is named for this hour, or the named one did not answer the page by the deadline. The machine holds the campus alone under the unattended authority, and the chain continues outward: the campus's external fallback (its dispatch, security contractor, or 911 as the campus ratified at seating) and Libration's own named escalation (F-P11: the founder today).

A schedule sets expectations and staffs the chain; it never sets the mode. The mode is a fact with a witness, like every other fact we show.

## 3. The second principle: what varies with presence, and what never does

Presence must change the KEY-HOLDER and the DEADLINE. It must never change the CHAIN.

Never varies (the floor and the ceiling, both published):
- Guidance to the affected person never waits on presence (Book II's *no silent suffering*). Routing and notifying the responder never wait. The person's exit (911, the campus number) is in every notice in every mode.
- The judgment ceiling does not move at night. The machine gains no wider power over a person because no one is watching; the surveillance refusal, the reporter shield, and appeal to a named human hold at 3 a.m. exactly as at noon. Autonomy at night is autonomy to ACT for the person, never to JUDGE the person more freely.
- Every act is recorded with its reason, its mode, and who held the key, and every unattended act is provisional until a named human reviews it (§5).

Varies with presence (per act-class, a row in a published matrix):
- ATTENDED: the machine prepares, the operator confirms the second-key acts; the machine acts alone on the first-key acts (understand, route, notify, guide) as it does today.
- REACHABLE: the machine acts on the first-key acts, pages the on-call for second-key acts, and after the page deadline takes the PRE-RATIFIED DEFAULT for that act-class, logged as taken-on-deadline.
- UNATTENDED: the machine takes the pre-ratified default immediately, wakes the named escalation, and the act enters the morning review as provisional.

The pre-ratified default is the heart of it. For each second-key act it is one of three things the campus ratified at seating and Libration published: ACT (the default is the act itself, e.g. send the wider notice), HOLD-AND-ESCALATE-OUTWARD (the machine does not take the act; it hands the matter to the external fallback and tells the person what to do now), or NEVER (the act is not available without a human key in any mode; the default is the outward hand-off). The gravest class, a judgment of a person, is NEVER in every mode: the machine never becomes the judge because the judge went home.

## 4. The matrix as the deliverable (data, not prose)

`authority_matrix` is a ratified, versioned table: act_class × presence_state → {key_holder, deadline, default}. It is published to the campus (seating), read by the route and notice organs at act time, and the mode it read is written into the act's record. A change to the matrix is a ratification event, never a config edit. The corpus gains a presence dimension: every case that touches a second-key act runs in all three states, and its expected answer names the mode. (This is one of C4's gaps; the research sub-agent is told nothing of this memo, so its independent gap table is a check on it.)

Act classes, first cut, in stakes order (his list to amend):
1. understand + route + notify the responder — first key, all modes.
2. guide the affected person — first key, all modes, never gated.
3. contact the reporter (ride-back, disposition) — first key; unattended lengthens nothing for the person.
4. widen the audience of a notice (a floor, a building, the campus) — second key; default per seating; UNATTENDED default for a crisis-class report is ACT for the floor and HOLD-AND-ESCALATE-OUTWARD beyond it, until he rules otherwise.
5. an instruction that moves people (evacuate, shelter, avoid) — second key; the default is the campus's ratified script for that class or HOLD-AND-ESCALATE-OUTWARD.
6. an outward call on the machine's own initiative (dispatch, 911) — second key; today the machine hands the person the number and never calls; this is the fork with the gravest second-order consequences (§7, fork 1).
7. verify, close, and the 72-hour window — first key by the resolve track as built; presence only changes who is named on the escalation when the window lapses.
8. any judgment of a person — NEVER; a human key in every mode; appealable; recorded.

## 5. The morning review: autonomy at night is ratified in the morning

Every act the machine took without a confirmed human key is provisional. It stands (the person was told; the responder was sent), but it is not finished until a named human reviews it against the record: ratify, or overrule and tell the person first (the confession the Vision owes). The review has a due-by; an unreviewed unattended act past its SLA escalates exactly as the stale wall does, so "no one looked" is impossible to hide. The morning review is where the campus and Libration learn (C1's learning lane): each overruled act is a proposal for the matrix or the corpus, with its evidence.

## 6. The organs, in landing order (each one doored arc; each an escalation with its restraint in the same breath)

1. **The presence ledger and the page.** A `watch` table (who, since, last ack, mode), the console's take-the-watch and ack acts, the page organ (page → ack within deadline → else next in chain → the chain's end is always an external fallback; a chain that ends in nobody is refused at seating). Restraint: the mode is computed from acks and pages only; the schedule is advisory.
2. **The matrix and the unattended act record.** The table, its ratification path, the read at act time, the mode written into every act record, the pre-ratified defaults, the wake of the named escalation. Restraint: the judgment ceiling is a constant row (NEVER) the matrix cannot override; a migration constraint, not a convention.
3. **The morning review and its wall.** The queue of provisional acts with due-bys, the ratify/overrule acts, the person-first confession on overrule, the wall that escalates the unreviewed. Restraint: nothing closes while a provisional act is unreviewed.
4. **The drills and the corpus dimension.** Worst-night drills run in each mode (E11.2); the corpus gains the presence axis; the seating's DEPLOY sheets gain a presence section (his, at seating v0).

What the person sees: the notice always tells the truth about presence. Not "a person has seen your report" when it was only routed; "your report is with the campus's on-call, who answers within N minutes; here is what to do now; here is the number." Presumed and confirmed, applied to people as well as deliveries.

## 7. Recommendations

**FIRST (recommended): the three-state, measured-presence matrix with pre-ratified defaults, an external fallback at every chain's end, and the morning review**, landed as the four arcs above. Reasoning: it answers C3's objection in its own terms (the leash is no longer the operator's attentiveness; it is the published matrix plus a chain that never ends in nobody); it keeps the covenant's chain constant while moving only who holds the key and how long the machine waits; it measures presence instead of presuming it; it turns every unattended act into a reviewed, learnable record; and it is data, so a campus can be seated on it without new code. Cost: four arcs, a migration for the watch and act tables, the corpus grows by a dimension, and a seating section he must ratify per campus.

**SECOND: two states by schedule (office hours / after hours) with the same defaults and fallback.** Reasoning for it: simplest to explain to a campus, cheapest to build (one arc), and closest to his words as spoken. Reasoning against, which is why it is second: it presumes presence from a calendar, so it fails the covenant's first honesty exactly where it matters (the holiday afternoon; the operator who stayed late), and it has no ack signal, so it cannot tell the difference between a watched desk and an empty one. If he chooses it, the memo asks that the notice never claim a human is present, since the machine would not know.

Not recommended: making the machine more restrained at night (waiting for a human who is not there) — the quiet veto by another name; or a single always-autonomous mode — the judge with no key.

## 8. His forks (nothing in §3–§6 lands until these are ruled)

1. **The outward call.** May the machine, unattended, on a crisis-class report, call the campus's dispatch or 911 itself, rather than only hand the person the number? Options: (A) never, by machine; the chain hands to a human who calls; (B) yes, for the ratified crisis classes, with the call recorded and the person told. Recommendation: (A) for the pilot, (B) as a seated option a campus may ratify later; the harm of a false machine-initiated 911 call to a person's home is the "judge no one answers for" in another costume.
2. **The deadlines.** The ack SLA that keeps ATTENDED, the page deadline that keeps REACHABLE: provisional settings like D-15/D-16, replaced by the campus's at seating. Recommendation: ack 10 minutes, page 15 minutes, as placeholders marked PROVISIONAL.
3. **Who may widen or narrow the defaults.** Is the matrix's ACT/HOLD/NEVER per act-class the campus's to set at seating within a floor Libration publishes, or Libration's alone? Recommendation: the campus sets rows 4–6 within the floor; rows 1–3 and 8 are the floor and ceiling, not negotiable (the covenant's *those three are not features a buyer negotiates*).
4. **Does REACHABLE count as attended for the second key?** Recommendation: no; a paged human who answered is a key-holder for that act, not a watch; ATTENDED requires the watch taken on the console.
5. **The morning reviewer.** The campus's operator, or Libration's named escalation, or both in order? Recommendation: the campus's operator first, Libration's named escalation as the wall's escalation target.
6. **Whether this memo's matrix enters the seating v0 now** (a presence section in the seating drafts he ratified as v0) or waits for the organs. Recommendation: enter the section now as provisional text, so the campus conversation starts with the truth about nights.

## 9. What I could get wrong here

I have not driven the code for this memo; the citations are to the ratified books and Engineering by name, read at cb2add6, and to Book V's account of the stale wall, not to the organs' code. Whether today's escalation organ (`packages/spine/escalation.py`, per Book V) can carry the page chain or needs a new organ is a maker's finding, not mine. The act-class list is a first cut and will be wrong in its boundaries somewhere; that is why it is data he amends, not code he waits on.
