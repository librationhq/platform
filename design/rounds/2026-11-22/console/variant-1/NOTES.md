# Variant 1 · "The room": the act stands beside the whole case

## The thesis in five lines

1. The seat-scoped cards (handoffs, the last inch, appeals) say what is owed, to whom, and how long they have waited. Each row opens its case through the drawn door, «Open the case-room».
2. An act that seals a judgment (an answer to an appeal, a ratification, a manual route, a verdict, an instruction line, a withdrawal, a work-order close, an attestation, a ride-back approval, a reopen, a correction, an apology) is taken in the card's room. It stands under the report, the notice and the ledger it binds.
3. The order inside the room is what to read first, then what to decide: evidence, then the act. The grave acts are folded lowest (not-campus, withdraw, attest, reopen, correction), so «gravity folds down and slows down».
4. Some acts have no evidence beyond the row the read already serves: claiming an emergency handoff, and taking or closing a follow-up. Those acts stand on the row. That applies the thesis. It does not break it.
5. Before anything is sealed, the seat sees what the affected person will read, verbatim and under her page's mark. For an appeal, the next act the answer creates sits in the same room.

## What is in this folder

| File | What it is |
|---|---|
| `index.html` | The way in: the room (RM-1, storm and calm), the thesis, and the three walks as links |
| `states.html` | All 197 frames of appendix A, each linked. A link opens that frame alone, because the page shows only the frame its address names (`:target`) |
| `shell.html` | SO-1 sign-out, SE-1 session end |
| `appeals.html` | AP-1 the card, AP-2 the rows, AP-6 the clock |
| `appeal-room.html` | AP-3 the coverage answer (reference ceremony), AP-4 the contested handling, AP-5 the take-over |
| `handoffs.html` | OA-12 (reference ceremony) |
| `lastinch.html` | FU-1, FU-2 (reference ceremony), FU-3 |
| `triage-room.html` | OA-1, OA-2, OA-3 |
| `notice-room.html` | OA-4, OA-5 |
| `work-room.html` | OA-6, OA-7, OA-8, OA-9 |
| `correction-room.html` | OA-10 (reference ceremony), OA-11 |
| `src/*.mjs` | The generator. `node src/build.mjs` rewrites every page. It reads the brief for every S, D and H sentence and the repository's two sealed sheets for every token and shell rule, so no seated word or token value is retyped by hand |
| `check.mjs` → `check.log` | My own jsdom + axe-core check, run over every frame on its own |
| `check-output.txt` | The round's shared `check/check-variant.mjs`, run on this folder |
| `browser-check.mjs` → `browser.log`, `shots/` | The real engine: Chrome Headless Shell 159 at 1280, 640 and 320 px (dark) and 1280 px (light). Screenshots are named `<frame>--<scheme>-<width>.jpg` |

Opening and using it: open `index.html` from disk. No network is used. Holds work: on an armed hold, Space-hold or pointer-hold for 900 ms moves to the next state, Enter does nothing, and an early release sends nothing. Typing a reason into an unarmed act arms it live. The grey frame label, the frame heading and the "Prototype ·" links under some frames are scaffolding that the product would not carry. The frame label shows where a state leads for each route answer.

**Folder.** The brief names `variants/1-the-room/`. My task named `variant-1/`, and I followed the task. **Browser.** The brief says no browser was available to this round. One was available to me, so every frame was run in it (R-33 is marked in RM-1/storm-all).

## What I chose at each fork, and why

