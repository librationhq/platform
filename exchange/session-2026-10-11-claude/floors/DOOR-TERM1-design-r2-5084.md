*Saved verbatim by the orchestrating hand from worker 5084's round-2 SubagentHandback message (DOOR-TERM1-design round 2, the ruling-147 design door over TERM-1's round 4, a7664287d..8eda4e00a; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:58 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5084, round 2: the ruling-147 design door re-reads TERM-1's round 4 (`claude/term1-correction-hold-5056`, delta `a7664287d..8eda4e00a`)

Worker 5084. Report-only. I wrote nothing in W or H, made no commit, push, fetch or `gh` call, and started no container. **Verdict: SAFE.** B1 and B2 are fixed: every word now gets a line that is true of it, or silence. The face now follows DESIGN.md by its letter, and every line renders with its mark. Three advisories remain. The sharpest: a sabotage that makes the neutral line speak for the two silent reopen words leaves all 40 Holds cases green (A1).

## Opening, measured
- **Clock** (`date`): started `Mon Oct 12 06:45:37 IST 2026`, closed `06:54:30 IST`. Your message said "past 06:50"; my clock read 06:45 at the start.
- **W:** HEAD `8eda4e00a35ef95904d01fb93a37826f319dd029`. `GIT_OPTIONAL_LOCKS=0 git status --porcelain=v1 --ignored` printed only `!! web/node_modules/`. Containers named 5084: `0` (pipestatus `0 1`).
- **My scratch from round 1:** only `scripts/` (`measure.py`, `corpus_main.py`, `Holds.base.tsx`) and two vitest logs. No export was left.
- **The delta:**
  - `git log --oneline a7664287d..8eda4e00a` lists 12 commits: eleven code commits and the register note `8eda4e00a`.
  - `--numstat`: CHECKER_CHANGES 49/0, the witness 49/13, ratify.py 2/2, worker.py 10/2, Holds.test.tsx 63/3, Holds.tsx 41/20. That sums to +214 −40.
- **The export:** `git -C W archive … 8eda4e00a -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`; walled names in the tar: `0`. `npm --prefix <export>/web ci` printed `added 167 packages, and audited 168 packages in 1s`.
- **Read whole:** the maker's round-4 report and the round-4 diffs of Holds.tsx, Holds.test.tsx, ratify.py, worker.py and the register note.

## 1. B1/B2: the table again, per word (`Holds.tsx` at the tip)
`CONFESSION_STAGE` = {`awaiting_confession`, `correction_not_sealed`} (`:141-142`). `REACH_STAGE` = {`last_inch_open`, `unreached`, `never_sent`, `no_last_inch`} (`:143-144`). `UNSTAGED` = {`correction_unreadable`, `reach_unreadable`} (`:150`). All three lines render under one guard, `(confessing || reaching || unstaged)` (`:786`), with one mark (`:805`).

| word | line shown | true of the hold? |
|---|---|---|
| `awaiting_confession` with an id | "A harm correction on this card waits for its confession." (`:791`) | **yes.** No confession of it has ended (`correction.py:183-186`), and the read counts only harm corrections (`:396-398`). |
| `correction_not_sealed` | same | **yes.** Staged with a harmed list longer than zero (`:416-418`, `:432`). |
| `last_inch_open`, `unreached` | "A harm correction on this card waits for a person to be reached." (`:796-797`) | **yes.** |
| `never_sent`, `no_last_inch` | same | **yes in content.** Nothing performs the clearing act; the maker left these unchanged, and they are recorded for the lock with item 42. |
| `correction_unreadable` | "A harm correction on this card is not yet made right." (`:802`) | **yes.** It names no stage, so it no longer points the operator at a confession that cannot be made. "Harm" matches how the read classes it, conservatively (`:337-339`, `:426-429`). |
| `reach_unreadable` | same | **yes.** It names no person, so it no longer claims anyone is unreached. |
| `reopen_not_sealed`, id-less `awaiting_confession`, `returns_to_triage` | none: silent, never calm (`clear` needs an empty list) | **yes.** Nothing is asserted. |

**Runs (Holds.test.tsx alone, from the export):**
- Clean: `Tests  40 passed (40)`. Both new cases passed: "correction_unreadable alone says the stage-neutral line…" and "reach_unreadable alone…".
- **S1**, `correction_unreadable` moved back into `CONFESSION_STAGE`: `Tests  2 failed | 38 passed (40)`. Its own case and the face case fail with `Unable to find an element with the text: A harm correction on this card is not yet made right.`
- **S2**, `reach_unreadable` moved back into `REACH_STAGE`: `Tests  1 failed | 39 passed (40)`, its own case, same message.
- Each sabotage was applied to the export only, with `<S>/5084/scripts/sab.py`. After each I restored from a pristine copy, and `git show 8eda4e00a:web/src/console/Holds.tsx | cmp -` against the export gave `cmp exit=0`.

