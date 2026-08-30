# HOLDS_LANE_SENTENCES_FOR_RATIFICATION — what holds a card open, for your hand

*The sixth sentence sitting in the A43/A44/A45 shape, beside
`sheets/SENTENCES_FOR_RATIFICATION_2026-08-29.md`. The drafting is mine; the
sitting is short. Written 2026-08-30, the same night THE LAST MILE · arc 1
landed and a door read it.*

**What this sheet is.** Every build-authored HUMAN sentence on ONE new live
operator surface no sitting has ever ruled: `web/src/console/Holds.tsx` —
**what holds this card open**, and the four acts that let a named human
release each hold. **Measured string by string from the component, every
branch: 47 rows.** Two atoms are excluded as already yours by the drawing
(§7). Zero placeholders exist on this surface — every input carries a label,
so nothing hides in an attribute the tables below do not show.

**Why the surface exists, in `console_api.py`'s own words:** *"No emergency
card in this platform's history has ever reached a terminal."*
`statespec/model.py::terminals_unblocked` has four clauses, every one of them
had a performer somewhere and a button nowhere, and until this lane there was
no surface that could even NAME which clause held a card. The words below are
what an operator reads at the moment they decide whether a campus still owes
somebody a notice.

---

## WHY THIS SHEET EXISTS AT ALL — the process finding, said first

**Nothing forced it.** `Holds.tsx` sits OUTSIDE
`packages/spine/tests/test_console_panel_sentences.py`'s four guarded
surfaces (`CaseRoom.tsx` · `Quarantine.tsx` · `Escalations.tsx` ·
`ConsoleShell.tsx`). No tooth reds on an unratified sentence here. The
component's own flag block promised instead that *"the arc report lists every
one of them for his hand"* — and an arc report is not a document your hand
can reach: the Storm / quarantine / dispatch precedent landed its candidates
on repo SHEETS, and a repo-wide grep for these strings returned `Holds.tsx`
and nothing else.

**The door was right about what that cost.** Four of the sentences on this
screen were FALSE, and the sheet is exactly where they would have been
caught — because writing a sentence out beside the column *"what a wrong word
costs at 2 AM"* IS that review. Three of the four are in §0, cured before
your eyes ever met them, with their old words struck. The build wrote this
sheet because the door was right, not because a guard demanded it.

**The cite when you rule: `A48-RAT <date>`.** A43 → A44 → A45 → A46 (the
prompts sitting) are taken, and A47 is claimed by the 2026-08-29 sheet
(Storm + the dispatcher lane), which is still out for your mark. A48 is next.

---

## READ ME FAST — the 20-minute path

1. **§0 — the four that were false.** Four sentences, old and new side by
   side. Not a proposal; a correction already landed. Read them to judge
   whether the REPLACEMENTS are true, which is the only open question.
2. **The starred rows.** The sharp edges: A-2 · A-4 · D-1 · D-2 · D-3 ·
   D-4 · D-8 · D-9 · C-3 · E-2 · E-6 · F-6. Each star's note says what a
   wrong word costs at 2 AM.
3. **§8 — the one lexicon item**, which is an A35 question, not a sentence
   of mine: `event:protect.obligation_discharged` is `null` in
   `lexicon.ts` and reaches the Ledger for the FIRST time with this arc.
4. **§9's five class marks** — five strokes cover all 47 rows; name any row
   beside your mark to carve it out.

Everything else is *unchanged, for your cite* in the A43 sense: already the
calm register, listed so the authority becomes yours, not to be churned.

---

## THE LAW OF THIS SHEET — A43's, unchanged

1. **Every candidate is mine, not yours.** `BUILD_AUTHORED` chrome in your
   drawn grammar, not wire words — R8's lexicon has no registry to derive a
   domain from here, so `lexicon.ts` cannot host them.
2. **Your word replaces mine wherever you touch it.** Strike (**S**),
   rewrite (**R**), ratify (**✓**) — all three are answers.
3. **An untouched row keeps rendering exactly as it is, still marked** —
   silence cannot make a button lose its label. A strike on a load-bearing
   slot (a hold label, an accountability small, a reason-well label, a
   weight-note) owes a replacement, and I will ask for one rather than ship
   a bare atom.
