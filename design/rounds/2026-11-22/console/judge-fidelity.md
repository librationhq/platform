# Judgment · the console's missing screens · lens: fidelity to what is his, and what can be built

*Independent judge. I built none of the three variants. Written 22 November 2026 from the files as they stand. The repository at `[home]` was only read: no git command, no edit, no file written there. Every working file of this judgment is under `SCRATCH/design/console/judgments/fidelity/` (absolute: `[scratch]/design/console/judgments/fidelity/`).*

**Checked in one real engine, in one form.** Chrome Headless Shell 159 (`HeadlessChrome/159.0.8154.6`), started as one `--single-process` process, driven over its DevTools port. That is not how an operator's or a member's browser runs. WebKit (what an iPhone runs) and Firefox were not checked. No screen reader was run: names, roles and live regions come from axe and from the markup, not from speech. Pointer-hold was not driven; Space-hold was. Every engine I started has ended (its DevTools port refuses connections); no server was started (pages were opened as `file://`).

## 0 · The verdict on this lens

| Variant | Score (1–10) | What the score rests on |
|---|---|---|
| **1 · the room** | **6.5** | Closest to his drawn structure (the act stands in his case-room, grave acts in his `.grave` fold, his drawn door, his withheld entry and delivery-honesty panel; the built last inch and the locked queue are left as they are; every one of the 34 register points is marked in place) and the most incremental build (most acts land on surfaces that are already acting panels). It alone found that the built ledger can name who asked. It loses most on words: five builder sentences stand in slots that are his (two of them on the harm and the emergency-handoff acts), S-60 is assigned to a reason silently, 11 new styled classes are explained only in CSS comments, and its R-29 route removes the 900 ms clock. |
| **2 · the owed lanes** | **6** | The cleanest on words (no builder sentence in his domains; the one correction-hold reason it shows is the real wire value, inside R-15) and the only variant that styles **no** class outside the sealed sheets. It loses on three things that are his: the signer's name is missing from the accountability line of 80 holds, among them the appeal answer, the correction and the emergency-handoff claim ("No anonymous gravity"); it takes the built close away from an untaken last-inch row (the brief: "A variant adds to it and changes none of it"); and it turns aria-labels of ruled surfaces into visible headings and puts acts on the locked queue's rows. Its case-room door from an appeal row leads to a ledger that can name who asked, unflagged. |
| **3 · the brief and one act** | **5.5** | The most faithful in detail (the safety header as built, with its own DRAFT mark; the built `<select>` grammar for choices; the last-inch row and the queue rows unchanged; the name on every hold; S-60 to S-62 shown unassigned inside R-15; only candidate-drawn atoms). It loses on the largest structural departure of the round: the room hides four ruled surfaces (the last inch, the quarantine, the storm queue, the dispatcher lane) behind doors, so twelve unreached people become a door with a count, against his law that an unreached person is "never a dashboard number nobody works". Its doors compose the count lines of the appeals and handoffs cards in builder words (his H-3 and H-59), one admission says the handoffs card "names people who may be in danger" (it names episodes), and its main idea rests on eleven unwritten sentences and an unruled ranking. |

**Strongest on this lens: variant 1.** **The one idea to graft into it, from variant 2:** the sentence discipline of its weight-notes. Beside every act whose consequence is his, variant 2 puts his placeholder in the bold slot and lets the mono line state only record facts (`emergency_handoff.claim · request id rq-7d41 kept for a retry`; `a notice in state approved · the approver is the correction’s human, not this seat`). Grafted, it removes variant 1's builder sentences from his slots: `never a reach, never a person safe` (OA-12), `2 people named as harmed are owed the truth, then an apology.` (OA-10), `nobody under a live STOP is sent it; for such a person a follow-up opens for a human.` (OA-11), and the builder consequences that push H-36 (OA-3) and H-41 (OA-5) out of the place beside the button.

---

