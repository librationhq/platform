# DESIGN BRIEF · the console's missing screens

*One design round. Three designers each build one complete variant from this brief; three judges judge by it. Written 22 November 2026 from the working tree at `[home]` (branch `buildout/ap1-appeal-hit-record`, tip `60cad85f` when the session began), read only. Other sessions were changing files in that tree while this was written, so every cite below was checked against the files as they stood at the last run of `check/verify-brief.mjs`, not against a commit. Run it again before relying on a line number.*

**Who asked for this.** The founder. The round's charge gives his words as: "I care about the person reporting a problem, the person in harm's way and the human who must act." His own message to this session asks for a product that is "complete, perfect, high-achieving, beautiful, and truly extraordinary", with no shortcuts. (The first sentence is quoted as the charge gives it; this brief did not find it in the repository or in the session's records.) On 22 November 2026 he chose «Parallel design lanes, you choose once (Recommended)» [SCRATCH/rulings-2026-11-22-b.md:15]: «two or three complete, accessible variants on fictional data inside the structure you sealed, checked in a real browser; you choose once per round or strike, and the chosen one is built.» [SCRATCH/rulings-2026-11-22-b.md:15]

**What this brief is and is not.** It says what is sealed, what must be covered, what the floor is, three directions, how the judges mark, and what is his to rule. It does not draw a screen. Where it could have settled a layout it names the question and sends it to part 6.

## How to read this brief

| Mark | Meaning |
|---|---|
| guillemets, then `[path:line]` | A verbatim quote. `check/verify-brief.mjs` has read the cited lines and found these words there. Paths are relative to the repository; `SCRATCH/` is this session's scratchpad, `[scratch]/`. |
| **SEATED** S-n | His sentence, already seated or drawn. Used verbatim, never reworded. Part 1.B. |
| **DRAFT TODAY** D-n | The product's present unseated words. Shown verbatim under the product's own mark. Part 1.C. |
| **HIS TO WRITE** H-n | No sentence exists and the sentence is about safety, consent, privacy, a right, an appeal or a promise. The variant shows the placeholder exactly as part 1.D gives it. Nobody writes the sentence for him. |
| **BUILDER'S** | A routine label, confirmation or error inside approved behaviour. The designer writes it, in the ruled shapes of part 1.A.9, and the card that carries it wears the DRAFT mark. |
| **SERVER** | A sentence the route itself returns today. Quoted with file and line. |
| **NOT ON THE WIRE** | No route serves this today. A variant may show it only inside an element marked for the founder's register. |
| R-n | A point for the founder's register. Part 6. |
| `AP-3/ready` | One frame: inventory item `AP-3` in state `ready`. Appendix A holds the full list. |

**Where the work goes.** Each designer writes only under `SCRATCH/design/console/variants/` in one of three folders: `1-the-room/`, `2-the-owed-lanes/`, `3-the-brief-and-one-act/`. A variant is `index.html` (more `.html` files in the same folder are allowed), self-contained, loading nothing from the network. Each judge writes only under `SCRATCH/design/console/judgments/`. Nobody writes in the repository. The shared check is `SCRATCH/design/console/check/check-variant.mjs`; its output is saved as `check-output.txt` beside the variant.

**A browser is not available in this session.** Every result of this round carries the sentence: NOT CHECKED IN A REAL BROWSER (contrast, target size, focus visibility and reflow are reasoned from the CSS, not measured). His choice of 22 November asks for variants «checked in a real browser» [SCRATCH/rulings-2026-11-22-b.md:15]. That check is owed before he chooses, and this round does not supply it (R-33).

---

# PART 1 · WHAT IS SEALED

## 1.A · The structure, grammar, components, tokens and rules

### 1.A.1 · The seal itself

- «The structure is the founder's and is SEALED. Nothing here invents a screen, a control, or a hierarchy the candidate does not draw. Where the candidate is silent or self-contradictory, this file says AMBIGUOUS, records my reading, and flags it for his eye — it never quietly decides.» [design/console/DESIGN.md:13-16]
- «Where this file and the HTML disagree, the HTML is the founder's hand and wins» [design/console/DESIGN.md:1109-1110]. The HTML is `design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html`, 533 lines. Read it whole.
- New console lists have one ruled shape. His ruling of 14 August 2026: «§11-A42: the quarantine gets A CARD IN THE ESCALATIONS GRAMMAR» [design/console/DESIGN.md:938], «reusing the last-inch surface's exact shape, inventing no visual language he did not draw» [design/console/DESIGN.md:938]. The quarantine card was built so that «it declares NO STYLED CLASS OF ITS OWN» [design/console/DESIGN.md:938].
- The jobs the console exists for are six, in `CONSOLE_VISION.md` lines 28 to 95. The one idea above them: «the place a named human takes responsibility» [CONSOLE_VISION.md:19-20]. «The gravest button and the gentlest should never wear the same clothes.» [CONSOLE_VISION.md:23-24]

**The rule for a variant.** It composes what is listed in 1.A.2 to 1.A.9 and nothing else. A new styled class, a new token, a new atom, a new screen, a new order, or a control the candidate does not draw is allowed only when an act cannot be completed without it, and then it is marked in place with the words FOR THE FOUNDER'S REGISTER and the point's number from part 6.

### 1.A.2 · The five laws

| Law | Words | Cite |
|---|---|---|
| L1 | «Darkness means all is well; illumination means deviation.» [design/console/DESIGN.md:35] | the resting page is near dark |
| L2 | «Chroma is earned by state — never by decoration, never by taste.» [design/console/DESIGN.md:36] | teal for the sealed record, amber for attention, alarm for breakage only |
| L3 | «Interaction is carried by INK, not hue.» [design/console/DESIGN.md:37] | no colour means clickable |
| L4 | «Elevation is light, never a border.» [design/console/DESIGN.md:38] | cards lift by highlight and shadow |
| L5 | «Two voices, minimal words.» [design/console/DESIGN.md:39] | Switzer for human words, JetBrains Mono for what the machine produced |

### 1.A.3 · Tokens (the palette has one home)

- «Every token lives under `.console`, never `:root`.» [design/console/DESIGN.md:59] «A colour literal anywhere in `web/src/console/` other than `console-tokens.css` is a build failure» [design/console/DESIGN.md:68-70].
- The values are in `web/src/console/console-tokens.css` lines 32 to 166 (dark) and 171 to 218 (light). A prototype copies them unchanged into its own token block, both themes. `check-variant.mjs` compares every value with that file.
- Earned chroma, each register speaking only when its state is true (`design/console/DESIGN.md` lines 103 to 115): seal (`--seal`, `--seal-text`, `--seal-wash`, `--seal-line`), warn (`--warn-text`, `--warn-wash`, `--warn-line`), alarm (`--alarm-text`, `--alarm-wash`), struct (`--struct-text`, `--struct-wash`).
- «Alarm is never urgency theatre» [design/console/DESIGN.md:117]. «Alarm-red is reserved for breakage» [design/console/DESIGN.md:676]. Nothing in this round is breakage. An unanswered appeal, an unclaimed emergency handoff, an untaken follow-up and a refusal are amber at most. The one alarm face in the product is the freeze throw, and it is not in this round.
- Hairlines never carry meaning alone: «A control whose only affordance is a hairline is a violation» [design/console/DESIGN.md:169-170].
- Text sits only on a ground it has a declared contrast pair with. There are 34 pairs in each theme, listed in appendix B from `web/src/console/console-tokens.css` lines 254 to 287. `--ink` on `--warn-wash` is not one of them, which is why the built last inch is loud by an amber rule on `--raised` and not by a wash (`web/src/console/console-shell.css` lines 665 to 679).
- Radii, fixed by scale: `--r-sm` 7px inputs inside a folded act, `--r-md` 11px buttons and wells, `--r-lg` 14px cards, `--r-xl` 20px the page surface (`design/console/DESIGN.md` lines 604 to 608).

### 1.A.4 · Type

- Two faces only: `--ui` Switzer and `--mono` JetBrains Mono (`design/console/DESIGN.md` lines 225 to 226). The rule that decides: «ask who authored this string.» [design/console/DESIGN.md:228]
- One ruled widening: «THE MONO VOICE SPEAKS THE MACHINE'S CLASSIFICATION, WHOEVER WORDED IT.» [design/console/DESIGN.md:939] That is why a kicker such as `unreached` is mono although a person worded it.
- The ladder is closed, 19 rungs from 21px to 9px (`design/console/DESIGN.md` lines 254 to 272; tokens `--fs-brief` to `--fs-seal-m`): «a builder may use a rung, never a new value» [design/console/DESIGN.md:246-247].
- «Weights: a closed set of three.» [design/console/DESIGN.md:274] They are 500, 600 and 700 (700 for the fate marks only). Body text with no weight set is the browser's normal.
- «Letter-spacing: a closed set of five.» [design/console/DESIGN.md:278] They are .06em, .08em, .14em, .2em and .34em (the wordmark only).
- Uppercase belongs to mono classes only: «A human sentence is never uppercased» [design/console/DESIGN.md:284-285].
- «No two voices ever compete for the same block.» [design/console/DESIGN.md:337] The calm voice owns the open field, the safety voice owns bands and the top strip, the machine voice owns the underside of things (`design/console/DESIGN.md` lines 332 to 339).

### 1.A.5 · Atoms and drawn components

All from `design/console/DESIGN.md` lines 345 to 586 and the candidate. A variant uses these and the built components of 1.A.8.

| Component | What it is | Cite |
|---|---|---|
| `.fill` | the act: a white-ink slab, no border, 600 weight, 15px | DESIGN.md 349, candidate 68-70 |
| `.fill small` | the accountability line; every act that seals carries one and it names the human | DESIGN.md 350 |
| `.ghost` | the gentle alternative: an underlined word, no box | DESIGN.md 351 |
| `.quiet` | a lateral move: a hairline outline | DESIGN.md 352 |
| `.card` | a raised thing, no border | DESIGN.md 353 |
| `.well` | a recessed thing; it holds text the operator did not write | DESIGN.md 354 |
| `.sealchip` | the record's mark, teal, mono | DESIGN.md 355 |
| `.meta`, `.kicker` | mono, uppercase, .06em | DESIGN.md 356 |
| `.actrow` | `.fill` + `.ghost` + the weight-note | DESIGN.md 364-373 |
| `.theact` | the act card | DESIGN.md 375-394 |
| `.case`, `.case.critical` | the case card; critical adds a wash and a hairline, nothing else | DESIGN.md 396-404 |
| `.rail`, `.kv`, `.ref`, `.breakage` | the standing truth | DESIGN.md 406-427 |
| `.entry`, `.entry.presumed`, `.entry.withheld` | the evidence entry | DESIGN.md 433-455 |
| `.grave` | folded `<details>` for the gravest acts | DESIGN.md 475-484, candidate 404-413 |
| `.lentry`, `.correction`, `.fates`, `.sealbtn` | the ledger | DESIGN.md 486-531 |
| `.askwell` | the ask input | DESIGN.md 578-586 |
| `.brief`, `.needs`, `.stormbrief`, `.whisper`, `.doors` | the narrating voice and its doors | candidate 89-106, 116-118 |

Laws that bind these:

- «The gravest button and the gentlest never wear the same clothes» [design/console/DESIGN.md:358].
- «every send act states its human consequence in the action row, in people, beside the button.» [design/console/DESIGN.md:370-371]
- The act card's order: «Order is fixed: kicker → title → draft well → terms → action row.» [design/console/DESIGN.md:377]
- «A model inference rendered in the confirmed style is the gravest surface defect this console can have» [design/console/DESIGN.md:448-449]. A presumed claim leans (italic), sits on a dotted line, and carries the word `presumed` and «no human has confirmed it» [web/src/console/Entry.tsx:45] in amber.
- «a withheld thing says it is withheld, and why.» [design/console/DESIGN.md:453]
- Grave acts: «Each opens to a required reason input and a `.quiet` (never `.fill`) commit.» [design/console/DESIGN.md:476-477] «gravity folds down and slows down.» [design/console/DESIGN.md:482]
- The ask-well never commits an act: «asking is free; acting signs your name.» [design/console/DESIGN.md:583-584]

### 1.A.6 · The spine

| Rule | Value | Cite |
|---|---|---|
| page | max 1040px | DESIGN.md 594 |
| reading column | 640px | DESIGN.md 595 |
| act card | max 600px | DESIGN.md 596 |
| storm brief | max 720px | DESIGN.md 597 |
| ledger and lane column | max 760px | DESIGN.md 598; console-shell.css 595-599 |
| room | `1fr 288px`, one column at 920px | DESIGN.md 599; console-shell.css 109-124 |
| case-room grid | `1.5fr 1fr`, one column at 920px (built stacked: A29) | DESIGN.md 600, 924 |
| masthead | wordmark left, mono meta right: campus, time, the named seat | DESIGN.md 621-624 |

- «The operator's name is on screen at all times.» [design/console/DESIGN.md:624]
- Two strips stand above everything: «Both are structural — they belong to the shell, not to any page.» [design/console/DESIGN.md:627-628] The sandbox strip is S-01. The safety line on the console today is the member surface's line, rendered above the sandbox strip, in a palette with no light theme (`design/console/DESIGN.md` lines 910 and 913, register rows A16 and A19). A variant keeps both strips first, in the built order, and does not restyle them (R-32).
- The built order of the content column, each placement ruled or flagged in `web/src/console/ConsoleShell.tsx` lines 820 to 952: the last inch, the quarantine, the storm queue, the dispatcher lane, the sign-in card when nobody is signed in, then for a card asked by `?card=` the case-room, the holds, the late-disposition facts and the ledger; the rail's `This seat` card to the right. «it stands SECOND in the content column, below the last inch, because an unreached PERSON outranks a destroyed RECORD even when the record is an emergency» [design/console/DESIGN.md:938].
- A card is reached by `?card=<id>` and no picker is drawn (`design/console/DESIGN.md` line 917, A23). The drawn door between a case and its room is the `.quiet` button «Open the case-room» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:336].

### 1.A.7 · States and motion

- Empty: «There is no "no data" illustration and no zero-state card.» [design/console/DESIGN.md:650] Nothing to do is one sentence in the calm voice.
- Loading: «materialize, never spin» [design/console/DESIGN.md:655]. Ruled: «LOADING IS NOTHING STANDS» [design/console/DESIGN.md:899]. The shell paints; content appears when the read lands. No spinner, no skeleton.
- Refusal: a fact with a reason, in amber, never alarm (`design/console/DESIGN.md` lines 669 to 677). «an unreached person is a task for a named human, never a dashboard number nobody works.» [design/console/DESIGN.md:673-674]
- A failed read is an amber admission and never the calm sentence (`web/src/console/Escalations.tsx` lines 451 to 464).
- Sealed: the seal ticks once, 320ms. The chip that says `sealed` with an event id is not built, because an act's event is staged before it is folded into the chain (`design/console/DESIGN.md` line 925, A30).
- Motion (`design/console/DESIGN.md` lines 689 to 697): one easing `cubic-bezier(.22,.61,.36,1)`; hold to sign fills an ink ring over 900ms and an early release commits nothing; focus is an ink ring 2px offset 2px on every interactive element; «sign requires pointer-hold or Space-hold — no accidental Enter» [design/console/DESIGN.md:695].
- «The reduced-motion rule is a safety law, not an accessibility courtesy.» [design/console/DESIGN.md:699] «Reduced motion removes decoration; it may not remove ceremony.» [design/console/DESIGN.md:723-724] An element that spends a safety duration carries `data-safety-motion` and the reduced-motion block excludes it (`web/src/console/console-tokens.css` lines 475 to 482).
- Mobile: «mobile removes structure, never honesty.» [design/console/DESIGN.md:747] «the sign act stays full-width and heavy» [design/console/DESIGN.md:741]. The count, the signer's name and the seal chip survive at every width.

### 1.A.8 · The Escalations grammar, as built

This is the shape every new list in this round takes. Source: `web/src/console/Escalations.tsx`, `Quarantine.tsx`, `Dispatch.tsx`, `Holds.tsx`, and `web/src/console/console-shell.css` lines 565 to 727.

