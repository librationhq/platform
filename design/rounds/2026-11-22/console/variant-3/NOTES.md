# Variant 3 · "The brief and one act"

*Thesis 3 of `../BRIEF.md`, built whole. Fictional data only (Meridian Ridge, appendix C). Written 22 November 2026.*

## The thesis in five lines

1. At two in the morning the console speaks first: one sentence names the one thing that needs this human now, and the act for it stands directly under it.
2. Everything else that is owed waits behind a named door that always carries its count and its basis, so nothing is hidden and nothing shouts.
3. Every act is taken in focus, as one card in the Escalations grammar: the record it binds on top, a member's own words in a well, what she will read quoted before the hold, the hold last.
4. After an act lands, the brief reads again and names the next thing. Focus moves to the result, never to the page's body.
5. Wherever the brief would speak about an appeal, a harm or a person in danger, the sentence is the founder's to write. The page shows his placeholder in the brief's own place and voice, so he can see exactly where his words are needed.

## How to open it

- `index.html` is the console as the operator meets it on the stormy night: frame `RM-1/storm-all`.
- `states.html` lists all 197 frames of appendix A, each with a one-line account of what is true in it, and the three walks of the rubric as ordered links.
- Each frame is its own page, `ITEM--state.html`. At the foot of every page a **prototype** strip (not part of the console) gives the frame's id and what it shows, the previous and next state of the same item, any walk it belongs to, and the list of all states.
- The holds work. Space-hold or press-and-hold for 900ms commits. Early release, Enter, blur or leaving the button commits nothing. A completed hold moves to the frame the act leads to (usually `sending`, whose prototype strip offers each reply). A field that is typed into arms its hold live, and the text tied to the hold says what is still missing.
- `tools/gen.mjs` writes every page. It reads the sentences from `../BRIEF.md` and copies the two sealed token and shell sheets from the repository byte for byte, so a seated sentence or a token is never retyped. The pages are already written, and the generator is only needed after a change.
- The checks: `tools/check.mjs` (jsdom with axe-core from `web/node_modules`, plus this variant's own structural and truth checks), whose final output is `check.log`. Also `tools/browser.mjs` (the real engine) → `browser-results.json`, `browser.log` and `shots/` (every page at 1280, 640 and 320 in dark, plus 1280 in light). The round's shared check, `../check/check-variant.mjs`, was also run; its output is `check-output.txt`.

**The folder.** The task put this variant in `variant-3/`. The brief's own folder plan says `variants/3-the-brief-and-one-act/`. I followed the task.

## What it looks like, in one paragraph

The page is near dark. The two standing strips come first: the safety line as the member surface serves it, then the sandbox strip. Under them is the masthead: `LIBRATION`, the seat's name, and a quiet `Sign out` (R-1). Then the brief speaks. A one-line register caption (R-2) says what composed it, then the needs clause as the page's `h1` (his placeholder, with the amber underline only when a recorded fact earns it). Under that, in the machine's mono voice, comes *why this is first*, taken from the record, for example `first by the record: ep-0385 · first_deadline_missed_at 12m ago · page_status unconfigured_contact`. Below it stands one card with one row and its one act. Then the whisper row of doors, each with a raw wire noun, a count and a basis: `emergency_handoffs · 4 open on this page · 3 without an active owner`, `12 unreached · a named human is owed` (S-23), `appeals · 6 unanswered · the oldest waiting 2d`, `queue · 2 cards waiting for a person`. The rail keeps `This seat · Sends open` as built.

## The forks, what I chose and why

| Fork | Chosen | Why |
|---|---|---|
| What the brief names first (R-2) | A person whose first promised contact time has already passed by the record's own mark (`first_deadline_missed_at`); then anyone in danger with no living owner (unassigned, or the owner has left the directory), in the read's order; then the unreached; then appeals; then reports still to be understood. | Every step rests on a fact the wire serves, never on client arithmetic. The person whose promised contact has already lapsed is the one the institution is failing now. The handoff `ep-0385` (its page could not even be delivered: `unconfigured_contact`) is therefore the room's one case. |
| The brief's needs clause | His placeholder, in `h1`, one per kind of thing (11 new placeholders, listed below). | The thesis says so: the brief is composition, «a claim until you act», and every narrating sentence about an appeal, a harm or a person in danger is his. I did not write "one thing needs you" over twenty owed things; his drawn sentence is true only when one thing is owed. |
| *Why first*, under the brief | The machine voice, raw: the item's id and the served fact that ranked it. | Truth: the operator can check the ordering against the record without trusting the composition. |
| Where the other lanes live | Behind the drawn whisper doors (candidate L103–106), each door with its count and basis. | That is thesis 3. The doors keep every debt visible by number and basis, so none is out of sight. The built order of the shell (last inch, quarantine, storm, dispatch, all stacked) is replaced by this, which is why the whole room carries R-2. |
| The shape of an act | One card in the Escalations grammar (`.card.esccard > .esc > .escact`), in the order kicker → identity → the well → meta → the act. It is the act card's fixed order mapped onto the row atoms. | No new visual language. `.case.critical` was not used because its band puts `--ink` on `--warn-wash`, which is not a declared pair. Loudness is the built `.esc.high` amber rule on `--raised`. |
| Many-option fields (outcome, urgency, cause, attestation code, safety-adjacent) | A native `<select>` with an empty first option (`choose one`) and nothing preselected, followed by a mono echo `chosen · <raw word>`. | Dispatch.tsx already builds multi-field acts this way, so no new atom is needed. Because the placeholders are long and a closed select clips them, the raw word is echoed underneath. |
| What she will read (R-8) | A well under the fields: "her page now", then "her page after this answer", which changes with the chosen outcome. Every unseated sentence is followed by her page's own mark, `DRAFT — not seated`. | The seat cannot know what its answer does to her otherwise. The typed reason never appears in it (ruling 263). |
| Her words (R-7) | Whole, in a `.well.draftwell`, with H-8 above them. They are never cut or summarised, and no result or refusal repeats them. | The `.well` holds text the operator did not write. |
| The unarmed hold (R-30) | `aria-disabled="true"` (not `disabled`), with the built 0.55 opacity, and a line tied by `aria-describedby` that says "Not armed — still needed: …" and updates as fields fill. | A disabled button cannot be focused, so a keyboard or screen-reader operator could never land on it and hear why. Pressing an unarmed hold commits nothing and re-announces the reason. |
| An operator who cannot sustain a press (R-29) | On `AP-3/ready`, a `.quiet` button "Start the hold without keeping a key down". It starts the same 900ms ring on its own. When the ring is full, a second, separate button appears and takes focus, and pressing it seals. Escape or a second press of the first button cancels. | The hold stays (it is his sealed ceremony), and the deliberation stays: two separate acts with 900ms between them, with no sustained press and no timing to keep. Checked in the engine by keyboard alone. |
| The drawn correction fold (R-10, R-11, R-12) | The fold is drawn as he drew it: summary S-06, inner sentence S-07 (inside R-11, unedited), and S-08 as the input's visible label (R-12). The drawn `.quiet` S-09 «Draft correction» does not commit. It *opens* the hold, and the hold commits. Which ledger event is corrected is a `<select>` of the card's ledger entries (R-10). | It keeps both his drawing and the decided "each grave act keeps the hold" without making the quiet button the commit. |
| Taking a follow-up (R-18) | One hold, no reason (the built precedent for a reasonless act). The hold label is H-70, the consequence is H-71, and the accountability line is `taken by Dean Rivera · recorded`. It stands above the built close act. Nothing of the built last-inch row changes. | It is the lightest recorded act that still names a human. Whether a reason is asked is his. |
| Sign-out (R-1) | `.ghost` `Sign out` beside the seat's name in the masthead. It is the gentle-clothes atom, because signing out seals nothing. If any act's well holds typed words, it first offers `SO-1/unsent-text`. | "Reachable by keyboard from the seat's name." The label matches the member door's seated "Sign out" (S-64), so one act wears one label everywhere. |
| The safety line (R-32) | The member surface's line and its own DRAFT mark, verbatim and first. It is worn in the console's `.safety` atom, because the member palette's tokens cannot enter a console token block (`check-variant.mjs` refuses any token not in the sealed sheet). | The words are kept and the order is kept; the restyle is forced by the token law, and I have not decided it. |
| Headings | Each page has one `h1` (the brief, the lane's name, or "Sign in to the console" when nobody is at the seat). Rows are `h2` (`.escwho`). The rail's and sign-in card's built `h4`/`h3` become `h2`. | The outline has no hole. Ledger.tsx moved its level for the same reason (A24). |
| After an act (R-31) | Every result and refusal is a `role="status"` element with `tabindex="-1"`. The frame's `data-focus-after` names it, and arriving from a hold moves focus to it. A row that leaves leaves focus on the result, inside the card. | Focus is never dropped to the body (checked in the engine: focus lands on `p#result` or the `sending` line). |
| Session end (SE-1, R-20) | 401 mid-act: the server's sentence, the typed words kept in the locked fields, and the sign-in card offered. After the same operator signs in again, the act shows the record (not done) with the words kept. The frame says in words that a different operator would find them gone. | It is the decided acceptance. It needs a build (see below). |

## What I would not do

- I would not write any needs clause, kicker, consequence or answer label about an appeal, a harm or a person in danger. Every one is his placeholder or a seated sentence.
- I would not let the brief rank on a client clock or on taste. Amber appears only on `high_need`, `first_deadline_missed_at` and a live `overlay`. The appeal clock's amber (AP-6) appears only inside the R-6 mark.
- I would not hide a debt behind a door without its number, and I would not show a page of a list as its total (`OA-12/more` says the count is this page's).
- I would not use alarm red anywhere, or give a soft hold, a one-click commit, or an Enter commit.
- I would not show a seal chip on a `done` frame, or the word "sealed" in a result. Where the server's own flat-miss sentence contains it, it is quoted whole.
- I would not show who asked. No appeal row, result or refusal names the appellant. The only person-refs on screen are the last inch's built `member_ref` and the harmed refs a human types into OA-10.
- I would not let any field take a name. Every name on an act is the session's.
- I would not redraw the quarantine, the storm queue or the dispatcher lane. They are outside this round and stay as built; under this thesis they would become further doors (R-2).

## The keyboard path of each act, walked from the markup

The page order is the same on every page: the safety line's three links (911, 555-0199, "Is this an emergency?"), then `Sign out` (when signed in), then `← The brief` (on focus and lane pages), then the act's own controls in DOM order, then the doors, then the prototype strip. Tab and Shift+Tab move between controls. Space or pointer held for 900ms commits a hold. Enter on a hold does nothing. Releasing, Tab-ing away or leaving cancels it.

- **RM-1 / OA-12 claim** (the room's one act): Tab to the reason field (H-64) and type. The hold arms and its describing line changes to "Armed — …". Tab once more to the hold and Space-hold. Focus lands on the `sending` line. If the reply is lost, `result-not-confirmed` keeps the same `request_id`, and the same hold now replays that request (it cannot claim twice). `Read the handoff again` is a `.quiet` button beside it.
- **AP-3 answer, coverage**: from `AP-1/rows`, Tab to `Open the act` on a row (its description is the row's heading). The order is then the outcome select (arrow keys choose, and the "her page after this answer" preview changes) → the policy field (only for `record_expired`) → the reason field → the hold. On `ready` it continues → the R-29 latch button → (after 900ms) the confirm button, which takes focus. Done: focus goes to the result.
- **AP-4 answer, contested handling**: the same order and the same hold, with three placeholder answers inside R-4.
- **AP-5 take-over**: reason (H-26) → hold.
- **OA-1 ratify**: issue class → place → urgency select → safety-adjacent select (H-33, no default) → reason → hold.
- **OA-2 route**: duty seat → reason → hold.
- **OA-3 not-campus**: reason (H-37) → hold.
- **OA-4 instruction line**: the line field (H-38) → `Save the line` (`.quiet`, no hold: saving is not a send, R-19) → `Clear the line` (`.ghost`) → the built sign reason (S-43) → `Hold to sign`.
- **OA-5 withdraw, OA-9 reopen**: the fold's `summary` (Enter or Space opens it) → reason → hold.
- **OA-6 work order**: cause select → optional note → hold.
- **OA-7 attest**: lawful-reason select → evidence → (on `weakening`) override reason → hold.
- **OA-8 ride-back**: reason (H-45) → hold. The words she would be sent are quoted between the two, as text.
- **OA-10 correction**: fold `summary` → event select → notice select → reason (labelled S-08) → harmed refs textarea (one per line, shape checked before arming) → `Draft correction` (S-09). That reveals the hold and moves focus into it → hold.
- **OA-11 apology clock**: end time (`datetime-local`, campus time stated) → hold.
- **FU-1 / FU-2 take, FU-3 close**: on `FU-1/many` a list of the twelve people stands first (R-24), and each link jumps to that row's heading, so no one has to pass through every act above a row. In each row the order is the take hold (H-70, no reason) → the built close reason (S-13) → `Hold to close the last inch`.
- **SO-1 sign-out**: `Sign out` is the first control after the safety line. With typed words anywhere, it goes to the confirmation, where focus lands on the warning and the order is `Stay signed in` (`.ghost`) → `Sign out and drop the typed words` (`.quiet`). After signing out, focus goes to the sign-in heading.

## What cannot be built on the present product without new behaviour

| Frames | Missing on the wire |
|---|---|
| AP-4 (all) | A route admitting the three contested-handling answers. `POST /appeals/{id}/answer` takes only `covered`, `should_have_been`, `correctly_not_covered`, `record_expired`. The member-page sentences H-16 and H-17. |
| AP-5 (all), AP-2 held-by-other/nobody | A take-over route (`POST /appeals/{id}/take`, with a reason) and a refusal for the contested seat. Today any signed-in seat's answer is accepted. |
| AP-2/row-contested-seat-is-me, AP-5/refused-contested-seat | A field on the appeals read naming the seat whose act is contested (`contests_actor` or the like). |
| AP-6, AP-2/row-past-clock | A per-campus appeal clock, a served deadline or past-clock mark on each appeal, and an escalation closed by the answer. Today nothing ages an appeal (`appeal.py` 209–211). |
| AP-3 `policy` | A read of the campus's retention policies (it is typed today, R-16). |
| AP-3/done, AP-4/done | A read of her receipt to show what her page now says. This variant shows only what the route returned. |
| FU-1, FU-2, FU-3 | The take act: a route (`POST /escalations/{task_id}/take`), and `taken_by` and `taken_at` on the escalations read, with the taker's directory status. A campus setting for "untaken past its time" and its once-per-notice stale mark. |
| OA-12 (whole card) | A console reader for refusals that arrive as `{code, message}` (the reader rule today shows a fallback for anything that is not a string). |
| OA-1 presumed values (R-14) | A read that serves the machine's proposed class, place and urgency to this screen. |
| OA-2 | Why routing found no seat, and the duty seats that could take the card. |
| OA-7 | The six code names, and whether the card needs an override reason, before the act. |
| OA-8 | The ride-back words with the place filled, before approval. |
| OA-11 | The apology's words before the act. Which of S-60 to S-62 each `reason` calls for. |
| SE-1/signed-in-again, every `session-ended` | The shell re-reading `whoami` on a 401 without remounting the lanes, so typed words survive the same operator signing in again and are dropped for a different one. This is client behaviour only: no route is needed. |
| The brief itself | A seat-scoped composer that reads the four lanes and picks the first by the R-2 rule. It is client composition of reads that exist, except that it needs the handoffs, appeals and escalations reads together. A rail `Chain` row stays refused, as built. |
| R-29 latch | A second commit path in the act code. The 900ms clock is the same `HOLD_MS`, but `test_console_design.py`'s committing-clock check would need to accept the latch's confirm as a hold. |

**Pins this would move (R-34).** It would add a new console file for the appeals card, for the handoffs card, and for the brief and its doors. It would change `ConsoleShell.tsx` (masthead sign-out, the room's order, the focus target), `Escalations.tsx` (the take act and the row list), `CaseRoom.tsx` (the instruction field, the correction fold, withdraw), `Holds.tsx` (ride-back, apology), `LateDisposition.tsx` (close), and `Storm.tsx` (the triage acts' door). That moves `ACT_PANELS`, the unruled-surfaces docket, the pinned reader sites, the ruled-surface string count (110) and the journey test's no-screen list. Each is his to approve.

## The register, met in place

R-1 · R-2 · R-3 · R-4 · R-5 · R-6 · R-7 · R-8 · R-10 · R-11 · R-12 · R-13 · R-14 · R-15 · R-16 · R-17 · R-18 · R-19 · R-20 · R-23 (CSS, below) · R-24 · R-25 · R-26 · R-27 (CSS, below) · R-29 · R-30. R-9 is kept as ruled: the participle-by lines end `· sealed`, and no `done` frame shows a chip. R-28: D-15 appears once per new card or changed row, as text. R-31: the title is per frame in this prototype, and focus targets are named per `done` frame. R-32 is described above. R-33: this round *was* checked in a real engine (see below), unlike what the brief assumed. R-21: H-73 appears on `SO-1/rest`, `done` and `second`.

**New placeholders this thesis needs, beyond H-1 to H-73.** These are the brief's needs clauses, one per kind of thing in focus: the room's first thing; the room at rest; an appeal; an emergency handoff; an unreached person's follow-up; a report waiting for judgment; a notice; a work order; a fix waiting to be shown as held; the campus having to say it was wrong; this seat's session. They sit in `h1`, inside the R-2 mark, written as `[his sentence: …]` with no key, because the brief gives none.

## Classes styled beyond the two sealed sheets (F-8)

- **Drawn in the candidate**, transcribed with tokens and rungs: `.brief`, `.brief .needs`, `.rest`, `.briefattr` (L89–93), `.whisper`, `.doors` (L103–106), `.grave summary`, `.grave .inner` (L174–180).
- **Added by this variant**: `.regmark` (the face of a register caption, for his eye, never built), `.protonav` (prototype scaffolding, like `.screenhead`, never built). There are also selector-level additions: R-27 padding on `.doors a` and `.ghost` so each is at least 24px tall; R-23's 640px block (narrower surface padding, full-width hold); `.mast > div` (sign-out on the seat's line); the unarmed hold's `[aria-disabled]` opacity (R-30); and `overflow-wrap:anywhere` on mono ids. No colour literal, no size off the ladder, no third face, and no weight or letter-spacing outside the closed sets (`check-variant.mjs` F-7 passes).

## Its weaknesses, honestly

- **The most important sentence on every page is a placeholder.** The thesis puts the brief first, and the brief is his to write, so the `h1` of nearly every frame reads `[his sentence: …]`. To him it shows exactly where his voice is owed. To a judge it can read as thin. Until he writes eleven sentences, the thesis cannot be judged at its best.
- **Something chooses what is named first, and nothing has ruled it.** My order is a reading (R-2). A wrong order puts a person behind a door, even a door with a count on it.
- **One act at a time costs walking.** In a storm the operator goes brief → door → act → brief. Thesis 2 would keep them on one page. The doors carry counts, but a waiting person still depends on someone opening a door.
- **Placeholders make some controls awkward.** A hold labelled "[his sentence: the claim's reason question, hold label and accountability line]" is long, and the closed select clips the placeholder labels at 320px (the mono echo underneath carries the chosen raw word).
- **The appeal act is long at 320px** (about 3,300px tall). The ready frame stacks the well, the fields, her page's preview, the hold, R-30 and R-29.
- **The last inch at `many` stays long** (twelve rows, each with a take hold and the built close act). The row list helps keyboard users, but the page is long at every width, because the built surface keeps its act inline and I did not change a ruled surface.
- **The register captions are visible on every page.** They are honest, and they add noise a built screen would not have.
- **The brief composition is client-side** across four reads, three of them gated. A partial failure (one read down) needs its own wording in the brief, and this round draws only the per-lane admissions on the doors.
- **The reason fields are single-line inputs**, as built, so a long reason scrolls inside the field at 320px.
- **A frame-per-page prototype** means the `holding` frame shows a ring that fills once on load. The live ceremony can be tried on any `rest` or `ready` frame.

## What the checks show and do not show

See `check.log` (final run) for the numbers. In short: the shared check finds 197 of 197 frames, 0 axe violations and 0 failures. This variant's own check, in jsdom, finds 0 failures across 199 pages. In the engine (Chrome Headless Shell 159, single process), every page was run at 1280, 640 and 320 in dark and at 1280 in light, with axe-core (WCAG 2.0, 2.1 and 2.2 A and AA, contrast included). The run measured text contrast against both stops of every gradient ground, horizontal overflow, a Tab walk through every stop (focus ring present, in view, not covered), and target sizes, and took a full-page screenshot of each. The ceremony was driven by keyboard: Space-hold commits, early release and Enter commit nothing, an unarmed hold commits nothing, and the R-29 latch seals by two presses.

**Not shown.** One headless, single-process Chromium is not how a member's or an operator's browser runs. WebKit (Safari, every iPhone) was not checked. No screen reader was run: names, roles and reading order are checked by axe and by reading the markup. Pointer-hold was not driven, only Space-hold. Zoom to 400% was approximated by the 320px width, not performed.