## 2. A1: the face
- **The markup.** The three lines are `div.escmeta` inside one `div.esc` (`:788-804`), and the mark is `<p className="exportnote">` (`:805`).
- **No uppercase rule reaches them.** I printed the selector that owns every `text-transform: uppercase` in the web stylesheets. `find web -name '*.css'` (outside node_modules) lists three files, and `tokens.css` has none. The owners are:
  - `console-shell.css` `:297 .entry .prov`, `:408 .termsmeta`, `:458 .wnote .wmeta`, `:656 .esccard .escwhat`, `:687 .esckick`;
  - `console-tokens.css` `:342 .meta`, `:347 .kicker`, `:402 .sealchip`, `:452 .railcard h4`.

  None selects `.esc`, `.escmeta` or `.exportnote`. Their ancestors are `section.holds` (`:599`), `.card` (background, radius and shadow only) and `.esccard` (padding only), so they inherit no uppercase.
- **One small miss in the maker's list.** It names eight selectors for its nine lines and leaves out `.kicker` (`console-tokens.css:347`). That changes nothing here.
- **The typeface is Switzer.** `.console` sets `font: … var(--ui)` (`console-tokens.css:331`), and the `.esc`, `.escmeta` and `.exportnote` rules set no family.
- **One mark face across the console.** `grep 'DRAFT, not locked'` over the non-test `.tsx` files at the tip gives `Holds.tsx:805` and `Ledger.tsx:363`, both `<p className="exportnote">`. This matches EM-1 `:425` and J6 `:487` (round 1). The human sentences sit in `div.escmeta`, as in EM-1 and J6.
- **DESIGN.md §3.1 (L5, "Switzer speaks every human word") and §3.2 ("A human sentence is never uppercased") are now met by their letter**, as far as the stylesheet can show. Nothing was rendered (see Could not verify).

## 3. A2: the both-lines state
- The new case (`correction_not_sealed` beside `unreached`) asserts both lines and `queryAllByText('DRAFT, not locked')` of length 1.
- The face case renders all three lines and takes the mark with `getByText`, which throws if there are two marks.
- **Re-run (S3)**, the mark gated on `confessing !== reaching`: `Tests  4 failed | 36 passed (40)`. The two unreadable cases, the face case and the both-lines case fail; three with `expected [] to have a length of 1 but got +0`, one with `Unable to find an element with the text: DRAFT, not locked`. This matches the maker's four. Restored; `cmp exit=0`.

