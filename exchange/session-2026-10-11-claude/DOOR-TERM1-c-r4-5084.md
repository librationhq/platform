*Saved verbatim by the orchestrating hand from door 5084's round-4 SubagentHandback message (DOOR-TERM1-c round 4: the ruling-147 design door over TERM-1's round 6, `a9e3f5363..ba3b9e7a7`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:35 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5084, round 4: the ruling-147 design door over TERM-1's round 6 (`claude/term1-correction-hold-5056`, `a9e3f5363..ba3b9e7a7`)

Worker 5084. Report-only. Nothing was written in W or H; no commit, push, fetch or `gh`; no container. **Verdict: REFUSED.** Ruling 267's lock is applied exactly: the three seated lines are byte-identical to the locked words and carry no mark, and the re-pin goes red. But the new last-inch act has two problems on the face it creates:
- **B1:** the tasks it opens are sealed with a task reason word whose ruled meaning is false for the people tasked, and the Escalations surface then shows that word's ratified sentence, which is also false for them. One of those people withdrew their own declaration, which `restore_reach.py` says must never be chased.
- **B2:** its lead promises more than the act does.

## Opening, measured
- **Clock** (`date`): started `Tue Oct 13 07:19:54 IST 2026`, closed `07:31:29 IST`. The brief's hand measure was 03:18 IST.
- **W:** HEAD `ba3b9e7a7cb7bdc0190b532ac3b0aebe44970cc2`; porcelain `!! web/node_modules/` only; containers named 5084: `0` (pipestatus `0 1`). The same at the close.
- **The delta:** `git log --oneline a9e3f5363..ba3b9e7a7` lists 16 commits.
  - `--numstat` matches the brief: Holds.tsx 45/4, Holds.test.tsx 75/13, SHEET-DRAFTS.md 23/0, correction.py 300/15, console_api.py 89/3, restore_reach.py 65/0, and the rest as the maker lists.
- **The export:** `git archive ba3b9e7a7 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`; walled names in the tar `0`. `npm ci`: `added 167 packages, and audited 168 packages in 3s`.
- **Read whole:** the maker's round-6 report; `RULINGS_2026-10-13.md` (rulings 259–270); the round-6 diffs of Holds.tsx, Holds.test.tsx, correction.py, restore_reach.py and console_api.py; `SHEET-DRAFTS.md`; the renders MANIFEST's TERM-1 rows; `pin.py`'s header.

## 1. The lock (ruling 267)
- **The seated lines.** A script using the scanner's `_visible_texts` (`scripts/lock_check.py`) extracts them at the tip: `['A harm correction on this card waits for its confession.', 'A harm correction on this card waits for a person to be reached.', 'A harm correction on this card is not yet made right.']`.
  - `tip == r5 frames' source: True`. The frames were rendered from `a9e3f5363` (MANIFEST line 13).
  - `tip == ruling 267's words: True`.
  - The MANIFEST's distinct confession, reach and neutral lines equal ruling 267's words (6 mentions).
- **The mark.** The only rendered "DRAFT, not locked" left in Holds.tsx is the new act row's (`:852`). The diff removes only the `<p className="exportnote">` beside the seated lines; the three line `div.escmeta`s are untouched. Ledger.tsx is not in the delta.
- **Red first, re-driven (T1):** I put the mark back beside the seated lines, in the export only, and ran Holds.test.tsx: `Tests  8 failed | 35 passed (43)`.
  - Seven failures read `expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1`; one reads `… length of 1 but got 2`.
  - Those eight are the six re-pinned cases plus the two round-6 cases. The maker's red at `a74588899` was six, because the act did not exist yet.
  - Restored; `git show ba3b9e7a7:web/src/console/Holds.tsx | cmp -` gives `exit 0`.
- **The sheet section** in `exchange/SHEET-DRAFTS.md` ("TERM-1's three seated lines, ruling 267 — drafted 02:34 IST") carries the three lines verbatim and when each shows. It names no value.

## 2. The new act's seven DRAFT sentences (`Holds.tsx:830-853`; route `console_api.py:2231` ff.)
Word counts are by script (`scripts/count_words.py`), as whitespace tokens / words containing a letter.

