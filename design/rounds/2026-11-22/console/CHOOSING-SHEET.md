# Choosing sheet · the console's missing screens

*22 November 2026. I built none of the three and judged none. Fictional data only (Meridian Ridge). "Driven" below means I ran it again myself in the engine. My scripts, numbers and screenshots are in `[scratch]/design/console/sheet-check/`.*

## How to look (open from disk; nothing loads from the network; hold Space or the pointer 900 ms on an armed hold; each states.html links all 197 frames; your slots read `[his sentence: …]`)
- **1 · The room:** `[scratch]/design/console/variant-1/index.html` and `[scratch]/design/console/variant-1/states.html`
- **2 · The owed lanes:** `[scratch]/design/console/variant-2/index.html` (a live room: acts answer from a pretend record, and "Prototype controls" set the next reply) and `[scratch]/design/console/variant-2/states.html`
- **3 · The brief and one act:** `[scratch]/design/console/variant-3/index.html` and `[scratch]/design/console/variant-3/states.html`

## The three, in five lines each
**1 · The room.** Thesis: any act that seals a judgment is taken in the case's own room, under the report, notice and ledger it binds. Claims, takes and closes stand on their rows.
- Best for **the person reporting**: someone looking at her case answers her contest, and walk 1 ends at the reopen now owed, with nothing for the operator to remember. Under stress, no slip seals anything in one move (stress judge, every slip driven).
- Gravest weakness: distance in a storm. It takes 62 Tab presses to reach the first appeal, the gas-leak appeal sits ~9,600 px down, and eleven take holds have identical names. Five builder sentences stand in your slots (e.g. "never a reach, never a person safe" on the emergency claim).
- Driven by me, not caught whole by any judge: its her-page preview never changes. After you choose "correctly not covered" it still shows her page for "should have been covered". Its two-press route (R-29) has no 900 ms and seals even after the reason is cleared.
- What the product lacks for it: new Appeals and Handoffs files; a rule that keeps the case-room ledger from naming who asked (list item 21); routes for take-over, the follow-up take and the contested answers; a second commit path for R-29.

**2 · The owed lanes.** Thesis: everything a named human owes someone is a row in a lane, with its own ceremony, on one page the operator never leaves.
- Best for **the person in harm's way and the person waiting**: every debt stays in sight with its age. Every hold opens with its row's identity (`loop-wren | …`), the round's best answer to many armed holds at once. It is the cleanest on your words.
- Gravest weakness: it seals with no name. 80 holds, including the appeal answer, the correction and the emergency claim, carry your placeholder and no signer (count from two judges; I checked three of those frames in the files). Its live room reports a lost reply as "refused … Nothing was written". After another operator signs in, it still shows "taken by Dean Rivera" (the name is fixed in `src/ui.js:14`).
- Also: with the R-29 latch on, holding Enter for one second seals (driven). Session-ended frames leave holds armed. The emergency replay is a one-press button. The untaken last-inch row loses its built close.
- What the product lacks for it: all that V1 lacks, plus acts on the locked queue's rows, visible headings on ruled surfaces, and the ledger rule of item 21 (it has a case-room door from every appeal and never flags the problem).

**3 · The brief and one act.** Thesis: the calm voice speaks first. It names the one thing that needs this human now, gives the recorded fact that put it first ("first by the record: ep-0385 · first_deadline_missed_at 12m ago"), and stands its act under it. Everything else waits behind doors with counts.
- Best for **the human who must act** at 2 a.m.: the storm room is 1,241 px tall, and the appeals are 9 Tab presses away. It is the only variant whose holds say how to be held and whose her-page preview is spoken as the answer changes.
- Gravest weakness: its R-29 route steals focus. Press it, go back to finish the reason, and 900 ms later the confirm button takes focus; the next Space you type seals the answer mid-sentence (driven: the page landed on `AP-3--sending`). After the first claim its brief reads "first now: the unreached" while the gas-leak handoff still has no owner (checked in the file).
- Also: twelve unreached people become one door with a count, against your law "never a dashboard number nobody works". Some lead lines say more than the record: "DRAFTED, UNSIGNED" on a notice that is dispatching, and "first due met" read from a null. Walk 1's reopen link lands on a different case (C-2188).
- What the product lacks for it: your ranking (R-2) and eleven new sentences before its main idea can be built; a composer over four gated reads; the largest change to `ConsoleShell.tsx`.

## The judges (1–10 on each lens; the judges did not add them up)
| Variant | Accessible route | Person under stress, and truth | Your structure and words; buildable |
|---|---|---|---|
| 1 · the room | 6 (fails one heading check as delivered; one-line cure) | **7.5** | **6.5** |
| 2 · the owed lanes | 6 | 4 | 6 |
| 3 · the brief and one act | **8** | 5 | 5.5 |