- **Where an act stands (the thesis, R-22).** Rows carry the drawn `.quiet` door and the `?card=` address. Judgment acts stand in the room. I invented no picker, tab or search. The room is the built stack: case-room, holds, late-disposition facts, ledger, with the grave stack at the foot. The act sits under the evidence, as A29 already built it.
- **Order of the room (R-2).** Emergency handoffs, then the last inch, then appeals, then quarantine, the queue and the dispatcher lane in their ruled order. The reason, about people: a person who may be in danger now comes before a person a notice did not reach. That person comes before someone waiting for an answer about what was already done. Records and work come after people.
- **Appeals card (R-3).** A card in the Escalations grammar. The lane name, calm line, count line and kickers are H placeholders. Her words stand whole in the `.well` under his lead H-8 (R-7). The kind is told apart by the record's own key, shown raw in mono (`uncovered_claim` against `report_id rpt-…`), and a coverage question also shows `where` and `when`. Nothing shows who asked. The withheld line in the room says so, and the room omits the ledger's `appeal.opened` entry, because its actor would be who asked (R-7). The live-emergency row leads and is amber, on `overlay: engaged`.
- **The answer (AP-3, AP-4).** Taken in the appeal's room, in §5.3's order: kicker, title, outcome, what her page will say, reason, terms, then the hold. Nothing is preselected. Choosing an outcome shows her page's sentences (D-01, D-03 filled, D-08 to D-11), each with D-16 (R-8). The typed reason is never in that quote. The policy field appears only for `record_expired`, and is typed (R-16). AP-4's three answers are placeholders inside R-4, marked not on the wire.
- **After "should have been" or "wrong".** H-22 stands, and the machine line says plainly that nothing has been corrected yet. On the contested-handling card, the reopen fold (OA-9) is in the same room, directly below: the owed act is in view. On a coverage card, nothing links the notice that missed her. The frame says so (R-16) and does not pretend.
- **Take-over (AP-5, R-5).** The row offers only the door. The take-over is the taking seat's own act in the room, with a reason, entirely inside R-5 and not on the wire. The refusal for the contested seat is H-7.
- **The clock (AP-6, R-6).** Rows show elapsed age only and are never amber on client arithmetic. The escalated look is drawn only inside the R-6 mark, as what the row becomes once the wire serves the mark. A missing setting is said in the machine voice, in S-44's shape.
- **Emergency handoffs (R-17).** The claim stands on the row, under the handoff's own record: phase, page status, origin, first due, owner and status, and each attempt, all raw. The row is amber only on `first_deadline_missed_at`. The `request_id` is shown and kept. After a 503 the same id is replayed through the same hold. A disabled owner is shown as `owner_status: disabled`, never as someone present. The `wmeta` says claiming is "never a reach, never a person safe".
- **Follow-ups (R-18).** My reading: taking is a hold with no reason, following the built precedent for a reasonless act. Who has the follow-up, and since when, is its own line, apart from S-19's desk. A colleague's follow-up offers no take, but the built close stays offered so that no person waits on a colleague's absence. FU-3/close-by-other shows that as a question. In a storm, the card opens with a jump list to each person, so a keyboard user does not pass through every act to reach row 12. No seated word on the last inch changed.
- **Instruction line (R-19).** The field sits in the sign panel's draft well, under the words it joins and above the terms. Save is a `.quiet` act with no hold, because saving seals nothing and the signature signs the line. The well shows only what the re-read returns. "Saved and in nobody's message" is said with H-39 before anyone signs.
- **Correction (R-10, R-11, R-12).** His drawn fold and its words stay. I read the drawn `.quiet` «Draft correction» as the first, lateral step: it composes the correction and opens the commit. The commit is the hold, as the twelve acts were decided to keep. The event is chosen from this card's ledger entries as radios. S-07 is shown where drawn, inside R-11. S-08 becomes the visible label (R-12). Harmed refs are typed, one per line, and are never proposed. The frame says in mono whether this is a harm correction or a routine one.
- **Apology (R-26).** Both names appear before and after: "Goes out under ops-lead, who named the harm" and "Sets how long it stands: Dean Rivera". The end time has no default and states its time zone. No read can show the apology's words before the act, and the frame says so.
- **Attest under ask (OA-7, OA-8).** On the work-done card, the reporter's question stands in the holds and attestation is folded below it, because asking her is the default and attesting is the floor. A refusal because the ask still stands leads up to the question.
- **Sign-out (R-1, R-21, R-27).** A `.ghost` "Sign out" directly after the seat in the masthead. It is the gentlest face, reachable by Tab from the seat. It says only "This browser is signed out" plus H-73, never that the session ended everywhere. With an unsent reason, it asks first.
- **The unarmed hold (R-30).** It stays focusable (`aria-disabled`, not `disabled`), so a keyboard or screen-reader user reaches it and hears "Not armed: …" through `aria-describedby`.
- **The operator who cannot hold (R-29, A-3).** On AP-3/ready only: "Sign in two presses instead of holding". The first press opens a second step. That step repeats what is sealed, the name and that it cannot be amended, and its button stands after that text. The hold is not removed or shortened.
- **No seat.** No disabled button appears. The ruled class is used: D-17's shape, with his imperative for an appeal (H-31) and a handoff (H-67), and S-12 as built on the last inch.
- **Outcome unknown.** No frame says done or failed. The hold is withdrawn and a "Read again" button is offered. The re-read decides. For an appeal: still listed means not answered, gone means answered by someone.

## What I would not do