| # | Sentence | Words | Register against the incumbent acts | True of what the act does? |
|---|---|---|---|---|
| well | "Why you will walk to these people, in your words" | 10/10 | matches the four sibling wells ("Why the matter is over, in your words") | an undertaking stated as the seat's own; no system assignment exists, but the reason is theirs. **Yes.** |
| label | "Hold to open the last inch" | 6/6 | pairs with Escalations' ratified "Hold to close the last inch" (A43-RAT) | **Yes.** |
| lead | "Opens one task for each person this confession never reached." | 10/10 | the consequence slot (§5.2's law), like the ratified "One person comes off the last inch." | **No: B2.** |
| meta | "the tasks keep your name and your sentence" | 8/8 | copies TaskRow's "the task keeps your name and your sentence" | **imprecise:** A3 |
| small | "opened", shown as "opened by ‹seat› · reason required · sealed" | 1, rendered 8/6 | the ruled `<past-participle> by {name}` class | see A4 |
| sign-in act | "open the last inch", in "Asking is free; acting signs your name. Sign in to open the last inch." | 4, rendered 14/14 | the house line (DON'T 11) | **Yes.** |
| 422 refusal | "opening the last inch carries its reason — why this seat takes these people on" | 15/14 | server copy | **Yes.** It has no screen: the button arms only on visible characters, the server applies the same check, and any other 422 is a list detail, which the panel renders as its fallback. |

- **Every sentence is 20 words or fewer.** The 409 refusals that do render in the row (A6) are 11, 20 and 12 words.
- **The mark** is once per act row (`:852`), inside the `.esc` row, whether or not a seat is present. The seated lines beside it carry none.
- **Is "the last inch" the right name? Yes.** It is the console's own ratified word for the reach: Escalations' "Hold to close the last inch" and "One person comes off the last inch." (A43/A44-RAT), its section label "Unreached — the last inch", and lexicon `reason:unreached_timeout` "… the last inch is a human's to walk." (A35-RAT, `lexicon.ts:416-417`). The machine hold words (`last_inch_open`, `no_last_inch`) never reach the face. This is not a hold word leaking.

## 3. The face
- **Order:** the seated-lines `.esc` row comes first, unmarked. Then come one act row per hold in `LAST_INCH` that carries a notice id (`:832`), each its own `.esc` with its own `ReleaseAct` (or `Unsigned`) and one mark. They appear in the read's order: reach holds per ended confession, sorted by word.
- **One hold:** the seated line ("waits for a person to be reached." for `never_sent`/`no_last_inch`; "is not yet made right." for `reach_unreadable`), then one marked act row.
- **Two holds:** for example `never_sent` and `no_last_inch` on one confession, or `never_sent` on two confessions. The seat sees **two identical rows**: same well, label, lead and meta, two marks, and nothing saying which hold or which confession each answers. Each lead claims "each person this confession never reached" while each act opens only its own word's people. That reads twice and contradicts (B2).
- **After one is cleared:** the opened people read `last_inch_open`, so that row leaves `LAST_INCH` and disappears on the re-read. The seated reach line stays, which is true: tasks are open and waiting to be walked. The other row remains.
- **A refusal:** it renders in `p.refused` inside the marked row.
- **The small line** sits inside the hold button, as with every sibling act.
- **The re-issue path has no face** (A5).

## 4. The DRAFT register for next week's frames
- **Operator-facing on the panel:** well (10), label (6), lead (10), meta (8), small "opened" (rendered 8), and the sign-in act "open the last inch" (house line 14).
- **Rendered in the row, if they occur:**
  - the 409 race: "no person on this confession holds as '‹word›': nothing was opened" (11);
  - "notice '‹id›' is not a harm correction's confession whose honest end is sealed: the last inch opens only on one" (20);
  - "the signed snapshot cannot classify these people's need (…): nothing was opened" (12);
  - the 404 "no such notice".

  The maker's register omits these.
- **No screen:** the 422 sentence (15).
- **Frames the hand owes**, by extending `renders-5096/pin.py`:
  1. one act row with a seat (`never_sent`);
  2. the same with no seat (the sign-in line);
  3. two act rows on one card (`never_sent` + `no_last_inch`);
  4. a `reach_unreadable` act row beside the neutral line;
  5. a refusal rendered in the row;
  6. the four seated-line states again, now unmarked.
- `pin.py`'s rule (3), that "DRAFT, not locked" appears exactly once per page, must become 0 for the seated-only TERM-1 pages and one per act row (2 on page 3).

## 5. Runs (from the export)
| run | result |
|---|---|
| `npm --prefix <export>/web test` (exit 0) | `Test Files  11 passed (11)` / `Tests  383 passed (383)` / `Duration  31.19s` |
| `node_modules/.bin/tsc -p web/tsconfig.json --noEmit` (it includes `src`, strict) | `tsc exit=0` |
| T1 (mark back beside the seated lines) | `Tests  8 failed \| 35 passed (43)` (§1) |
| T2 (the act row's mark gated on `seat &&`) | `Tests  43 passed (43)`: **survives** (A1) |

Both sabotages were in the export only and restored; `cmp exit=0`.

## 6. Close
- **W:** HEAD `ba3b9e7a7…`; porcelain `!! web/node_modules/`, unchanged.
- **Containers:** `0`.
- **Export:** deleted with its `node_modules`, and the tar too (`rm exit=0`).
- **Left in `<S>/5084/r4/`:** `Holds.tip.tsx`, `Holds.r5.tsx`, `vitest-whole.log`, `sab-t1.log`, `sab-t2.log`. Scripts are in `<S>/5084/scripts/`.

## BLOCKING

**B1. The act seals task reasons that are false for the people it tasks, and the console then tells the seat that false "why"; one shape is re-contacting a person who withdrew.**

`open_last_inch_for_hold` picks each task's reason by one test: does the person have any delivery row? `reason=("endpoint_suppressed" if member in with_rows else "unreached_timeout")` (`correction.py:784-785`). It seals that reason in `restore_reach.opened`. The Escalations read returns `t.reason` (`console/escalation_read.py:158-167`), and the console renders `sentence(\`reason:${e.reason}\`)` (`Escalations.tsx:343`).

The ruled meanings of those words do not fit the three shapes this act tasks:
- **`endpoint_suppressed`** means "the endpoint-invalidation law: the obligation SURVIVES the suppression and the person is still owed the notice" (`0094`'s CHECK comment, lines 93-95). Its ratified sentence is "their endpoint is suppressed, and they are still owed this notice on another handle — the obligation survives the suppression." (`lexicon.ts:413-414`, A35-RAT).
  - The act gives it to **`never_sent`** people, whose row was withdrawn because the confession ended (`: never sent`, `restore_reach.py:325`). No endpoint was invalidated, and no "other handle" exists.
  - It also gives it to **`no_last_inch`** people whose every row is `declaration_revoked` (`correction.py:663`). For them `restore_reach.py:298-301` says: "The member removed THEMSELVES from the obligation set (`0054` makes that irreversible on purpose — chasing them back is the act it exists to prevent)." The sweep's own `_obligation_survives` treats both shapes as not owed: "treating it as owed chases a person a human may have lawfully closed" (`:357-393`).
  - So for a revoked person the seat reads "the obligation survives", which is false, and the act puts that person on the last inch for a human to walk to.
- **`unreached_timeout`** means "the channel timeout elapsed from ACTUAL DISPATCH with no projection at gateway-accepted-or-better" (`0094` lines 90-92). Its ratified sentence is "the channel window ran out and the machine could not confirm reaching them …" (`lexicon.ts:416-417`). The act gives it to people with **no delivery row at all** (`no_last_inch` without a row; `reach_unreadable` without a row). Nothing was dispatched, so the sealed record claims a dispatch that never happened.

That is a falsehood sealed into the append-only chain and shown to the seat about why each person holds. The revoked case also sits inside ruling 236's privacy boundary, which ruling 265's delegation does not cross ("with no ruling collided and no widening …"). It was established by reading: the round-6 witness drives `never_sent` with a withdrawn row and `no_last_inch` with no row (`test_terminal_correction_hold.py:734-743`). It asserts neither the reason word nor the Escalations sentence, and does not drive the revoked shape.

This is substance, not wording, so under ruling 259 class 1 it goes to the founder. One part the hand may settle itself: excluding revoked-declaration people is ruling 259 class 2's most protective default. But those people then hold the card with no performer, which is item 42 again, for him. The reason vocabulary (0094 rules three words) needs either a fourth ruled reason with its own sentence, or Escalations rendering a DRAFT sentence keyed on the seal's `hold` word for tasks opened on request. That choice is the hand's to frame and, for vocabulary, his to rule.

**B2. The lead misstates what the act does.**
- "Opens one task for each person this confession never reached." (`Holds.tsx:844-845`) is the consequence shown beside the button.
- The act opens tasks only for the people held under **this row's word** on this confession: `_unreached_members(...).get(hold, [])` (`correction.py:759`).
  - On a confession that also has `unreached` people (their clock is running) or `last_inch_open` people, pressing the `never_sent` act does not task them. The lead says it does.
  - With two words on one confession, two identical rows each promise "each person" (§3).
- For a tied `reach_unreadable`, the act tasks every person the correction names, minus those walked or with an open task (`correction.py:610-625`), without reading any delivery outcome. The record cannot say they were "never reached". That is round 1's B2 again, and it sits beside the seated neutral line, which was chosen because the record cannot say it.
- This is a wording fix (ruling 259 class 1, the §4.8b loop). For example: "Opens one task for each person this hold stands on." Ideally each row would also say, in DRAFT words, which hold it answers, so two rows can be told apart.

## Advisory
- **A1. T2 survives.** Gating the act row's mark on `seat &&` leaves `Tests  43 passed (43)`, so the no-seat row's DRAFT words ("Sign in to open the last inch.") could render unmarked.
  - The no-seat case asserts the sign-in line but not the mark.
  - Add `expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)` to it, and a two-row case asserting 2.
  - At the tip the mark is present; this is witness signal, the same species as door 5078's A5.
- **A2. `pin.py` and the frames** need the round-6 states and the new mark counts (§4).
- **A3. The meta "the tasks keep your name and your sentence" is not true of the task rows.**
  - `restore_reach_tasks` keeps `resolved_by` and `resolved_reason` (0095), the resolver's, not the opener's.
  - The opener's name and reason live only in the `restore_reach.opened` payload (`requested_by`, `request_reason`), which no production read selects. A grep of `packages/spine` and `web/src` outside tests finds only writers.
  - "the record keeps your name and your sentence" would be exact.
- **A4. "opened by ‹seat› · … · sealed" against the record.**
  - The opening seal's actor is the machine (`system_job`, `notify.restore_reach`), with the seat in the payload; the maker chose this deliberately to leave the human-act census unmoved.
  - The accountability line says the seat opened it. A verifier's chain says the machine opened it at the seat's request. Worth his eye at the frames.
- **A5. Faces the act does not cover.**
  - An untied `reach_unreadable` (0 people) that still carries a notice id gets an act row the store refuses with 409. That breaks the file's own law: "the states with no human act say so rather than offering a button the store would refuse." The read now serves `people`, so filter on `people > 0`. By the maker's reading no production path writes this shape.
  - `correction_unreadable` and the legacy fourth shape show the neutral line and no act; their performer, the re-issue, is API-only, as the maker disclosed. A seat on the panel has nothing to press.
- **A6. Two records out of step.**
  - The DRAFT register omits the 409/404 sentences that render inside the marked row (§4).
  - The `UNSTAGED` comment, "a confession whose harmed set cannot be read (`reach_unreadable`) names no person to reach" (`Holds.tsx:152-153`), is now stale for a tied `reach_unreadable`, whose correction's list is the set.

## Could not verify
- **Nothing was rendered in a browser** and no frame was made. Placement, wrapping and contrast of the act rows beside the seated line are unmeasured.
- **B1's Escalations rendering is by reading** (read query → `reason` → lexicon). I did not drive the revoked shape or render an Escalations row for a task this act opened. The DB-backed witnesses were read, not run (the brief named web runs only).
- **The ratified sheets are walled.** I cannot see whether a sheet line beyond `lexicon.ts` governs these reason sentences.
- **Doors 5060 and 5061 on this tip** I have not seen; B1's substance overlaps their lanes.
- **Token cost** was not measured.
- **Walls and slips, disclosed:**
  - No walled path was opened; the export excluded all three (count 0).
  - I read `RULINGS_2026-10-13.md` and the renders MANIFEST and `pin.py` in H (the hand's records, not walled), and wrote nothing there.
  - My first word-count attempt was a `python3 -c` one-liner that failed on quoting (exit 1, a read-only computation); I re-ran it as a script.
  - `npm ci` read 167 packages from the registry.
  - The harness refused nothing. No `cd` in any chain, no `&`, no shell variable named `path`.

REFUSED
