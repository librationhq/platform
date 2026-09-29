# AMENDMENT 1 to the plan for the SMS distress card — written by the orchestrator on door 4687's refusal, for that door's re-judgment (2026-09-30)

*The plan is investigator 4683's (`PLAN.md`, beside this file). Door 4687 REFUSED it on one blocking finding, B1, and gave seven advisories. This amendment is the orchestrator's own text: the cure the door specified is one witness card and one σ, a change too small to send back to the planner, and the orchestrator says so. It is not the orchestrator's to judge: door 4687 re-judges the plan AS AMENDED. Where this amendment and the plan disagree, the amendment governs; everything in the plan that the amendment does not name stands.*

## 1. B1 cured — the clause that makes this "a danger word" gets its witness
**W2 gains a fourth card.** Its construction becomes four cards on one isolated campus:
- (a) a real SMS text that names a danger, through the webhook — `engaged`;
- (b) the mixed card (one `member_sms` report and one `member_web` report), direct fixture;
- (c) the report-less `engaged` card, direct fixture;
- **(d) an ordinary SMS text that names NO danger, through the real webhook** (`POST /webhooks/sms/inbound`, a fictional `+1555015x` number, a body such as "The fictional study lamp needs a new shade <label>"). The witness reads the card's overlay from the store and asserts it is `none` before the beat — so that a fixture which accidentally tripped the wire fails as a fixture, by name, and not as the witness.

**W2's failure mode, restated:** the arm takes a card it must not — a web card that may still render, a mixed card, a report-less card, **or an ordinary text that named no danger** — and makes of it a permanent emergency obligation with an immediate page.

**W2's assertion is unchanged in form:** after one beat, the set of card ids in `spine.emergency_handoffs` for the tenant equals `{a}`. **First red before the build, unchanged:** `set() != {a}`.

**W2's σ's are now three, each one hunk of the arm:**
- σ1 drops `NOT EXISTS(… r.source_channel<>'member_sms')` → (b) is taken → red;
- σ2 drops `EXISTS(… r.source_channel='member_sms')` → (c) is taken → red;
- **σ4 drops `AND c.overlay='engaged'` → (d) is taken → red.** Door 4687 measured that this sabotage leaves W1, W2 (as first planned), W3 and journey 1 all green; with card (d) it bites.

**Renumbering, so no two things share a name:** the plan's σ3 (W3's, the `NOT EXISTS emergency_handoffs` clause) keeps its number; σ4 is the new one. The maker's σ table therefore has five rows: W1's σ, σ1, σ2, σ3, σ4.

## 2. Corrections to the plan's text that a maker would otherwise build wrong
- **W1, leg 11** reads `spine.delivery_projections`, not `spine.deliveries` (migration 0070 dropped that table at :139; door 4687 measured `UndefinedTable`). The leg's meaning is unchanged: nothing was sent — no attempt, no permit, no delivery row for the campus.
- **The sketch's indentation** is `sweep`'s own: the loop's `for` at four spaces and its body at eight. The saved sketch's two and six will not parse.
- **The new class sets `cls.api`** beside `db_util.start_db()`: `cls.api = importlib.import_module('packages.spine.api.app')` — `gh.handoff_fixture` reads `case.api.app`.
- **Anchors drift.** `BEAT_SECONDS` is `worker.py:343` at the integrated tip; the legacy SMS fixture test is `test_governed_handoff.py:1818` and its `member_sms` literal `:1823`. The maker re-greps every anchor before using it and says so.