4. **Where the live sentence is already right, my candidate is the live
   sentence** — all 47 rows are that. There is no row on this sheet I am
   asking you not to bless, because the four I could not defend were
   replaced before the sheet was written rather than put to you as-was.
5. **A ruling that is not a wording gets flagged, not guessed.** Cites below
   are by component, slot and quoted string — never by line number.
6. Fictional register only. No candidate names a real person, place or
   institution. **And a standing property of this surface: no sentence here
   claims a person was told anything.** The read touches ids, slot indices,
   machine state words and timestamps; the people live in
   `delivery_projections`, which it never opens.

---

## §0 · THE FOUR THAT WERE FALSE — cured before your eyes met them

These four shipped in the arc's first cut, stood for a few hours, were named
by the door that drove the lane, and were REPLACED IN PLACE rather than
struck-and-appended — because they were hours old and had not landed, and a
false sentence about people is not an argument worth preserving on a screen.
The old words are kept HERE, which is where the record of them belongs.

### 0.1 · The notice row said the system knew about a person

| | |
|---|---|
| **was** | ~~`people are reading this notice now`~~ |
| **is** | `this notice's dispatch is live` |
| **where** | `NoticeRow`, `.escmeta` — a notice at `notice_active` |
| **why it was false** | The read knows `spine.notices.state`, a dispatch-machinery row state. It does not know that one person opened anything. `console/holds.py`'s own header forbids exactly this: *"an audience is a SLOT and a notice is a DRAFT: the people behind them live in `delivery_projections`, which this read never touches."* |

### 0.2 · The audience row contradicted the notice row about the same people