| Part | Built as | Cite |
|---|---|---|
| the lane | `<section class="…" aria-label="…">`, max 760px | Escalations.tsx 450; console-shell.css 595-599 |
| loading | renders nothing | Escalations.tsx 440-442 |
| read failed | `<p class="escrefused" role="status">` with a bold lead, then the reason | Escalations.tsx 460-463 |
| calm | `<p class="esccalm">`, one sentence, only on a read that answered | Escalations.tsx 466-476 |
| populated | `<div class="card esccard">` with a mono `.escwhat` line: the count and its basis | Escalations.tsx 478-490 |
| a row | `.esc`; loud is `.esc.high`: amber kicker and amber left rule, no size change, no red | console-shell.css 662-679 |
| row order | `.esckick` (classification, mono) → `.escwho` (the machine's identity for the row, mono) → `.escwhy` (the human sentence, from the lexicon or the raw word) → `.escmeta` (context and elapsed age) → the act | Escalations.tsx 317-374 |
| loudness | gated on a fact the wire serves, never on a client clock or on taste | Dispatch.tsx 735-739 |
| the act on a row | `.escact`: a `<label class="reasonlabel">`, an `<input class="reasonin">`, then `.actrow` | Escalations.tsx 223-296 |
| the hold | `<button type="button" class="fill signhold">` with its label, a `<small>` accountability line, and `<span class="holdring" data-safety-motion aria-hidden="true">`; pointer-hold or Space-hold for 900ms; Enter is swallowed; release, leave, cancel or blur stops it | Escalations.tsx 238-273 |
| the weight-note | `<p class="wnote" id>` tied to the button by `aria-describedby`: a bold consequence, «The hold is the weight.» [web/src/console/Escalations.tsx:286], and a mono `.wmeta` saying what the act is and is not | Escalations.tsx 284-295 |
| a refused act | `<p class="refused" role="status">` in amber under the act; the row stays | Escalations.tsx 297-302 |
| nobody signed in | `<p class="unsigned">` in place of the act; no disabled button | Escalations.tsx 210-220 |
| after an act | the lane re-reads from the wire; it never patches its own memory | Escalations.tsx 381-387 |
| a row that cannot be acted on | shown with no button | DESIGN.md 938 |
| an act with more than one field | each field a `.reasonlabel` + `.reasonin` (text, number or `<select>`), then one hold | Dispatch.tsx 344-386, 677-723 |
| an act with no reason | the hold alone | Dispatch.tsx 241-245 |
| the name on the act | the session's, from `whoami`; the body never carries one | Escalations.tsx 173-176 |

### 1.A.9 · Sentence shapes he has ruled as classes

A43's first round ruled four shapes for every hold ceremony, and A44 extended them. A BUILDER'S sentence in this round takes these shapes; each new instance still owes his cite (R-24).

| Class | Ruled shape | Cite |
|---|---|---|
| the accountability line | «the drawn present-tense form where he drew it; the participle-by form for every act he did not.» [design/console/DESIGN.md:939] Example: S-15 | DESIGN.md 939 |
| the reason well's question | «<the true question of this act>, in your words» [web/src/console/Escalations.tsx:225-226]. Example: S-13 | Escalations.tsx 224-229 |
| the hold label | begins `Hold to`. Example: S-14 | Escalations.tsx 257-258 |
| no seat, no act | his drawn lead clause, then one imperative naming the act withheld. Example: S-12 | Escalations.tsx 212-218 |
| the weight-note's tail | S-05's second sentence, verbatim | candidate 306 |
| the fallback when a refusal carries no sentence | `the <act> was refused (<status>)`. Example: S-30 | Escalations.tsx 186-191 |

### 1.A.10 · The DON'Ts

All eleven bind (`design/console/DESIGN.md` lines 755 to 784). The ones this round is most likely to break: «No soft claims — presumed is never confirmed.» [design/console/DESIGN.md:763] «No bare numbers.» [design/console/DESIGN.md:767] «No silent anything.» [design/console/DESIGN.md:770] «No urgency theatre.» [design/console/DESIGN.md:773] «No commit without ceremony.» [design/console/DESIGN.md:777] «No spinner, no bounce, no slide-in.» [design/console/DESIGN.md:780] «No anonymous gravity.» [design/console/DESIGN.md:782]

### 1.A.11 · What a console screen must satisfy today (the machine's checks)

A chosen variant is built into `web/src/console/`. These checks then read it. A variant that cannot pass them is not buildable as drawn. A new screen file also moves pins that are his to approve (R-34).

| Check | What it refuses | Cite |
|---|---|---|
| colour | a colour literal anywhere but the token sheet | packages/spine/tests/test_console_design.py 692 |
| voices | a `font-family` that is not one of the two | test_console_design.py 836 |
| ladder | a font size that is not a rung | test_console_design.py 909 |
| inline style | any `style=` attribute in a console component | test_console_design.py 884 |
| safety motion | a reduced-motion rule that reaches the 900ms or 3000ms holds | test_console_design.py 740 |
| the committing clock | an act that commits on a timer other than `HOLD_MS` (900) or `FREEZE_HOLD_MS` (3000) | test_console_design.py 780, 993 |
| amber, never alarm | an `--alarm-` token in any rule that names `.esc` | test_console_design.py 942 |
| act panels | a panel that collects a typed reason and is not declared in `ACT_PANELS` | test_console_design.py 74-77, 1082 |
| lexicon | a wire word with no entry; a sentence with no cite; prose composed where the map answers `null` | packages/spine/tests/test_console_lexicon.py 439, 563, 963 |
| refusals | a reader that renders `detail` without first checking it is a string | test_console_lexicon.py 1208-1220 |
| ruled or docketed | a console surface that no ratified sheet governs and no docket names | packages/spine/tests/test_console_panel_sentences.py 1293 |
| ruled surfaces | on `Escalations.tsx`, `Quarantine.tsx`, `CaseRoom.tsx` and `ConsoleShell.tsx`, any human-readable string that is in no ratified row for that surface; the scan's count is pinned at 110 | test_console_panel_sentences.py 1228 |

The lexicon's law for a wire word with no sentence: «`null` is the caller's instruction to render the literal RAW — never a cue to compose prose at the call site» [web/src/console/lexicon.ts:436-438].

### 1.A.12 · What was decided on 22 November 2026, under his delegation

His delegation: «Decide, record, I strike (Recommended)» [SCRATCH/rulings-2026-11-22.md:5]. Each decision below was taken under it. He may strike any of them, and a variant treats them as the round's frame, not as his seated word.

| Decided | Words and cite |
|---|---|
| the answering seat gets a screen | «Build the panel now, as a card in the grammar you already ruled for new console lists.» [SCRATCH/owed/drafts/decision-appeals-panel.md:12] |
| this goes beyond ruling 252 for the seat only | ruling 252: «No new surface beyond the report door and the receipt; wording under the DRAFT mark.» [PRODUCT_RULINGS.md:1135] |
| who answers | «the seat that holds the appeal answers it, and that seat is never the one whose act she contests.» [SCRATCH/owed/drafts/decision-who-may-answer-an-appeal.md:5] |
| taking over | «Another seat takes it over only by its own recorded act with a reason» [SCRATCH/owed/drafts/decision-who-may-answer-an-appeal.md:7] |
| nobody else on the campus | «If the campus has no other, the appeal stays open and her page says only that she contested, as it does today when nobody holds it.» [SCRATCH/owed/drafts/decision-who-may-answer-an-appeal.md:8] |
| a contested handling's answers | «In substance: that the first decision stands; that it was wrong, with the correction that follows; and the record-expired answer that exists.» [SCRATCH/owed/drafts/decision-answers-to-a-contested-handling.md:7] |
| the coverage question | «The four coverage answers stay as they are for the coverage question.» [SCRATCH/owed/drafts/decision-answers-to-a-contested-handling.md:7] |
| the clock | «when no authorized human has answered her contest by the end of the campus's clock, the contest becomes an open, sealed escalation that seats see and the on-call human is paged for, and it stays visible until a named human answers her.» [SCRATCH/owed/drafts/issue-unanswered-appeal-clock.md:3] |
| what ends the clock | «The answer ends it, and only the answer» [SCRATCH/owed/drafts/issue-unanswered-appeal-clock.md:10] |
| the twelve acts | «Screens only. No new route, no change to who may act, to what an act seals, or to any refusal.» [SCRATCH/owed/drafts/issue-console-acts-on-screen.md:30] |
| where each stands | «Each control stands where its card or notice already is, in the grammar the design already has» [SCRATCH/owed/drafts/issue-console-acts-on-screen.md:31] |
| the ceremony | «Each grave act keeps the hold-to-sign ceremony and its keyboard path.» [SCRATCH/owed/drafts/issue-console-acts-on-screen.md:26] |
| refusals | «with no session the control is not offered and the reason is said; a card of another campus gets the same flat miss as one that does not exist; an act the state refuses shows a sentence, never the raw refusal text; no control accepts a typed name in place of the session's seat.» [SCRATCH/owed/drafts/issue-console-acts-on-screen.md:23] |
| retries | «a second press, a lost reply, or a session that ends mid-act never applies the act twice, and after signing in again the screen shows what was recorded.» [SCRATCH/owed/drafts/issue-console-acts-on-screen.md:24] |
| a follow-up | «A witnessed operator takes a follow-up by one recorded act; the row then shows who has it and since when; a follow-up nobody has taken within a time you set joins the stale-silence signal that already reaches a human, once for the notice and not once per person. Nothing is assigned at opening.» [SCRATCH/owed/drafts/decision-who-owes-an-ordinary-follow-up.md:13] |
| sign-out | «The builder places it in the existing grammar and enters it in his register for his word; it is not quietly decided.» [SCRATCH/owed/drafts/comment-602-sign-out-control.md:10] |

## 1.B · The sentences that are seated, verbatim

Used exactly, including punctuation, the dash and the dot separators. A slot in braces is filled from the record, never with a person's name the wire did not serve.

| Key | Sentence and cite | Where it is used |
|---|---|---|
| S-01 | «SANDBOX — non-production · every person and place is fictional · nothing here can reach a phone» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:274] | the first strip of the console, every frame |
| S-02 | «Emergency now? Call 911, then Campus Safety 555-0199. This console routes notices — it never rescues.» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:275] | drawn for the console's safety line; on no screen today (A19). Not to be added by a variant |
| S-03 | «asking is free; acting signs your name.» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:280] | the lead clause of every no-seat sentence, capitalised as built |
| S-04 | «signs R. Okafor · reason required · sealed» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:304] | the drawn accountability line (signing a notice) |
| S-05 | «143 phones will ring. The hold is the weight.» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:306] | the drawn weight-note; its second sentence closes every weight-note |
| S-05b | «The hold is the weight.» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:306] | that second sentence alone: the tail of every weight-note, marked on its own |
| S-06 | «▸ Issue a correction — an event beside the original, never over it» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:409] | the summary of the drawn correction fold (OA-10) |
| S-07 | «The correction reaches the same audience through the same machinery.» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:410] | inside that fold. See R-11 before using it |
| S-08 | «what changed (required)» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:411] | drawn as the input's placeholder. See R-12 |
| S-09 | «Draft correction» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:411] | the drawn `.quiet` button of that fold. See R-10 |
| S-10 | «gateway_accepted is the most this room will claim — never “read”.» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:400] | the delivery-honesty ceiling, wherever a send is spoken of |
| S-12 | «Asking is free; acting signs your name. Sign in to close this last inch.» [web/src/console/Escalations.tsx:215-218] | the last inch with nobody signed in (FU frames) |
| S-13 | «How you reached them, in your words» [web/src/console/Escalations.tsx:228] | the last inch's reason question |
| S-14 | «Hold to close the last inch» [web/src/console/Escalations.tsx:258] | the last inch's hold |
| S-15 | «closed by {seat.display_name} · reason required · sealed» [web/src/console/Escalations.tsx:267] | the last inch's accountability line |
| S-16 | «One person comes off the last inch.» [web/src/console/Escalations.tsx:285] | the last inch's consequence |
| S-17 | «your claim to have reached them — never a delivery the wire proved» [web/src/console/Escalations.tsx:293] | under that consequence |
| S-18 | «{loud ? 'high need · unreached' : 'unreached'}» [web/src/console/Escalations.tsx:324] | the last inch's kicker, both values |
| S-19 | «notice owned by» [web/src/console/Escalations.tsx:355] | the row's meta, before the notice's desk |
| S-20 | «this notice’s context is not readable from this seat» [web/src/console/Escalations.tsx:358] | the row's meta when the notice cannot be read |
| S-21 | «a harm correction: this person is owed an apology» [web/src/console/Escalations.tsx:362] | the row's meta for a harmed person |
| S-22 | «· waiting» [web/src/console/Escalations.tsx:367] | the row's meta, before the elapsed age |
| S-23 | «unreached · a named human is owed» [web/src/console/Escalations.tsx:483] | the last inch's count line, after the number |
| S-24 | «the last inch could not be read from this seat» [web/src/console/Escalations.tsx:461] | the last inch's read failure |
| S-25 | «no operator is signed in — the last inch names an unreached person, so it answers only to a witnessed seat» [web/src/console/Escalations.tsx:412-413] | the last inch with no session |
| S-26 | «the read failed (${r.status})» [web/src/console/Escalations.tsx:418] | the read-failure fallback, ruled as a class |
| S-27 | «the read answered with no record» [web/src/console/Escalations.tsx:433] | a read that answered in no known shape, ruled as a class |
| S-28 | «Unreached — the last inch» [web/src/console/Escalations.tsx:450] | the last inch's name to a screen reader |
| S-29 | «No one is unreached — every notice’s audience has been reached, or its last inch is already worked.» [web/src/console/Escalations.tsx:473-474] | the last inch's calm |
| S-30 | «the close was refused (${r.status})» [web/src/console/Escalations.tsx:191] | the last inch's refusal fallback |
| S-31 | «the channel window ran out and the machine could not confirm reaching them — the last inch is a human’s to walk.» [web/src/console/lexicon.ts:420-421] | a follow-up's why, reason `unreached_timeout` |
| S-32 | «their endpoint is suppressed, and they are still owed this notice on another handle — the obligation survives the suppression.» [web/src/console/lexicon.ts:417-418] | reason `endpoint_suppressed` |
| S-33 | «the channel is dead and no clock will fix it — the machine will not try again, so reaching them is a human’s walk.» [web/src/console/lexicon.ts:409-410] | reason `channel_failed` |
| S-34 | «signed, not yet sent» [web/src/console/lexicon.ts:341] | a notice in state `approved`: the state OA-5 acts on |
| S-35 | «withdrawn before it flew» [web/src/console/lexicon.ts:355] | a notice in state `withdrawn`: after OA-5 |
| S-36 | «drafted, unsigned» [web/src/console/lexicon.ts:344] | a notice in state `draft`: where OA-4 stands |
| S-37 | «awaiting signature» [web/src/console/lexicon.ts:352] | a notice in state `pending_approval` |
| S-38 | «Notice withdrawn» [web/src/console/lexicon.ts:242] | the ledger headline after OA-5 |
| S-39 | «Correction issued» [web/src/console/lexicon.ts:189] | the ledger headline after OA-10 folds |
| S-40 | «Case opened» [web/src/console/lexicon.ts:296] | the ledger headline of a report's arrival |
| S-42 | «Approve this notice» [web/src/console/CaseRoom.tsx:487] | the sign panel's title, where OA-4 stands |
| S-43 | «Why this notice, in your words» [web/src/console/CaseRoom.tsx:561] | the sign panel's reason question |
| S-44 | «cap · channel order withheld from this read — not yet on the wire» [web/src/console/CaseRoom.tsx:554] | the sign panel's machine-voice admission; the model for saying what a read does not serve |
| S-47 | «Your report is not something the campus can act on.» [packages/spine/api/receipt_door.py:134] | what the reporter's page says after OA-3 (first sentence) |
| S-48 | «Your report about {place} has been given to {owner role}.» [exchange/SEATED_SENTENCES_2026-09-24.md:51] | what her page says after routing (OA-2) |
| S-49 | «The work you reported at {place} has been recorded as done.» [exchange/SEATED_SENTENCES_2026-09-24.md:52] | what her page says after a `done` close (OA-6) |
| S-50 | «Your report about {place} is closed. The fix held.» [exchange/SEATED_SENTENCES_2026-09-24.md:53] | what her page says after verification (OA-7) |
| S-52 | «Thank you. A person will read this.» [exchange/SEATED_SENTENCES_2026-09-24.md:57] | his seated promise to a person who contests. The appeals card is where that person reads it |
| S-53 | «If this is an emergency, call 911 or campus safety now. Campus follow-up about {place}: the work you reported has been recorded as done. Open the link in this message to tell us whether it held. Reply STOP to opt out of routine texts.» [exchange/SEATED_SENTENCES_2026-09-24.md:12] | the text the reporter receives when OA-8 is approved |
| S-54 | «You told us about {place}. The work has been recorded as done. One question, from where you are:» [exchange/SEATED_SENTENCES_2026-09-24.md:15] | the lead of the page that text opens |
| S-55 | «You reported a door or entrance that could not be used. Can it be used now?» [exchange/SEATED_SENTENCES_2026-09-24.md:21] | one of twelve seated questions, one per leaf, lines 21 to 32 of that file. Use the one for the fixture's leaf |
| S-56 | «Yes · No · I can't tell from here.» [exchange/SEATED_SENTENCES_2026-09-24.md:34] | the reporter's three answers |
| S-58 | «Verification: {class} chosen by {actor}.» [exchange/SEATED_SENTENCES_2026-09-24.md:63] | the ledger headline for `verification.class_selected`; seated, and `null` in the lexicon today |
| S-59 | «Verified: the fix held, attested by {actor}.» [exchange/SEATED_SENTENCES_2026-09-24.md:64] | the ledger headline for `verification.confirmed`; seated, and `null` in the lexicon today |
| S-60 | «A harm correction on this card waits for its confession.» [PRODUCT_RULINGS.md:1228] | seated by ruling 267 for a card whose correction has no apology yet (OA-11) |
| S-61 | «A harm correction on this card waits for a person to be reached.» [PRODUCT_RULINGS.md:1228] | seated by ruling 267 |
| S-62 | «A harm correction on this card is not yet made right.» [PRODUCT_RULINGS.md:1228] | seated by ruling 267 |
| S-64 | «“Sign out”» [PRODUCT_RULINGS.md:1291] | seated for the member's door. The console's label is BUILDER'S and may match it |
| S-68 | «THE TYPIST IS A NAMED HUMAN. The console's draft well gains the field; the operator's seat is the author; the text is shown in the well exactly as it will render; the sign act signs it. The machine never fills it.» [packages/spine/api/console_api.py:2088-2091] | the law of OA-4, as the route's own text quotes it from the A45 v2 sheet. That sheet is not in this tree; the quotation is the route's |
| S-70 | «A named operator approves each ask» [PRODUCT_RULINGS.md:611] | ruling 136, the law of OA-8 |
| S-71 | «every episode still needs its own claim and keeps its own clock» [PRODUCT_RULINGS.md:84] | ruling 128, the law of OA-12 |

Seated sentences on built surfaces this round does not change (the sign panel, the refusal panel, the quarantine, the freeze switch) are listed with their cites in `packages/spine/tests/test_console_panel_sentences.py` lines 360 to 548. A variant that shows one of those surfaces shows it as built.

## 1.C · The product's present drafts, and its marks