## 3. The orchestrator's decisions, as now fixed (they were provisional; the door agreed with seven and disagreed with one)
- **D1, D2, D4, D5, D7, D8:** the plan's FIRST recommendation, as the door agrees.
- **D3:** FIRST — no re-read of the predicate under the card lock; `_discover` is reused. The `ponytail:` comment says BOTH things the door asks: *why* it is safe (no product path changes a card's reports or moves an SMS-only card's overlay, and the guard derives every recorded value under the card lock, so even a mis-nomination is recorded truthfully) and *when* it must be revisited (a merge performer — ledger row G-A15-a).
- **D6: FIRST — the door's judgment is adopted over the orchestrator's provisional SECOND.** C-W3's docstring (`packages/spine/tests/test_governed_handoff.py`, `GovernedHandoffCutCDiscoveryAndLadder`, near :3485 and :3489) is amended in two places to say that its failure mode and its leg (d) are about a WEB card that may still render. No assertion changes. The reason is the door's: after this unit the docstring as written would be false for an SMS card, and a false witness docstring is a defect this campaign has paid landings for. It moves no check's teeth, so it is not entered in the checker-change register; the unit's one ordinary door reads it.
- **One addition the orchestrator makes to the unit, from PR-127:** the same docstring the unit already amends (`sweep`'s) has two definitions that door 4678 found not true as written. The unit corrects both, in words only, no count's code moved: `recovered` counts the lookups appended by pass 3's FIRST TWO arms (expired claims and reconcile rows) — the restoration arm's own lookup is appended and counted in no key; `held.drift` counts a row refused `eh_entry_authority`/`eh_entry_claim`, or whose authority moved, ONLY when the re-read under the locks finds no guard reason — with a reason the row is manualized and counted in `manual`.

## 4. What the founder is told, corrected — none of it is built by this unit
- **S1, the bound.** The plan's "at most 20 SMS-distress pages per rolling 60 s per tenant" is the intake's admission rate: it bounds CARDS, and so the long-run average. It does not bound pages. Pass 5 is unbounded and pass 1b discovers twenty per sweep, so a backlog pages twenty per beat (forty per sixty seconds at the thirty-second beat); and **episodes that accumulated while no on-call contact was configured are ALL paged in the one beat after a contact is configured** — the door measured 25 in 0.18 s. Because an SMS distress episode cannot close until FF-8 is ruled, "accumulated" means every SMS distress card ever texted on that campus. S1's option (b), a cap on discoveries per sweep, does not bound that burst. The open list is oldest-first with a default limit of fifty, and these episodes never leave it: new emergencies sink below old ones.
- **§0.2's detail.** "No human is told by push that a person in danger texted" stands. The sentence after it is corrected: the incumbent page organ can page, after hours, for any of FOUR task kinds on such a card (`notice_draft`, from about thirty minutes for an urgent draft; `card_waiting_<base>`; `assignment_ack`; `card_waiting_owner_assigned`). None of them names danger.
- **S3, extended.** A reserved word inside a longer text is worse off than a bare one: "SOS 911" is not a whole-body keyword and trips no wire, so it gets neither the redirect-first reply nor a hold — only the standing line at the end of the ordinary reply.
- **FF-8 gains option E — the canon-preserving one.** A named human records their OWN contact attempt (a call-back, say), moving the overlay `engaged → contact_attempted` by a human act; the incumbent confirmation route and its compare-and-swap then apply unchanged, and the architecture's enumerated order is kept. Its cost is a human-act route and possibly one surface word, which is his vocabulary. The plan's recommendations (first A, second C) are left as the planner wrote them; the hand brings all five options to him.
- **The web analogue, named.** A WEB tripwire card whose render callback never arrives also sits `engaged`, unpaged, forever (contract 4650 §1's exclusion; the queued-web half of G-A4-a, behind a hold). After this unit the person who texted is seen by a human on call and that web reporter is not. "Seen by no one on call" is closed for one door and open for the other, and the record says so.
- **A residual the refusal surfaces, recorded as E-25:** the open list's oldest-first order and its limit of fifty, once unclosable episodes accumulate.

## 5. The cut, as amended
Unchanged from the plan's §8 except: the base is the integrated tip (`276fde735d2e0a0aef960a2f956c703a3ca380c2` on W2's branch, or a later integrated tip the orchestrator names in the maker's brief); commit A holds W1, W2 (four cards) and W3, red at their named first assertions, **and C-W3's two docstring lines**; commit B holds the arm, the loop, the comment, and `sweep`'s docstring (the pass list, the `discovered` definition, and the two corrected definitions of §3); the σ runs are five.