Where they disagree, and what I found when I drove it:
- **V3's R-29 latch.** The access judge calls it the most robust of the three, because the confirm takes focus. The stress judge calls it grave, because it takes focus away from a text field. Both saw the same behaviour, and the stress judge is right: in my run, "and she was" was typed after one press, and its Space sealed the answer.
- **V1's R-29 route.** The stress judge says it "cannot be set off by accident"; the access and fidelity judges say it has no clock. Both are true. It also seals with an empty reason while the hold beside it reads "not armed" (driven).
- **V2's R-29 latch.** The access judge found it working; the stress judge found that Enter held seals. Driven: with the latch on, Enter held 1.6 s gives "The hold completed"; with it off, nothing happens.
- **V3's doors.** The access judge counts the shortest paths in its favour. The fidelity judge calls them the largest departure (the last inch leaves the room). The stress judge notes that no door names the gas leak. This is a question of your law, not of measurement; I side with fidelity.
- **Choice fields.** The fidelity judge counts V3's `<select>` as the built grammar and V1/V2's radios as an unmarked departure. The access judge says the select clips the choice. Driven: at both 320 and 1280 px the closed select reads «[his sentence: the answer "should ▾». Yours to rule (item 27).
- **V2's end-time field.** The three judges said, in order: no ring, ring not reproduced, ring present. Driven: at the 7th Tab stop (the calendar button) the console's ring is gone, and only the browser's thin box around the icon remains. V1 cured the same thing with `:focus-within`.
- **V1's jump list at 320 px.** The stress judge says the links are covered; the fidelity judge says that is the probe's error. Driven: they are not covered, but `loop-res-05` and `loop-res-10` break across two lines.

## FIRST RECOMMENDATION: 1 · the room, with grafts
- **The person reporting:** someone with her case in view answers her contest. Walk 1 ends at the act now owed. It never sends the operator to reopen a card that holds no notice (V2 does). **The person in harm's way:** emergency handoffs come first, a claim says it is not a reach, and the replay keeps the hold and the same request id. **The human who must act:** no single slip seals; the price is distance. **Truth:** every sending, unknown, session-ended and second-press state says exactly what is known. **Accessible route:** every outcome is reachable. It is the longest route, and the grafts shorten it. It is also the smallest build: its acts land on panels that already act.
- Grafts, in order. (1) V2: every hold's description opens with its row's identity. (2) V2: your placeholder sits in the bold slot beside each button, and the mono line states only record facts; this removes V1's five builder sentences. (3) V3: the hold's tied line says how it is held, and the her-page preview is live and spoken for all four answers (V1 never draws D-06 or D-10). (4) V3: one "first by the record" machine line at the top of the room, so a storm has a first thing to do and no lane is hidden. (5) V2: the live-emergency appeal keeps H-30 and its overlay in the storm, as V1's own appeals card already does. (6) V2: S-60 to S-62 stay unassigned, beside the true wire value `awaiting_confession`, and a second correction starts empty. (7) V3: the safety header keeps its own "DRAFT, not locked", and "Stay signed in" comes first at sign-out. (8) V1's own cures: the heading skip, a re-read after the withdraw race, and the replay placed after its message.
- R-29 (item 26): keep V1's restated second step, put the 900 ms ring between the two presses (as V2 and V3 do), check arming on the second press, and never move focus out of a text field.

## SECOND RECOMMENDATION: 3 · the brief and one act, if you want calm before completeness
- It is the best for the human who must act under stress, and on the accessible route. Its first screen names the person whose promised contact has already lapsed, by a recorded fact. Take it only with these conditions: the last inch stays in the room as built, under the brief rather than behind a door; the latch is fixed; the brief re-ranks after every act by its own rule; the false lead lines are cured.
- Grafts: V1's walk-1 ending (the reopen fold in the same room, with the verdict's ledger line); V2's row identity on every hold; radios in place of the clipping selects (V1/V2). It cannot be built before you rule R-2 and write its eleven sentences.
- Not V2 second: on 80 holds it seals with no name, and its live room says more than the record knows. That breaks your "No anonymous gravity" and the truth floor exactly where a person is affected.

