# Judgment · the console's missing screens · lens: the accessible route reaches the same outcome

*Independent judge; I built none of the three variants. 22 November 2026. Fictional data only (Meridian Ridge, appendix C). Nothing in the repository was changed; it was read only. Every file named below is under `SCRATCH/design/console/`, where `SCRATCH` is `[scratch]`.*

**What this does not show.** Every engine result below comes from one Chrome Headless Shell 159 process (`--single-process`). That is not how an operator's or a member's browser runs. WebKit (what an iPhone runs) and Firefox were not checked. No screen reader was run. "What a screen reader user hears" is read from names, roles, descriptions and live regions in the markup. In the engine it is approximated by recording focus moves and changes inside live regions. Forced colours (Windows high contrast) were not checked. Zoom to 400% was approximated by a 320 CSS px viewport. Pointer-hold was driven by a short mouse press only, not by touch or by an assistive technology's long-press.

---

## 1 · What I ran

| Run | Script | Output |
|---|---|---|
| jsdom 30.0.1 + axe-core 4.12.1 (from `web/node_modules`), **every frame isolated**: each other frame was removed and axe ran with `wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa`, then a second pass of named best-practice rules (heading-order, region, label-content-name-mismatch and others), then my own markup reads: hold names and descriptions, focus targets, live regions, heading skips, radio groups, labels, broken references | `judge-access/jsdom-frames.mjs` | `judge-access/logs/jsdom-v{1,2,3}.json`, `jsdom-analysis.txt` |
| The engine, **every frame of every variant at 1280, 640 and 320 CSS px (dark)**, then 1280 light, then 320 with WCAG 1.4.12 text spacing forced. In each run: axe in the engine (same tags, contrast included); my own contrast check of every text element against every stop of its ground, opacity included; field-boundary contrast (1.4.11); horizontal overflow and clipped text; target size with the spacing and inline exceptions; a Tab walk checking at each stop that the ink ring is present, at least 3:1, in view and not covered; a screenshot | `judge-access/engine-frames.mjs`, `cdp.mjs`, `measure.js` | `logs/engine-v{n}.jsonl` (985 runs each), `logs/engine-analysis.txt`, `shots/v{1,2,3}/` (591 JPEGs each) |
| The ceremony in the engine, on the four reference ceremonies of each variant. Enter; a default-action click with no key held (what a screen reader's browse mode, a switch or speech input sends); a quick pointer click; Space released at 400 ms; Space held 1050 ms. Then each R-29 route **by clicks only**. Then the walks' Tab counts, and in variant 2's live room: typing, lost reply and recovery, take then close | `judge-access/behaviour.mjs`, `walks.mjs` | `logs/behaviour.log`, `logs/walk2.log` |
| The round's shared check, run again by me | `check/check-variant.mjs` | `logs/shared-check-v{n}.txt` |
| Reading aids (tab order, virtual-cursor reading, outline, loud rows, what is owed) | `taborder.mjs`, `outline.mjs`, `loud.mjs`, `owed.mjs` | in this text |
| Close crops of the act at 320 px (light scheme, the engine's default) | `crops.mjs` | `shots/crops/*.png` |

Every engine was started by a script that kills it on exit, and every script exited normally. No HTTP server was started: pages were opened as `file://`. The sandbox would not let me list processes to confirm that none is left.

---

## 2 · The machine's results, per variant

| | Variant 1 · the room | Variant 2 · the owed lanes | Variant 3 · the brief and one act |
|---|---|---|---|
| Frames found (shared check) | 197/197, 0 failures | 197/197, 0 failures | 197/197, 0 failures |
| jsdom axe, frame by frame | 0 violations; color-contrast incomplete in 197 | 0 violations; color-contrast incomplete in 197 | 0 violations; color-contrast incomplete in 197 |
| Best-practice rules (not the floor) | heading-order in RM-1/calm-all and RM-1/storm-all (h2 → h4) | region in 197 (the safety line and the sandbox strip stand outside any landmark) | region in 197 (sandbox strip, wordmark, seat meta outside landmarks) |
| Engine axe, 788 runs | 0 violations; color-contrast incomplete in 728 runs (gradient grounds) | 0 violations; incomplete in 736 | 0 violations; incomplete in 760 |
| Own contrast (every text against every gradient stop) | 36,888 texts; 0 active below AA; lowest 5.44 (AP-3/noseat, light, `.sealchip`) | 30,744; 0 below; lowest 5.44 | 33,536; 0 below; lowest 5.12 (OA-1/ready, light, the word "presumed") |
| Unarmed hold text (`aria-disabled`, opacity .55) | 2.51:1, inactive, so exempt from 1.4.3 | same | same |
| Text-field boundary (1.4.11), the sealed `.reasonin` | 1.38:1 dark, 1.87:1 light | same | same |
| Page overflow at 1280 / 640 / 320 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Clipped content at 320 | reason textareas scroll inside themselves (27 runs; 42 with forced text spacing), e.g. AP-3/ready | none | a closed `<select>` clips its chosen option in 18 frames at 1280 and 640 and 19 at 320 (AP-3/ready: 256 px wide, 659 px of text) |
| 1.4.12 text spacing at 320 | no overflow | no overflow, nothing clipped | no overflow, nothing clipped |
| Target size (2.5.8) | 0 failures. The FU-1/many jump-list links are 15 px tall and pass only as inline links in a sentence | 0 failures, 0 undersized | 0 failures |
| Tab walk, each width | 1,187 stops: 0 without the ring, 0 ring under 3:1, 0 covered, 0 out of view | 544 stops (inside the frame): 0 / 0 / 0 / 0 | 2,714 stops (whole page): 0 / 0 / 0 / 0 |
| Fixed or sticky elements that could cover focus | none | none | none |

On the machine's terms the three variants are equal and clean. The differences in this judgment come from driving the variants and from reading the markup.

---

## 3 · The ceremony, driven in the engine (`logs/behaviour.log`)

On every reference ceremony in all three variants, the following held:

- Enter on the hold commits nothing.
- Space released at 400 ms commits nothing.
- Space held for 1050 ms commits.

All three are correct by keyboard. The rows below record what was **heard**: what the screen reader would be given.

| | Variant 1 | Variant 2 | Variant 3 |
|---|---|---|---|
| A default-action click on an armed hold: a screen reader in browse mode, a switch, or "click" by voice | Nothing happens and nothing is said (AP-3, OA-12, FU-2, OA-10) | Nothing happens and nothing is said (the claim in the live room) | Nothing happens and nothing is said (AP-3, OA-12, FU-2, OA-10) |
| Does the hold tell its user how to operate it? | No: 0 of 175 holds carry "Space" or "press and hold" in their name or description | No: 0 of 173 | Yes, once armed. The tied line reads «Armed — every required field holds words. Hold Space, or press and hold, until the ring closes. Enter does nothing.» (68 of 148 holds; the rest say what is still missing) |
| Pressing an unarmed hold | Silent | Silent | It re-announces «Not armed — still needed: …» |
| After the hold lands | On a same-page jump, focus goes to the next frame's named target. On `sending` that target is the prototype's frame heading; on done and refusal frames it is a `role=status` result. On the prototype's cross-page jumps focus is lost: storm room → `handoffs.html#OA-12--sending` lands on BODY | Focus goes to the act's `role=status` result | Focus goes to the `sending` line, then `#result` (`role=status`, `tabindex=-1`) on every done and refusal frame |
| R-29, by clicks only | **Reaches the outcome.** "Sign in two presses instead of holding" opens a second step and moves focus to «Second press — read before you sign». The commit button there sends on one press. Nothing waits 900 ms | **Reaches the outcome.** The toggle "Hold without keeping a key pressed", then a press on the hold, then 900 ms, then «The ring is full. Press the hold once more to commit…», then a second press | **Reaches the outcome.** "Start the hold without keeping a key down", then 900 ms, then a separate confirm button appears **and takes focus** («… Dean Rivera · second press»), then a press |

---

## 4 · The floor (part 3.A), pass or fail, with the frame

| Check | V1 | V2 | V3 |
|---|---|---|---|
| A-1 keyboard alone, native controls, no positive tabindex, no trap | pass | pass | pass |
| A-2 the hold by keyboard | pass (engine) | pass (engine) | pass (engine) |
| A-3 an operator who cannot sustain a press | pass by the brief's letter: one act (AP-3/ready), marked R-29 | pass, same | pass, same |
| A-4 axe | pass (0 in jsdom and engine) | pass | pass |
| A-5 labels | pass | pass | pass |
| A-6 the unarmed hold says why | pass | pass | pass |
| A-7 results announced, focus placed | pass | pass. In FU-2/done the focus target is the close reason, not the result | pass |
| A-8 focus visible, not hidden | pass (engine) | pass | pass |
| A-9 target size | pass (inline-link exception on the jump list) | pass | pass |
| A-10 reflow at 320 | pass | pass | pass (the closed selects clip, see 5.3) |
| A-11 contrast | pass on active text, both themes | pass | pass |
| A-12 no meaning by colour alone | pass. The loud appeal rows in AP-1/rows and RM-1/storm-all carry only the raw `overlay: engaged` as their reason, not H-30 | pass | pass |
| A-13 errors tied, `aria-invalid`, words kept | pass | pass | pass |
| A-14 no time limit | pass | pass | pass |
| A-15 nothing asked twice | pass (drawn) | pass (driven in the live room) | pass (drawn) |
| A-16 help stays where it is | pass | pass | pass |
| **A-17 headings do not skip inside a frame** | **FAIL: RM-1/calm-all and RM-1/storm-all (`index.html`)** go from the frame's h2 to the rail's built h4 «This seat», with no lane heading between. A one-line cure (V3 made that heading h2 for the same reason) | pass | pass |
| A-18 motion | pass | pass | pass |
| A-19 pointer | pass | pass | pass |
| A-20, A-21 | pass | pass | pass |

By the brief's rule, variant 1 is not marked on criterion 5 until A-17 is cured. The cure is trivial, and I mark the lens below as if it were made, saying so.

---

## 5 · Beyond the tool: where a switch, magnifier or screen-reader user would not reach the same outcome

### 5.0 · Shared by all three (pre-existing or the round's frame)

1. **The hold is a timed keystroke on every act except the appeal answer** (WCAG 2.1.1, "without requiring specific timings for individual keystrokes"). In all three variants, R-29 is offered on `AP-3/ready` only. A screen reader in browse mode, a switch or speech input cannot complete any of these: OA-12 claim, FU-2 take, FU-3 close, OA-10 correction, OA-11 apology clock, OA-1/2/3, OA-5 to OA-9. The engine shows that a default-action click on each of them does nothing and says nothing. **The emergency-handoff claim, the act nearest the person in harm's way, has no route for these operators in any variant.** Each variant says its route is offered "on this one act, for his word", so the brief's A-3 passes. The gap is still the gravest accessibility fact of the round, and it is for his register (R-29).
2. **The alternative stands after the hold in DOM order in all three, and the hold's own description does not mention it.** An operator who cannot hold meets the hold first, presses it, hears nothing, and only then may find the route.
3. **The sealed text field's boundary is 1.38:1 (dark) and 1.87:1 (light).** It is a `--hair-strong` line on a `--sunk` fill (`web/src/console/console-shell.css` 420–427). A magnifier user can lose where to type. The label above each field is the mitigation. This is the built atom, not any variant's doing, and it belongs in the register beside DESIGN.md's own law «A control whose only affordance is a hairline is a violation».
4. **After a lost reply on the claim (`OA-12/result-not-confirmed`), variants 1 and 3 place focus on a message that stands after the replay hold.** Tab moves away from the recovery, and the operator must press Shift+Tab to reach the hold the message tells them to use. Variant 2 puts its recovery after the message.

### 5.1 · Variant 1 · the room

- **The storm room is the longest keyboard path of the three** (`index.html`, RM-1/storm-all). Reaching the first appeal's door from the top of the page takes 62 Tab presses, against 23 in V2 and 9 in V3 (engine). The lanes are named regions, but none has a heading, and no row has one. A keyboard user without a screen reader has no way to skip to a lane. A screen reader user has landmarks, but heading navigation finds nothing.
- **The claim fields and holds on the three handoff rows have identical names and say nothing about which row they belong to** (RM-1/storm-all, OA-12/rows). The hold's description is the weight-note alone. A screen reader user tabbing through hears the same placeholder three times and cannot tell which emergency they are claiming without going back to read. V2 puts the row's identity at the head of each hold's description.
- **No hold tells its user how to operate it** (0 of 175). A screen reader user who presses Enter on «Hold to close the last inch» hears nothing, on every hold of the variant.
- **R-29 (AP-3/ready, `appeal-room.html`).** It works by clicks alone, moves focus well, and repeats what is sealed before the commit. Three faults:
  - The label «Sign in two presses instead of holding» begins with the words of the console's own sign-in act. Heard aloud, it reads as "Sign in".
  - The second press commits at once, with no 900 ms.
  - The commit button wears the hold's label, which will begin "Hold to" once he seats it, on a button that is pressed, not held.
- **What she will read is not announced when the outcome changes.** The her-page well is a static `role=group` (AP-3/outcome-chosen). Tab goes from the radios to the reason field and skips it.
- **The prototype loses focus on every cross-page jump.** The storm room's claim goes to `handoffs.html#OA-12--sending` and lands on BODY (`logs/walk2.log`). Every frame opened directly by its address also lands on BODY. I observed this; my likely explanation, not verified, is that the browser's own scroll-to-fragment step runs after `place()` and resets focus. Same-page acts keep focus correctly. This is a prototype artifact, but the founder's check in a browser will meet it.
- **Strong points.**
  - The design names a focus target and a `role=status` result on its done and refusal frames.
  - After AP-4/done-wrong, the next Tab stop is «▸ Reopen for correction», so the owed act is one step away.
  - Choices are radios in a fieldset with a legend, all visible, each 24 px.
  - FU-1/many opens with a jump list to each person.

### 5.2 · Variant 2 · the owed lanes

- **The live room replaces the focused field on every keystroke and every choice** (`src/app.js` 129–137, `rerenderAct`). The engine confirms it: after one typed character the focused node is a new node, and focus fires again. A screen reader re-speaks the field's label after every character, and typing a reason this way is close to unusable. Choosing an outcome re-focuses the new radio, and the change in what she will read is never announced. A React build would not do this, but the live room is the variant's flagship and the surface the founder would test.
- **The signer is missing from the hold's accessible name on the answer, the claim and the correction.** 80 of 173 holds name no seat: H-25, H-64 and H-52 are shown without the session's name (AP-3/ready, OA-12/ready, OA-10/ready). The name is in the masthead only, and «staged under the session's seat» names no one. V1 and V3 append «Dean Rivera».
- **The R-29 latch** (`src/hold.js`) has three faults:
  - Its «ring is full» line is a `role=status` created on demand and filled at once (`hold.js` 13–16). Some screen reader and browser pairs miss the first announcement of a region they did not already know.
  - Any focus loss cancels it silently (`hold.js` 62). A VoiceOver user whose keyboard focus follows the VO cursor, moving to re-read that line, loses the ring without being told.
  - The toggle stands after the hold, so the user must go back with Shift+Tab.
- **The take's result is not where focus goes** (FU-2/done; `app.js` 192). Focus moves to the close reason field, and «You have … follow-up. Nobody has been reached by this.» sits in a status inserted by a full re-render, which is likely unheard.
- **There is no jump list.** Reaching the twelfth unreached person takes 21 Tab presses. That is the designer's own count; I measured 11 to the first take hold.
- **The claim's recovery is a plain button.** «Send the same request again» is not a hold (`ui.js` 331), so it is reachable by everyone, switch users included, but one press re-claims with no ceremony. That is for the truth judge.
- **Strong points.**
  - Every lane has a visible h3 name (`frames-shell.html` RM-1/storm-all), so heading navigation works.
  - Every hold's description opens with its row: `he-0201 · c-loop-0201`, `loop-wren`.
  - The recovery stands directly after the message, so Tab moves forward to it.
  - It is the only variant whose walks were driven end to end by keyboard in one live page. In my run walk 2 and walk 3 complete, and so does the latch.
  - 0 undersized targets, and nothing clipped at 320.

### 5.3 · Variant 3 · the brief and one act

- **The hold says how to operate it** (R-30 line tied by `aria-describedby`), and an unarmed hold that is pressed re-announces what is missing. This is the only variant in which a screen reader user is told "Hold Space … Enter does nothing" at the hold itself.
- **What she will read is a polite live region** (AP-3/ready: the R-8 well has `aria-live="polite"`). Changing the outcome speaks her new page sentences with their `DRAFT — not seated` marks. Only here does a screen reader user hear the consequence for her at the moment of choosing.
- **The R-29 latch is the most robust of the three.** A press starts the same 900 ms ring. A separate confirm button then appears **and takes focus**, so any assistive technology announces it. Only Escape or a second press cancels it, and it does not time out.
- **The keyboard paths are the shortest.** From the top of the room: 5 Tab presses to the claim reason, 8 to the follow-ups door, 9 to the appeals door. Every page has one h1, and rows are h2.
- **Focus after every act lands on the same element**, `#result` (`role=status`). After AP-4/done-wrong the next stop is «Open the reopen act for C-2207».
- **Faults.**
  - **Closed `<select>`s clip the chosen option.** This affects the outcome, urgency, cause, attestation code and safety-adjacent fields, in AP-3/ready, AP-3/outcome-chosen, OA-1/ready and others: 19 frames at 320 and 18 even at 1280 with today's placeholders. A magnifier or reflow user sees «[his sentence: the answer "should ▾». Only the mono echo «chosen · should_have_been» names the choice, and only as the raw word. A select also hides the other three outcomes until opened (`shots/crops/v3-AP-3-ready-act-320.png`).
  - **The arm line is a polite live region rewritten on every input event** (`tools/lib.mjs` 147–165), even when its words do not change. That risks re-speaking «Not armed — …» per keystroke on some screen reader and browser pairs. Not verified with a screen reader; the build should write it only when it changes.
  - **On FU-1/many the twelve take holds have identical names** with no row identity in their descriptions. The jump list and the row h2s mitigate this.
  - **The OA-12/done row is self-contradictory to a listener.** Its kicker says owned, `owner_status: active`, while its meta still reads «owner null · owner_status unassigned».

---

## 6 · The three walks through this lens

1. **She contested** (reach the Aspen Hall appeal, read her words, answer that the first decision was wrong, find what is owed).
   - **V1:** 62 Tab presses from the room's top to the first appeals door. The room's well is read in browse order. The answer radios sit in a legend group. Done → the reopen fold is the next stop. Reachable; the length is the cost.
   - **V2:** 23 presses to the first answer control. In the live room, typing re-announces the field on every character. Done → the next stop is another row's door; the owed reopen is in the case-room by `?card=`.
   - **V3:** 9 presses to the appeals door, then «Open the act», then a select, a reason and the hold. Her page is spoken on choosing. Done → «Open the reopen act». Shortest and clearest.
2. **Someone may be in danger** (claim, lose the reply, recover).
   - **All three:** 5 Tab presses to the claim reason. **No route for an operator who cannot hold (5.0.1).**
   - **V1:** no row identity at the hold. In the prototype, focus is lost after the cross-page jump. On result-not-confirmed the replay hold is behind focus.
   - **V2:** row identity at the hold, but no signer. The recovery button is next in Tab order. The replay is one press.
   - **V3:** the hold says how to hold it. Focus moves to the sending line, then to `#result`. The replay hold is behind focus (Shift+Tab).
3. **Twelve people were not reached** (find who has which, take one, close it).
   - **V1:** a jump list. Take holds have identical names, but the rows are reachable by link.
   - **V2:** each hold opens with its person's ref. There is no jump list. After the take, focus goes to the close reason and the take's result is likely unheard.
   - **V3:** a jump list to the row h2s. The take holds have identical names. The result is focused.

At 320 CSS px no variant loses the count, the signer's name or the DRAFT mark. V2 loses the signer's name everywhere, not only at 320, on the three acts named in 5.2.

---

## 7 · Scores on this lens

| Variant | Score | What it rests on |
|---|---|---|
| **3 · the brief and one act** | **8** | The only variant that tells a screen reader user how to operate the hold, speaks what she will read as the outcome changes, and moves focus to a separate confirm in its R-29 route. It also has the shortest keyboard paths and one focus target (`#result`) for every outcome. It loses points for the closed selects that clip the chosen outcome, the arm line rewritten on every keystroke, the replay hold behind focus, and R-29 on one act only (shared). |
| **2 · the owed lanes** | **6** | Good structure for a screen reader: lane headings, each hold's row identity in its description, and recovery after the message. Its live room was the only one I could drive end to end. Against that: the live room re-renders the focused field on every keystroke and choice, the signer is missing from the answer, claim and correction holds, the take's result is not where focus goes, and the latch announces through a region it creates on demand and cancels on any blur. |
| **1 · the room** | **6** (after the A-17 cure; it fails A-17 as delivered) | Clean machine results, focus targets named in the design, a click-only R-29 route that repeats the consequence before the commit, radios with every choice visible, a jump list, and the owed act next after the answer. Against that: 62 Tab presses through a storm room with no lane or row headings, identical claim controls with no row identity, silent holds that never say how they are held, an R-29 label that sounds like "Sign in", a second press with no 900 ms, and focus lost on the prototype's cross-page jumps. |

**Strongest on this lens: variant 3.**

**The one idea to graft into it.** Take variant 1's radio fieldsets for closed choices (`fieldset` + `legend`, `.choice` with 24 px radios, `accent-color: var(--ink)`; variant 2 builds the same) in place of variant 3's closed `<select>`s. Keep variant 3's live her-page preview. Every choice is then visible at once, the chosen one is shown by the native control's own state rather than a clipped label and a raw-word echo, and nothing clips at 320.

The runner-up graft is variant 2's practice of opening every hold's `aria-describedby` with its row's identity. Variant 3 needs it on FU-1/many.

**For his register, whichever variant he chooses.**
1. Extend one R-29 route to every hold, first of all the emergency-handoff claim.
2. Tie the route's existence into the hold's own description.
3. Settle the 1.38:1 boundary of the sealed reason field.

NOT CHECKED with a screen reader, in WebKit, in Firefox or under forced colours. The engine evidence is from one single-process Chromium.