| | |
|---|---|
| **was** | ~~` · this campus has not told these people and has not said why not`~~ — on EVERY unserved slot, including one with a live notice standing to it |
| **is** | ` · a notice on this slot has not finished — the record does not yet say these people were reached, and it does not say they were not. There is nothing to excuse while a notice is standing: end the notice below, and this row ends with it` — and the discharge ceremony is WITHHELD in that state |
| **where** | `AudienceRow`, `.escmeta` — an `unserved` slot carrying an in-flight notice |
| **why it was false** | An audience row goes `unserved → served` only when a notice reaches its honest lifecycle end, so for the whole live window the column still reads `unserved` while a notice is standing to those very people. That is the NORMAL mid-incident card. The old sentence rendered four inches above the notice row saying its dispatch was live, with `Hold to discharge the obligation` immediately beneath it — **and at 2 AM the operator who believes "we never told them" reaches for the adjacent button.** The store now refuses that act (`protect.py`'s CAS carries an in-flight predicate), but a refusal an operator earns by pressing the wrong button is a worse surface, not a fixed one. |

### 0.3 · The overlay row told an operator to walk away

| | |
|---|---|
| **was** | ~~`…this row clears when the member surface records the attempt.`~~ |
| **is** | `…this row will offer its act once the member surface records the attempt.` |
| **where** | `OverlayRow`, `.escmeta` — overlay `engaged` |
| **why it was false** | `OVERLAY_LIVE` is `{engaged, contact_attempted}`. When the member surface records the attempt, `engaged → contact_attempted` — still live. The row does NOT clear; it grows a button. An operator reading the old words concludes there is nothing to do here and leaves — the exact abandonment this lane was built to end. |

### 0.4 · The clock act leaked a promise the screen disclaims

| | |
|---|---|
| **was** | ~~`the task keeps your name and your sentence — the card clears only when its last open clock closes`~~ |
| **is** | `the task keeps your name and your sentence` |
| **where** | `TaskRow`, the `.wmeta` beside `Hold to answer the clock` |
| **why it was false** | Strictly a NECESSARY condition; at 2 AM it reads as a SUFFICIENT one. `Holds.tsx`'s own header says *"IT REPORTS, IT DOES NOT PROMISE"*, and what the record will hold is complete without the clause. |

**The one sentence I most want your eye on** is 0.2's replacement — it is the
longest new sentence on the screen and it carries the whole of the
correction: it must say that the record is SILENT about these people without
implying either that they were reached or that they were abandoned, and it
must point one row down without becoming an instruction the surface cannot
keep.

______________________________________________________________________

---

## §1 · THE READ, THE CALM AND THE ADMISSIONS — 7 rows

**What a wrong word costs here:** this surface answers *why will this card
not close* at the hour a card is refusing to close. A false calm reports a
broken read as good news about an emergency card; a refusal that names
nothing leaves an operator with a wall.

| # | ★ | The sentence, verbatim | Where (component · trigger) | Class | Note |
|---|---|---|---|---|---|
| **A-1** | | `What holds this card open` | `<section aria-label>` — on all branches; the surface's NAME to a screen-reader user | calm | A43 row 14's precedent: the name deserves your eye precisely because a sighted reader never sees it. |
| **A-2** | ★ | `Nothing holds this card open — no emergency hold, no obligation outstanding, no notice in flight, no clock waiting.` | `Holds`, `.esccalm` — ONLY on a successful read with the overlay clear AND all three arrays empty | calm | §7.1's best state, and the gravest sentence on the sheet to get wrong: a false calm about an emergency card. As gated it is true, and it deliberately claims NOTHING about whether an act exists to close the card — of the six terminal-committing actions the statespec declares, exactly one has a production caller. |
| **A-3** | | `what holds this card open could not be read` | `Holds`, `.escrefused` bold LEAD — any failed read; the tail after the dash is the server's own sentence or A-5/A-6 | refusal | §7.3 / DON'T 2 — the amber admission, never the calm. An unreadable card reported as free would be the false calm the covenant refuses. |
| **A-4** | ★ | `no operator is signed in — what holds a card open answers only to a witnessed seat` | the fetch handler — 401, an ORDINARY answer on this gated read | refusal | Says what to DO, in the surface's own words. This read is gated because it was born beside its acts; a signed-out browser meets this sentence, not a blank. |
| **A-5** | | `the read failed ({status})` | the fetch handler — a non-OK response carrying no `detail` | refusal | A43 §2.4's fallback family, near-unreachable (a proxy page, a 502). Rule with the class. |
| **A-6** | | `the read answered with no record` | the fetch handler — a 200 whose body is not the whole four-clause contract | refusal | The falsy-200 admission, the siblings' exact words. |
| **A-7** | | `the act was refused ({status})` | `post()` — an act's non-OK response carrying no string `detail` | refusal | The ACT-side fallback. The server's own sentence is rendered whole (§7.3) whenever there is one; this is what stands when a response carries no sentence at all. |

---

## §2 · THE FOUR GROUP HEADERS — 4 rows

**What a wrong word costs here:** each header is a COUNT with its basis
(DON'T 5), and each names a class of obligation. A header that overstates
turns a bookkeeping row into an alarm; one that understates hides a hold.

| # | ★ | The sentence, verbatim | Where (component · trigger) | Class | Note |
|---|---|---|---|---|---|
| **B-1** | | `emergency hold · blocks every terminal` | `.escwhat` — the overlay card, rendered only when the read's own `live_overlays` contains this card's overlay | count | The one card in the AMBER attention register. The claim is the statespec's (§5.9), not this surface's, and it is exact: the overlay clause gates every terminal transition. |
| **B-2** | | `{n} audience(s) still owed a notice` | `.escwhat` — any `unserved` slot | count | The count carries its basis. "Still owed" is the discharge law's own frame (D-059): the obligation stands until a notice serves it or a named human excuses it. |
| **B-3** | | `{n} notice(s) in flight` | `.escwhat` — any notice in `NOTICE_IN_FLIGHT` | count | "In flight" is §5.9's own phrase for the dispatch machinery being live, and it is the machine's fact, never a person's. |
| **B-4** | | `{n} escalation(s) unanswered` | `.escwhat` — any open escalation task on this card | count | Floor 4's quiet veto. "Unanswered" is the record's word: the task carries no `resolved_at`. |

---

## §3 · HOLD 1 · THE EMERGENCY OVERLAY — 9 rows

**What a wrong word costs here:** this is the hold that stands when a person
in danger was routed to an emergency channel. The act is an
ACKNOWLEDGMENT — that the person reached the channel — and it must never
read as a claim that anyone answered them.

| # | ★ | The sentence, verbatim | Where (component · trigger) | Class | Note |
|---|---|---|---|---|---|
| **C-1** | | `emergency overlay · the hold is live` | `OverlayRow` `.esckick`, the `.high` warn voice | urgent | The only loud ink on the screen, gated on the RECORD's own axis. Attention, never alarm (§2.3). |
| **C-2** | | `the deflection was rendered — a named human confirms the person reached the emergency channel` | `.escmeta` — overlay `contact_attempted` | calm | Verified against `triage/release.py::confirm_handoff`'s CAS, which admits only this one state. |
| **C-3** | ★ | `the deflection has not been rendered to the person yet. Nothing here can confirm a handoff that has not been attempted; this row will offer its act once the member surface records the attempt.` | `.escmeta` — overlay `engaged`; **no ceremony renders** | calm | **§0.3's replacement.** The two states with no human act say so rather than offering a button `confirm_handoff` would refuse. The corrected clause promises an OFFER, not a clearing — the row stays a hold either way, and an operator must not be sent away by it. |
| **C-4** | | `How you know the person was handed off, in your words` | the reason well's label | ceremony | The A43 ask-class shape. |
| **C-5** | | `Hold to confirm the handoff` | the hold button | ceremony | |
| **C-6** | | `confirmed by {name} · reason required · sealed` | the `.fill small` accountability line | ceremony | `{name}` is the session's seat from the signed cookie; nothing on this surface can name a different one. Verified: the act seals `redirect.handoff_confirmed` as a human act. |
| **C-7** | | `The emergency hold releases.` | the `.wnote` bold LEAD | ceremony | What the record will do, stated before the hold begins. |
| **C-8** | | `your acknowledgment that the person reached the channel — never a claim that anyone answered them` | the `.wmeta` | ceremony | The T1 line drawn explicitly, in the one place on this screen where a human is closest to asserting something about a person. |
| **C-9** | | `Sign in to confirm this handoff` | the `.unsigned` imperative — no seat | refusal | DON'T 11's ruled class: the drawn lead clause, then one imperative naming the act being withheld. |

---

## §4 · HOLD 2 · THE OBLIGATION — 10 rows

**What a wrong word costs here — the sharpest section on the sheet.** This
act writes a PERMANENT, IMMUTABLE record that a campus ruled a group of
people need not be told something, sealed with a named human's name, into an
append-only chain. There is no un-doing it. Every sentence beside the button
has to be true about people the system deliberately cannot see, and the state
word the row prints (`unserved`) means two different things depending on
whether a notice is standing.

| # | ★ | The sentence, verbatim | Where (component · trigger) | Class | Note |
|---|---|---|---|---|---|
| **D-1** | ★ | `obligation · a notice is still owed` | `AudienceRow` `.esckick` — an `unserved` slot with NO in-flight notice on it | urgent | Quiet ink; the duty is real and nothing is in motion about it. |
| **D-2** | ★ | `obligation · a notice is standing to these people` | `AudienceRow` `.esckick` — an `unserved` slot WITH an in-flight notice on it | urgent | **New with §0.2's cure.** Names the live window in the machine's own terms without claiming anybody read anything. |
| **D-3** | ★ | `status {status} · this campus has not told these people and has not said why not` | `.escmeta` — the no-notice branch; `{status}` is the wire's word in the mono face | calm | True exactly where it renders now: the slot is `unserved`, no notice is in flight on it, and `discharge_reason` is null. It was NOT true on the other branch, which is §0.2. |
| **D-4** | ★ | `status {status} · a notice on this slot has not finished — the record does not yet say these people were reached, and it does not say they were not. There is nothing to excuse while a notice is standing: end the notice below, and this row ends with it` | `.escmeta` — the live-notice branch; **no ceremony renders** | calm | **§0.2's replacement, and the row I most want your eye on.** It has to hold the record's silence open in both directions and point at the lawful act without promising an outcome. The final clause is verified against `notify/lifecycle.py::_end_notice`: resolving the notice runs the statespec's `_serve` write, which marks this audience `served` and removes the row. |
| **D-5** | | `Why these people are no longer owed a notice, in your words` | the reason well's label | ceremony | The whole of what this seal records, asked as a question. |
| **D-6** | | `Hold to discharge the obligation` | the hold button — the no-notice branch only | ceremony | |
| **D-7** | | `discharged by {name} · reason required · sealed` | the `.fill small` | ceremony | Verified: `protect.obligation_discharged` seals `{audience_ref, reason, ratified_by}` with `actor_type='human'` and folds clean into the permanent chain. |
| **D-8** | ★ | `This campus stops owing these people a notice.` | the `.wnote` bold LEAD | ceremony | The plainest statement of consequence on the screen, and it is exactly what the row will say forever. |
| **D-9** | ★ | `your ruling, sealed in your name, with your reason — never a record that anyone was told` | the `.wmeta` | ceremony | The T1 line again, load-bearing: §5.9's two endings are two different facts, and this one must never be readable as the other. |
| **D-10** | | `Sign in to discharge this obligation` | the `.unsigned` imperative — no seat | refusal | |

______________________________________________________________________

*(A line of its own for D-4, the sentence §0.2 replaced. Mark it here if you
want it worded differently; the class stroke at §9 covers it otherwise.)*

---

## §5 · HOLD 3 · THE LIVE NOTICE — 9 rows

**What a wrong word costs here:** the resolve is the act that most operators
will reach for, and it is the act the discharge row now points at. It ends a
notice AND its audience obligation in one transaction, and it withdraws
still-held delivery rows unsent. A word that overstates its reach would read
as a recall of something already delivered, which it is not.

| # | ★ | The sentence, verbatim | Where (component · trigger) | Class | Note |
|---|---|---|---|---|---|
| **E-1** | | `notice · still in flight` | `NoticeRow` `.esckick` | urgent | |
| **E-2** | ★ | `this notice's dispatch is live` | `.escmeta` — a notice at `notice_active` | calm | **§0.1's replacement.** The read's honest ceiling, stated as a ceiling: a row state, not a person. |
| **E-3** | | `this one is not ended here — an approved notice is recalled in the case-room, and one already dispatching is on the wire, where the honest answer is to wait` | `.escmeta` — `approved` or `dispatching`; **no ceremony renders** | calm | The other no-act state, saying which act owns it rather than offering one `_end_notice`'s `resolve` row would refuse. |
| **E-4** | | `Why the matter is over, in your words` | the reason well's label | ceremony | |
| **E-5** | | `Hold to resolve the notice` | the hold button — `notice_active` only | ceremony | The act D-4 points at. |
| **E-6** | ★ | `resolved by {name} · reason required · sealed` | the `.fill small` | ceremony | Verified: seals `notice.resolved` as a human act, and the same transaction marks the audience `served`. |
| **E-7** | | `The notice stops standing, and its audience ends with it.` | the `.wnote` bold LEAD | ceremony | Both halves verified at the store; the second half is the whole reason this act clears two holds. |
| **E-8** | | `held rows end unsent, with your reason on each — never a recall of anything already delivered` | the `.wmeta` | ceremony | Verified against 0077's `endpoint_suppressed` edge: `queued` rows end with the notice and carry the reason; `sending` rows are deliberately untouched, because the wire may already hold their bytes. |
| **E-9** | | `Sign in to resolve this notice` | the `.unsigned` imperative — no seat | refusal | |

---

## §6 · HOLD 4 · THE OPEN CLOCK — 8 rows

**What a wrong word costs here:** floor 4's quiet veto. The sweep noticed
silence on this card, and a named human must answer it rather than bury it by
closing the card over it.

| # | ★ | The sentence, verbatim | Where (component · trigger) | Class | Note |
|---|---|---|---|---|---|
| **F-1** | | `escalation · the clock noticed silence` | `TaskRow` `.esckick` | urgent | The sweep's own fact. `{kind}` beside it is the wire's word, raw. |
| **F-2** | | ` · open {age}` | `.escmeta` — the age in the mono face | count | `Escalations.tsx`'s coarse-rung helper, body-identical; only the word `open` is mine. |
| **F-3** | | `What you did about the silence, in your words` | the reason well's label | ceremony | |
| **F-4** | | `Hold to answer the clock` | the hold button | ceremony | |
| **F-5** | | `answered by {name} · reason required · sealed` | the `.fill small` | ceremony | Verified: `escalation.py::resolve_stale_task` records the name and the sentence and clears the card's `stale_pending` axis. |
| **F-6** | ★ | `This escalation stops waiting.` | the `.wnote` bold LEAD | ceremony | True of the TASK, and deliberately says nothing about the card. |
| **F-7** | | `the task keeps your name and your sentence` | the `.wmeta` | ceremony | **§0.4's replacement** — the promise clause is gone, and what the record will hold is complete without it. |
| **F-8** | | `Sign in to answer this clock` | the `.unsigned` imperative — no seat | refusal | |

---

## §7 · WHAT IS DELIBERATELY NOT A ROW HERE

**The two drawn atoms, which are yours by the drawing and take their `L`
cites at seating, not a ruling here:** the no-seat lead clause *"Asking is
free; acting signs your name."* (four instances) and the weight-note tail
*"The hold is the weight."* (four instances).

**Wire values in the machine voice:** the overlay word, the audience
`status`, the notice `state`, the escalation `kind`, every id, and `age()`'s
`3m/4h/2d`. The `·` joins.

**The server's own `detail` on any refusal**, rendered whole (§7.3, never
narrowed) — including `protect.py`'s new in-flight refusal, which an operator
will now meet if they reach the discharge from a stale screen:

> *"audience {n} has a notice in flight ({state}) — a discharge is the record
> that this campus never told these people and never will, and a notice is
> standing to them right now. RESOLVE THE NOTICE instead: its honest ending
> serves this audience and clears both holds in one act (§5.9's G-1 — a
> DISPATCHED audience receives a corrected final update; only an UN-SERVED
> one is discharged)."*

That sentence lives in `packages/spine/protect.py`, its surface is the wire,
and A43 §0.3's precedent keeps store-side sentences off a panel sheet. It is
named here rather than smuggled, and it is on the same docket the dispatcher
lane's seven API-side sentences sit on.

---

## §8 · THE ONE LEXICON ITEM — an A35 question, not a sentence of mine

`web/src/console/lexicon.ts` carries
`'event:protect.obligation_discharged': null`. In that file `null` is not a
gap, it is the flag: the sentence is absent and explicitly so, and the Ledger
renders the raw literal.

**What changed on 2026-08-30:** until this arc, `protect.obligation_discharged`
was ratified in 0002's closed table, given columns and a CHECK by 0003, and
performed by nothing at all — so the `null` cost nothing, because the literal
could never appear in any chain. **It now reaches the Ledger for the first
time**, sealed by a named human, on the act with the heaviest meaning on this
screen: a campus ruling that people need not be told.

This is your §11-A35 held list's question, not a sentence I may draft: what
the Ledger should SAY when this literal appears. Until you answer it the
Ledger renders `protect.obligation_discharged` raw, which is honest and
ugly. One line here settles it, or defers it knowingly.

______________________________________________________________________

---

## §9 · THE MARKS — five classes, one stroke each

Your mark. Strike (**S**) · rewrite (**R**) · ratify (**✓**). A class mark
rules every row of that class as listed; name any row (`A-n` / `B-n` / `C-n`
/ `D-n` / `E-n` / `F-n`) beside your mark to carve it out, and §10.2 says what
happens to a carved-out row. D-4 carries its own line at §4 and the A35 item
its own at §8; both are still covered by the class strokes below unless you
mark them separately.

**CALM** — A-1 · A-2 · C-2 · C-3 · D-3 · D-4 · E-2 · E-3
*(the true calm, the surface's name, the four record-fact body words, the
two no-act sentences)*

______________________________________________________________________

**COUNT** — B-1 · B-2 · B-3 · B-4 · F-2
*(every count carries its basis — DON'T 5)*

______________________________________________________________________

**URGENT** — C-1 · D-1 · D-2 · E-1 · F-1
*(attention, never alarm; every loud word gated on the record's own axis)*

______________________________________________________________________

**REFUSAL** — A-3 · A-4 · A-5 · A-6 · A-7 · C-9 · D-10 · E-9 · F-8
*(the amber admissions, the 401, the two fallback families, the four no-seat
atoms — A43 ruled the fallback family as one class; this stroke keeps that
shape)*

______________________________________________________________________

**CEREMONY** — C-4 through C-8 · D-5 through D-9 · E-4 through E-8 ·
F-3 through F-7
*(the four hold labels, the four accountability smalls, the four weight-note
leads, the four wmetas, the four well labels — every "sealed" verified
against the store that seals it)*

______________________________________________________________________

---

## §10 · WHAT HAPPENS WHEN THIS SHEET RETURNS

### 10.1 · On your mark — the seating

1. Every ratified sentence takes your cite **`A48-RAT <date>`** as a marker
   at the sentence in its surface file, under the guard's
   `<surface>:<slot>` key shape.
2. **The guard's surface list grows to include `Holds.tsx`.**
   `packages/spine/tests/test_console_panel_sentences.py` gains this
   sitting: `SITTINGS` takes the A48 row, `TABLE` takes these rows keyed
   per surface, and tooth 4's scan opens `Holds.tsx` whole beside the
   surfaces it already sweeps — its string-count control re-measured at the
   new tip, never estimated. The teeth that then pin these words by name:
   **tooth 1** (a sentence silently reworded goes red), **tooth 3** (the
   cite checked against §11's own A48 row, so it can never become a string
   a hand types), **tooth 4** (the next build-authored sentence on this
   surface reds instead of landing quietly). **That is the half that makes
   this sheet more than a one-time read** — without it, the next arc writes
   the next false sentence with nothing to catch it.
3. `design/console/DESIGN.md` §11 gains the **A48 register row** recording
   what the sitting settled, listing every ratified key — tooth 3's other
   half.
4. `Holds.tsx`'s flag block is brought level and marked ruled in the same
   act (the A43 F4 shape: a register that quietly falls behind is the class
   the guard exists to refuse).
5. The behavioural witnesses (`Holds.test.tsx`, 27 of them) keep proving the
   sentences RENDER; the guard is what proves they are YOURS.
6. `npm run gate` + the sharded oracle go green or nothing lands.

### 10.2 · On any STRIKE

The build re-words **that row only** and re-submits it — a one-row follow-on
page in this sheet's own shape, nothing else re-asked. Until your mark on the
replacement, the struck row keeps rendering, still marked `BUILD_AUTHORED`
(law 3), except that a struck load-bearing slot ships nothing new without
your word.

### 10.3 · What this sitting deliberately does not reach

`protect.py`'s in-flight refusal and the other store-side sentences (their
surface is the wire, §7); the `audience_ref`-carries-the-slot-index question,
which is `protect.py`'s own flagged item and is HIS, not settled by a
wording; the two structural holds this lane names in a comment and not on the
screen (the discharge law over `spine.audiences` and terminals-clean over
`spine.notices` have no DB constraint, which is a defect in the STORE and a
migration with a ruling attached). All named, none smuggled.

**APPENDED 2026-08-30 — one structural gap, named here because nowhere a
hand reads names it.** `packages/spine/tests/test_reason_visible.py`'s
`test_every_acting_panel_imports_the_shared_gate` HAND-LISTS four panels —
`Quarantine.tsx` · `CaseRoom.tsx` · `ConsoleShell.tsx` · `Escalations.tsx` —
and reaches neither `Holds.tsx`, this lane's own surface, nor
`Dispatch.tsx`. Both POST. **Both already satisfy the assertion**: each
imports `hasVisibleCharacter` from `'./reason'`, and the sibling
`test_no_panel_gates_on_trim` scans EVERY non-test `.tsx` under `web/src`
for the old `reason.trim()` spelling, so no surface can grow the drift back
unseen. The gap is therefore STRUCTURAL ONLY — a hand-list two lawful acting
panels have shipped past, the same shape as §11's own defect below and as
the `ACT_CLOCK_SITES` floor `test_console_design.py` cured this night — and
the two-line edit that closes it is GREEN ON ARRIVAL. It is not made here
because that file is another maker's live set tonight; it is owed the moment
that lane is free. Until now it existed only inside a door record, which is
not a place your hand reaches — which is why it is on the sheet.

---

## §11 · THE ARC'S OWN FOOTPRINT — ~~thirteen~~ **SIXTEEN** files, declared

The arc report declared TWELVE files touched and touched THIRTEEN. The
thirteenth is `packages/spine/tests/test_full_loop_rehearsal.py` (+16/−5), a
route-census correction whose content is honest and whose arithmetic is
right — but a maker who declares twelve owes the thirteenth. The full
footprint of THE LAST MILE · arc 1, so no later reader has to re-derive it:

**New (~~7~~ 6):** `packages/spine/protect.py` ·
`packages/spine/console/holds.py` ·
`packages/spine/tests/test_console_holds.py` ·
`web/src/console/Holds.tsx` · `web/src/console/Holds.test.tsx` ·
~~`sheets/THE_CONNECTION_TEST_FOR_RATIFICATION.md`~~ · **this sheet.**

**Changed (~~6~~ 10):** `packages/spine/api/console_api.py` ·
`packages/spine/notify/lifecycle.py` · `packages/spine/store/fold.py` ·
`packages/spine/tests/test_full_loop_rehearsal.py` ·
**`packages/spine/tests/test_console_design.py`** ·
**`packages/spine/tests/test_human_act_actor.py`** ·
**`packages/spine/tests/test_reason_visible.py`** ·
`web/src/console/ConsoleShell.tsx` · `web/src/console/console-shell.css` ·
and `fix_plan.md`, which the campaign's own docket owns — counted here,
because a file the arc changed is in its footprint whoever owns the docket.

**No migration.** `db/` is untouched by this arc.

### 11.1 · CORRECTED 2026-08-30 — the section written to cure an under-declaration under-declared again

**Say it plainly.** §11 exists because the arc report declared TWELVE files
and touched THIRTEEN. §11 then declared THIRTEEN and touched SIXTEEN. It is
the same defect one level up, inside its own cure, and the micro-door that
read both cure rounds found it (N2) — the build did not.

**Three files were absent, and each carries this arc's own cure:**

- `packages/spine/tests/test_console_design.py` (+10/−1) — **the F14 cure
  itself.** `ACT_CLOCK_SITES` gained `Holds.tsx` and `Dispatch.tsx`, two
  lawful acting panels that had shipped without raising the floor the
  comment directly above that table demands.
- `packages/spine/tests/test_human_act_actor.py` (+19/−0) — `protect.py`
  seated in `HUMAN_ACTOR_SITES`, with `protect.obligation_discharged`'s
  payload, because the discharge law's seal is a named human's act and the
  census derives its literals rather than trusting a list.
- `packages/spine/tests/test_reason_visible.py` (+27/−2) —
  `discharge_audience` seated in the reason-and-name census, and the route
  guard count re-counted from ~~seven sites / eight paths~~ nine / ten.

**One listed file was never this arc's.**
`sheets/THE_CONNECTION_TEST_FOR_RATIFICATION.md` belongs to ruling ③, the
connection test — its own first line reads *"You ruled: 'Yes — add the
connection test.'"* — and it was written at **01:32**, ninety minutes before
this arc's first file (`packages/spine/protect.py`, **02:59**). It is out of
this footprint and stands on its own for its own mark.

**Re-derived, not remembered.** The corrected list above is `git status` in
this working tree, split by file mtime and by what each diff actually says.
Excluded deliberately, and named rather than dropped: the **corpus/tranche
lane's nine files** (`packages/spine/tests/corpus_harness.py`, four
`packages/spine/tests/corpus/*.json`,
`packages/spine/tests/test_corpus.py`, `evals/tranche/run_tranche.py`,
`sheets/TRANCHE_2_REVIEW_SHEET.md`,
`exchange/AFTER_THE_SITTINGS_MACHINE_TRACK.md`), which are a different
maker's live set on a different ruling; the **three door records** in
`evals/records/`, which are the doors' own artifacts and not the build's;
and `evals/records/the-47-mind-outputs-2026-08-29.sql`, a database dump from
the prior night's audit, written at 00:58 before this arc began.

**And the accounting CLOSES, which is why this count can be trusted where
the last one could not:** the working tree carries **30** changed or new
paths. **16** are this arc · **9** the corpus/tranche lane · **1** ruling
③'s sheet · **3** door records · **1** the prior audit's dump.
16 + 9 + 1 + 3 + 1 = 30, with nothing left over and nothing counted twice.
The old declaration named thirteen and could not be balanced against
anything, which is the whole difference between a number that was measured
and a number that was remembered.

---

**Nothing on this sheet is blocking.** All 47 rows render honestly today and
need only your authority. Four of them did not, three days' worth of
operators never saw them, and they are in §0 with their old words struck. On
the screen where a named human decides whether a campus still owes somebody a
notice, whose voice the words are in is worth one short sitting.