## What is yours before any of it is built (one sitting; H = a sentence only you write, R = a register point)
1. H-1–H-8, the appeals card: its name, calm line and count line; the three classifications (this seat holds it, another seat does, nobody does); the line for a seat whose own act is contested; the lead over her words.
2. H-9–H-12 and H-18–H-25, the coverage answer: the four answers as the seat reads them; the reason question; where the reason goes; sealed once; the consequence in people; what is owed after; the retention-policy label; the hold label; the accountability line.
3. H-13–H-17, the contested handling: the three answers, and her two page sentences (the decision stands; it was wrong and a correction follows).
4. H-26–H-32: the take-over act and its consequence; the past-clock rows (held, and unheld); the live-emergency row; "Sign in to …" for an appeal; "already answered".
5. H-33–H-37, triage: the safety-adjacent question (it can override a routine opt-out); replacing an earlier human verdict; the not-campus verdict's name, consequence and reason question.
6. H-38–H-41, the notice: the instruction-line label; "saved, and in nobody's message"; signed at approval; the consequence of withdrawal.
7. H-42–H-48, the fix and the ask: attesting weakens a person-facing check; its consequence; six reason names; the ride-back act and its consequence; five refusing terms; seven states.
8. H-49–H-56, correction and apology: who was harmed; the name that stands as approver; staged but not sealed; the hold; the apology act; the end-time label; the two names; who receives it, and nobody under a live STOP.
9. H-57–H-67, emergency handoffs: the card's name, calm line and count line; four classifications; the claim's reason, hold and accountability; "not a claim that the person is safe"; several at once; "Sign in to …".
10. H-68–H-73: the follow-up rows (untaken, taken and since when, past time), the take act and its consequence, and what sign-out ends. Only if you choose V3: eleven more, the brief's needs clauses.
11. R-1, R-21: sign-out as a `.ghost` after the seat's name (all three), and what is said about words typed but not sent.
12. R-2: the room's order. All three put the person who may be in danger first. V1 and V2: handoffs, then the last inch, then appeals, then the built lanes. I recommend that order, with V3's "first by the record" line above it.
13. R-3: an answering-seat screen beyond ruling 252, decided under your delegation. Keep it or strike it.
14. R-4, R-5, R-6: the contested-handling answers (they need a route); who answers, the take-over, and the contested seat (none of it on the wire); the appeal clock's value, and when a row may turn amber.
15. R-7, R-8: her words whole on the seat's screen, and her page quoted before the seal (all three do both).
16. R-9, R-24, R-28: "· sealed" on new lines; new instances of your ruled sentence classes; the DRAFT mark once per new card.
17. R-10, R-11, R-12: the correction ("Draft correction" opens, the hold commits, in all three) and the chooser for which event it corrects; whether S-07 is true of the built act; S-08 as the visible label.
18. R-13, R-14, R-25: where the triage acts stand (V1: in the room; V2: on the locked queue's rows); ratifying a report the seat cannot read; showing the machine's reading; not-campus on a coverage question's bare card.
19. R-15, R-16: raw wire words where no sentence exists, including which of S-60–S-62 goes with which hold reason; the reads that no route serves (duty seats, retention policies, codes, the ride-back and apology words, who has a follow-up, the deadline, the contested seat).
20. R-17, R-18, R-19: the handoffs card, amber only on a recorded missed deadline, and a reader for `{code, message}` refusals; taking a follow-up as a hold with no reason (I advise against gating the built close behind it, as V2 does); the instruction line saved with no hold.
21. New, privacy: the built ledger prints "act of <actor_ref>", and `appeal.opened` and `report.received` name the appellant or reporter as that actor (`web/src/console/Ledger.tsx:191-198`, `packages/spine/appeal.py:597`, `packages/spine/intake/intake.py:179`). Any door from an appeal to its room would show who asked. It needs your rule before V1 or V2 is built.
22. R-20: the twelve-hour session ends with no warning and no extension; typed words survive only when the same operator signs in again.
23. R-22, R-23, R-27: the drawn door and `?card=`; a several-field row at 320 px; padding so that drawn atoms reach 24 px.
24. R-26: two names on the apology; V1's wording is the clearest.
25. R-30, new: the unarmed hold is drawn as `aria-disabled` so that it can be focused and can say why. As drawn, every variant turns `packages/spine/tests/test_reason_visible.py` red (line 875). That is a check, so changing it is yours.
26. R-29, new: all three offer the route for an operator who cannot hold on one act only. All three judges ask that it reach every hold, the emergency claim first, and that the hold's description say the route exists.
27. New: radios (V1, V2) or the built `<select>` (V3) for choices; visible lane names (V1, V2) where the built lanes carry only an aria-label.
28. New: the sealed reason field's border is 1.38:1 (dark) and 1.87:1 (light), against DESIGN.md's "a control whose only affordance is a hairline is a violation".
29. R-31, R-32: a title per frame, and focus when a row leaves; the light theme under the dark safety band; keep the header's own DRAFT mark (V1 and V2 drop it).
30. R-33, R-34: the real-browser check (below); the pins a build moves (`ACT_PANELS`, the docket, reader sites, the ruled-surface count of 110, the journey test's no-screen list).

## What is NOT yet shown
- **What was checked, in one form only.** Chrome Headless Shell 159, as one `--single-process` process, which is not how an operator's or member's browser runs. Every frame of every variant at 1280, 640 and 320 px (dark) and 1280 px (light): 2,364 axe runs (WCAG 2.0, 2.1 and 2.2, A and AA), 0 violations. Page overflow: 0. Targets under 24 px other than inline links: 0. Tab stops without a ring: 0, apart from the V2 stop above. 1,773 screenshots.
- **Not checked:** WebKit (what an iPhone runs), Firefox, any screen reader (names and live regions were read from the markup, not heard), touch-and-hold, forced colours, and real 400% zoom (320 px stands in for it). My Tab walk stops at 60 stops per frame, so the longest rooms were not walked to the end. axe left contrast "incomplete" on the gradient cards; the judges' own count found nothing under AA, and I did not recount it.
- **Left out by the variants:** V1 never draws her page for "correctly not covered". V3 has no wording for when one of its four reads fails. None draws a session warning (R-20, deliberately). None runs against the product's routes: V2's server is its own. None can be judged for calm or beauty until your sentences replace the placeholders. No build exists, so the product's own tests were run against nothing.