## 4. A3: the 409, re-measured
- `ratify.py:444-448` now reads: `"DRAFT, not locked: a harm correction on this card is not yet made right (" + reasons + "). 'Not ours' would close the card over the people it names. Nothing was written."`
- Measured with `measure2.py` (scanner's own `_sentences`/`_syllables`; FK = 0.39·words/sentences + 11.8·syllables/words − 15.59):

| set | words per sentence | FK | ≤ 20 words |
|---|---|---|---|
| one reason | 15 / 11 / 3 | 5.27 | 100% |
| two reasons | 16 / 11 / 3 | 6.40 | 100% |

- Round 1 measured 7.17 and 8.35 FK at 50%. Both bars now pass.
- The witness now checks the bar per sentence (`[n for n in (len(sentence.split()) for sentence in str(refused.exception).split(". ")) if n > 20]` equals `[]`). It is DB-backed; I read it and did not run it.

## 5. A4: the nouns
L1, L2 and the neutral line all begin "A harm correction on this card". The read counts only harm corrections: harmed list longer than zero or not a list (`correction.py:396-398`, `:416-418`, `:426-429`). The confession, reach and neutral lines and the 409 now agree.

## 6. A5: the fourth ceiling's wording
- `worker.py::_terminal` (ceiling 4) and the witness module docstring (`:80-85`) say:
  - the field is optional (`CorrectionIn`) — **exact**;
  - its confession is refused by `_authorize_under_the_lease` — **exact**, and it is the only production path to compose a confession: `compose_and_approve_confession(` is called only at `confession.py:1366`, and `authorize_confession_send(` only at `console_api.py:2736`;
  - the claim is labelled as my reading, not driven — **correct**.
- **Two precisions, plus a citation to fix (A2):**
  - Until the fold seals it, such a correction holds as `correction_not_sealed`; the `awaiting_confession` word with its id comes only after sealing.
  - The close leg is held the same way as the gate.
  - The citation "batch item 42's addendum" points at a record that does not carry the question yet.

## 7. The scanners, the suite and the person-data guard
| run | result |
|---|---|
| `test_readability_floor` | `Ran 4 tests in 0.021s` / `OK` |
| `test_console_design` | `Ran 20 tests in 0.143s` / `OK` |
| `test_console_lexicon` | `Ran 17 tests in 0.391s` / `OK` |
| `test_console_panel_sentences` | `Ran 16 tests in 0.092s` / `OK` |
| `npm --prefix <export>/web test` (exit 0) | `Test Files  11 passed (11)` / `Tests  380 passed (380)` / `Duration  30.95s` |
| person-data guard (`pii.non_fictional_pii`, every added line of `a7664287d..8eda4e00a`) | `added lines scanned: 214 \| lines with kinds: 0 \| kinds: {} \| whole-text kinds: []` |

**How the readability corpus moved.** The scanner sees TERM-1's JSX text nodes, and the two-line reach sentence normalises to one sentence. Measured with the scanner's own extractor:
- Holds.tsx: main **6**, round 3 **9**, round 4 **10**. Round 4 adds the neutral line; round 3's L1 is replaced word for word by the "harm" L1.
- Operator corpus: main **111** (99.0991%, FK 4.6601), round 3 **114** (99.1228%, FK 4.6317), round 4 **115** (99.1304%, FK 4.5986), with one sentence over 20 words throughout.
- Whole corpus at round 4: 155 sentences, 3 over 20 words (98.0645%), FK 4.4974.

## 8. The lock batch
The note (`CHECKER_CHANGES.md`, round-4 section, "Held with the founder's batch") records three things: TERM-1's lines go with item 48's W-1 to W-8 and J6's S1/S3; `never_sent` and `no_last_inch` go with item 42; and three-state renders are owed by the hand. **Four more things belong in that sitting** (A2):
- **Renders of the neutral line.** It came after the note's "three states" was written, so the renders should cover the confession line, the reach line, the neutral line and all three together (the state the face case uses).
- **The 409 sentence, as text.** It has no screen, but it is DRAFT copy under ruling 147.
- **Ceiling 4's product question** (should the route require `corrects_notice_id` when it names harmed people?). It should be carried into item 42, where the docstrings already say it lives. `grep -n -E 'corrects_notice_id|5084'` over `FOUNDER-BATCH-2026-10-11.md` in H finds nothing.
- **LateDisposition.tsx:96 is not one of them.** Its strings are pinned, so a change there is a separate checker change.

## 9. Close
- **W:** HEAD `8eda4e00a35ef95904d01fb93a37826f319dd029`; porcelain `!! web/node_modules/`, the same as at the start. Nothing of mine was written in W.
- **Containers:** `0` (pipestatus `0 1`).
- **Export:** the export and `tip.tar` are deleted (`rm exit=0`).
- **Left in `<S>/5084/`:** `scripts/` (round-1 files plus `measure2.py`, `sab.py`, `pii_scan.py`); `r2/` (`Holds.tip.tsx`, `Holds.r3.tsx`, `r4.diff`, and the vitest and sabotage logs).

## BLOCKING
**None.**

## Advisory
- **A1. The silent words' contract has a gap: S4 survives.**
  - Adding `reopen_not_sealed` and `returns_to_triage` to `UNSTAGED` (export only, restored, `cmp exit=0`) left `Tests  40 passed (40)`.
  - Under it, a card going back to triage carries no correction at all, yet it would read "A harm correction on this card is not yet made right." with a mark. A reopened card with no correction yet would read the same. Both are untrue.
  - The cause: the triage case and the no-correction case assert that L1 and L2 are absent, but never the neutral line or the mark.
  - Fix: add `expect(queryByText(NEUTRAL_LINE)).toBeNull()` and `expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)` to both.
  - Not blocking, because the product at the tip is correct; this is witness signal.
- **A2. Records the hand still owes (§6, §8).**
  - The ceiling-4 docstrings cite "batch item 42's addendum", which does not carry the question yet (grep: no hit). The note says the hand carries it there. Until it does, the citation points at nothing.
  - Optional precision for the docstrings: the hold reads `correction_not_sealed` before the fold; it binds the close leg too.
  - The lock record's renders and contents should add the neutral line's states, the 409 text, and ceiling 4 under item 42.
- **A3. The 409's first sentence grows by one word per distinct reason** (measured: 15 words with one reason, 16 with two).
  - Eight reasons are reachable on its pre-active bases. The 20-word bar would break only if seven of them stood on one triage card. The witness asserts the bar for one reason only.
  - Noted, not owed.

## Could not verify
- **Nothing was rendered in a browser.** "No uppercase, Switzer face" is read from the stylesheets; jsdom computes no CSS, so the face case checks classes, not appearance. Contrast, placement and reflow of the one-row card are unmeasured. No screenshot exists for ruling 147's lock.
- **The ratified sheets are walled.** I cannot confirm that the three lines or the 409 sit on no sheet; I judged them as DRAFT, and they are marked.
- **DB-backed witnesses were read, not run.** These are the 20-word assertion on the refusal, CONFESSED/NONHARM/CONTROL, and AC-15 `:546`. Their reds and greens are the maker's.
- **Ceiling 4 is still by reading.** No drive of a correction staged without `corrects_notice_id` was named, and I ran none.
- **Doors 5060 and 5061 on round 4** I have not seen.
- **Token cost** was not measured.
- **Walls and slips, disclosed:**
  - No walled path was opened; the export excluded all three (count 0). The founder batch file was read by `grep` for the two terms and for its headings only.
  - **Slip:** one shell call ran a `cat >> sab.py` with an empty heredoc before the S4 run. It appended zero bytes to my own scratch script and nothing else.
  - The maker reports applying its A2 and over-refusal sabotages in W itself and restoring them. W's HEAD and porcelain were clean at my start and at my close.
  - `npm ci` read 167 packages from the registry; the brief named it.
  - The harness refused nothing. No `cd` in any chain, no `&`, no shell variable named `path`.

SAFE