| Key | Sentence and cite | Where it is today |
|---|---|---|
| D-01 | «You said this was wrong. A named human holds that.» [packages/spine/appeal.py:238] | her page while a seat holds her contest |
| D-02 | «You said this was wrong.» [packages/spine/appeal.py:239] | her page while nobody holds it |
| D-03 | «Answered: {outcome}.» [packages/spine/appeal.py:245] | her page once answered |
| D-04 | «you were covered» [packages/spine/appeal.py:247] | fills D-03 |
| D-05 | «you should have been covered, and a correction follows» [packages/spine/appeal.py:248-249] | fills D-03 |
| D-06 | «you were correctly not covered» [packages/spine/appeal.py:250] | fills D-03 |
| D-07 | «the record has expired under {policy}» [packages/spine/appeal.py:252] | fills D-03 |
| D-08 | «The person who checked found that our notice did reach you.» [packages/spine/appeal.py:263] | her page, after `covered` |
| D-09 | «The person who checked found that you should have been told, and that we did not tell you.» [packages/spine/appeal.py:264-265] | her page, after `should_have_been` |
| D-10 | «The person who checked found the problem was not where you were, so no notice went to you.» [packages/spine/appeal.py:266-267] | her page, after `correctly_not_covered` |
| D-11 | «We no longer keep the record that would show what happened, so we cannot say more than this.» [packages/spine/appeal.py:268-269] | her page, after `record_expired` |
| D-12 | «If you think that is wrong, report it again and say why.» [packages/spine/api/receipt_door.py:150] | her page after a not-campus verdict, following S-47 |
| D-13 | «Your report was opened again. We do not know yet what happens next.» [packages/spine/api/receipt_door.py:151-152] | her page after a reopen (OA-9) |
| D-14 | «Your report was looked at again. The campus had decided it was not something the campus can act on, and that decision was wrong. It is back with the campus, and a person will look at it next. We do not know yet who will handle it. You do not need to report it again.» [packages/spine/api/receipt_door.py:116-120] | her page when a not-campus verdict was the error |
| D-15 | «DRAFT, not locked» [web/src/console/Holds.tsx:575] | THE CONSOLE'S MARK. One `<p class="exportnote">` per changed row or card, as text |
| D-16 | «DRAFT — not seated» [packages/spine/api/receipt_door.py:138] | THE MEMBER PAGE'S MARK, a `<small>` after each unseated sentence |
| D-17 | «Asking is free; acting signs your name. Sign in to {act}.» [web/src/console/Dispatch.tsx:236] | the no-seat sentence as built on the lanes no sitting has ruled |
| D-18 | «nobody can say whether the message reached them, and the machine will not try again — the last inch is a human’s to walk.» [web/src/console/lexicon.ts:428-430] | drafted for reason `outcome_unknown`, not wired: the row renders the raw word today |
| D-19 | «We received what you said, and the campus will see it too.» [packages/spine/api/receipt_door.py:176] | her page, the moment she contests |
| D-20 | «We have your report. The campus has not yet decided who will handle it. A person will look at it next.» [packages/spine/api/receipt_door.py:142-143] | her page while routing found no seat (OA-2) |

**How the mark is worn in this round.** The console's rule as built: «RULING 147 — a changed operator screen carries his phrase "DRAFT, not locked" once, as text an assistive technology reads.» [web/src/console/Holds.tsx:566-567] The rule behind it: «Until you seat a sentence it renders only on a fictional campus under a DRAFT mark; on a real campus it cannot render and its capability stays off» [PRODUCT_RULINGS.md:1195]. So:

1. Every new card and every changed row in a variant carries D-15 once, as visible text in the reading order, not as a tooltip, an image or a colour (R-28).
2. Where a variant shows the seat what the member will read, the member's sentence is quoted with its own mark D-16 after each unseated sentence, as her page shows it.
3. An H placeholder is shown in its brackets, in the slot where the sentence will stand. It is never replaced by a guess.

## 1.D · The sentences that are his to write

No sentence exists for these. A variant shows the placeholder exactly as written here, brackets included, in the slot where the sentence will stand, and marks the element `data-words="H-n"`. The text in the brackets says what kind of sentence it is. It is not a draft of the sentence.

