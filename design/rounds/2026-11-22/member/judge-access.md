# Judge: the accessible route reaches the same outcome

Member-page round (#507), 22 November 2026. I am an independent judge and built none of the variants. My lens is part 3.1 of `BRIEF.md` (A-01 to A-17) and rubric question 5. In short: can a person using a keyboard, a switch, a magnifier, a screen reader, 320 CSS pixels, large text spacing or no script reach the same sealed outcome as anyone else, with the same facts?

All paths below are relative to `scratchpad/design/member/`. My tools, results and screenshots are in `judge-access/`. I changed nothing in the repository and ran no git command. All data is the brief's fictional cast.

## The verdict in five lines

| variant | score | what the score rests on |
|---|---|---|
| **1 · "The page is a letter"** | **7 / 10** | Measured clean, and one route for everyone. With scripts off its words differ on 0 of 162 pages. On every page the API writes, a screen reader starts at the safety line. The code door asks for a new code and keeps her words. Two refusals on the report page are silent to a screen reader (M-03.j, M-07.f). |
| **2 · "One thing, then the rest"** | **6 / 10** | Measured clean, with the best focus discipline of the three: every refusal and every send keeps focus on words. It loses points for three reasons: folds hide the only statement of some states (M-19 "What opening this page recorded", M-25 entries); what she typed is lost when her sign-in ends (M-24.i); and there is no new code on M-24.b. |
| **3 · "Her copy of the record"** | **5.5 / 10** | Measured clean, with the richest structure. The same two report-page refusals are silent, and so is the 20,000-character limit. After a report the focus lands on a section named "Your report", and the live status node is gone. The notes claim the heading list carries each entry's state; it does not. There is no new code on M-24.b. The brief's own tool reports one FAIL (A-13, M-27.a). |

**Strongest on this lens: variant 1.** **The one graft:** variant 2's focus rule for results that arrive without a new page. A refused send puts focus in the field, and the field's `aria-describedby` carries the error (variant 2 `pages/M-03.j.html`, `pages/M-07.f.html`). A control she pressed stays focusable as `aria-disabled` while it works (variant 2 `pages/M-03.f.html`, `pages/M-06.d.html`, `pages/M-07.b.html`). Today variant 1 leaves the refusals unannounced and uses `disabled` on M-06.d.

The machine layer is clean in all three variants, so it does not separate them. In the engine, at five configurations each, every variant has 0 axe violations, 0 overflow at 320, 0 controls under 24 px outside a sentence, 0 focus stops without the ring, 0 covered stops, 0 traps and 0 out-of-order stops. What separates them is what the tools cannot see: where focus goes after an act, what a screen reader is told, what a fold hides, and what a timer takes.

---

## 1. What I ran

| instrument | what it does | output |
|---|---|---|
| `judge-access/tools/jsdom-axe.cjs` | jsdom 30.0.1 and axe-core 4.12.1 from `web/node_modules`. Runs every page of each variant with scripts not run and the variant's stylesheet loaded. Tags: wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa. | `judge-access/out/jsdom-v{1,2,3}.json` |
| `judge-access/tools/engine.mjs` | Extended from `scratchpad/tools/browser-drive-proof.mjs`: one Chrome Headless Shell 159.0.8154.6 process, single-process mode, `MAC_CHROMIUM_TMPDIR=$TMPDIR`, pages opened as `file://`. For every page, at dark 1280, 640 and 320 and light 1280 and 320: axe inside the engine (same tags, contrast included), horizontal overflow, the rendered size of every control and every `tel:` link, and a viewport screenshot. At dark 320 it also does five things. (a) The keyboard walk from the top: a click at the page's corner, then Tab until focus wraps, recording at each stop the ring (computed outline), on screen or not, and covered or not (`elementFromPoint`). Then Shift+Tab back the whole way. (b) Where focus rests on load. (c) The accessibility tree read in order, which approximates what a screen reader meets. (d) The page's words with scripts off compared with scripts on. (e) The WCAG 1.4.12 text-spacing override, checking for overflow and clipping. | `judge-access/out/v{1,2,3}/engine.json`, `out/v{n}/ax/<state>.txt`, `out/summary-v{n}.txt` |
| `judge-access/tools/lengths.mjs`, `arrival.mjs` | The same engine. Measures page length at 320 with the register notes and prototype strips hidden, and where the act sits. Checks whether the standing line's 911 is still in view after focus moves on arrival. | `out/lengths-320.txt`, `out/arrival-320.txt` |
| `judge-access/tools/tokens.mjs` | Contrast computed from the sealed token values, both themes, with alpha composited. | `out/tokens.txt` |
| the brief's `check/floor-check.cjs` | Re-run by me, from `web/`, on each variant folder. | `out/floor-v{1,2,3}.txt` |
| reading | The markup of every state my lens touches, in all three variants, against part 2's inventory and part 3.1. | below |

Screenshots: `judge-access/shots/v{1,2,3}/<state>@{d1280,d640,d320,l1280,l320}.png`, plus `<state>@d320-full.png`, the whole page at 320. That is 984, 960 and 960 files.

Every browser process and script I started has ended. No server was started; pages were opened as `file://`.

## 2. Measured, per variant

| measure | V1 | V2 | V3 |
|---|---|---|---|
| pages run in the engine | 164 (158 states + 4 alternates + board + list) | 160 | 160 |
| jsdom + axe, scripts off: violations | 0 | 0 | 0 |
| jsdom + axe: incomplete | color-contrast on every page (jsdom has no layout) | same | same |
| engine + axe, 5 configurations: violations | 0 | 0 | 0 |
| engine + axe: incomplete (nodes per run) | 67, on 64 pages | 572, on 158 pages | 81, on 69 pages |
| sideways overflow at 1280 / 640 / 320, both themes | none | none | none |
| WCAG 1.4.12 text spacing at 320: overflow or clipping | none | none | none (only the visually hidden name span, which is clipped by design) |
| controls under 24 × 24 outside a sentence (member pages) | none | none | none |
| links inside a sentence under 24 px tall | 15: `911` inside quoted texts and the notice's signed words, 18 px tall (M-17.a/c/d/e, M-19.b, M-19.j, M-22.b, M-25.a/b/c/e) | none | 1: `make a new report`, 134 × 18 (M-15.a) |
| standing-line numbers at 320 | 911 and 555-0199 or "campus safety": all 44 px tall | all 44 px | all 44 px |
| numbers in the page body at 320 | 44 px, except the 18 px ones above | 44–48 px; the emergency answer's numbers are 48 px ink slabs | 44 px, except 911 on M-08.a (28 × 34) and in the notice's words (31 × 42) |
| keyboard walk: stops (all pages) | 1,351 | 1,510 | 1,895 |
| first Tab stop on every state page | `911` (162 of 162) | `911` (158 of 158) | `911` (158 of 158) |
| stops without a 2 px ring / off screen / covered | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| stops out of document order; Shift+Tab not the exact reverse | 0; 0 | 0; 0 | 0; 0 |
| skips or traps (stops walked compared with tabbable count) | 0 on member pages | 0 | 0 |
| one h1, one main, no heading skip | every page | every page | every page |
| fields without a label; `aria-describedby` to nothing | 0; 0 | 0; 0 | 0; 0 |
| pages whose words differ with scripts off | **0** | 15 (the copy control only) | 13 (the copy control only) |
| pages where focus moves on load | 22 (the report page's in-place states, M-26.c, M-27.c) | 45 (by `autofocus`, so it also happens without script) | 44 (by `member.js`, so it does not happen without script) |
| standing-line 911 out of view at 320 × 720 after focus moves | 6 states | 8 | 16 |
| folds (`details`) | 0 | 69 pages | 0 |
| contest act's position at 320, notes hidden (M-11.h; M-12.i) | field 531 px, button 782 px; 835, 1086 | fold's summary 473 px; 790 | field 769 px, button 1009 px; 1298, 1538 |
| the brief's floor tool (my re-run) | FAIL 0 | FAIL 0 | **FAIL 1**: M-27.a, A-13 |

**Contrast.** axe in the engine judged every text node on a solid ground in both themes and found no violation. What it left incomplete is text on a gradient: the `.fill` act in all three, and variant 2's cards. I computed both ends of each gradient from the sealed tokens. The act's words are at least 15.58:1 dark and 14.76:1 light. Ink, ink-soft, ink-muted and struct-text on `--raised-hi` and `--raised` are at least 5.46:1 dark and 7.35:1 light. I accept the three variants' arguments for the incompletes.

The lowest text pair any variant uses is 5.11:1, alarm-text on alarm-wash in light, in variant 3 only. Field and control edges in `--ink-muted` are 5.46 to 7.71:1. The focus ring in `--ink` is at least 14.12:1 on every ground. The band's hairline (`--warn-line`, 1.57 to 1.83:1) carries no meaning by itself: the wash and the words do.

Each ledger misses a pair or two that it uses, and every one of them passes:

- variant 3 lacks warn-text on struct-wash (5.36:1 light);
- variant 2 lacks struct-text on raised-hi (6.11:1);
- variant 1 lacks struct-text on field (6.93:1) and ink on raised (14.73:1).

## 3. Beyond the tool, by reading

Each finding gives its file and state. "Confirmed" means seen in the markup, and where marked, in the engine. "Plausible" means it depends on screen-reader behaviour I could not run.

### Variant 1 · "The page is a letter"

**V1-1 · important · confirmed. A refusal on the report page is silent to a screen reader.** Files: `variant-1/pages/M-03.j.html` and `variant-1/pages/M-07.f.html`. In both, the error (`div.err#content-err`, `#why-err`) is tied to the field by `aria-describedby` and the field has `aria-invalid`. But the error is not inside the live `#report-status` region, which stays empty, and no `data-focus` names where focus goes. These are states of the single-page report form. After she presses "Send report" or "Say this is wrong", focus stays on the button and nothing is announced: the refusal exists only for someone who looks. That fails A-09.

By contrast, M-03.h and M-07.e in the same variant do move focus to their sentence. The pages the API writes (M-13.c, M-24.d) are new pages: their titles name the error and the field carries it, which A-09 accepts.

**V1-2 · moderate · confirmed. M-06.d disables the retry button.** File: `pages/M-06.d.html`, "Try recording this guidance again" `disabled`. A disabled button leaves the Tab order. `focus.js` returns focus to the emergency heading, which is not lost and does reorient her to the numbers. But nothing tells her a retry is running: the live region's sentence `S-325-24` is unchanged, so nothing new is announced. The product today also disables this button.

**V1-3 · moderate · confirmed. While her contest sends, it can be sent again.** File: `pages/M-07.b.html`. Focus correctly rests on "Sending…", which cures #604. But the field stays editable and "Say this is wrong" stays enabled, so a keyboard user who Tabs on can press it a second time.

**V1-4 · minor · confirmed. Entry headings carry no state.** Files: `pages/M-12.i.html` and `out/v1/ax/M-12.i.txt`. Her contests are an ordered list with headings "First contest" and "Second contest". Each entry's state is in its own text, as A-08 asks. But the screen reader's list of headings, alone, reads "First contest, Second contest", with no answered or held.

**V1-5 · minor · confirmed. English marks are not marked as English on the Spanish page.** File: `pages/M-27.a.html`. The page sets `lang="es"`. The page mark and the "DRAFT — not seated" marks are English, with no `lang="en"`, so a screen reader voices them by Spanish rules (WCAG 3.1.2). Elsewhere on that page the English standing line is correctly `lang="en"`.

**V1-6 · minor · confirmed. The one act sits low on a phone.** At 320 × 720 with the register notes hidden, the contest button on M-11.h is at 782 px and on M-12.i at 1086 px. A magnifier user scrolls past every fact to reach it. That is the thesis's own risk, and the variant names it.

**V1-7 · minor · confirmed. Some numbers are text height.** `911` inside quoted messages and a notice's signed words is 25 × 18 px (M-17.a, M-19.b, M-19.j, M-25.a). A link inside a sentence is exempt from the target rule, and the 44 px standing line is above it on every page.

**What it does well on this lens:**

- New pages start at the top: on every page the API writes, a screen reader hears the safety sentence first.
- Its words are identical with and without script, so the route by no-script is the same page.
- M-24.b offers "Send a code" without losing her place, and keeps her contact.
- M-24.i keeps and shows what she was writing.
- M-03.e says the box is full in a `role="status"` hint.
- The help never folds.

### Variant 2 · "One thing, then the rest"

**V2-1 · important · confirmed. Folds hide the only statement of a state.** This is the rubric's own failing mark for question 5: "a fold … that hides the only statement of a state". The summaries say what a fold holds, not its state.

- On M-19.a to M-19.j, the fold "What opening this page recorded" (`pages/M-19.a.html`) holds the only sentence that says whether this opening was counted on her delivery record (`P-NP-COUNTED` or `P-NP-NOTCOUNTED`).
- On M-25.a and M-25.e–h, each record entry is a fold. Its summary is the kind and the place ("A notice sent to you Aspen Hall, level 2"). The entry's delivery state (H-20) and the need itself are only inside.

In the engine the accessibility tree reads `[DisclosureTriangle collapsed] What opening this page recorded`, and nothing of the state (`out/v2/ax/M-19.a.txt`). Keyboard, switch and screen-reader users can open each fold with one press, so this is reachable. But a screen reader's "read all" and a skim by headings or lists skip closed content, and nothing in the summary tells her a state is waiting inside. The variant marks these folds V-10, V-11 and V-16, but the summaries do not carry the state that its thesis promises ("each under a summary that says what is inside it and its state").

**V2-2 · important · confirmed. A sign-in that ends loses what she typed.** File: `pages/M-24.i.html`. It shows the placeholder H-16, "Get a sign-in code →" and "Go to the report form →". Nothing she was writing is kept or shown. That fails A-10: "Nothing she has typed is lost to a timer". The brief's line for M-24.i: "Nothing she typed is thrown away without her being told". Variants 1 and 3 keep her words and offer "Sign in again".

**V2-3 · moderate · confirmed. M-24.b has no way to ask for another code.** File: `pages/M-24.b.html`; the engine walk reads `911 › campus safety › [code] › [contact] › Sign in`. "Send a code" appears only after a wrong code (M-24.d). If no code arrives, she cannot submit, because the field is required. Her only way on is Back to M-24.a, where she types her contact again. That falls short of A-10's "she can ask for another without losing her place". Variant 3 has the same gap.

**V2-4 · moderate · confirmed in the engine. On pages the API writes, a screen reader starts below the safety line.** `autofocus` moves focus past the standing line on 18 pages that the API or her door would write: M-13.c, M-13.e, M-14.a/b, M-20.b–e, M-21.c, M-23.b, M-24.b/d/f/h and M-26.c–f. It does the same on the emergency page, M-08.a/b. A screen reader begins at the result or the field and does not hear `S-SAFE` first. This is a real trade: on the report page's in-place states, moving focus to the result is the product's own behaviour. On a page that is a new page, A-09 asks only for the h1 and the title, and M-01 asks for the line "first, on every page". `autofocus` does this with scripts off too, so the route without script agrees with the route with it.

**V2-5 · moderate · confirmed. Her right to contest sits behind a fold.** On 41 pages the contest is behind "What is wrong with how this was handled? DRAFT — not seated". It is closed on 30 or more receipt and report states and open only where she is acting. It costs one more press for every keyboard and switch user. In its favour, the summary's accessible name carries the draft mark, and the field is labelled by the same span. The variant marks it V-01. Not checked: whether VoiceOver on iOS announces the summary's expanded state, and whether WebKit honours `display:flex` on `summary`.

**V2-6 · minor · confirmed. A full box is announced as invalid.** File: `pages/M-03.e.html`. Reaching 20,000 characters sets `aria-invalid="true"` and draws the error style. Her words are valid and can be sent, but a screen reader announces "invalid entry".

**V2-7 · minor · confirmed. The receipt page's heading outline is "Report status" alone.** Her contests are list items whose labels ("First contest") are paragraphs (`out/v2/ax/M-12.i.txt`). A-08 allows a list, but heading navigation finds no entry.

**What it does well on this lens:**

- Every refusal and lost reply puts focus in the field, and the field's description carries the error: M-03.j, M-07.e, M-07.f, M-13.c, M-24.d.
- Nothing she pressed is disabled out from under her focus: "Sending…" and the retry are `aria-disabled` (M-03.f, M-03.g, M-06.d, M-07.b).
- While a contest sends, a status line says so and focus rests on it.
- The numbers are 44–48 px everywhere, including the emergency slabs.
- The pages are the shortest of the three.
- The help is never folded.

### Variant 3 · "Her copy of the record"

**V3-1 · important · confirmed. A refusal on the report page is silent to a screen reader.** This is the same defect as V1-1. Files: `variant-3/pages/M-03.j.html` and `variant-3/pages/M-07.f.html`. The error `p.fielderr` is tied by `aria-describedby`, but it is outside the live `#report-status` region and has no `data-focus-on-load`. Focus stays on the button and nothing is announced. That fails A-09.

**V3-2 · moderate · confirmed. The 20,000-character limit is silent.** File: `pages/M-03.e.html`. "You have reached the limit of 20,000 characters." is a `fieldnote` tied by `aria-describedby`, but it is not live. A screen-reader user who is typing is told nothing when the box stops taking letters. She would hear it only if she left the field and came back.

**V3-3 · moderate · plausible. After a report, focus lands on a section and the live status node is replaced.** Files: `pages/M-04.a.html`, M-04.b, M-04.c, M-05.a, M-07.a/c/d/h and M-18.a. Focus moves to `<section aria-labelledby="acct-h">`, which the engine names `[region FOCUSED] Your report` (`out/v3/ax/M-04.a.txt`). The product's own live node `#report-status` is gone in these states. Many screen readers announce a focused named region by its name, "Your report, region". "Received. Your report is on the record." would then be heard only when she reads on. The product today focuses the live status node itself (`web/src/ReportPage.tsx:175-179`). Variants 1 and 2 focus a status node, which has no name, so its text is what is spoken.

**V3-4 · moderate · confirmed. The notes overstate the heading route.** `NOTES.md` line 15 says the heading list reads "Your report, Your first contest (answered), Your second contest (not answered) …". In the markup the state is a sibling `p.prov`, not part of the heading. The engine's tree reads `Your first contest`, `Your second contest`, `Your third contest` (`out/v3/ax/M-12.i.txt`). Each entry's text does hold its state, so A-08 is met. But the claim is untrue, and the route of headings alone does not carry the states.

**V3-5 · moderate · confirmed. The code door has two paste and new-code gaps.**

- M-24.b has no "Send a code" (engine walk: `… › Sign in › [route]`). As in V2-3, a code that never arrives leaves her with only Back.
- The code field has `maxlength="6"` (`pages/M-24.b.html`, `M-24.d.html`). A code pasted with a space, a hyphen or a trailing newline is cut to six characters before she sees it. That sits close to A-12: "nothing interferes with paste".

**V3-6 · minor-moderate · confirmed. The brief's tool fails M-27.a on A-13.** File: `pages/M-27.a.html`. The page's first words are a pseudo-localised standing line, with no English line before it. The designer marks it V-12. On my lens: someone holding the link who reads English, which is not the language on the record, meets help only in a language she may not read. Variant 1 keeps the English line first and hers beside it (its V-04).

**V3-7 · minor · confirmed. The page lengths are the longest of the three.** At 320 with the register notes hidden, M-12.i's contest field is at 1298 px and its button at 1538 px; M-04.a is 1455 px tall. After focus moves on arrival, the standing line's 911 is out of view at 320 × 720 on 16 states (V1: 6, V2: 8). That count is measured with the notes in place, so all three are inflated. For a magnifier user this is the longest walk to the act.

**V3-8 · minor · confirmed. Two of the help's targets are small.**

- On M-15.a the only way to report is the link "make a new report" inside the refusal's sentence: 134 × 18 px. It is exempt as a link inside a sentence, but it is the page's one act. Variants 1 and 2 give a 44 px standalone link.
- On M-08.a, the emergency page, 911 in the body is 28 × 34 px. Variant 1 makes it 44 px and variant 2 a 48 px slab.

**V3-9 · minor · confirmed. The focus moves on API pages need a script those pages do not carry.** They are made by `member.js` on pages the API writes (M-13.b, M-20.b–e, M-23.b, M-24.*), and M16 says those pages are server-rendered without script. In the built product, as with scripts off here, these pages would start at the top, as variant 1's do. That is not harmful, but the board does not say it.

**V3-10 · prototype note.** `pages/M-03.j.html`, `M-07.f.html` and `M-13.c.html` each hold a literal NUL byte (U+0000) inside the textarea, standing for an unstorable character. The browser shows U+FFFD in its place. `file` reports these pages as "data", and line tools skip them as binary.

**What it does well on this lens:**

- Entries are real headings, and "withheld" is an entry that says so.
- After a contest, focus lands on her new entry (M-13.b, M-26.c).
- A lost reply puts focus on his seated sentence, `S-445-LOST`, with the field tied to it (M-07.e).
- A wrong code puts focus in the code field, with its error tied to it (M-24.d).
- `aria-disabled` keeps focus on "Sending…" and on the retry (M-07.b, M-06.d).
- M-24.i keeps her words.
- With script, M-13.h keeps her words in place when the network fails (its V-08).

### Shared by all three

**S-1 · moderate · no time limit warns or extends.** No variant warns before a sign-in ends or offers to extend it (WCAG 2.2.1), and none marks that FOR THE FOUNDER'S REGISTER. M-24.i is drawn only after the fact. How long a sign-in lasts is not established (brief part 7, item 5), which is exactly why it should be marked: A-10 asks for "none that bites unannounced".

**S-2 · moderate · the retry runs in silence.** On M-06.d nothing announces that the retry is running. `S-325-24` stays the same, so the live region never speaks.

**S-3 · minor · the draft mark is outside the controls' names.** The "DRAFT — not seated" mark beside the contest's label and button is not part of either control's accessible name or description in variants 1 and 3, nor in variant 2's field. Someone moving by Tab hears "What is wrong with how this was handled?" without the mark that a sighted reader sees beside it (TR-09). Only variant 2's fold summary carries it.

**S-4 · the lead comes before the question.** On M-20.a, in all three, `S-RB-LEAD` stands before the h1 question. Someone who jumps by heading lands on the question and skips "The work has been recorded as done". This is correct as drawn; I note it only for the builder.

## 4. The walks on this lens

| walk | V1 | V2 | V3 |
|---|---|---|---|
| W1 report, received, keep the way back | Focus goes to the live status, so "Received" is announced. Her link is at Tab 4. | Focus goes to the status card, so it is announced. Her link is at Tab 4, then a copy control (script only). | Focus goes to a region named "Your report", and "Received" may not be spoken (V3-3). Her link is at Tab 4. |
| W2 her words name danger | The h1 takes focus. Numbers are 44 px. The retry is `disabled`, and focus goes back to the h1 (V1-2). M-08.a's numbers are 44 px. | The h1 takes focus. Numbers are 48 px slabs. The retry is `aria-disabled`. "How this page was chosen" is folded. | The h1 takes focus. Numbers are 44 px in the band. The retry is `aria-disabled` and keeps focus. M-08.a's 911 is 28 × 34. |
| W3 the network fails | M-03.g/h focus the live status. M-02.a is whole without script. | Same. | Same, in the uncertain form. |
| W4 return, contest, answers | The form is open and last (782 px). M-13.c's title names the error. Contests are under headings without states. | The fold is one press away (473 px). M-13.c puts focus in the field with the error. Contests are list items. | The form is open, at 1009–1538 px. M-13.c's title names the error. Contests are under headings; their states are in sibling text. |
| W5 texted reporter, did the fix hold | `fieldset` with the question as its legend's h1; 3 equal buttons. The thanks page starts at the top. | Same; the thanks page `autofocus` skips `S-SAFE` (V2-4). | Same; the thanks page's focus skips `S-SAFE` (script only). |
| W6 notice, then corrected | Linear, every fact open. | Owner, approval and count are folded; the count's state is hidden (V2-1). | Entries under headings; the validity is the fourth entry. |
| W7 screen reader, code door, record | Best: "Send a code" on M-24.b, her contact kept, her words kept (M-24.i), entries under headings. | The code field comes first with `autofocus`, which is good. No new code on M-24.b. Her words are lost on M-24.i. Entries are folded. | No new code on M-24.b; `maxlength=6`. Her words kept; entries under headings. |
| W8 never warned, asks | Labelled slots; plain path. | Same. | Same. |
| W9 dead link, too often | A 44 px way to report. | A 44 px way to report. | M-15.a: only an inline 18 px link (V3-8). |
| W10 stop email | The button comes after "the button below"; true in reading order. | Same. | Same. |
| W11 Spanish, right to left | `lang="es"`; the English marks are not tagged (V1-5); the English standing line stays first. `dir="rtl"` holds at 320. | `en-XA`; the two-language emergency puts the numbers first; `dir="rtl"` holds. | The pseudo-localised standing line alone (V3-6, a FAIL by the brief's tool); `dir="rtl"` holds. |

## 5. Where the theses pull against this lens

- **Thesis A (variant 1) is length against sameness.** It buys an identical route for every reader at the cost of the act sitting lowest on a phone. On this lens the trade is mostly worth it, and its one real defect, the two silent refusals, is cheap to cure.
- **Thesis B (variant 2) is folds against reach.** It has the best announcement discipline of the three, but its folds turn some facts into an act. They hide the counted state and the record entries' states, which the rubric names as failing. The fold also puts one more press between a switch user and her right to contest.
- **Thesis C (variant 3) is structure against what the structure says.** Its headings are the richest route for a screen reader, but they do not say the states the notes claim. Its result focus lands on a name rather than on the news. Its pages are the longest for a magnifier user.

## 6. Strongest, and the one graft

**Variant 1** is strongest on the accessible route. It is the only variant in which the page a screen reader hears, the page with scripts off (0 differing pages of 162) and the page at 320 are measurably the same. It keeps the safety sentence first for a screen reader on every new page. It is the only one that both offers a new code on M-24.b and keeps her words on M-24.i.

**Graft into it:** variant 2's focus rule for results that arrive without a new page. A refused send lands focus in the field, and the field's described-by error says why (variant 2 `pages/M-03.j.html`, `pages/M-07.f.html`). A control she pressed stays focusable as `aria-disabled` while it works, and a status line says so (variant 2 `pages/M-03.f.html`, `M-06.d.html`, `M-07.b.html`). That cures V1-1, V1-2 and V1-3 at once.

## 7. What this does not show

- It is one Chrome Headless Shell 159 process in single-process mode, driven over DevTools from `file://` pages. That is not how a member's browser runs.
- WebKit, what an iPhone runs, was not checked, and neither was Firefox. So `details`/`summary` and `autofocus` behaviour on iOS are unverified.
- No real screen reader (VoiceOver, TalkBack, NVDA, JAWS) was run. What a screen reader "hears" here is Chromium's accessibility tree read in order, and announcement behaviour on focus is reasoned (V3-3 is marked plausible for that reason).
- No switch device, no real magnifier, no 200 per cent browser text-only setting and no touch input were used.
- `tel:` links were not followed to a dialler.
- Live-region announcements were not observed: each state is a separate page, so I read which region holds the words and where focus is put.
- axe finds part of WCAG. The keyboard walk shows order, ring, visibility and traps, not whether the order makes sense; that came from reading.
- The brief asks every verdict to end with "NOT CHECKED IN A REAL BROWSER (contrast, target size, focus visibility and reflow are reasoned from the CSS, not measured)". For Chromium that line would be untrue here: these were measured in one Chromium engine. They remain not checked in WebKit or Firefox, and not with a screen reader.