- Put an answer, a verdict or a correction on a list row, away from the case.
- Turn any row amber on elapsed time, or use red anywhere.
- Word any sentence about an appeal, safety, consent, privacy or a promise. Every such slot is an H placeholder, and I wrote no draft of one.
- Show a seal chip or an event id on a done frame (R-9). Ruled accountability lines keep «· sealed».
- Propose harmed people, preselect an outcome, a cause, a code, urgency or `safety_adjacent`, or default an apology's end time.
- Show a refusal's migration number, constraint name, section sign, route path or state tuple. Those refusals are said in plain words, and plain server sentences are shown whole.
- Show who asked, a member's contact, or her words anywhere but the gated card and her own card's room.

## What cannot be built on the present product without new behaviour

| Frames | What is missing |
|---|---|
| AP-4 (all) | The route admits only `covered`, `should_have_been`, `correctly_not_covered`, `record_expired`. It needs the three contested-handling answers (a migration widening `answer_class`) and his sentences |
| AP-5 (all), AP-2/row-held-by-other's offer | No take-over route. No `held_since` on the appeals read. The answer route does not check `held_by` |
| AP-2/row-contested-seat-is-me, AP-5/refused-contested-seat | No field says which seat's act an appeal contests, and no refusal enforces it |
| AP-2/row-past-clock, AP-6 past-escalated, past-unheld, answered-closes, clock-missing | No appeal clock, escalation mark, deadline or setting row is served. The appeals read would need the mark |
| AP-3 (the room's ledger) | The ledger read serves `actor_ref`. On `appeal.opened` that can be who asked, so the room must filter it. That is a new rule in `Ledger.tsx`, or better, in the read |
| AP-3/done-should-have-been | No read links a coverage question to the notice that may have missed her |
| AP-3 `record_expired` | No read lists the campus's retention policies |
| FU-1 taken rows, FU-2 (all), FU-3/close-by-other | No take route. No `taken_by` or `taken_at` on `GET /api/console/escalations`. No stale signal for an untaken follow-up |
| OA-12 refusals | They arrive as `{code, message}`. The console's reader rule shows a fallback for non-strings, so the build needs a reader for the object |
| OA-1 machine reading (R-14) | Not established that any read serves the machine's proposals to this screen |
| OA-2 | No read of the duty seats a card could go to. The route.exception payload (why no seat answered) is withheld |
| OA-7 | No read of the six codes, their names, or whether the card needs an override reason. That is learned only from the refusal |
| OA-8 | No read of the rendered ride-back words before approval |
| OA-9 reached from the appeal | Closed cards are reached by `?card=` only. No list of closed cards exists |
| OA-11 | No read of the apology's words before the act |
| SE-1/signed-in-again | The shell remounts gated lanes when the seat changes, so typed words are lost, and it notices a 401 only on reload. Keeping words for the same operator needs a build |
| SO-1/unsent-text | Needs the shell to know an act well holds unsent text |
| R-29 two-press route | A second committing path beside `HOLD_MS`. `test_console_design.py` (the committing clock) would refuse it until he rules |

**Pins it would move (R-34).** Each would need his approval. New files `Appeals.tsx` and `Handoffs.tsx`, and act panels added to `CaseRoom.tsx`, `Holds.tsx`, `LateDisposition.tsx`, `Escalations.tsx` and `ConsoleShell.tsx` (the masthead control). Each panel that collects a typed reason must be declared in `ACT_PANELS`. The new surfaces go on the unruled-surfaces docket. The reader sites for `{code, message}` must be pinned. The last inch's ruled-surface count (110) moves with every new string on it. The journey test's no-screen list (`test_journey_2_operator_accepts.py` 194–198) shrinks.

## The keyboard path of each act, walked from the markup

These come from the markup and were confirmed by the real engine's Tab log in `browser.log` (1280 px, dark). That log records every stop, its focus ring, and whether anything covers it. Every hold is a `button type="button"` outside any form. Space-hold arms it for 900 ms. Enter is swallowed. Release, pointer-leave or blur cancels.

- **Room (RM-1/storm-all).** Sign out. Then, for each handoff row: claim reason → claim hold → Open the case-room. Then the last inch's jump list, one link per person. Then per row: take hold → close reason → close hold. Then each appeal's Open the case-room. Then each queue row's Open the case-room.
- **AP-3 answer.** Outcome radios (one Tab stop, arrows choose) → reason → hold → in AP-3/ready only, "Sign in two presses instead of holding". That opens the second step and moves focus to its heading. Tab then reaches the second-press button after the consequence. With `record_expired`, the policy field comes between outcome and reason.
- **AP-4.** Answer radios (inside R-4) → reason → hold. After done-wrong, the reopen fold's summary is the next stop.
- **AP-5.** Reason → hold.
- **OA-1.** Issue class → place → urgency select → safety radios → reason → hold.
- **OA-2.** Duty seat → reason → hold.
- **OA-3, OA-5, OA-7, OA-9, OA-10.** The fold's `summary` (Enter or Space opens it) → its fields → hold. OA-10 adds: event radios → notice radios → harmed refs → what changed → «Draft correction» → (ready) hold. OA-7 adds: code radios → evidence → (weakening) override → hold.
- **OA-4.** Instruction line → Save the line → Clear the line → why → Hold to sign.
- **OA-6.** Cause radios → note → hold.
- **OA-8.** Reason → hold.
- **OA-11.** End time → hold.
- **OA-12.** Reason → hold → Open the case-room.
- **FU-2 and FU-3.** Take hold → close reason → close hold.
- **SO-1.** Sign out is the first stop after the frame's heading. On done, focus lands on the sign-in card's heading and the next stops are handle → password → Sign in.
- **Focus placement.** Every done, refusal, session-ended and outcome-unknown frame names its target in `data-focus-after`, and the script moves focus there when the frame opens. When a row leaves, focus goes to a stable element: the card's count line (AP-6/answered-closes) or the result line in the room. It never goes to the body (R-31).

## Results of the checks (final run, on the files as they stand)

- `check.log` (own, jsdom + axe-core 4.12.1, every frame alone): 197 of 197 frames; 0 failures; 0 axe violations; contrast "incomplete" in jsdom (no layout); all 73 H placeholders and every R-1 to R-34 point met in place; states.html's 197 links each land on their frame.
- `check-output.txt` (the round's shared script): 197 of 197 frames, FAILURES (0), axe 0 violating nodes. Its F-4 list names my builder sentences that share five words with S-24, S-25 and S-44: they are new instances in those ruled shapes, deliberately (R-24).
- `browser.log` (Chrome Headless Shell 159): 788 axe runs (197 frames × 1280/640/320 dark + 1280 light): 0 violations; 0 runs with horizontal overflow at any width; 0 controls under 24×24 that are not inline text links; 0 focus stops without the ink ring or covered by anything; own contrast computation 0 failures, lowest ratio 5.44:1 (the seal chip, light). The hold, by keyboard, on the four reference ceremonies, with and without reduced motion: Enter sends nothing, a 400 ms Space release sends nothing, the ring keeps 0.9 s, a 1050 ms Space-hold moves on: 8 of 8 pass. Axe left color-contrast "incomplete" in 728 runs because the cards are gradients; that is why the own computation exists.
- One fix the engine found that jsdom could not: the date-time field of OA-11 takes focus in its parts and lost the ring; `:focus-within` now carries it. Its parts are separate Tab stops (native).

## Honest account of its weaknesses

- **Distance under a storm.** A waiting person depends on the operator opening a room. Twelve appeals mean twelve rooms. In a storm the operator walks in and out, and the room frames are long. At 320 px, AP-3/ready is several screens of evidence before the act. That is the thesis's price, and it is real.
- **Thin rooms.** A coverage question's card holds no report and no notice. Its room is her words and one ledger line, so the evidence the thesis promises is not there. Without a read that links the notice that missed her, the room cannot show why she was missed.
- **The rule has an exception.** Claims, takes and closes stand on the row. I argue that the row is their whole evidence, but a judge may read this as the thesis bending exactly where a person may be in danger.
- **Placeholders everywhere.** Most new words are his (73 placeholders, 72 used), so the screens read as scaffolding until he seats them. Uppercase mono kickers make long placeholders hard to read. I kept the sealed atom anyway.
- **Many register marks.** The dashed register boxes interrupt the calm. They are honest annotation, but they make the frames busier than the product would be.
- **Two holds on one follow-up row** (take and close). They are told apart by label and order, and the close is unarmed until a reason is typed. In "many" there are still twelve armed take holds on one card.
- **The safety line's member palette is not carried**, because only sealed tokens may appear here. Its words, links and order are as built (see the note at the foot of each page).
- **`aria-disabled` instead of `disabled`, radios at 24 px, `.ghost` padding, and `h5` ledger entries inside a panel** are small departures from the built atoms, each marked (R-30, R-27) or forced by heading order.
- **The two-press route (R-29) is a second commit path.** It is offered on one act only, for his word, and the design checks would refuse it as built.
- **The prototype's state changes are navigation between static frames.** "Read again" and route answers are links, not a model of the wire.

## What this does not show

The real-engine run used one headless Chromium process. That is not how an operator's browser runs. WebKit (what an iPhone runs) and Firefox were not checked. No screen reader was run: names, roles, states and live regions were checked by axe and read from the markup, not heard. Axe leaves text on the cards' gradient as "incomplete" for contrast. `browser-check.mjs` therefore computes contrast itself, for every text element against every stop of its ground, in both schemes, and those numbers are in `browser.log`.