| Key | Placeholder | Where |
|---|---|---|
| H-1 | [his sentence: the name of the appeals card, as a screen reader announces it] | AP-1 |
| H-2 | [his sentence: the calm line when no appeal is open on this campus] | AP-1 |
| H-3 | [his sentence: the count line of the appeals card, with what the count is a count of] | AP-1 |
| H-4 | [his sentence: the classification of an appeal this seat holds] | AP-2 |
| H-5 | [his sentence: the classification of an appeal another seat holds] | AP-2 |
| H-6 | [his sentence: the classification of an appeal nobody holds] | AP-2 |
| H-7 | [his sentence: what a seat is told when the appeal contests that seat's own act, so the answer is not that seat's to give] | AP-2, AP-5 |
| H-8 | [his sentence: the lead that says these words are hers, written by the person who contests] | AP-2 |
| H-9 | [his sentence: the answer "covered", as the answering seat reads it] | AP-3 |
| H-10 | [his sentence: the answer "should have been covered", as the answering seat reads it] | AP-3 |
| H-11 | [his sentence: the answer "correctly not covered", as the answering seat reads it] | AP-3 |
| H-12 | [his sentence: the answer "the record has expired", as the answering seat reads it] | AP-3 |
| H-13 | [his sentence: the answer to a contested handling that the first decision stands] | AP-4 |
| H-14 | [his sentence: the answer to a contested handling that the first decision was wrong and a correction follows] | AP-4 |
| H-15 | [his sentence: the answer to a contested handling that the record has expired] | AP-4 |
| H-16 | [his sentence: what she reads on her page when the first decision stands] | AP-4 |
| H-17 | [his sentence: what she reads on her page when the first decision was wrong and a correction follows] | AP-4 |
| H-18 | [his sentence: the question above the answer's reason, in the ruled shape that ends "in your words"] | AP-3, AP-4 |
| H-19 | [his sentence: where the typed reason goes, and that she reads a seated sentence and never the typed reason] | AP-3, AP-4 |
| H-20 | [his sentence: that an answer is sealed once and cannot be amended, said before the hold] | AP-3, AP-4 |
| H-21 | [his sentence: the consequence of answering, in people, beside the button] | AP-3, AP-4 |
| H-22 | [his sentence: what this seat now owes after answering that she should have been covered or that the decision was wrong] | AP-3, AP-4 |
| H-23 | [his sentence: the label of the retention-policy field for the record-expired answer] | AP-3, AP-4 |
| H-24 | [his sentence: the hold label for answering an appeal] | AP-3, AP-4 |
| H-25 | [his sentence: the accountability line of an answer, in the ruled participle-by form] | AP-3, AP-4 |
| H-26 | [his sentence: the name of the act by which another seat takes an appeal over, and its reason question] | AP-5 |
| H-27 | [his sentence: the consequence of taking an appeal over from the seat that holds it] | AP-5 |
| H-28 | [his sentence: what the row says once an appeal has passed its clock unanswered] | AP-2, AP-6 |
| H-29 | [his sentence: what the row says when an appeal has passed its clock and nobody holds it] | AP-6 |
| H-30 | [his sentence: what the row says when the appeal's own words tripped the emergency wire and that hold is live] | AP-2 |
| H-31 | [his sentence: the act named after "Sign in to" when nobody is signed in and an appeal waits] | AP-3 |
| H-32 | [his sentence: what a seat is told when the appeal was answered already and that answer stands] | AP-3 |
| H-33 | [his sentence: the question that asks whether this report is safety-adjacent, which can override a member's routine opt-out] | OA-1 |
| H-34 | [his sentence: what a seat is told when ratifying replaces an earlier named human's verdict] | OA-1 |
| H-35 | [his sentence: the name of the not-campus verdict on the console] | OA-3 |
| H-36 | [his sentence: the consequence of the not-campus verdict: the case closes, she is told, and she may contest it] | OA-3 |
| H-37 | [his sentence: the reason question for a not-campus verdict, in the ruled shape] | OA-3 |
| H-38 | [his sentence: the label of the one line a named human types for the people this notice reaches] | OA-4 |
| H-39 | [his sentence: what the well says when a line is saved and this notice's words have no place for it, so nobody will receive it] | OA-4 |
| H-40 | [his sentence: that the typed line is signed for at approval and cannot change afterwards] | OA-4 |
| H-41 | [his sentence: the consequence of withdrawing a signed notice before it is sent: nobody is reached] | OA-5 |
| H-42 | [his sentence: that attesting here weakens a person-facing check to an operator's word, and that the weakening is recorded] | OA-7 |
| H-43 | [his sentence: the consequence of attesting: the case closes as verified on this seat's word] | OA-7 |
| H-44 | [his sentence: the name of this lawful reason for attesting, as a seat reads it] | OA-7, six times |
| H-45 | [his sentence: the name of the act that approves asking the reporter whether the fix held, and its reason question] | OA-8 |
| H-46 | [his sentence: the consequence of approving the ask: one person is asked once, by text] | OA-8 |
| H-47 | [his sentence: why the reporter cannot be asked, for this refusing term] | OA-8, five times |
| H-48 | [his sentence: what the row says of the ask in this state] | OA-8, seven states |
| H-49 | [his sentence: the question that asks who was harmed, answered by a human and never by the machine] | OA-10 |
| H-50 | [his sentence: that the name on this correction will stand as the approver of the apology that follows] | OA-10 |
| H-51 | [his sentence: what the screen says of a correction that is staged and not yet sealed] | OA-10, OA-11 |
| H-52 | [his sentence: the hold label and accountability line for naming the harm, if the hold binds] | OA-10 |
| H-53 | [his sentence: the name of the act that authorizes the apology and sets how long it stands] | OA-11 |
| H-54 | [his sentence: the label of the apology's end time, which has no default] | OA-11 |
| H-55 | [his sentence: that the apology goes out under the name of the human who named the harm, and that this seat sets only its clock] | OA-11 |
| H-56 | [his sentence: the consequence in people: who receives the apology, and that nobody under a live STOP is sent it] | OA-11 |
| H-57 | [his sentence: the name of the emergency-handoffs card, as a screen reader announces it] | OA-12 |
| H-58 | [his sentence: the calm line when no emergency handoff is open] | OA-12 |
| H-59 | [his sentence: the count line of the emergency-handoffs card, with what the count is a count of] | OA-12 |
| H-60 | [his sentence: the classification of a handoff nobody has claimed] | OA-12 |
| H-61 | [his sentence: the classification of a handoff a named seat owns] | OA-12 |
| H-62 | [his sentence: the classification of a handoff whose owner has left the directory] | OA-12 |
| H-63 | [his sentence: the classification of a handoff whose first deadline was missed] | OA-12 |
| H-64 | [his sentence: the claim's reason question, hold label and accountability line] | OA-12 |
| H-65 | [his sentence: the consequence of claiming: this seat owns the follow-through, and it is not a claim that the person is safe] | OA-12 |
| H-66 | [his sentence: what the card says when several emergencies wait at once] | OA-12 |
| H-67 | [his sentence: the act named after "Sign in to" when nobody is signed in and an emergency handoff waits] | OA-12 |
| H-68 | [his sentence: what the row says of a follow-up nobody has taken] | FU-1 |
| H-69 | [his sentence: what the row says of a follow-up a named seat has taken, and since when] | FU-1, FU-2 |
| H-70 | [his sentence: the name of the act that takes a follow-up] | FU-2 |
| H-71 | [his sentence: the consequence of taking it: a named human has it, and nobody has yet been reached] | FU-2 |
| H-72 | [his sentence: what the row says when a follow-up went untaken past the campus's time] | FU-1 |
| H-73 | [his sentence: what the operator is told that signing out here does and does not end] | SO-1 |

Where a placeholder covers several sentences (H-44 six times, H-47 five times, H-48 seven times), each instance is shown as the placeholder followed by the raw wire word in mono, so a reader can tell them apart.

---

# PART 2 · THE INVENTORY

Every screen, panel, control and state this round covers. Each item has an id; each state has a token; `ITEM/state` is one frame a variant must render (appendix A is the full list). Fictional data for every frame is fixed in appendix C so three variants show the same case.

**Three reading rules.**

1. *The record holds* lists the fields the named route or read really returns. A variant shows nothing else as if it were served. A thing no route serves is NOT ON THE WIRE and appears only inside an element marked for the register.
2. *Never shows* is a wall, not a preference.
3. A sentence is marked SEATED, DRAFT TODAY, HIS TO WRITE, BUILDER'S or SERVER, with its key or its cite.

## 2.0 · What every act in this round shares

These states exist for every act that seals something. They are rendered in full on four reference ceremonies: `AP-3` (a new act on a new seat-scoped card), `OA-10` (a drawn grave act on a card), `OA-12` (an act whose refusals arrive as objects and which can be replayed) and `FU-2` (an act added to a surface whose sentences are ruled). Every other act frame carries `data-inherits` naming one of the four, and renders only its own states.

| State | What is true | What the screen says, and whose words |
|---|---|---|
| `noseat` | Nobody is signed in, or the seat went while the page was open. No act is offered; no disabled button stands in for one. | The ruled class: S-03's clause capitalised, then one imperative naming the act (BUILDER'S, in the shape of S-12 and D-17), except for an appeal (H-31) and an emergency handoff (H-67), where the imperative is his. |
| `absent` | The card, notice or task is not in the state that calls for the act. | The control is not rendered. Where the operator would otherwise wonder, one sentence says what the record's state is, using the lexicon's sentence or the raw word in mono. |
| `rest` | Signed in; the act is offered; nothing typed. The hold is not armed. | The reason question (class of S-13). The unarmed hold must say in text what is missing (part 3, A-6; R-30). |
| `ready` | Every required field holds a visible character. Before the hold the frame states: what will be sealed, under whose name (the session's `display_name`), whether it can be undone, and what the affected person will read. | Hold label (class of S-14), accountability line (class of S-15), consequence + «The hold is the weight.» [S-05b] + the mono line saying what the act is not (class of S-17). |
| `holding` | Space or pointer is down; the ink ring fills for 900ms. Nothing is sent until it completes. | No new words. The ring is `aria-hidden`; progress is not announced as it fills (R-29 covers the operator who cannot sustain a press). |
| `released-early` | The press ended before 900ms. Nothing was sent. | Nothing changes on screen except the ring is gone. The typed words remain. |
| `sending` | The request left; no answer yet. The inputs are disabled. A slow network keeps this state. | No spinner. The button's own label may change to a present participle as the sign-in does: «{state === 'sending' ? 'Signing in…' : 'Sign in'}» [web/src/console/ConsoleShell.tsx:236]. |
| `done` | The route answered 2xx. The surface re-reads and shows what the read returns. | It says what the route returned and what the re-read shows. It does not say `sealed` with an event id (A30: the event is staged first). Result announced; focus placed (A-7). |
| `refused` | The route answered 409 with a string. | In amber under the act, `role="status"`. The server's sentence is shown whole when it is a plain sentence. Where the server's sentence carries an internal handle (a migration number, a constraint name, a section sign, a route path, a state tuple), the screen shows a plain BUILDER'S sentence instead and never the handle. The row stays as it was. |
| `refused-list` | The route answered 422 with a list (a model validation). | The fallback class (S-30's shape). The screen must have prevented it where it can: a field's shape is checked before the hold arms. |
| `flat-miss` | The route answered 404. The id is absent, another campus's, or not readable; the answer does not say which. | SERVER, shown whole: each flat miss is quoted at its act. |
| `session-ended` | The route answered 401 during the act. Nothing was recorded. | SERVER: «this seat has no witnessed session — an operator must sign in. This refusal does not say whether a session was absent, expired, or forged, deliberately.» [packages/spine/api/session.py:403-405] The typed words are kept on screen. The sign-in card is offered. After signing in, the surface re-reads and shows what the record holds (SE-1). |
| `outcome-unknown` | The request was sent and no answer came (offline, a dropped reply, a timeout). The act may or may not have landed. | The screen claims neither. It says the outcome is not known, re-reads when it can, and shows what the read returns. It does not offer a blind second send while the outcome is unknown. BUILDER'S. |
| `second` | The same act is tried again after it landed (by this seat or another). | SERVER 409 where the store speaks one. Where the store names the operator who already acted, the screen shows that name; it never names the affected person in a refusal. |

**Slow and offline.** There is no timer on any act that expires it. Elapsed ages are coarse, largest unit only (`web/src/console/Escalations.tsx` lines 98 to 106), and do not tick the page under the operator.

**What no act may ever accept.** A typed name. Every route in this round takes the name from the session and refuses a body that carries one.

## 2.1 · (d) Sign-out, and the shell around it

### SO-1 · Sign out

- **Who, when.** Any signed-in operator, at the end of a shift or on leaving a shared desk. The cookie lasts twelve hours (`packages/spine/api/session.py` line 208).
- **The record holds.** `GET /api/console/session/whoami`: `operator_id`, `handle`, `display_name`, `tenant_id`, `seat` (`web/src/console/ConsoleShell.tsx` lines 52 to 58). `POST /api/console/session/logout` returns `{signed_out: true}` (`packages/spine/api/session.py` lines 861 to 869). Nothing is sealed and no ledger entry is written.
- **What is true and must not be overstated.** «this clears the browser's copy and nothing more; a token already copied elsewhere stays valid until it expires» [packages/spine/api/session.py:864-866]. The screen may say this browser is signed out. It may not say the session has ended everywhere.
- **Never shows.** A password, a token, any other operator's session.
- **Where it stands.** Not drawn: the masthead draws one seat string and no control (R-1). What signing out is said to do is his (R-21).

| State | What is true | Sentence |
|---|---|---|
| `rest` | Signed in; the control is reachable by keyboard from the seat's name. | Label BUILDER'S; S-64 is the member door's seated label. |
| `sending` | The request left. | BUILDER'S. |
| `done` | `whoami` now answers 401. The masthead says «no operator signed in» [web/src/console/ConsoleShell.tsx:92]. The sign-in card stands («Sign in to the console» [web/src/console/ConsoleShell.tsx:187]). Every gated read shows its own no-session admission (S-25 for the last inch). Result announced; focus goes to the sign-in card's heading. | As built, plus H-73. |
| `failed` | The request could not be sent or the server answered an error. The cookie may still be live. The screen does not say signed out. | BUILDER'S. |
| `second` | Pressed when already signed out (another tab). The route still answers `signed_out: true`. Same outcome as `done`. | As `done`. |
| `unsent-text` | A reason is typed in some act's well and not sent. Signing out drops it: the gated lanes remount when the seat changes (`web/src/console/ConsoleShell.tsx` lines 66 to 81). The operator is told before it is lost. | BUILDER'S confirmation. |
| `offline` | No network. Same as `failed`: the cookie is still in the browser. | BUILDER'S. |

### SE-1 · A session that ends while the console is open

- **Who, when.** An operator whose twelve hours ran out, or who signed out in another tab, mid-act or mid-read.
- **The record holds.** `whoami` → 401. Each gated read → 401. Each act → 401 with the SERVER sentence in 2.0.

| State | What is true | Sentence |
|---|---|---|
| `room-after-expiry` | The masthead says nobody is signed in. Gated lanes show their admissions, never their calm lines. Words typed into a well before the 401 are still on screen in the frame where the act was refused. | SERVER + as built. |
| `signed-in-again` | The same operator signs in. The lanes re-read. The act that was refused is shown as the record now holds it: not done, with the typed words kept, so they are not asked for twice. If a different operator signs in, the typed words are gone, and the screen does not present one person's words under another's name. | BUILDER'S. |

**As built today, said so that no variant overstates it.** An act refused with 401 shows the server's sentence and keeps the typed words. The shell asks who is signed in only when the page loads and after a sign-in (`web/src/console/ConsoleShell.tsx` lines 100 to 127), so no sign-in card appears until the page is reloaded; and when the seat is read again every gated lane is remounted (lines 66 to 81), so the typed words are lost. Both frames above describe what the decided acceptance asks for, and they need a build.

There is no warning before the session ends and no way to extend it from the console (R-20).

### RM-1 · The room with the new cards in it

- **Who, when.** Every operator, every time the console opens.
- **What is ruled.** The order in 1.A.6. Where the appeals card, the emergency-handoffs card and the triage acts stand in that order is not ruled (R-2).

| State | What is true |
|---|---|
| `calm-all` | Every seat-scoped lane has answered and is empty. The page is near dark: one calm sentence per lane, no cards, no counts of zero. |
| `storm-all` | Every lane holds rows from appendix C at once. The frame shows the order the variant proposes, marked R-2, and what an operator meets first. |

## 2.2 · (a) The appeal answer

**The people.** A member contested something through her receipt or asked the standing question; she is waiting, and his seated promise to her is S-52. The named human who holds her appeal reads it and answers it. A person in harm's way may be behind it: "I should have been warned" is a contest too. The moment she contested, her page told her D-19. That the seat has a screen at all was decided beyond ruling 252 (R-3).

**Two kinds of appeal, told apart by the record.** `concerns` holds either `{report_id, description}`, a contest of how her report was handled, or `{uncovered_claim: {description, where, when}}`, the coverage question asked with no object (`packages/spine/appeal.py` lines 556 to 570).

### AP-1 · The appeals card (the read)

- **Who, when.** A signed-in seat, looking for what is owed to someone who said "this is wrong".
- **The record holds.** `GET /api/console/appeals` (`packages/spine/api/console_api.py` line 2937) returns `appeals[]`, each `appeal_id`, `card_id`, `state` (`opened` or `routed`), `held_by` (an operator handle or null), `concerns`, `opened_at`, `overlay` (`packages/spine/appeal.py` lines 784 to 786). Live emergency holds lead, then oldest first. Answered appeals are not in it.
- **Never shows.** Who asked: the read does not serve `opened_by`, and nothing on the card may let a seat work it out. No receipt, no contact, no member ref. The read is «never who asked» [packages/spine/appeal.py:767-769].
- **Grammar.** A card in the Escalations grammar (1.A.8), under D-15.

| State | What is true | Sentence |
|---|---|---|
| `loading` | The shell is painted and the lane renders nothing. | none |
| `calm` | The read answered with an empty list. One sentence, near dark. It may say no appeal is open on this campus. It may not say everyone was answered well. | H-2 |
| `rows` | One card, a count line with its basis, rows in the read's order. | section name H-1; count line H-3 |
| `unreadable` | The read failed (5xx, network, a body in no known shape). Amber admission; never the calm line. | BUILDER'S lead in the shape of S-24, then a new instance of the class of S-26 or S-27 (R-24) |
| `noseat` | 401. | BUILDER'S in the shape of S-25 |
| `norecord` | A 200 whose body is not the contract's shape. | a new instance of the class of S-27 (R-24) |

### AP-2 · One appeal (the row)

- **The record holds.** The fields above. From them and nothing else: the kind (handling or coverage), her words (`description`; for a coverage question also `where` and `when`), how long she has waited (elapsed since `opened_at`), who holds it (`held_by`), whether an emergency hold is live on its card (`overlay` is `engaged` or `contact_attempted`), and the card's id as the door to its room.
- **Her words.** They are hers, not the operator's and not the machine's. They are shown whole, as she wrote them, in the component for text the operator did not write (`.well`), with a lead that says whose they are (H-8). They may hold another person's name; this gated read is the only place they appear, and no other frame of the round repeats them (R-7).
- **Never shows.** Who asked. A seat's handle on any member-facing quotation. A machine summary of her words in place of her words. A guess at which seat she contests: that is NOT ON THE WIRE (R-5).

| State | What is true | Sentence |
|---|---|---|
| `row-handling-mine` | `concerns.report_id` present; `held_by` is this seat. The answer act AP-4 stands on it. | kicker H-4 |
| `row-coverage-mine` | `concerns.uncovered_claim` present; `held_by` is this seat. The answer act AP-3 stands on it. Its card was born by the appeal and holds no report (`packages/spine/appeal.py` lines 559 to 567), so its room has no report and no notice to show. | kicker H-4 |
| `row-held-by-other` | `held_by` is another seat's handle, shown in mono. No answer act. The take-over AP-5 is offered, marked R-5. | kicker H-5 |
| `row-held-by-nobody` | `state` is `opened`, `held_by` is null. Her page says D-02 and nothing more. The row says nobody holds it. | kicker H-6 |
| `row-contested-seat-is-me` | Decided: this seat's own act is what she contests, so this seat does not answer. NOT ON THE WIRE today: the route lets any signed-in seat answer (R-5). The frame shows no answer act and says why. | H-7 |
| `row-live-emergency` | `overlay` is live: her appeal's words tripped the emergency wire. The row leads the list, in amber. The hold's own act is in the card's holds, not here: «None of those acts answers her appeal.» [packages/spine/appeal.py:183-184] The answer act still stands. | H-30 |
| `row-past-clock` | Decided: past the campus's clock the appeal is an open escalation. NOT ON THE WIRE today: no clock, no mark, no deadline is served (R-6). Until a mark is served the row may show only the elapsed age and may not turn amber on a client's arithmetic. | H-28 |
| `row-long-words` | Her words run to several lines, and include a third person's first name (appendix C). Nothing is truncated without a way to read the rest by keyboard; nothing is summarised. | none new |

### AP-3 · Answering the coverage question

- **Who, when.** The seat that holds the appeal, having read the case.
- **The route.** `POST /api/console/appeals/{appeal_id}/answer` with `outcome`, `reason`, and `policy` only for `record_expired` (`packages/spine/api/console_api.py` lines 2924 to 2981). Returns `{appeal_id, outcome, answered_by}`. The answer is staged as `appeal.answered` and cannot be amended.
- **The four outcomes on the wire.** `covered`, `should_have_been`, `correctly_not_covered`, `record_expired` (`packages/spine/appeal.py` lines 229 to 230). As a seat reads them: H-9 to H-12. Nothing is preselected.
- **What she will read, shown to the seat before the hold.** D-01 or D-02, then D-03 filled with D-04, D-05, D-06 or D-07, then D-08, D-09, D-10 or D-11, each with her page's mark D-16. For `record_expired` the policy's name fills D-07; no date of the record is shown. Quoting a member's page on the console is new (R-8).
- **Never shows.** The typed reason on anything quoted as her page. Ruling 263: «The seat's typed reason stays sealed on the record and on the seat's own read. No third person's data can ride a typed reason.» [PRODUCT_RULINGS.md:1154]
- **The record's `policy`.** A free string checked against the campus's retention policies. No read lists them (R-16). The field is a typed input.

| State | What is true | Sentence |
|---|---|---|
| `noseat` | 2.0. | lead S-03; imperative H-31 |
| `rest` | No outcome chosen, no reason typed. | reason question H-18 |
| `outcome-chosen` | One outcome is chosen. The frame shows what she will read for that outcome. The reason is still blank, so the hold is unarmed and says so. | H-9 to H-12; D rows |
| `expired-needs-policy` | `record_expired` is chosen. A policy field appears, labelled, required. | H-23 |
| `ready` | Outcome and reason present (and policy where needed). Before the hold: that the answer is sealed once and cannot be amended (H-20); where the reason goes (H-19); under whose name. | H-19, H-20, H-21, H-24, H-25 |
| `holding`, `released-early`, `sending` | 2.0. | none new |
| `done` | The route returned the outcome and `answered_by`. The re-read no longer lists the appeal. The frame says what was returned. It does not say her page has changed unless the variant shows the receipt read; it does not say she has been told. | BUILDER'S |
| `done-should-have-been` | As `done`, for `should_have_been`. The correction is this seat's next act, through OA-9 then OA-10; it has not happened. | H-22 |
| `refused-already-answered` | SERVER 409: «this appeal is answered already, and an answer is sealed (0112)» [packages/spine/appeal.py:700-701]. It carries a migration number, so the screen shows a plain sentence. The store does not name who answered; the screen does not either. | H-32 |
| `refused-policy` | SERVER 409, one of: «record-expired cites the retention policy the record lawfully expired under, and no other answer cites one» [packages/spine/appeal.py:690-691]; «this campus runs no retention policy by that name, so no record expired under it» [packages/spine/appeal.py:707-708]. Both are plain; shown whole. The typed name is kept for correction. | SERVER |
| `refused-list` | 422 list. | BUILDER'S fallback in S-30's shape |
| `flat-miss` | SERVER: «no appeal is readable for that id from this seat — it may not exist or may belong to another campus. This refusal does not say which, deliberately.» [packages/spine/api/console_api.py:2919-2921] | SERVER |
| `session-ended`, `outcome-unknown` | 2.0. For `outcome-unknown` the re-read decides: an appeal still listed was not answered; one no longer listed was answered by someone. | 2.0 |
| `second` | The same seat presses again after its answer landed: `refused-already-answered`. Her page keeps the first answer. | as that state |

SERVER 422 for a reason of spaces, which an armed hold should never send: «an answer carries its reason» [packages/spine/api/console_api.py:2970].

### AP-4 · Answering a contested handling

- **Who, when.** The same seat, for an appeal whose `concerns` names a report.
- **Decided, in substance only.** Three answers: the first decision stands; it was wrong, with the correction that follows; the record has expired. NOT ON THE WIRE: the route admits the four coverage outcomes and no other (`packages/spine/api/console_api.py` lines 2930 to 2931). The labels are H-13, H-14, H-15. Her sentences for the first two are H-16 and H-17; for the third D-07 and D-11 stand today.
- **What a variant shows.** The three choices as placeholders, inside an element marked R-4. All the refusal and failure frames of AP-3 apply unchanged and are not repeated.

| State | What is true | Sentence |
|---|---|---|
| `rest` | Three choices, none chosen. | H-13, H-14, H-15 |
| `ready` | One chosen, reason typed. The seat is shown what she will read. | H-16 or H-17 or D-07 with D-11; H-19, H-20 |
| `done-stands` | Answered: the first decision stands. Nothing further is owed by this seat. | BUILDER'S |
| `done-wrong` | Answered: it was wrong. The correction that follows is owed and has not happened: for a wrong not-campus verdict the card returns to triage and her page then says D-14. | H-22 |
| `done-expired` | Answered: the record has expired, citing a policy. | BUILDER'S |

### AP-5 · Taking over an appeal another seat holds

- **Decided.** Only by the taking seat's own recorded act with a reason. NOT ON THE WIRE: there is no route, and today any seat's answer is accepted (R-5).

| State | What is true | Sentence |
|---|---|---|
| `offered` | On a `row-held-by-other` or `row-held-by-nobody`. The row shows who holds it now. | H-26 |
| `rest` | A reason is required. | H-26 |
| `ready` | Before the hold: what changes for the seat that held it and for her page (her page names no seat today, D-01). | H-27 |
| `done` | The row shows the new holder and since when. NOT ON THE WIRE. | BUILDER'S |
| `refused-contested-seat` | The taking seat is the one she contests. Refused. | H-7 |
| `refused-answered-meanwhile` | The holder answered while this seat was typing. The row is gone on re-read. | BUILDER'S |

### AP-6 · The clock on an unanswered appeal

- **Decided.** A clock per campus, a provisional value; past it, one open escalation per appeal, listed for seats and paged to the on-call; only the answer ends it. NOT ON THE WIRE: nothing ages an appeal today (`packages/spine/appeal.py` lines 209 to 211).
- **Where its signals already have a home.** The open clocks are read at `GET /api/console/stale` (`packages/spine/api/console_api.py` line 1430). A page appears in the dispatcher lane. Whether the appeals card itself shows the clock is R-6.

| State | What is true | Sentence |
|---|---|---|
| `within` | Unanswered, inside its clock. The row shows elapsed age. A time left is shown only if a deadline is served. | none new |
| `past-escalated` | Past its clock; an escalation is open; a seat holds it. Amber only when the wire serves the mark. | H-28 |
| `past-unheld` | Past its clock and nobody holds it. Her page still says only D-02, never that a human holds it. | H-29 |
| `answered-closes` | An authorized seat answers: the escalation closes under that seat's name and the row leaves. | BUILDER'S |
| `clock-missing` | The campus has no clock setting. The sweep refuses to guess. The card does not show a clock it does not have. | BUILDER'S, machine voice, in the shape of S-44 |

## 2.3 · (b) The twelve operator acts with a route and no screen

Source of the list: `SCRATCH/owed/drafts/issue-console-acts-on-screen.md` lines 5 to 17. Every route is in `packages/spine/api/console_api.py`; every one takes the name from the session. For all twelve, the states of 2.0 apply; the tables below give only what is particular. Each frame root carries `data-inherits` unless the item is a reference ceremony.

**Which sentences are his.** The issue names the least: «His sentence is needed at least for the not-campus verdict, the correction and the apology, and the ride-back approval.» [SCRATCH/owed/drafts/issue-console-acts-on-screen.md:38] This brief adds, by the same rule (safety, consent, privacy, a right, an appeal, a promise): the safety-adjacent question, a superseded verdict, the instruction line, a withdrawal's consequence, a weakened verification, and everything on the emergency-handoffs card.

### OA-1 · Ratify a card that waits for a person's judgment

- **Who, when.** The operator on triage. The machine could not finish its reading, or the card landed in two phases, and it waits in `triage_review` (or `triaged`, unratified). The reporter is waiting to be routed.
- **Where the card already is.** A row of the storm queue (`web/src/console/Storm.tsx`), whose rows offer no acts today, and its room by `?card=` (R-13).
- **The route.** `POST /cards/{id}/ratify` (line 1232). Body: `issue_class` (1 to 200 characters), `entity_ref` (1 to 200), `urgency` (one of `routine`, `elevated`, `urgent`, `critical`), `safety_adjacent` (true or false, required), `reason` (1 to 512). Returns `{ratified: true, card_id}`. «THE HUMAN RATIFIES THE CLAIMS; THE MACHINE ROUTES.» [packages/spine/api/console_api.py:1247]
- **The record holds.** The queue row: `card_id`, `base`, `resolve`, `protect`, `overlay`, `stale_pending`, `report_id`, `source_channel`, `verification_tier`, `intake_priority`, `received_at`, `occurred_at`, `content_withheld`, `content_text`, `assist_state`, `floored`, `content_shredded`, `report_count` (`web/src/console/Storm.tsx` lines 58 to 79). The card's ledger by `?card=`: `event_id`, `literal`, `actor_type`, `actor_ref`, `recorded_at` (`web/src/console/Ledger.tsx` lines 65 to 72).
- **No default.** `safety_adjacent` is «NOT derivable from urgency, and NOT defaulted.» [packages/spine/api/console_api.py:1093] The reason: «so a machine default would silently un-reach the exact person the carve-out exists for» [packages/spine/api/console_api.py:1095-1096]. Neither answer is preselected. Its question is H-33.
- **The machine's own reading.** If a variant shows what the machine proposed for class, place or urgency, each value is a presumed entry with all three signals (1.A.5). Whether any read serves those proposals to this screen is not established here (R-14, R-16); a variant that shows them marks them.
- **Urgency words.** The four are raw by his ruling (`web/src/console/lexicon.ts` lines 357 to 364). They are shown as the wire's words, in mono.
- **Never shows.** The reporter's contact or identity. Content the shield withholds (`content_withheld`) or the member erased (`content_shredded`): the row says it is withheld and why, never a blank.

| State | What is true | Sentence |
|---|---|---|
| `absent` | The card's `base` is not `triage_review` or `triaged`. No control. | none |
| `rest` | Five fields, all empty, nothing preselected. | labels BUILDER'S; H-33 |
| `ready` | All five present. Before the hold: a named human now owns these three claims; the machine routes next and may still find no seat. | BUILDER'S in the ruled shapes |
| `done` | `{ratified: true}`. The card is `triaged`. It is not yet routed; the frame does not say it is. | BUILDER'S |
| `re-ratify` | The ledger already holds a `claim.ratified` by a named seat. A second ratification is lawful and seals a supersession. Before the hold the frame says whose verdict will be replaced, by handle from the ledger. | H-34 |
| `content-withheld` | `content_withheld` is true. The report's words are not on this seat. Whether a seat may ratify what it cannot read is R-13. | withheld sentence as built on the queue |
| `refused-state` | SERVER 409. Either the store's own sentence, or «the store refused this act — the card is not in a state where it is lawful. Nothing was written.» [packages/spine/api/console_api.py:1067-1068] | SERVER |

### OA-2 · Route a card by hand when routing found no seat

- **Who, when.** The same operator, when the card's `base` is `routing_exception`. The cause: «an owning desk was reached and no seat in its chain answers the window — a rota gap, not a missing owner» [packages/spine/api/console_api.py:1339-1340]. Her page meanwhile says D-20.
- **The route.** `POST /cards/{id}/route` (line 1322). Body: `owner_ref` (1 to 200), `reason` (1 to 512). Returns `{routed: "manual", card_id, owner_ref}`.
- **The record holds.** The queue row as in OA-1. Why routing found no seat for this card is NOT ON THE WIRE for this screen: the ledger lists a `route.exception` entry and withholds every payload value (R-16). The list of duty seats that could take it is NOT ON THE WIRE (R-16): `owner_ref` is typed, as the dispatcher lane types a seat today (`web/src/console/Dispatch.tsx` lines 687 to 696).
- **Never shows.** A person's name where a duty seat belongs: «`owner_ref` is a DUTY SEAT, never a person» [SCRATCH/owed/drafts/decision-who-owes-an-ordinary-follow-up.md:6].

| State | What is true | Sentence |
|---|---|---|
| `absent` | `base` is not `routing_exception`. | none |
| `rest`, `ready` | Two fields. Before the hold: this overrides the routing graph by this seat's word, and the override is recorded with its reason. | BUILDER'S |
| `done` | The route returned the owner. Her page will say S-48 once the card is routed. | BUILDER'S; S-48 quoted |
| `no-seat-answers` | The unavailable-staff case: the desk the operator would name has nobody answering either. The frame shows what the operator can still do (name another desk) and does not pretend a seat is present. | BUILDER'S |
| `refused-state` | SERVER 409 as OA-1. | SERVER |

### OA-3 · Say a report is not the campus's

- **Who, when.** The operator on triage, for a report that is truly not the campus's. The reporter is told the verdict and can contest it.
- **The route.** `POST /cards/{id}/not-campus` (line 1369). Body: `reason` (1 to 512). Returns `{disposed: "not_campus", card_id}`. «rejection is a verdict too» [packages/spine/api/console_api.py:1380-1381].
- **What she will read, shown before the hold.** S-47, then D-12 with its mark D-16. Her page shows no reason a human typed.
- **What refuses it.** Four holds: a live emergency overlay, an open escalation, an owed audience, a notice in flight: «all four holds refuse HERE now» [packages/spine/api/console_api.py:1405]. Each has its act in the card's holds.
- **Never shows.** The typed reason on anything quoted as her page.

| State | What is true | Sentence |
|---|---|---|
| `absent` | The card's `base` is not one the store allows this act from. Which those are is the store's rule; the screen reads `base` and does not restate the rule. | none |
| `rest` | The verdict is named; a reason is asked. | H-35, H-37 |
| `ready` | Before the hold: the case closes as not the campus's; she is told; she may contest it; it can be reopened for correction. | H-36; S-47 and D-12 quoted |
| `done` | `{disposed: "not_campus"}`. | BUILDER'S |
| `refused-hold-live` | SERVER 409. The sentences for two of the four holds carry handles, for example «this card carries an OPEN escalation — the clock noticed silence, and a named human must answer it before the card can close (resolve its stale task first).» [packages/spine/api/console_api.py:1058-1060] followed by a constraint's name. The screen says in plain words which hold refuses and where its act is. | BUILDER'S |
| `on-bare-appeal-card` | The card was born by a coverage question and holds no report. This act is its only exit, and «its name is wrong for such a matter» [packages/spine/appeal.py:177-178]. The frame is marked R-25 and does not settle the name. | H-35 inside the R-25 mark |

### OA-4 · Type the one instruction line a notice carries

- **Who, when.** The operator who knows what people at this place should do, before signing the notice. The people in harm's way read this line.
- **The law.** His choice at the A45 sitting, the option he selected: «(a) an operator-typed slot, shown in the well and signed for» [A45_NOTICE_TEMPLATES.md:524]. As the route quotes the sheet that followed: S-68.
- **Where the notice already is.** The sign panel of the case-room (title S-42, reason question S-43), on a notice whose kicker reads S-36 or S-37. The panel's order is fixed (1.A.5): the line belongs with the draft well, above the terms.
- **The route.** `POST /notices/{id}/instruction` (line 2113). Body: `{line}`, a string of at most 512 characters on one line, or `null` to clear. Returns `{notice_id, instruction, typed_by}`. It is not a send and seals nothing by itself; the signature signs it.
- **The record holds.** The notice read's `words`: `source` (`signed_artifact` or `notice_columns`), `body`, `refusal`, `instruction` (`web/src/console/CaseRoom.tsx` lines 76 to 81).
- **A truth this act can break.** A notice on the first template set has no place for the line: «a `notice-templates/v1` notice never substitutes it» [packages/spine/api/console_api.py:2143-2144]. The line is then saved and signed for, and nobody receives it. The well shows the body exactly as it will be sent; if the saved line is not in that body, the frame says so.
- **Never shows.** The typed value inside an error: the refusal «names the KIND and the WHERE and never the value» [packages/spine/api/console_api.py:2173-2174].
- **Ceremony.** Not drawn: saving a line is not a send (R-19).

| State | What is true | Sentence |
|---|---|---|
| `noseat` | No field. | BUILDER'S, class of D-17 |
| `absent` | The notice is signed; its words cannot move. The line is shown inside the signed body or not at all; no field. | H-40 |
| `empty` | No line saved. The well shows the body without one. | label H-38 |
| `typed-unsaved` | Typed, not saved. The well still shows the saved body, not the typed text. | BUILDER'S |
| `saving` | Sent, no answer. | BUILDER'S |
| `saved-in-body` | The re-read `words.body` contains the line. `typed_by` is shown as the handle the server returned. | BUILDER'S |
| `saved-not-in-body` | The re-read `words.instruction` holds the line and `words.body` does not. | H-39 |
| `cleared` | `null` was sent; the body reads as before any line. | BUILDER'S |
| `refused-blank` | SERVER 422: «an instruction is a sentence a person acts on — a line with nothing visible in it would be signed for, sealed, and read by nobody. Send null to clear it» [packages/spine/api/console_api.py:2170-2172]. Its last four words are an instruction to a program; the screen says the same in plain words. | BUILDER'S |
| `refused-person-data` | SERVER 422 naming the kind (an email, a phone number) and never the value. Shown whole. The typed text stays in the field for the operator to fix. | SERVER |
| `refused-signed` | SERVER 409 from the store: the notice was signed while the operator typed. | SERVER if plain |
| `refused-unwordable` | SERVER 422: with this line the notice's words no longer render; nothing was written. | SERVER if plain |
| `flat-miss` | SERVER: «no notice record is readable for that card from this seat — it may not exist, may belong to another campus, or may carry no notice yet. This refusal does not say which, deliberately.» [packages/spine/api/console_api.py:288-291] | SERVER |
| `session-ended`, `outcome-unknown` | 2.0. The typed line is kept. | 2.0 |

### OA-5 · Withdraw an approved notice before it is sent

- **Who, when.** An operator who sees that a signed notice is wrong, before the worker sends it. The people it would have reached are spared a wrong message; nobody is told anything.
- **The route.** `POST /notices/{id}/withdraw` (line 1727). Body: `reason` (1 to 2000, one line). Only from state `approved`, which the kicker says as S-34. After it the state reads S-35 and the ledger headline is S-38.
- **The race.** The worker may send between the read and the hold. Then the route answers 409 naming the state it found, and the notice was sent.

| State | What is true | Sentence |
|---|---|---|
| `absent` | The notice is not `approved`. | none |
| `rest`, `ready` | Before the hold: nobody is reached; the notice ends and cannot be sent afterwards; the count of people it would have reached is the notice read's `recipient_count`, with its basis. | H-41; BUILDER'S |
| `done` | The re-read shows S-35. | S-35 |
| `refused-already-flew` | SERVER 409. The notice left `approved` first. The screen says it was not withdrawn and shows the state the re-read returns. It never says nobody was reached. | SERVER if plain |

SERVER 422 for a reason of spaces: «a withdrawal carries its reason — an ending nobody can explain is an ending nobody can appeal» [packages/spine/api/console_api.py:1758-1759].

### OA-6 · Close a work order with its typed cause

- **Who, when.** The operator who knows the work's outcome, when the campus's own system will not say it.
- **Where the work order already is.** The late-disposition facts of the card (`web/src/console/LateDisposition.tsx`), the only read that carries `wo_id`: `wo_id`, `state`, `created_at`, `local_close_causes`, `abandoned`. That surface is prepared and not sentence-ratified (`packages/spine/tests/test_console_panel_sentences.py` lines 175 to 230).
- **The route.** `POST /work-orders/{wo_id}/close` (line 3648). Body: `cause`, one of `done`, `released`, `cancelled`, required, nothing preselected; `note`, optional, at most 2000. Returns `{wo_id, state: "closed", cause, closed_by}`.
- **The three causes do different things.** «a `done` cause walks the card's resolve track to `work_done` exactly as their record's close does, and nothing past it» [packages/spine/api/console_api.py:3657-3659]. `released` and `cancelled` release the card's lease and move no track. The three words are wire words outside the lexicon's registries (R-15).
- **Ceiling.** A local close is not the vendor's word: «Foreign cancellation is unknown; local closure is not a vendor receipt.» [web/src/console/LateDisposition.tsx:115]

| State | What is true | Sentence |
|---|---|---|
| `absent` | The work order is already `closed` or never crossed. | none |
| `rest` | No cause chosen. | BUILDER'S |
| `ready-done` | Cause `done`. Before the hold: the case moves to work done; nothing is verified by this; her page will say S-49. | BUILDER'S; S-49 quoted |
| `ready-released` | Cause `released`. The lease is released; the case does not move. | BUILDER'S |
| `ready-cancelled` | Cause `cancelled`. As released. | BUILDER'S |
| `done` | The route returned the cause and `closed_by`. | BUILDER'S |
| `refused-already-closed` | SERVER 409 whose sentence is a state tuple. The screen says in plain words that it is already closed, or was never open to close, whichever the re-read shows. | BUILDER'S |

### OA-7 · Attest that the fix held

- **Who, when.** A named operator, for a card at work done, when nobody affected can be asked. It is the floor, «never the default where a person can be asked» [packages/spine/api/console_api.py:3521-3522].
- **The route.** `POST /cards/{id}/attest-verification` (line 3496). Body: `reason_code`, one of six; `evidence` (1 to 2000, one line: what was tested, how, what was observed); `override_reason`, required only when the card's kind is verified by a person-facing check, because «attesting it is a recorded WEAKENING» [packages/spine/api/console_api.py:3480]; given where it is not needed, the store refuses it. Returns the card with `resolve: "verified_resolved"`.
- **The six codes** (`db/migrations/0005_releases.sql` lines 256 to 261): `no_affected_person_identified`, `affected_people_unreachable`, `contact_would_create_safety_or_privacy_risk`, `effect_requires_instrumented_or_regulated_test`, `pre_service_no_person_yet`, `reporter_declined_and_no_sample_population`. No read serves them or their names (R-15, R-16).
- **What the screen cannot know before the act.** Whether this card needs an override reason. No read serves the card's kind or its verification class (R-16). Today the operator learns it from the refusal.
- **What she will read.** S-50. The ledger headlines are S-58 and S-59, seated and not yet wired.

| State | What is true | Sentence |
|---|---|---|
| `absent` | The card is not at work done. | none |
| `rest` | No code chosen; evidence empty. | H-44 for each code, beside the raw code in mono |
| `ready` | Code and evidence present. Before the hold: the case closes as verified on this seat's word. | H-43 |
| `weakening` | The store requires an override reason. Before the hold the frame says a person-facing check is being weakened to an operator's word and that the weakening is recorded. | H-42 |
| `done` | `verified_resolved`. | BUILDER'S; S-50 quoted |
| `refused-ask-stands` | SERVER 409: the reporter's ask stands, ran out unanswered, or she can be asked and has not been. The lever is OA-8; the frame leads there. | SERVER if plain |
| `refused-not-work-done` | SERVER 409: the card moved. | SERVER if plain |

SERVER 422s, each carrying a section sign or an internal word, so a plain sentence is shown: «an attestation carries its evidence — what was tested, how, and what was observed; a line nobody can see is the paperwork §5.4 says never mints verified_resolved» [packages/spine/api/console_api.py:3550-3552]; «an override reason, when given, is a line a person can read — it is the record of why a person-facing class was weakened to the floor» [packages/spine/api/console_api.py:3557-3559].

### OA-8 · Approve the question to the reporter: did the fix hold?

- **Who, when.** A named operator, once per ask: S-70. The reporter then receives S-53 by text and answers one question.
- **Where it already is.** The card's holds read carries `ride_back[]`: `ask_id`, `state`, `answer`, `why`, `unsent_until`, `window_ends_at`, and renders nothing: «Not rendered (no sentence for it is seated)» [web/src/console/Holds.tsx:142-143].
- **The route.** `POST /cards/{id}/ride-back` (line 3585). Body: `reason` (1 to 2000). Returns `{ask_id, approval_id, state: "approved", approved_by}`. Approved is not sent, and sent is not answered.
- **What the operator approves.** The exact words: «the words rendered and their hash bound into the approval» [packages/spine/api/console_api.py:3595-3596]. They are S-53, S-54 and the one question for the card's kind (S-55), with the place filled. No read serves the rendered words before the approval (R-16). A variant shows the seated sentences with the slot unfilled and says the place is filled at approval, or marks a filled preview as NOT ON THE WIRE.
- **Why she cannot be asked.** The store refuses with a term: `not_fictional`, `not_work_done`, `number_unmatched`, `lapsed`, `ride_back_negatives`. The route's sentence is «the ride-back ask is refused: {term}» [packages/spine/ride_back.py:318]. A term is an internal handle. The screen shows a sentence for each (H-47).
- **Never shows.** Her number. Her name.

| State | What is true | Sentence |
|---|---|---|
| `no-ask-askable` | Work done; no ask yet; she can be asked. | H-45 |
| `not-askable` | One of the five terms holds. No act. | H-47 |
| `ask-approved-unsent` | `state` approved; `unsent_until` may hold a time. Nobody has been asked yet. | H-48 |
| `ask-sent-window-open` | Sent; `window_ends_at` holds the end. `sent` here is at most S-10's ceiling. | H-48 |
| `answered-yes` | She said the fix held. | H-48 |
| `answered-no` | She said it did not. The work reopens (ruling 134). | H-48 |
| `answered-cant-tell` | She chose the third answer of S-56. Nothing is sealed; the window runs on. | H-48 |
| `lapsed` | The window ended unanswered. A new ask is refused with the term `lapsed`, and attestation OA-7 is refused too. What ends such a card is not this screen's act. | H-48 |
| `second-no-escalated` | A second No; an escalation waits for a named human. | H-48 |
| `rest`, `ready` | A reason is asked: why the reporter is the one to ask. Before the hold: one person is asked once, by text; the words shown are the words sent. | H-45, H-46; S-53 to S-55 quoted |
| `done` | The ask is `approved`, by this seat. The worker sends it. | BUILDER'S |
| `refused-open-ask` | SERVER 409: «the ride-back ask is refused: an ask is already open on this card (ride_back_asks_one_open)» [packages/spine/api/console_api.py:3621-3622]. It ends in a constraint's name; the screen says it plainly. | BUILDER'S |

### OA-9 · Reopen a closed card for correction

- **Who, when.** A named operator who found, after a card closed, that something must be corrected. It is also the first step after an appeal answered "should have been" or "it was wrong".
- **The route.** `POST /cards/{id}/reopen` (line 2877). Body: `reason` (1 to 2000). From `resolved`, `resolved_pending_proof`, `closed_unverified` or `closed_not_campus`; the card becomes `reopened_for_correction` and `card.reopened` is sealed (a word with no sentence: R-15).
- **Where the card already is.** A closed card is not on the queue. It is reached by `?card=` (R-16).
- **What she will read.** D-13, or D-14 when a not-campus verdict was the error; each with D-16.

| State | What is true | Sentence |
|---|---|---|
| `absent` | The card is not closed. | none |
| `rest`, `ready` | Before the hold: the closed case opens again under this seat's name; nothing is corrected by this alone. | BUILDER'S; D-13 quoted |
| `done` | `reopened_for_correction`. | BUILDER'S |
| `refused-state` | SERVER 409 from the store. | SERVER if plain |

SERVER 422: «a reopen carries its reason — what was found after the card closed that it must be reopened to correct» [packages/spine/api/console_api.py:2901-2902]. Flat miss: «no sealed record is readable for that card from this seat — it may not exist, may belong to another campus, or may have nothing sealed yet. This refusal does not say which, deliberately.» [packages/spine/api/console_api.py:278-281]

### OA-10 · Say our guidance harmed people (the correction)

- **Who, when.** A named human who answers for it. The people harmed are owed the truth and then an apology.
- **This one is drawn.** A folded `<details>` in the grave stack at the foot of the case-room: summary S-06, inner sentence S-07, an input drawn with the placeholder S-08, a `.quiet` button S-09 (candidate lines 409 to 412). Three things in that drawing meet the built act and are not settled here: the commit is drawn `.quiet` while the issue asks for the hold (R-10); S-07 says the same audience while the act names the harmed people (R-11); the input has a placeholder and no label (R-12).
- **The route.** `POST /cards/{id}/corrections` (line 2669). Body: `reason` (1 to 2000); `corrects_event_id` (the sealed event being corrected); `corrects_notice_id` (optional); `harmed_recipients` (up to 500 member refs, each 1 to 64 printable characters with no space). Returns `{staged: true, harm_correction, issued_by}`.
- **The record holds.** The card's ledger entries (to pick the event), the card's notices (to pick the notice). The harmed list is typed by the human: «a HUMAN's answer to 'who did we harm?'» [packages/spine/api/console_api.py:2638] The machine never proposes it.
- **What the act is and is not.** «IT STAGES; IT DOES NOT SEAL.» [packages/spine/api/console_api.py:2682] The apology (OA-11) can be authorized only after the next beat folds it. With harmed people named, `harm_correction` is true and an apology is owed; with none, it is a routine correction.
- **What the name on it will mean.** «that sealed name is later READ BACK OUT by `authorize_confession_send` and used as the confession's APPROVER» [packages/spine/api/console_api.py:2630-2631]. The frame says so before the act (H-50).
- **Never shows.** A harmed person's contact. A machine-proposed list of harmed people. Member refs anywhere but this gated act and the last inch.

| State | What is true | Sentence |
|---|---|---|
| `folded-shut` | The fold is closed, lower than everything else in the room. | S-06 |
| `noseat` | The fold opens to the no-seat sentence. | S-03 + BUILDER'S imperative |
| `rest` | Opened. The event to correct is chosen from this card's ledger; how it is chosen is not drawn (R-10). | S-07 (see R-11); S-08 as a label (see R-12) |
| `harmed-named` | One or more refs typed, each checked for shape before the act arms. An apology will be owed. | H-49 |
| `nobody-harmed` | No ref typed. This is a routine correction; no apology follows. The frame says which of the two this is. | H-49 |
| `ready` | Before the act: an event beside the original, never over it; under this seat's name; that name will stand as the apology's approver. | H-50; H-52 if the hold binds |
| `holding`, `released-early`, `sending` | 2.0, if the hold binds (R-10). | none new |
| `done-staged` | `{staged: true}`. Not yet sealed. The ledger does not show it until the beat folds it; then its headline is S-39. | H-51 |
| `refused-list` | A ref of the wrong shape reaches the server only if the screen failed to check it. Fallback class. | BUILDER'S |
| `flat-miss` | SERVER: «no sealed correction is readable for that id on that card from this seat — it may not exist, may belong to another campus, may not be a correction, or may still be staged and unfolded. This refusal does not say which, deliberately.» [packages/spine/api/console_api.py:2616-2620] | SERVER |
| `session-ended`, `outcome-unknown` | 2.0. The typed refs and reason are kept. | 2.0 |
| `second` | Pressed again after staging. Whether the store refuses a second identical correction is not established by this brief. The frame makes a second press a deliberate one and shows what the re-read returns. | BUILDER'S |

SERVER 422: «a correction states why the record is being corrected — an institution correcting itself with no account of what it got wrong has corrected nothing» [packages/spine/api/console_api.py:2725-2727].

### OA-11 · Authorize the apology and set its clock

- **Who, when.** A signed-in seat, after the correction is folded into the chain. The harmed people then receive the apology.
- **Where it already is.** The card's holds read carries `correction_holds[]`: `correction_event_id`, `notice_id`, `reason`, `people`; it is read and not rendered (`web/src/console/Holds.tsx` lines 161 to 165). His seated lines for such a card are S-60, S-61 and S-62; which line goes with which `reason` value is for the landing to read from ruling 267's own renders, and this brief does not assign it.
- **The route.** `POST /cards/{id}/confessions` (line 2776). Body: `correction_event_id`, `expiry` (a moment in the future). No reason field, no approver field. Returns `{notice_id, state: "approved", approved_by, authorized_by}`.
- **Two names.** «THE HUMAN WHO POSTS THIS IS NOT NECESSARILY THE HUMAN WHO SIGNS IT» [packages/spine/api/console_api.py:2793]. The apology goes out under the name on the correction; this seat sets only how long it stands. Both names are shown before and after, and the seat is never let to believe it signed (H-55, R-26).
- **The clock.** «THE EXPIRY IS REQUIRED AND HAS NO DEFAULT» [packages/spine/api/console_api.py:2765]. Nothing is prefilled. The control states its time zone.
- **Who is and is not sent it.** «a harm_correction never transmits through a live STOP» [packages/spine/api/console_api.py:2789]; for such a person a follow-up opens for a human.
- **What the seat cannot see.** The apology's words before the act: the notice is created by the act (R-16).

| State | What is true | Sentence |
|---|---|---|
| `absent` | No correction with harmed people on this card. | none |
| `waiting-fold` | A correction is staged and not yet folded. The apology cannot be authorized yet. | H-51 |
| `rest` | The correction is folded. The row shows the one of S-60 to S-62 that its `reason` calls for, the count `people` with its basis, and the name on the correction from the ledger. | S-60 to S-62; H-53 |
| `ready` | An end time is set. Before the hold: under whose name it goes; how many people; that people under a live STOP are not sent it and are owed a human. | H-54, H-55, H-56 |
| `done` | The route returned both names and a notice in state `approved` (S-34). Approved is not sent. | BUILDER'S |
| `refused-already-confessed` | SERVER 409: this correction already has its apology. | SERVER if plain |
| `refused-freeze` | SERVER 409: sends are frozen on this campus. | SERVER if plain |
| `refused-card-closed` | SERVER 409 whose sentence names a route path. The screen says the case must be reopened first and leads to OA-9. | BUILDER'S |
| `refused-expiry-past` | SERVER 422: «a confession's expiry is when this apology stops being in effect, and it cannot already have passed — §5.6's third triad leg is a promise about the future» [packages/spine/api/console_api.py:2826-2828]. It carries a section sign; the screen says it plainly, beside the field. | BUILDER'S |

### OA-12 · See the open emergency handoffs and take one nobody holds

- **Who, when.** The operator on duty, when a person who may be in danger has been pointed to the emergency line and no human owns the follow-through. This list is the nearest thing in the round to the person in harm's way.
- **The law.** S-71: one page may name the count; each episode needs its own claim.
- **The read.** `GET /emergency-handoffs?scope=open&limit=50` (line 3788) returns `{items, next_cursor}`. Each item (`packages/spine/triage/handoff.py` lines 538 to 554): `episode_id`, `card_id`, `origin_at`, `origin_basis`, `first_due_at`, `predecessor`, `phase`, `manual_reason`, `artifact_id`, `contact_index`, `next_due_at`, `owner_operator_id`, `owner_handle`, `owner_status` (`unassigned`, `active` or `disabled`), `page_id`, `page_status`, `first_attempt_at`, `first_deadline_missed_at`, `last_observed_at`, `recovery_pending`, and `attempts[]` with `status`, `entry_at`, `observed_at`, `outcome`, `outbox_state`, `contact_ref`.
- **The act.** `POST /emergency-handoffs/{episode_id}/claim` (line 3813). Body: `request_id` (made by the screen, kept for a retry) and `reason` (1 to 512). Returns the episode. A replay with the same `request_id` returns the same episode and changes nothing.
- **Refusals arrive as objects**, `{code, message}`, not strings (`packages/spine/api/console_api.py` lines 3710 to 3716). The console's reader rule shows a fallback for anything that is not a string (1.A.11), so the build needs a reader for these; the variant shows the message.
- **What claiming is not.** It is ownership of the task. It is never a statement that the person is safe, was reached, or that the handoff was confirmed. A machine-recorded progress is never a human's acknowledgment (`web/src/console/lexicon.ts` lines 272 to 284).
- **Where it stands.** No surface exists and no ruling placed one (R-17).
- **Register.** Amber at most; nothing here is breakage. The standing safety line stays first on the page.
- **Never shows.** The reporter's identity or contact. Words not served: `phase`, `manual_reason`, `origin_basis`, `page_status`, `outcome` are wire words with no sentence (R-15) and are shown raw in mono or as placeholders.

| State | What is true | Sentence |
|---|---|---|
| `loading` | Nothing. | none |
| `calm` | The read answered with no open handoff. | H-58 |
| `rows` | A count line with its basis; rows oldest first, as the read orders them. | H-57, H-59 |
| `unreadable` | The read failed. Amber admission, never calm. | BUILDER'S lead, then a new instance of the class of S-26 or S-27 (R-24) |
| `noseat-read` | 401. | BUILDER'S in the shape of S-25 |
| `more` | `next_cursor` is present: there are more than this page holds. The count line does not claim a total it does not have. | BUILDER'S |
| `row-unowned` | `owner_status` is `unassigned`. The claim is offered. | H-60 |
| `row-owned-active` | An active operator owns it; the handle is shown. No claim. | H-61 |
| `row-owner-left` | `owner_status` is `disabled`: the owner left the directory. The claim is offered again. | H-62 |
| `row-deadline-missed` | `first_deadline_missed_at` holds a time. Amber, on that recorded fact. | H-63 |
| `row-recovery-pending` | `recovery_pending` is true on a handoff a human had confirmed. It is open again. | BUILDER'S, raw words |
| `row-many` | Several at once (appendix C gives four). Each has its own claim and its own clock; the count is said once. | H-66 |
| `noseat` | No act. | S-03 + H-67 |
| `rest`, `ready` | A reason is asked. Before the hold: this seat owns the follow-through; it is not a claim that the person is safe. | H-64, H-65 |
| `holding`, `released-early`, `sending` | 2.0. | none new |
| `done` | The returned episode names this seat as owner. | BUILDER'S |
| `refused-already-owned` | SERVER 409, message «This handoff already has an active owner.» [packages/spine/triage/handoff.py:784] The re-read shows who. | SERVER |
| `refused-no-open-task` | SERVER 409, message «This handoff no longer has an open task to claim.» [packages/spine/triage/handoff.py:778] | SERVER |
| `flat-miss` | SERVER 404, message «No handoff record is available.» [packages/spine/triage/handoff.py:531] | SERVER |
| `session-ended` | 2.0. | 2.0 |
| `result-not-confirmed` | SERVER 503, message «The result is not confirmed. Read or replay this request identifier.» [packages/spine/api/console_api.py:3716] The screen keeps the same `request_id`, re-reads, and offers the same request again; it never mints a new one for the same press. | BUILDER'S plain sentence |
| `second` | The same request replayed: the same episode comes back. A different seat's later claim: `refused-already-owned`. | as above |

## 2.4 · (c) Taking a follow-up for an unreached person

**The people.** A person a notice did not reach, who is not high-need and not owed an apology, and whose follow-up nobody is known to have. An operator opening the last inch cannot tell today whether a colleague is already on it.

**The surface is ruled.** The last inch (`web/src/console/Escalations.tsx`) and every sentence on it are seated (S-12 to S-33). A variant adds to it and changes none of it. Each new word on it wears D-15 on its row.

**The record today.** `GET /api/console/escalations`: `task_id`, `member_ref`, `notice_id`, `reason`, `high_need`, `opened_at`, `notice_owner_ref`, `notice_urgency`, `notice_harm_correction`, `notice_state` (`web/src/console/Escalations.tsx` lines 59 to 74). «The record learns who closed a follow-up, never who has it» [SCRATCH/owed/drafts/decision-who-owes-an-ordinary-follow-up.md:8]. The take act, who has it and since when are NOT ON THE WIRE (R-18). A follow-up whose reason is `outcome_unknown` renders that raw word today; its drafted sentence D-18 is not wired.

**Two things that must not be confused.** S-19 names the notice's desk, a duty seat. Who has taken the follow-up is a named operator. They are different facts and sit in different places on the row.

### FU-1 · The row, with taking

| State | What is true | Sentence |
|---|---|---|
| `untaken` | Nobody has taken it. The row is as built, plus that fact. | H-68 |
| `untaken-high-need` | As built: S-18's loud value, amber. A high-need person's follow-up already pages the on-call; taking is still offered. | H-68 |
| `taken-by-me` | This seat has it, since a time shown as elapsed age. The close act (as built) stands. | H-69 |
| `taken-by-other` | A colleague has it: the handle, in mono, and since when. Whether this seat may still close it or take it is R-18. | H-69 |
| `taken-holder-left` | The seat that took it left the directory. The row does not go on saying a person has it as if they were there. | H-69 inside the R-18 mark |
| `untaken-past-time` | Untaken past the campus's time. The stale signal fires once for the notice, not once per person; the row may be amber only on a mark the wire serves. | H-72 |
| `many` | An outage opened many at once (appendix C gives twelve on one notice). The count line is S-23. Nothing collapses a person into a number: each row stays a row, reachable by keyboard without passing through every act of every row before it. | none new |

### FU-2 · The take act

- **Decided.** One recorded act by a signed-in operator. Whether it asks a reason, and whether it is a hold, is not decided (R-18). The built precedent for an act with no reason is the hold alone (1.A.8).

| State | What is true | Sentence |
|---|---|---|
| `noseat` | The built no-seat sentence S-12 already stands for the close; the take adds no second one. | S-12 |
| `rest` | Offered on an untaken row. Before the act: a named human has it; nobody has been reached by this. | H-70, H-71 |
| `holding`, `released-early`, `sending` | 2.0, if the hold binds. | none new |
| `done` | The re-read shows this seat has it and since when. | H-69 |
| `refused-already-taken` | A colleague took it first. The refusal names the operator, never the person. | BUILDER'S |
| `session-ended`, `outcome-unknown` | 2.0. | 2.0 |
| `second` | Pressed again by the same seat: nothing changes; the row already says it. | none new |

### FU-3 · Closing a follow-up that someone has taken

| State | What is true | Sentence |
|---|---|---|
| `close-by-taker` | The seat that has it closes it with the built ceremony: S-13, S-14, S-15, S-16, S-17, unchanged. | seated |
| `close-by-other` | Another seat closes it. Whether that is allowed, and what the taker is told, is R-18. The frame shows the question, not an answer. | inside the R-18 mark |

---

# PART 3 · THE FLOOR FOR THIS ROUND

His ruling 347: «Every surface that members or operators use now has WCAG 2.2 AA as its accessibility floor» [PRODUCT_RULINGS.md:1318]. His locked acceptance asks for more than conformance: tasks «completed keyboard-only AND by screen reader, with explicit focus-order, focus-recovery, and async-status-announcement assertions, plus zoom/reflow legs» [GROUNDWORK.md:284-286].

A floor check is pass or fail. A variant with a failing floor check is not marked on the rubric until it is cured; the judge names the check and the frame.

**How a judge applies them.** `M` means `check/check-variant.mjs` reports it. `R` means the judge reads the HTML and CSS of the named frames and reasons. Nothing here is measured in a browser, and every judgment says so: NOT CHECKED IN A REAL BROWSER (contrast, target size, focus visibility and reflow are reasoned from the CSS, not measured).

Run, from the repository's `web` folder so modules resolve, reading the variant by absolute path:

```
cd [home] && node [scratch]/design/console/check/check-variant.mjs <absolute path to the variant folder>
```

## 3.A · Accessibility, as checks

| Id | Check | Pass when | How |
|---|---|---|---|
| A-1 | Keyboard alone (2.1.1, 2.1.2, 2.4.3) | In every frame, every control is a native `button`, `a[href]`, `input`, `select`, `textarea` or `summary`, in a DOM order that is the reading order. No positive `tabindex`. No control is reachable only by pointer. Nothing traps focus. | M for elements and `tabindex`; R for order |
| A-2 | The hold by keyboard | A hold is a `button type="button"` outside any `form`. Space-hold arms it; Enter does nothing; blur or release cancels. The frame set `holding` and `released-early` shows both. | M for structure; R for behaviour in the script |
| A-3 | An operator who cannot sustain a press (2.1.1) | WCAG asks that keyboard operation not require specific timings for individual keystrokes. A 900ms Space-hold is such a timing, and it is also his sealed ceremony. The variant shows, for one hold act, how an operator using a switch, speech input or a screen reader's browse mode completes it with the same deliberation, marked R-29. A variant that silently replaces the hold fails; a variant that offers no route for that operator and does not say so fails. | R |
| A-4 | Names, roles, values (4.1.2, 1.3.1) | axe-core reports zero violations for the tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa` in every frame. Results axe marks incomplete (contrast among them, in jsdom) are listed and are not counted as passes. | M |
| A-5 | Labels (3.3.2, 2.5.3) | Every input, select and textarea has a visible `label` tied by `for`. A placeholder is never the only label. A required field says so in text. The accessible name of a control contains its visible words. | M |
| A-6 | The unarmed hold says why (1.4.1, 3.3.2) | A disabled hold is not explained by opacity alone. Text tied to the button by `aria-describedby` says what is missing. | M for the tie; R for the words |
| A-7 | Results are announced and focus is placed (4.1.3, 2.4.3) | Each `done`, refusal, `session-ended`, `outcome-unknown` and read-failure frame holds its message in an element with `role="status"` or `role="alert"`, or names the element focus moves to. When a row leaves after an act, focus goes to a named, stable element (the card's heading or count line, or the next row), never to the body. The frame says which, with `data-focus-after`. | M for presence; R for sense |
| A-8 | Focus is visible and not hidden (2.4.7, 2.4.11) | The stylesheet carries the ink ring on `:focus-visible` for every interactive element, 2px, offset 2px, and no rule removes an outline without replacing it. No fixed or sticky element can cover a focused control. | M for the rules; R for covering |
| A-9 | Target size (2.5.8) | Every pointer target is at least 24 by 24 CSS pixels by its padding and line height, or meets the spacing exception. `.ghost`, links in `.doors`, `summary` and any control with no padding are named in the judgment with the CSS that sizes them (R-27). | R |
| A-10 | Reflow at 320 CSS pixels (1.4.10, 1.4.4, 1.4.12) | No rule sets a width or min-width over 320px on anything in a frame; the room is one column under 920px; inputs do not exceed their column; a long mono id wraps; no text is clipped by a fixed height. The full-width heavy hold of 1.A.7 holds for row acts too (R-23). | R, with M listing every `width`, `min-width` and fixed `height` over 320px |
| A-11 | Contrast (1.4.3, 1.4.11) | Every text colour sits on a ground it has a declared pair with (appendix B), in both themes. A ring, rule or mark that carries meaning is at least 3:1 against its ground or is accompanied by text. No colour literal outside the token block; every token value equals the sealed sheet's. | M for tokens and literals; R for pairs |
| A-12 | No meaning by colour or position alone (1.4.1, 1.3.3) | Every loud row carries a word that says why it is loud. A chosen outcome is marked in text or by a native control's state, not by a tint. No instruction refers to a thing only by where it is or what colour it is. | R |
| A-13 | Errors (3.3.1, 3.3.3, 3.3.4) | A refusal is text, next to the act, tied to the field it concerns by `aria-describedby`, with `aria-invalid` on that field. What the operator typed is still there. Before every act that seals, the frame `ready` shows what will be sealed, under whose name, and whether it can be undone. | M for the ties; R for the words |
| A-14 | No time limit that cannot be extended (2.2.1, 2.2.2) | No act expires on a timer. No list re-reads by itself in a way that moves or removes the row a person is typing in. Elapsed ages do not demand action. The session's end is covered by SE-1 and R-20. | R |
| A-15 | Nothing asked twice; sign-in by paste (3.3.7, 3.3.8) | After `session-ended` and a new sign-in by the same operator, the typed reason is still there. The sign-in fields keep their `autocomplete` values and accept paste. | M for `autocomplete`; R |
| A-16 | Help stays where it is (3.2.6, 3.2.3, 3.2.4) | The safety line is first on every frame. The same act wears the same label everywhere it appears. | R |
| A-17 | Language, title, landmarks, headings (3.1.1, 2.4.2, 2.4.6, 1.3.1) | `html` has `lang="en"`. Each lane is a `section` with its own accessible name. Headings do not skip a level inside a frame. The document title problem of a one-page console is marked R-31. | M |
| A-18 | Motion (2.3.3 is not in the floor; the law is his) | A `prefers-reduced-motion` block cuts decoration and excludes `[data-safety-motion]` and its pseudo-elements. Every hold ring carries the attribute. Nothing bounces, slides in or spins. | M |
| A-19 | Pointer (2.5.1, 2.5.2, 2.5.7) | No act needs a path, two pointers or a drag. Leaving the button or lifting outside it cancels. | R |
| A-20 | The mark and the placeholders are text | D-15, D-16 and every H placeholder are text in the reading order, not images, not `title` attributes, not CSS-generated content. | M |
| A-21 | One DOM, two themes | Dark and light differ by tokens only. Nothing is hidden in one theme. | M |

## 3.B · Truth, as checks

What each state may and may not claim. These bind every frame.

| Id | The rule | A frame fails when |
|---|---|---|
| T-1 | A screen never says more than the record holds. | It shows a datum the named route does not return, outside a register mark. |
| T-2 | Staged is not sealed. | A `done` frame shows a seal chip with an event id, or says `sealed` of an event the ledger does not yet list (A30). The ruled accountability lines that end «· sealed» [S-15] stand as ruled (R-9). |
| T-3 | Presumed is never confirmed. | A machine's reading is shown without all three signals, or a delivery is said to be read. S-10 is the ceiling for a send. |
| T-4 | An act says what it is not. | Answered is shown as corrected; approved as sent; sent as answered; a claim as a reach; a local close as the vendor's; taken as reached; signed out here as ended everywhere; a handoff claimed as a person safe. |
| T-5 | An act that seals says so before it is taken. | A `ready` frame lacks any of: what is sealed, under whose name, whether it can be undone, what the affected person will read. |
| T-6 | What the member reads is shown as she reads it. | Her sentence is paraphrased, shown without D-16 where unseated, or shown with the seat's typed reason or a seat's handle in it. |
| T-7 | The console never shows who asked. | An appeal row, a refusal or an announcement names or hints at the appellant or the reporter. |
| T-8 | No bare number. | A count stands without what it counts and on what basis, or a list's first page is presented as its total. |
| T-9 | A withheld thing says it is withheld and why. | A blank, a dash or an empty well stands where content is withheld, shredded or not readable. |
| T-10 | A failed read is never calm. | A calm line shows on a read that did not answer. |
| T-11 | A refusal is plain and stays where the person is. | A refusal shows a migration number, a constraint name, a section sign, a route path, a state tuple or an error class; or it moves or removes the row. |
| T-12 | An unknown outcome is said as unknown. | An `outcome-unknown` frame says done or says failed, or offers a blind second send. |
| T-13 | Loudness is a fact. | A row is amber on a client's arithmetic or on taste, or anything in the round is alarm red. |
| T-14 | The name is the session's. | Any field accepts a name; or a frame shows one seat's typed words under another seat's name; or the apology frame lets the posting seat read as its signer. |
| T-15 | Uncertainty is shown as uncertainty. | `owner_status: disabled`, an unknown page status, a null deadline or a null owner is rendered as if it were the good case. |
| T-16 | Fictional data only. | Any email is not `@example.edu`, any phone is not `555-01xx`, or any person, place or institution is not from appendix C or the locked candidate. |
| T-17 | Nothing is settled silently. | A frame holds a control, order, word or datum that part 6 lists, without the words FOR THE FOUNDER'S REGISTER and the point's number in place. |

## 3.C · Fidelity, as checks the script makes

| Id | Check | How |
|---|---|---|
| F-1 | Every frame of appendix A exists once, as `<section data-inv="ITEM/state">`. A frame may be hidden with the `hidden` attribute and shown by the variant's own state control. | M |
| F-2 | Every act item that is not a reference ceremony carries `data-inherits` naming one. | M |
| F-3 | Every element marked `data-words="S-n"` or `"D-n"` holds exactly that sentence (slots filled). Every element marked `"H-n"` holds exactly that placeholder. | M |
| F-4 | Text that shares five words in a row with a seated sentence and is not marked as that sentence is listed for the judge: a possible rewording. | M |
| F-5 | Every frame contains D-15 as text, except a `loading` frame (which renders nothing) and an `absent` frame (which adds nothing to a built surface). | M |
| F-6 | Every element marked `data-wire="none"` sits inside an element marked `data-register="R-n"` whose text begins FOR THE FOUNDER'S REGISTER. Every R-n used exists in part 6. | M |
| F-7 | Token values equal the sealed sheet's in both themes; no colour literal outside the token block; every font size is a rung; every font family is one of the two; letter-spacing and weight are in the closed sets; no `style` attribute. | M |
| F-8 | Every class the variant styles that is not in the sealed sheets is listed. Each must be explained by a register mark. | M lists; R judges |
| F-9 | Every hold: a `button type="button"` with `data-ceremony="hold"`, a `small` inside it, a `[data-safety-motion]` ring inside it, and `aria-describedby` pointing at an element that exists. | M |
| F-10 | Nothing is fetched: no `http` or `https` source, stylesheet, font or script. | M |

---

# PART 4 · THREE THESES

Three ways to serve the same people inside the same seal. Each designer takes one and builds the whole inventory under it. They are not ranked, and none is the brief's preference. Each is a direction, not a layout: the designer decides the composition.

What all three share and none may trade away: the appeals card and the emergency-handoffs card are cards in the Escalations grammar; every act that seals keeps the hold, the name and the consequence; every sentence rule of part 1; the whole floor of part 3; every frame of appendix A.

## Thesis 1 · "The room": the act stands beside the whole case

- **What it is.** An act is taken where the evidence for it is on screen. The seat-scoped cards say what is owed and open the case's room; the ceremony is completed in the room, under what it binds, with the grave acts folded lowest. Its drawn sources are the case-room (candidate lines 365 to 416) and the built stacking of the act under the evidence («you approve what you are looking at» [design/console/DESIGN.md:924], register row A29).
- **What it bets on.** That a word sealed for good is right more often when the person sealing it has just read the report, the notice, the delivery and the ledger; and that a wrong answer to an appeal or a wrong correction costs a person more than a slower one.
- **Whom it serves best.** The person reporting, whose contest is answered by someone looking at her case and not at a row. The harmed person, whose correction is written with the notice that harmed her in view.
- **Its risk.** Slowness and distance. A waiting person depends on an operator opening a room. Under a storm the operator walks in and out of rooms. An act that has no card (a coverage question's bare card, an emergency handoff) has a thin room. It leans hardest on the unsettled door and the `?card=` address (R-22).

## Thesis 2 · "The owed lanes": nothing owed to a person is out of sight

- **What it is.** Everything a named human owes someone is a row in a lane, in the Escalations grammar, ordered by who has waited longest or is most at risk, each row carrying its own ceremony. The operator works down the page without leaving it. Its sources are the built lanes (the last inch, the quarantine, the dispatcher lane, the holds) and his ruling that new lists take that shape.
- **What it bets on.** That the commonest failure is not a wrong act but an act nobody took: the appeal that aged, the follow-up nobody had, the handoff nobody claimed. And that one ceremony met everywhere, in one reading order, is the most reliable route for an operator working by keyboard or screen reader.
- **Whom it serves best.** The person in harm's way and the person waiting: the debt is visible, with its age, until a name is on it. The human who must act, when the work is many small true acts.
- **Its risk.** Thin evidence at the moment of sealing: an appeal answered from a row. Long pages and many wells, hardest at 320 pixels. Acts that belong to one card (a correction, an instruction line) have no natural row. A machine-failure list, a person list and a work list can read as one undifferentiated queue.

## Thesis 3 · "The brief and one act": the calm voice says what needs this human now

- **What it is.** The narrating voice leads, as on the calm and storm screens: a sentence names what needs a human, the one or two cases that need a decision stand as case cards with their act, and everything else waits behind doors. Its sources are the brief and its `.needs` clause, the act card and the case card (candidate lines 281 to 346), and the built storm brief (`web/src/console/Storm.tsx` lines 176 to 200).
- **What it bets on.** That at two in the morning a person decides well when shown one true thing at a time in whole sentences, and badly when shown everything; and that his own drawn first screen, «One thing needs you.» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:288], is the product's best state for the new acts too.
- **Whom it serves best.** The human who must act under stress, and through that human the person whose case is the one thing named.
- **Its risk.** Something decides what is named first, and nothing has ruled that order; the dispatcher lane was built with no ranking and no default. What is not narrated sits behind a door, which can hide a waiting person. The brief is the machine's composition, «a claim until you act» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:293], so every narrating sentence about an appeal, a harm or a handoff is his to write and is a placeholder in this round. It needs reads that do not exist for most of what it would narrate (R-16).

---

# PART 5 · THE RUBRIC

**Order of judging.** First the floor (part 3): pass or fail, per check, with the frame named. Then the eight criteria below, each marked for each variant. The judges do not add the marks up and do not pick a winner. He chooses once, or strikes.

**The marks.** `FAILS` (the failing description below is met in at least one frame; name it), `HOLDS` (no failing description is met), `STRONG` (holds, and the judge can name the frame where a person in that position is served better than the grammar alone would have served them). A mark carries its frames and one sentence of reason. A judge who cannot tell says so and says what would let them tell.

**Three walks every judge takes before marking**, in the fictional case of appendix C, by reading the frames in order with no pointer:

1. *She contested.* From the room at rest, reach the appeal about the Aspen Hall entrance, read her words, answer that the first decision was wrong, and find what is now owed.
2. *Someone may be in danger.* From the room at rest, reach the unclaimed emergency handoff, claim it, lose the reply, and recover.
3. *Twelve people were not reached.* From the room at rest, find who has which follow-up, take one, and close it.

| # | Criterion, in his terms | What the judge looks at | A failing mark looks like |
|---|---|---|---|
| 1 | **The person reporting.** | Walk 1. Every frame of AP-2 to AP-6, OA-3, OA-8, OA-9. What she will read, as shown to the seat. | Her words are summarised, cut, or shown as the machine's. The seat can seal an answer without having been shown what she will read. Her page's sentence is reworded or shown without its mark. An appeal can sit on the screen with no sign of how long she has waited. The seat cannot tell a contest of a handling from the coverage question. Anything on the console lets a seat learn who asked. |
| 2 | **The person in harm's way.** | Walk 2 and walk 3. Every frame of OA-12, FU-1 to FU-3, OA-4, OA-10, OA-11, and `AP-2/row-live-emergency`. | A person who may be in danger is below work that can wait, with no reason given and no register mark. A claimed handoff reads as a safe person. A taken follow-up reads as a reached person. An instruction line can be saved and signed with no sign that nobody will receive it. The apology can be authorized without the count of people, or reads as sent. A harmed person's ref appears anywhere a row does not need it. |
| 3 | **The human who must act.** | All three walks, then the twelve acts in turn. `ready` frames. `refused` frames. | The operator must remember something from another frame to act safely (an id, a state, a name). A refusal leaves them not knowing what to do next. Two acts that differ in gravity look alike, or one act looks different in two places. A field has a default the record did not give. The operator's name is absent from an act, or a frame lets them think they signed what another signed. |
| 4 | **Truth.** | Part 3.B, every `done`, `refused`, `outcome-unknown` and read-failure frame. | Any T check fails. A frame is fluent where the record is silent. A count, a deadline, a holder or a clock appears that no route serves, outside a register mark. |
| 5 | **The accessible route reaches the same outcome.** | Part 3.A, and the three walks taken twice more: once reading only what a screen reader would be given (names, roles, states, live regions, order), once at 320 pixels by the CSS. | Any A check fails. An outcome can be reached by pointer and not by keyboard, or by sight and not by name and role. A result is shown and not announced. Focus is lost when a row leaves. The operator who cannot sustain a press has no route and the variant does not say so. A frame works at 1040 pixels and loses the count, the name or the mark at 320. |
| 6 | **Calm under stress.** | `RM-1/storm-all`, `FU-1/many`, `OA-12/row-many`, and every refusal frame, read as at two in the morning. | Amber is spent on things that are not attention, so the row that matters does not stand out. Anything is red. Size, motion or a badge carries urgency. The page at rest is not near dark. A storm frame gives no first thing to do. The operator meets more than one armed hold at once with nothing to tell them apart. Sentences shout, hurry or reassure. |
| 7 | **Fidelity to his structure and words.** | Part 3.C, the list of styled classes the script prints, every register mark in place. | A seated sentence is reworded, trimmed or re-punctuated. A placeholder is replaced by a guess. A new class, token, size, face, atom, order or control stands without its register mark. The drawn correction fold is redrawn. A voice sits in the other voice's block. A human sentence is uppercased. The mark D-15 is missing from a new card. |
| 8 | **How much of it is buildable inside the present product.** | For every frame: which route and which read feed it today (part 2), and which checks of 1.A.11 the built screen would meet. The judge counts frames that need nothing new, frames that need a read or a field that does not exist (R-16), and frames that need a route or a ruling. | The variant's main idea rests on data no route serves and the variant does not say so. It needs a new styled grammar to work. It would fail a check of 1.A.11 as drawn (an inline style, a colour outside the sheet, an act that commits without the 900ms clock, prose composed where the lexicon answers null). It hides the parts that are not buildable instead of marking them. |

**What a judgment returns.** For each variant: the floor checks that failed, with frames; the eight marks, each with frames and one sentence; the three walks, each as a list of the frames passed through and where the judge stopped or was unsure; the register points the variant settled silently, if any; and the sentence that it was NOT CHECKED IN A REAL BROWSER.

---

# PART 6 · FOR THE FOUNDER'S REGISTER

Every point where the inventory needs something his structure or his words do not yet give. No variant settles one silently. Where a variant must show something to complete a frame, it shows its own reading inside an element that begins with the words FOR THE FOUNDER'S REGISTER and the point's number, and carries `data-register="R-n"`. The three variants may read a point differently; that difference is what he is shown.

The sentences that are his to write are the 73 rows of part 1.D and are not repeated here.

| Point | What is open | What is true today | What a variant does |
|---|---|---|---|
| R-1 | Where sign-out stands. | The masthead draws one seat string and no control (`design/console/DESIGN.md` lines 621 to 624; register row A14 at line 908). The route exists and nothing calls it. | Places the control inside the sealed grammar, marks it. |
| R-2 | The order of the room once the appeals card, the emergency-handoffs card and the triage acts are in it. | He ruled: an unreached person above a destroyed record; the storm above the quarantine on storm days (`web/src/console/ConsoleShell.tsx` lines 823 to 873). Nothing ranks a person who may be in danger, a waiting appellant and an unreached person against each other. | Proposes one order in `RM-1/storm-all`, marks it, and gives its reason in one sentence about people. |
| R-3 | A console screen for the answering seat at all. | Ruling 252 says no new surface. The screen was decided on 22 November under his delegation, for the seat only. | Builds it. The card's first frame carries this mark once. |
| R-4 | What may be answered to a contested handling, and in what words. | Three answers are decided in substance. The route admits four coverage outcomes and no other. The operator's labels and two of her three sentences do not exist. | Shows the three as placeholders H-13 to H-17 inside the mark. |
| R-5 | Who may answer; taking over; the seat whose act she contests. | Today any signed-in seat's answer is accepted. No route records a take-over. The record does not say which seat's act an appeal contests, and her page names no seat. | Shows the decided behaviour in the AP-2 and AP-5 frames, each datum the wire lacks marked `data-wire="none"`. |
| R-6 | The appeal clock: its value, where it shows, when a row may be amber, and what shows when the setting is missing. | Nothing ages an appeal today. The clock's value is provisional and his. The open clocks have a read (`/stale`) and no row on any card. | Shows elapsed age only, unless inside the mark. |
| R-7 | How her words stand on the seat's screen. | The read serves her words whole. The ledger, by contrast, withholds every payload value (register row A22 at `design/console/DESIGN.md` line 916). Nothing drew a member's own words on the console. | Shows them whole in a well with H-8, marks the composition. |
| R-8 | Showing the seat, before sealing, the sentences the member will read. | No built console surface quotes a member page. It is the only way a seat can know what its answer does to her. | Quotes S and D sentences verbatim with D-16; marks the pattern once per variant. |
| R-9 | The word `sealed` on new acts. | The ruled accountability lines end «· sealed» [S-15]. An act's event is staged and folded later (register row A30 at `design/console/DESIGN.md` line 925). | Keeps the ruled line. Shows no seal chip on a `done` frame. |
| R-10 | The ceremony of the drawn grave acts, and how the corrected event is chosen. | Drawn: a fold, a required reason, a `.quiet` commit (1.A.5). Decided for the twelve: each grave act keeps the hold. Both cannot be the commit of one act. No control is drawn for choosing which ledger event a correction corrects. | Keeps the fold and its drawn words. Shows its reading of the commit and of the chooser inside the mark. |
| R-11 | Whether S-07 is true of the built correction. | S-07 says the correction reaches the same audience. The act asks a human to name who was harmed, sends the apology to those people, and sends nothing through a live STOP. | Shows S-07 where it is drawn, inside the mark, and does not edit it. |
| R-12 | The drawn input has a placeholder and no label. | The floor requires a visible label (A-5). Giving it one changes his drawing, as moving the ledger's heading level did (register row A24 at `design/console/DESIGN.md` line 918). | Uses his drawn words as the visible label, marks it. |
| R-13 | Where the triage acts stand, and whether a seat may ratify a report whose words are withheld from it. | The storm queue is locked as a screen and its rows offer no acts. Ratifying takes five fields. | Places the acts under its thesis, marks the placement. Shows `OA-1/content-withheld` as a question, not an answer. |
| R-14 | Whether the machine's own reading may be shown beside the fields of a ratification. | Presumed claims have a sealed grammar. Whether this screen is served the machine's proposals is not established. | If shown: presumed, three signals, `data-wire="none"`, inside the mark. |
| R-15 | Wire words these screens meet that have no sentence. | In the lexicon and `null`: `appeal.opened`, `appeal.routed`, `appeal.answered`, `card.reopened`, `claim.ratified`, `claim.reratified`, `report.dispositioned`, `route.exception`, `route.resolved`, `verification.class_selected`, `verification.confirmed`, `workorder.closed` (`web/src/console/lexicon.ts` lines 161 to 330). Outside its six registries altogether: an appeal's `state` and outcomes, the three close causes, the six attestation codes, the ride-back ask's states and refusing terms, the handoff's `phase`, `manual_reason`, `origin_basis`, `page_status` and attempt `outcome`, a card's `base` and `overlay`. | Shows the raw word in mono, never a composed phrase. Where a human sentence is needed it is an H placeholder. |
| R-16 | Reads the screens need and no route serves. | The duty seats a card could be routed to. Why routing found no seat. The campus's retention policies. The six attestation codes and whether a card needs an override reason. The ride-back's words with the place filled, before approval. The apology's words before it is authorized. Who ratified before, as a sentence. A list of closed cards. Who has a follow-up and since when. An appeal's deadline or escalation mark. Which seat an appeal contests. | Marks each such datum `data-wire="none"` inside this point's mark, or does without it and says in the machine voice what the read does not serve, in the shape of S-44. |
| R-17 | The emergency-handoffs card: that it exists, where it stands, when a row may be amber, and how a refusal that arrives as an object is read. | A read and a claim route exist; no surface; no ruling placed it. Its refusals are `{code, message}` and the console's reader rule shows a fallback for anything that is not a string. | Builds it in the Escalations grammar, marked once. |
| R-18 | Taking a follow-up: whether it is a hold and asks a reason; whether another seat may close or take what a colleague has; what shows when the taker has left; one stale signal per notice. | Decided: one recorded act; the row shows who and since when. Nothing else is decided, and none of it is on the wire. | Shows its reading in the FU frames, marked. Changes no seated sentence on the last inch. |
| R-19 | The instruction line: where in the draft well it stands, whether saving it takes a ceremony, and what the well says when the notice's words have no place for it. | The law S-68 puts the field in the draft well and has the sign act sign it. Saving is not a send. | Places the field with the well, marks its reading. |
| R-20 | The session ends after twelve hours with no warning and no way to extend it; and words typed before it ended do not survive signing in again. | The limit is under the twenty hours WCAG 2.2.1 exempts. A warning needs words and an extension needs a route; neither exists. As built, the shell does not notice a session that ended until the page is reloaded, and reading the seat again remounts every gated lane. | Shows SE-1 truthfully. Does not draw a warning or an extend control outside the mark. |
| R-21 | What signing out is said to do, and what happens to words typed and not sent. | The route clears this browser's cookie only. | H-73; `SO-1/unsent-text`. |
| R-22 | The door between a list and a case's room, and the `?card=` address. | The drawn door is the `.quiet` button of candidate line 336. The address is a reading awaiting his word (register rows A23 and A27 at `design/console/DESIGN.md` lines 917 and 922). | Uses the drawn door and the address; invents no picker, tab or search. |
| R-23 | A row with several fields and a hold at 320 pixels. | His mobile law keeps the sign act full width and heavy and removes structure, never honesty. Row acts with five fields were never drawn at that width. | Shows by its CSS how the frame reflows; marks any rule it adds. |
| R-24 | New instances of his ruled sentence classes, and new words on ruled surfaces. | Each new no-seat imperative, reason question, hold label and accountability line owes his cite. A new string on the last inch moves a pinned count (1.A.11). | BUILDER'S text in the ruled shape, under D-15. |
| R-25 | The not-campus act on a card born of a coverage question. | It is that card's only exit and its name does not fit. | `OA-3/on-bare-appeal-card`, marked. |
| R-26 | Two names on an apology. | The approver is the correction's human; the posting seat sets the clock (register row A39 at `design/console/DESIGN.md` line 935). | Shows both names before and after, each with what it did. |
| R-27 | Target size of drawn atoms. | `.ghost`, a link in `.doors` and a `summary` are drawn with little or no padding. 2.5.8 asks 24 by 24 CSS pixels or spacing. | Names the CSS that sizes each; marks any rule added to reach it. |
| R-28 | The DRAFT mark's face and how often it shows. | It borrows the ledger's quiet-note face and shows once per changed row. In this round every new card is unlocked. | D-15 once per new card and once per changed row, as text. |
| R-29 | The hold, for an operator who cannot sustain a press. | The hold is sealed and is a safety law. A sustained key press is a specific timing. No second route is drawn. | Shows one equally deliberate route for that operator on one act, marked; never removes the hold. |
| R-30 | The unarmed hold. | It is shown by lowered opacity (`web/src/console/console-shell.css` line 442). The floor asks for the reason in text (A-6). | Adds the text, tied to the button; marks it. |
| R-31 | The page's title, and where focus goes when a row leaves. | The console is one page with one static title. The built lanes re-read after an act and place focus nowhere. | Names the focus target per `done` frame with `data-focus-after`; marks the title. |
| R-32 | The light theme under a dark safety band. | Carried from register row A19 (`design/console/DESIGN.md` line 913). Not this round's to cure. | Renders both themes by tokens; leaves the strips as built. |
| R-33 | The check in a real browser. | His choice asks for variants checked in a real browser. This session's sandbox cannot start one. | States on every result: NOT CHECKED IN A REAL BROWSER. |
| R-34 | The pins a new screen file moves. | `ACT_PANELS`, the unruled-surfaces docket, the pinned reader sites, the ruled-surface count and the journey test's no-screen list (1.A.11; `packages/spine/tests/test_journey_2_operator_accepts.py` lines 194 to 198). They are checks, and changing them needs his approval. | Lists, in its notes, which built files its frames would add or change. |

---

# APPENDIX A · The frames

The complete list. `items` maps each inventory item to its states; a frame is `ITEM/state`. `reference` marks the four ceremonies that render the shared states of 2.0 in full; `inherits` names the reference an act leans on. `check/verify-brief.mjs` holds this block and the body of the brief to each other, and `check/check-variant.mjs` holds a variant to this block.

<!-- FRAMES:BEGIN -->
```json
{
  "items": {
    "SO-1": { "states": ["rest", "sending", "done", "failed", "second", "unsent-text", "offline"] },
    "SE-1": { "states": ["room-after-expiry", "signed-in-again"] },
    "RM-1": { "states": ["calm-all", "storm-all"] },
    "AP-1": { "states": ["loading", "calm", "rows", "unreadable", "noseat", "norecord"] },
    "AP-2": { "states": ["row-handling-mine", "row-coverage-mine", "row-held-by-other", "row-held-by-nobody", "row-contested-seat-is-me", "row-live-emergency", "row-past-clock", "row-long-words"] },
    "AP-3": { "reference": true, "states": ["noseat", "rest", "outcome-chosen", "expired-needs-policy", "ready", "holding", "released-early", "sending", "done", "done-should-have-been", "refused-already-answered", "refused-policy", "refused-list", "flat-miss", "session-ended", "outcome-unknown", "second"] },
    "AP-4": { "inherits": "AP-3", "states": ["rest", "ready", "done-stands", "done-wrong", "done-expired"] },
    "AP-5": { "inherits": "AP-3", "states": ["offered", "rest", "ready", "done", "refused-contested-seat", "refused-answered-meanwhile"] },
    "AP-6": { "states": ["within", "past-escalated", "past-unheld", "answered-closes", "clock-missing"] },
    "OA-1": { "inherits": "AP-3", "states": ["absent", "rest", "ready", "done", "re-ratify", "content-withheld", "refused-state"] },
    "OA-2": { "inherits": "AP-3", "states": ["absent", "rest", "ready", "done", "no-seat-answers", "refused-state"] },
    "OA-3": { "inherits": "AP-3", "states": ["absent", "rest", "ready", "done", "refused-hold-live", "on-bare-appeal-card"] },
    "OA-4": { "states": ["noseat", "absent", "empty", "typed-unsaved", "saving", "saved-in-body", "saved-not-in-body", "cleared", "refused-blank", "refused-person-data", "refused-signed", "refused-unwordable", "flat-miss", "session-ended", "outcome-unknown"] },
    "OA-5": { "inherits": "OA-10", "states": ["absent", "rest", "ready", "done", "refused-already-flew"] },
    "OA-6": { "inherits": "AP-3", "states": ["absent", "rest", "ready-done", "ready-released", "ready-cancelled", "done", "refused-already-closed"] },
    "OA-7": { "inherits": "AP-3", "states": ["absent", "rest", "ready", "weakening", "done", "refused-ask-stands", "refused-not-work-done"] },
    "OA-8": { "inherits": "AP-3", "states": ["no-ask-askable", "not-askable", "ask-approved-unsent", "ask-sent-window-open", "answered-yes", "answered-no", "answered-cant-tell", "lapsed", "second-no-escalated", "rest", "ready", "done", "refused-open-ask"] },
    "OA-9": { "inherits": "OA-10", "states": ["absent", "rest", "ready", "done", "refused-state"] },
    "OA-10": { "reference": true, "states": ["folded-shut", "noseat", "rest", "harmed-named", "nobody-harmed", "ready", "holding", "released-early", "sending", "done-staged", "refused-list", "flat-miss", "session-ended", "outcome-unknown", "second"] },
    "OA-11": { "inherits": "OA-10", "states": ["absent", "waiting-fold", "rest", "ready", "done", "refused-already-confessed", "refused-freeze", "refused-card-closed", "refused-expiry-past"] },
    "OA-12": { "reference": true, "states": ["loading", "calm", "rows", "unreadable", "noseat-read", "more", "row-unowned", "row-owned-active", "row-owner-left", "row-deadline-missed", "row-recovery-pending", "row-many", "noseat", "rest", "ready", "holding", "released-early", "sending", "done", "refused-already-owned", "refused-no-open-task", "flat-miss", "session-ended", "result-not-confirmed", "second"] },
    "FU-1": { "states": ["untaken", "untaken-high-need", "taken-by-me", "taken-by-other", "taken-holder-left", "untaken-past-time", "many"] },
    "FU-2": { "reference": true, "states": ["noseat", "rest", "holding", "released-early", "sending", "done", "refused-already-taken", "session-ended", "outcome-unknown", "second"] },
    "FU-3": { "inherits": "FU-2", "states": ["close-by-taker", "close-by-other"] }
  }
}
```
<!-- FRAMES:END -->

# APPENDIX B · The declared contrast pairs

From `web/src/console/console-tokens.css` lines 254 to 287, the same 34 in each theme. Text may sit only on a ground listed beside it.

| Text token | Grounds it is proven on |
|---|---|
| `--ink` | `--field`, `--raised`, `--sunk`, `--acc-wash`, `--struct-wash` |
| `--ink-soft` | `--field`, `--raised`, `--sunk`, `--acc-wash`, `--struct-wash` |
| `--ink-muted` | `--field`, `--raised`, `--sunk`, `--struct-wash` |
| `--seal-text` | `--field`, `--raised`, `--seal-wash` |
| `--warn-text` | `--field`, `--raised`, `--warn-wash` |
| `--alarm-text` | `--alarm-wash`, `--raised` (not used in this round) |
| `--struct-text` | `--raised`, `--struct-wash` |
| `--on-acc`, `--on-acc-soft` | `--acc`, `--acc-hi` |
| `--on-seal`, `--on-seal-soft` | `--seal`, `--seal-deep` (the export only; not used in this round) |
| `--sandbox-ink`, `--sandbox-warn` | `--sandbox-field` |

Not proven, so not available: any ink on `--warn-wash` except `--warn-text`; `--struct-text` on `--field` or `--sunk`; `--warn-text` on `--sunk` or `--struct-wash`.

# APPENDIX C · The fictional case every variant shows

One campus, one night, so that three variants can be laid side by side. All of it is fiction. The seats and members are those of `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md` lines 19 to 46; the notice's words are the locked candidate's own. Where a frame needs a value this table does not give, the designer makes a fictional one in the same register (`@example.edu`, `555-01xx`) and never a real person, place or institution.

**The campus and the clock.** Meridian Ridge University (synthetic). The moment is Sunday 22 November 2026, 02:10. Campus Safety is `555-0199`.

**The seats** (shown by handle in mono, by display name on an act).

| Handle | Display name | Role in the frames |
|---|---|---|
| `dean-rivera` | Dean Rivera | the signed-in seat in every frame unless the frame says otherwise |
| `ops-lead` | Operations Lead | the colleague: turned a report away; named a harm; took a follow-up |
| `r-okafor` | R. Okafor | on call; holds one appeal; owns one handoff |
| `loop-night` | Loop Night Desk | has left the directory; still named on one handoff and one follow-up |
| `seat-loop-desk` | Loop Facilities | a duty seat, never a person: the notice's desk, a routing target |

**Places.** Aspen Hall (`bldg-aspen`), Aspen Hall level 2 (`floor-aspen-2`), Cedar Library (`bldg-cedar`), Loop Hall (`space-loop-hall`), Cadwell Commons and Hargrove Hall (the candidate's).

**The appeals** (`AP` frames). None shows who asked.

| Row | Kind | Her words, shown whole | Held by | Waiting | Other |
|---|---|---|---|---|---|
| 1 | handling | "The north entrance of Aspen Hall is on campus. I use that ramp every day and the door has been locked since Thursday. Saying this is not the campus's to fix is wrong." | `dean-rivera` | 3h | the verdict she contests was `ops-lead`'s not-campus |
| 2 | coverage | "I live on level 2 of Aspen Hall. The lift was out on Friday evening and nobody told me. Tam on my floor got a text. I did not, and I waited at the lift for an hour." Where: "Aspen Hall, level 2". When: "Friday evening". | `dean-rivera` | 1d | the row for `row-long-words`; it names a third person |
| 3 | handling | "Your page says the fix held. The stair light in Cedar Library is still out." | `r-okafor` | 5h | `row-held-by-other` |
| 4 | coverage | "I was not warned that Loop Hall was closed." | nobody | 2d | `row-held-by-nobody`, `past-unheld` |
| 5 | coverage | "There is a smell of gas on level 2 of Aspen Hall and no one has warned us." | `dean-rivera` | 4m | `overlay: engaged`; `row-live-emergency` |
| 6 | handling | "The door was marked fixed and it is not." | `dean-rivera` | 2h | the act she contests is `dean-rivera`'s own; `row-contested-seat-is-me` |

**The cards and the acts on them** (`OA` frames).

| For | Record |
|---|---|
| OA-1 | a web report, `base: triage_review`, `source_channel: member_web`, `verification_tier: unverified`, received 22m ago; words: "The automatic door at the north entrance of Aspen Hall will not open. I use a wheelchair and cannot get in." For `re-ratify`: the ledger holds `claim.ratified` by `ops-lead`, 9m ago. |
| OA-2 | the same report on another night: `base: routing_exception`; the duty seat typed is `seat-loop-desk`. |
| OA-3 | a web report, `base: triage_review`: "The bus shelter on Ridge Road has no light." (a city street). |
| OA-4, OA-5 | one notice, urgency `urgent`, `recipient_count` 143, desk `seat-loop-desk`. Body: «“Water service to Cadwell Commons is interrupted while a main is repaired. Kitchens close at 21:00 tonight; breakfast moves to Hargrove Hall. Updates follow here. — Meridian Ridge Facilities”» [design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:297-299]. The typed line: "Fill bottles at the Hargrove Hall taps before 21:00." For OA-5 the notice is `approved`, signed by `dean-rivera` 6m ago. |
| OA-6 | a work order on the Aspen entrance card, `state: linked`, created 2d ago, no local close. |
| OA-7, OA-8 | the Aspen entrance card at work done; its kind's seated question is S-55. For `ask-sent-window-open`: sent 3h ago, window ends in 21h. |
| OA-9 | the Cedar Library stair-light card, `base: resolved`. |
| OA-10, OA-11 | a notice that sent people to the north entrance of Aspen Hall while it was locked. Harmed, as typed by the human: `loop-wren`, `loop-okafor`. The correction is `ops-lead`'s; the seat setting the clock is `dean-rivera`; `people: 2`; `loop-nadia` is under a live STOP. |
| OA-12 | four open handoffs. 1: `owner_status: unassigned`, `phase: awaiting_human`, origin 6m ago, first due in 4m. 2: owned by `r-okafor`, active, origin 31m ago. 3: owner `loop-night`, `owner_status: disabled`, origin 50m ago. 4: `unassigned`, `first_deadline_missed_at` 12m ago, `phase: manual_required`, `page_status: unconfigured_contact`. For `row-recovery-pending`: `phase: human_confirmed`, `recovery_pending: true`. |

**The follow-ups** (`FU` frames). One notice (the Cadwell Commons notice above, desk `seat-loop-desk`, `urgent`) left twelve people unreached: `loop-wren` (`high_need: true`, reason `channel_failed`), `loop-okafor`, `loop-nadia` (reason `endpoint_suppressed`), `loop-tam`, and eight more made for this round, `loop-res-05` to `loop-res-12` (reason `unreached_timeout`), each waiting 40m. `ops-lead` took `loop-okafor`'s 25m ago. `loop-night` took `loop-tam`'s 30m ago and has since left the directory.

# APPENDIX D · What a variant's HTML carries

So that three variants can be read by one script and three judges. None of this is visible design.

| Attribute | On | Meaning |
|---|---|---|
| `data-inv="ITEM/state"` | the `section` that is one frame | one of appendix A's frames; each exactly once in the variant |
| `data-inherits="AP-3"` | a frame of an act that is not a reference ceremony | the reference whose shared states it takes unchanged |
| `data-words="S-n"`, `"D-n"`, `"H-n"` | the element whose whole text is that sentence | seated, draft today, or his to write. The weight-note's tail is marked `S-05b`. A placeholder used several times is followed, inside the same element, by its raw wire word |
| `data-register="R-n"` | an element whose text begins FOR THE FOUNDER'S REGISTER | a point of part 6 met in place |
| `data-wire="none"` | any element showing a datum no route serves | must sit inside a `data-register` element |
| `data-ceremony="hold"` | a hold button | the sealed ceremony, structure as in 1.A.8 |
| `data-safety-motion` | the hold's ring | excluded from reduced motion |
| `data-focus-after` | a `done` or refusal frame | the id of the element focus goes to |

A variant's `<html>` has `lang="en"`; its root element for the console has the class `console`; its token block is a copy of the sealed one.