## 1 · What I ran, and what it returned

| Check | Command (from `web/`, files in my folder) | Result |
|---|---|---|
| The brief's own quotes against the tree | `node SCRATCH/design/console/check/verify-brief.mjs` → `verify-brief.out` | 222 quotes, **1 failure**: «the ride-back ask is refused: {term}» is now at `packages/spine/ride_back.py:320`, not 318. The words are unchanged; only the line moved. No variant is affected. |
| The round's shared check, each variant | `node SCRATCH/design/console/check/check-variant.mjs <variant>` → `shared-check-variant-{1,2,3}.txt` | All three: 197 of 197 frames, **FAILURES (0)**, axe 0 violating nodes in jsdom (color-contrast incomplete). F-8 (classes styled outside the sealed sheets): **v1 27** (11 product classes + 16 scaffolding), **v2 0**, **v3 9** (7 drawn in the candidate + 2 scaffolding). F-4 (five words shared with a seated sentence, unmarked): v1 29, v2 15, v3 52; on reading, every one is a deliberate new instance of a ruled class (S-24, S-25, S-44 shapes) or scaffolding, except v3's five unmarked uses of S-03's clause in no-seat sentences (they are verbatim; they are simply not marked `D-17`). |
| My own extraction of every visible text run, marked and unmarked | `node extract-text.mjs` → `text-variant-N.txt`, `text-variant-N-marked.txt` | 1,899 / 1,424 / 1,780 unmarked runs; 140 / 168 / 156 distinct marked sentences. Read line by line for builder sentences in his domains (section 3). |
| Spot diff of seated sentences against the source files (not the brief) | `grep -F` of S-13, S-14, S-16, S-17, S-29, S-31, S-47, D-12, S-55, S-56, D-15, D-16, S-43, S-62, S-59 in their source files | All present verbatim (S-29 and S-31 span a line break in source; joined, identical). |
| Every frame in the engine | `node engine-check.mjs <variant> . vN` → `engine-vN.json`, `engine-vN-summary.json`, `shots/` | 197 frames × (1280, 640, 320 dark + 1280 light) = **788 axe runs per variant, 0 violations in each** (tags wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa). color-contrast "incomplete" (not a pass) in 728 / 736 / 760 runs, because the cards are gradients. Page overflow 0 and frame overflow 0 at every width. Pointer targets under 24×24 that are not inline text links: 0. 1,773 screenshots (`shots/vN--ITEM--state--dark-WIDTH.jpg`). |
| Tab walk through every frame (ring present, in view, not covered) | same run | v1: 2 flags (FU-1/many and RM-1/storm-all at 320, jump links `loop-res-05`, `loop-res-10`); on inspection each link wraps across two lines and my probe point fell on the neighbouring link: **not a defect**. v2: 18 flags, all the `datetime-local` field of OA-11 (no outline on one stop); **not reproduced** when tabbing into each segment (`crops/v2-oa11-datetime-focus-tab3.png` shows the ring): unconfirmed. v3: 0. No focus trap in any frame. |
| Own contrast computation (every text element against every stop of its composited ground) | `node contrast-check.mjs` → `contrast-vN.json` | 1280, dark and light, every frame: **0 failures** in all three (35,652 / 29,296 / 30,426 text checks). The lowest ratio, 2.51:1, is the text of an unarmed hold at the built 0.55 opacity, exempt as an inactive component. |
| The hold by keyboard (AP-3/ready in each, and v2's live room) | `node hold-check.mjs` | All four: Enter commits nothing; a 400 ms Space commits nothing; a 1050 ms Space commits. |

The tallest frames at 320 px: v1 RM-1/storm-all 19,443 px; v2 RM-1/storm-all 17,341 px; v3 FU-1/many 14,451 px.

---

## 2 · Findings that touch all three

1. **R-30 as drawn would not pass a check the product runs today.** All three turn the unarmed hold's `disabled` into `aria-disabled="true"` so it can be focused and explained. `packages/spine/tests/test_reason_visible.py` (lines 875–981, `test_every_control_that_ARMS_an_act_routes_through_the_gate`) holds that «WHAT ACTUALLY ARMS A CONTROL IS `disabled`» and requires, for every act in an acting panel, a control whose `disabled={…}` resolves through `hasVisibleCharacter(reason)`; «a gate written only inside the submit handler with the control never disabled is out of reach» and is RED. Built as drawn, every hold in every variant goes RED there. The brief's R-30 asked only to *add the text*; the swap to `aria-disabled` goes further and is the variants' own reading. It is a check, so changing it is his (the walls). Frames: every `rest` and unarmed frame of every act, all three variants.
2. **The case-room can name who asked.** The built ledger renders a human act as `act of <actor_ref>` (`web/src/console/Ledger.tsx:191-198`). `appeal.opened` is staged with `{"type": "human", "ref": by}`, the appellant (`packages/spine/appeal.py:589-597`), and `report.received` with `{"type": "human", "ref": reporter_ref or "anonymous"}` (`packages/spine/intake/intake.py:179`). For a contested handling the appellant is the reporter. So any door from an appeal row to that card's room meets a ledger that names her, which the brief forbids («never who asked», T-7). **v1** found half of it: its room leaves `appeal.opened` out and says the build needs a rule in `Ledger.tsx` or the read (NOTES, AP-3 row of its gap table); but it draws `report.received` as `Case opened · by intake` (AP-4/rest and the other room frames), which is not what the built ledger renders. **v2** puts «Open the case-room» on every appeal row (AP-1/rows, AP-2/*, R-22) and does not flag it. **v3** offers no door from an appeal to a ledger, so it does not meet the problem.
3. **Seated sentences are verbatim in all three.** The shared check's F-3 found 0 departures from the brief, the brief's quotes still match the tree (one line-number drift, words unchanged), and my spot diff against the source files found every sentence I tried. No variant adds S-02 to a screen (v2 carries it only inside an unrendered script table). All 73 placeholders appear in all three, each in the slot the brief names (spot-checked: H-31 after «Sign in to» on AP-3/noseat; H-73 on SO-1/done; H-22 on AP-4/done-wrong; H-44 beside each raw code on OA-7).
4. **The routes and fields the brief names exist as the brief says** (`packages/spine/api/console_api.py`: `GET /appeals` 2937, `POST /appeals/{id}/answer` 2949, `POST /emergency-handoffs/{id}/claim` 3813, and the twelve acts at the lines the brief gives). There is **no** route for an appeal take-over, a follow-up take, an appeal clock, a list of retention policies, or a list of duty seats; the appeals read returns exactly `appeal_id, card_id, state, held_by (= routed_to), concerns, opened_at, overlay` (`appeal.py:774-785`) and no `held_since`, no contested seat, no deadline. All three variants say so in their notes, and all three mark those frames `data-wire="none"` inside a register element (F-6 passes in all three).
5. **New strings on ruled surfaces move a pinned count.** `test_console_panel_sentences.py:1228-1282` refuses any human-readable string on `Quarantine.tsx`, `CaseRoom.tsx`, `Escalations.tsx` or `ConsoleShell.tsx` that no ratified row names, and pins the scan at 110. `Storm.tsx`, `Holds.tsx`, `LateDisposition.tsx`, `Dispatch.tsx`, `Ledger.tsx` and `Entry.tsx` are docketed, not ruled (lines 175–230). Where each variant puts its new words decides how much of it is RED until he ratifies: v1 puts most acts' words on `CaseRoom.tsx` (ruled); v2 puts the triage acts on `Storm.tsx` and the card acts on `Holds.tsx` (docketed), and the take and the visible lane names on `Escalations.tsx` and `ConsoleShell.tsx` (ruled); v3 puts the brief and doors on `ConsoleShell.tsx` (ruled) or a new file, and the take on `Escalations.tsx`. Every variant needs `ACT_PANELS`, the docket and the pin moved (R-34), which are his to approve.
6. **The checks a drawn screen must pass that the variants do meet**: no colour literal outside the token block, both themes' token values equal to the sealed sheet, only the two faces, only ladder rungs, weights and tracking in the closed sets, no `style` attribute, a reduced-motion block that exempts `[data-safety-motion]`, every hold a `button type="button"` outside any form with its `small`, ring and `aria-describedby`, and the 900 ms hold on Space or pointer with Enter swallowed (shared check F-7, F-9, A-18; my hold run). `a11y.test.tsx`'s axe census of every route would find nothing new (0 axe violations in jsdom and in the engine).

---

## 3 · Variant 1 · "the room"

### 3.1 Structure and grammar

- **Faithful.** The act stands in his drawn case-room under its evidence (`appeal-room.html`, `triage-room.html`, `notice-room.html`, `work-room.html`, `correction-room.html`): `.cr-head`, `.entries`, `.panel`, his withheld entry «Reporter identities withheld from this seat.» with «you act on the incident, not the person · the sealed record binds for everyone» (candidate L383–384), his «Delivery honesty» panel, his `.sealchip` «every entry sealed as it lands» (L373), and his drawn end-early fold verbatim («▸ End this notice early — a recorded act, never an erasure», «The page will say ENDED by name and reason; the original stays sealed.», L405–406) on OA-10. The correction fold keeps S-06, S-07 (inside R-11), S-08 as the visible label (R-12) and S-09 as the `.quiet` that opens the hold (R-10). Rows use the drawn door «Open the case-room» and the `?card=` address. New grave acts (attest, reopen, withdraw, not-campus) are new instances of his `.grave` atom, folded lowest. The built last inch keeps every seated word and still offers the built close on every row; the take is added (lastinch.html, FU-1/untaken). The locked storm queue's rows stay act-free; the triage acts live in the room (R-13). All 34 register points are marked in place.
- **New styled classes, explained only in CSS comments.** `.appeals`, `.handoffs` (added to the lanes' shared section rule, as `dispatch` and `holds` were: consistent with the built pattern), and nine more: `.lanename`, `.rowdoor`, `.req`, `.seatline`, `.unarmed`, `.choice`, `.herpage`, `.result`, `.stack` (`src/common.mjs:159-195`). The brief allows a new styled class only when an act cannot be completed without it, «marked in place». Five of them carry a register number in a CSS comment only; `.choice`, `.req`, `.result`, `.stack` and `.lanename` carry none. The quarantine was built so that «it declares NO STYLED CLASS OF ITS OWN» (DESIGN.md:938).
- **A visible lane name** (`.lanename`, a mono line above each new card: H-1 / H-57) where the built lanes carry only an `aria-label` (RM-1/storm-all, AP-1/*, OA-12/*). Not marked as a change of hierarchy.
- **Radio groups** (`fieldset` + 24 px radios, `.choice`) for outcome, cause, code, safety question, event and notice (AP-3/*, AP-4/*, OA-1/*, OA-6/*, OA-7/*, OA-10/*). The built grammar for a many-option field is a `<select>` (`Dispatch.tsx` 344–386, brief 1.A.8). Not marked.
- **The rail** shows «Keeper · Dean Rivera» (drawn at candidate L349, not built) and drops the built «Last beat» row (`ConsoleShell.tsx:670`). Not marked.
- **The standing strips.** The safety line's words are verbatim, but the built header's own `<small>DRAFT, not locked</small>` (`web/src/SafetyLine.tsx:16`) is dropped, and «Is this an emergency?» points at a prototype note (`#strip-note`) instead of the emergency guidance (every page). R-32 is marked.
- **R-29** («Sign in two presses instead of holding», AP-3/ready): the second button commits on a plain click, with no 900 ms clock at all (`src/common.mjs`; `data-ceremony="two-press"`). Marked R-29 and honestly described («the design checks would refuse it as built»), but it departs further from «sign requires pointer-hold or Space-hold» (DESIGN.md:695) than the other two, which keep the 900 ms ring between two presses.

### 3.2 Sentences

- Seated and draft sentences: verbatim. Her page is quoted correctly as `HELD/UNHELD + ANSWERED + WHY_NOT` (`appeal.py:756-763`), each unseated sentence followed by D-16 (AP-3/ready: D-01, D-03 filled with D-05, D-09). **D-06 and D-10 appear nowhere** in the variant, so the `correctly_not_covered` preview cannot be shown (AP-3/outcome-chosen shows one outcome only).
- **Builder sentences in his slots (the gravest point of this variant):**
  - OA-12/rows, row-unowned, ready and every handoff row on RM-1/storm-all: the mono line `ownership of the follow-through · never a reach, never a person safe`. The brief makes «everything on the emergency-handoffs card» his, and H-65 already holds «it is not a claim that the person is safe».
  - OA-10/ready, holding, released-early, sending: the consequence beside the button `2 people named as harmed are owed the truth, then an apology.` A promise to harmed people, in builder words.
  - OA-11/ready and its refusals: `people named as harmed · nobody under a live STOP is sent it; for such a person a follow-up opens for a human.` That is the content of H-56, written out.
  - OA-3/ready, rest, refused-hold-live, on-bare-appeal-card: H-36 (his consequence of the verdict) is moved up into the terms, and the bold slot beside the button says `The case closes as not the campus’s.`
  - OA-5/rest, ready, refused-already-flew: the same with H-41; the bold slot says `This notice ends before it is sent.`
- **Settled silently:** OA-11/rest and ready show S-60 for the reason `confession_pending` with no R-15 mark. The brief: «which line goes with which `reason` value is for the landing to read from ruling 267's own renders, and this brief does not assign it». And `confession_pending` is not a wire value: the store's correction holds carry `awaiting_confession`, `correction_not_sealed`, `correction_unreadable` or the told-first keys (`packages/spine/notify/correction.py`, `_hold` calls around lines 430–452).

### 3.3 What it needs that the product does not have

As section 2.4, plus: a rule in `Ledger.tsx` or `read_ledger` to keep `appeal.opened` (and, by the finding in 2.2, `report.received`) from naming the appellant in an appeal's room (AP-3, AP-4, AP-5 room frames); a read that links a coverage question to the notice that missed her (AP-3/done-should-have-been, which says so); the shell keeping typed words across a same-operator sign-in (SE-1/*) and knowing of unsent text (SO-1/unsent-text); a reader for `{code, message}` refusals (OA-12). A second commit path for R-29 with no clock.

**Against today's checks.** Passes the design guards (colour, faces, ladder, inline style, reduced motion, amber never alarm). Fails `test_reason_visible.py`'s arming tooth as drawn (2.1). New strings land mostly on `CaseRoom.tsx`, a ruled surface: each is RED under `test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE` until he ratifies it (2.5). New files `Appeals.tsx` and `Handoffs.tsx` must be docketed. Its acts otherwise land on files that are already in `ACT_PANELS` (`CaseRoom`, `Escalations`, `Holds`, `ConsoleShell`), plus `LateDisposition`. This is the smallest structural change of the three.

---

## 4 · Variant 2 · "the owed lanes"

### 4.1 Structure and grammar

- **Faithful.** It styles no class outside the sealed sheets (F-8: 0; its `src/additions.css` adds selector-level rules under existing classes only). The rail is as built (`Sends`, `Last beat`). The correction fold keeps S-06/S-07/S-08/S-09 (R-10, R-11, R-12). The instruction line stands with the draft well, saved by a `.quiet` with no hold (R-19). The R-29 latch keeps the same 900 ms ring between two separate presses (AP-3/ready). The real wire value `awaiting_confession` is shown raw beside S-60, inside an R-15 mark that says the assignment is not settled (OA-11/rest).
- **The built close is taken away from an untaken row.** FU-1/untaken, FU-1/untaken-high-need, FU-1/many and RM-1/storm-all offer only the take; the built close (S-13 to S-17) appears only after this seat has taken the row (`frames-followups.html`). The brief, 2.4: «The surface is ruled… A variant adds to it and changes none of it.» It is marked R-18, but R-18 asks «whether another seat may close or take what a colleague has», not whether an untaken row may be closed. In an outage an operator who has already reached someone must hold twice (the variant's own NOTES, weakness 3).
- **Aria-labels of ruled surfaces become visible headings.** `<h3 data-words="S-28">Unreached — the last inch</h3>` on the last inch, `What holds this card open · …` on the holds, and H-1 / H-57 as large `h3` headings on the new cards (FU-*, OA-7 to OA-11, AP-*, OA-12/*, RM-1/*). Marked under R-2 in the rail («Each lane has a visible name»), but this is a new hierarchy on ruled surfaces, which the brief allows only when an act cannot be completed without it.
- **Acts on the locked queue's rows** («Ratify the claims», route by hand, not-campus behind `.quiet` doors on `Storm.tsx` rows; OA-1 to OA-3). Marked R-13.
- **Radio groups** for outcome, cause, code and safety question, not the built `<select>` (unmarked; listed in its notes under «Choices»).
- **Ruling texts quoted as screen copy:** S-71 «every episode still needs its own claim and keeps its own clock» with «(ruling 128)» on the handoffs card (OA-12/rows, RM-1/storm-all), S-68 on OA-4, S-70 on OA-8. Verbatim, but they are seated as law, not as screen sentences.
- **The standing strips:** words verbatim, the built header's `<small>DRAFT, not locked</small>` dropped (every page). R-32 marked.

### 4.2 Sentences

- The cleanest of the three. Every consequence beside a button whose words are his is his placeholder (H-21, H-27, H-36, H-41, H-43, H-46, H-56, H-65, H-71), and the mono lines say only record facts (`emergency_handoff.claim · request id rq-7d41 kept for a retry`; `a notice in state approved · the approver is the correction’s human, not this seat`). Its no-seat admissions are neutral («this read answers only to a witnessed seat»). Her page is quoted correctly with D-16 after each sentence, all four outcomes available (D-04 to D-11).
- **No name on the gravest acts.** The accountability line of **80 holds** is his placeholder alone, with no display name: every appeal-answer hold (AP-1/rows, AP-2/row-handling-mine, row-coverage-mine, row-live-emergency, row-past-clock, row-long-words, AP-3/rest to AP-3/second, AP-4/*, AP-5/done, AP-6/*), every correction hold (OA-10/ready, holding, released-early, sending, refused-list, flat-miss, session-ended) and the handoff claims (OA-12/rows and the rest). In AP-3/ready, OA-10/ready and OA-12/ready the only «Dean Rivera» in the frame is the masthead. Variants 1 and 3 append the session's name after the placeholder. This fails T-5 («under whose name») and DON'T 11 «No anonymous gravity» (DESIGN.md:782) exactly where a person is most affected.

### 4.3 What it needs that the product does not have

As section 2.4, plus: `Storm.tsx` becomes an acting panel (`ACT_PANELS`, its docket); `Escalations.tsx` changes behaviour (close gated behind take) and gains visible strings (S-28 visible, take words) on a ruled surface; `ConsoleShell.tsx` gains visible lane headings on a ruled surface; the appeal row's door to the case-room needs the ledger rule of 2.2, which the variant does not name. Its live room (`index.html`) is a genuine simulation of reads and replies, which makes its keyboard walks real; the server is its own, not the product's.

**Against today's checks.** Passes the design guards. Fails the arming tooth as drawn (2.1). The take-before-close and the visible headings move the ruled-surface pin. The missing name would not be caught by any check, which is why it matters.

---

## 5 · Variant 3 · "the brief and one act"

### 5.1 Structure and grammar

- **Faithful in detail.** The safety header is the built one, with its own `<small>DRAFT, not locked</small>` (every page), above S-01. Many-option fields are the built `<select>` with an empty first option and a mono echo of the chosen raw word (AP-3/*, OA-1/*, OA-6/*, OA-7/*, OA-10/*). The built last-inch row is unchanged; the take stands above the built close (FU-1/*). The queue's rows offer no acts; the triage acts open from the queue's door into their own focus (R-13). Every hold names the session (0 holds without a name). S-60, S-61 and S-62 are all shown, unassigned, inside an R-15 mark (OA-11/rest, ready). Classes outside the sealed sheets are only the candidate's own (`.brief`, `.rest`, `.briefattr`, `.whisper`, `.doors`, `.grave`, `.inner`, L89–106, L174–180) plus two scaffolding classes. The R-29 latch keeps the 900 ms ring between two presses (AP-3/ready).
- **The room hides ruled surfaces.** RM-1/storm-all (`index.html`) and every frame's foot replace the built order of the content column (last inch, quarantine, storm queue, dispatcher lane, each placement «ruled or flagged» in `ConsoleShell.tsx` 820–952) with one case and a row of doors. Twelve unreached people become the door `12 unreached · a named human is owed`. DESIGN.md:673-674: «an unreached person is a task for a named human, never a dashboard number nobody works», and DESIGN.md:938 rules the last inch first in the column. It is marked R-2, and the brief's own thesis 3 invites doors; but R-2 asks where the *new* cards stand, not whether the ruled last inch may leave the room. This is the largest structural departure of the round.
- **A new screen per act** («focus» pages with `← The brief`, AP-3/*, OA-*/*), marked under R-2; the `← The brief` link itself is unmarked.
- **The rail** drops the built «Last beat» row, and the rail's and sign-in card's built `h4`/`h3` become `h2` (every page). Unmarked in place (its NOTES cite A24 as precedent).
- **Register points not marked in place:** R-9, R-21, R-22, R-23, R-27, R-28, R-31, R-32, R-33, R-34 (R-23 and R-27 add CSS rules, which the brief asks to mark).

### 5.2 Sentences

- Seated and draft sentences verbatim; her page shown as «her page now» and «her page after this answer», all four outcomes with D-16 (AP-3/ready). S-59 «Verified: the fix held, attested by dean-rivera.» is shown as what the ledger will say (OA-7/rest, ready and refusals); it is seated, but the lexicon answers `null` for `verification.confirmed` today, so the built ledger renders the raw literal (brief, S-59 row).
- **Eleven keyless placeholders** in the brief's `h1` (one per kind of thing in focus), inside the R-2 mark. Honest: no needs clause is written for him.
- **Builder words in his domains:**
  - The doors on every page: `appeals · 6 unanswered · the oldest waiting 2d` and `emergency_handoffs · 4 open on this page · 3 without an active owner`. They are, in effect, the count lines of the appeals card (H-3) and of the emergency-handoffs card (H-59), composed by the builder.
  - OA-12/noseat-read: `— no operator is signed in — this card names people who may be in danger, so it answers only to a witnessed seat`. Safety words on the handoffs card, and an overstatement: the read serves episodes and a `contact_ref`, not names.
  - OA-11/ready and refusals: the mono line `approved is not sent · a harm correction never transmits through a live STOP` (the content of H-56).
  - AP-1/noseat: `this card holds what members contested` (mild).
- **A wire value that is not on the wire:** OA-11/rest `reason confession_owed` (the store says `awaiting_confession`).

### 5.3 What it needs that the product does not have

As section 2.4, plus: a seat-scoped composer across four gated reads (handoffs, last inch, appeals, queue) and a ranking rule nobody has ruled (R-2); eleven sentences he has not written; a restructured `ConsoleShell.tsx` whose ruled order and words change (the doors' strings are new strings on a ruled surface); a new file for the brief and focus pages, docketed. Its own NOTES say all of this, so rubric 8's failing description («rests on data no route serves and the variant does not say so») is not met; but its main idea cannot be built before he rules R-2 and writes the brief's sentences.

**Against today's checks.** Passes the design guards. Fails the arming tooth as drawn (2.1). Its doors and brief move the ruled-surface pin on `ConsoleShell.tsx`.

---

## 6 · Side by side, on the points of this lens

| Point | v1 | v2 | v3 |
|---|---|---|---|
| Seated sentences verbatim | yes | yes | yes |
| All 73 placeholders, in their slots | yes | yes | yes (+11 keyless, marked) |
| Builder sentences in his domains | 5 (OA-12, OA-10, OA-11, OA-3, OA-5) | none found | 4 (doors ×2, OA-12/noseat-read, OA-11) |
| Name on every sealing hold | yes | **no** (80 holds) | yes |
| A ruled surface's behaviour changed | no (take added; close kept) | **yes** (close gated behind take) | **yes** (last inch and three lanes moved behind doors) |
| Locked queue rows given acts | no | yes (R-13) | no |
| Classes styled outside the sealed sheets (product) | 11 | 0 | 0 (candidate-drawn only) |
| Many-option field as built (`select`) | no (radios) | no (radios) | yes |
| Built safety header incl. its DRAFT small | no | no | yes |
| Built rail rows | adds Keeper, drops Last beat | as built | drops Last beat |
| S-60–S-62 left unassigned for his word | **no** (S-60 assigned) | yes (R-15) | yes (R-15) |
| Correction-hold reason as on the wire | no (`confession_pending`) | yes (`awaiting_confession`) | no (`confession_owed`) |
| R-29 keeps the 900 ms clock | **no** | yes | yes |
| Register points marked in place | 34 of 34 | 28 | 24 |
| Who-asked leak through the ledger | half found, flagged | not found, door present | not met (no door) |
| Buildability (structure) | smallest change | moderate | largest change, needs his rulings first |

## 7 · Why variant 1, and the graft

Variant 1 is the only one whose structure is, almost everywhere, his own drawing put to work: his case-room is the place the act is taken, his grave fold holds the gravest acts, his door joins the list to the room, and no ruled surface stops doing what it does. It is also the most buildable on today's files, and the only variant that read far enough into the product to find that the ledger can name who asked. Its faults on this lens are words and small pieces of grammar: they can be removed without changing its idea. Variant 2's weight-note discipline is the graft that removes the gravest of them (his slots filled by builder sentences on the harm, apology and emergency-handoff acts). After it, the smaller corrections are mechanical and come from the other two variants' own frames: S-60 inside an R-15 mark as v2 and v3 show it, the real wire value `awaiting_confession`, the safety header with its own DRAFT small as v3 builds it, and the R-29 route keeping the 900 ms ring as v2 and v3 do.

## 8 · What this judgment does not show

- One single-process headless Chromium is not how an operator's or a member's browser runs; WebKit (iPhone) and Firefox were not checked; no screen reader was run; pointer-hold was not driven; zoom to 400% was approximated by the 320 px width.
- axe left color-contrast "incomplete" on gradient grounds in most runs; my own computation covers text only (not the 3:1 non-text contrast of rings and rules, which I did not measure).
- The Tab walk stops after 70 stops per frame; every frame's walk left the frame or ended, but the longest rooms were not walked end to end.
- I did not run the product's test suites. Statements about what `test_reason_visible.py`, `test_console_design.py`, `test_console_lexicon.py`, `test_console_panel_sentences.py` and `a11y.test.tsx` would do with a build are read from their source, not executed against a build.
