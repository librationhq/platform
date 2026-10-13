*Saved verbatim by the orchestrating hand from door 5084's round-5 SubagentHandback message (DOOR-TERM1-c round 5 under §4.8b, the design door over TERM-1's round 8, `0909a80e2..f9948b286`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:27 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5084, round 5 (§4.8b): the design door over TERM-1's round 8 (`claude/term1-correction-hold-5056`, `0909a80e2..f9948b286`)

Worker 5084. Report-only. Nothing was written in W or H; no commit, push, fetch or `gh`; no container. **Verdict: SAFE.**

My round-4 refusal is cured at this tip:
- **B1** — round 7 stopped counting people who revoked their declaration, and round 8 seals the ruled `opened_on_request`, whose DRAFT sentence is true of every task the act opens.
- **B2** — round 7 made the lead true and has each row name its hold.

The new face, the lexicon's laws and the `||` fix all hold. One count in the records is wrong: the DRAFT sentence has **12** words, not 11 (A1).

## Opening, measured
- **Clock** (`date`): started `Tue Oct 13 13:14:22 IST 2026`, closed `13:25:49 IST`.
- **W:** HEAD `f9948b2866a676647d6e1a78c77a634657c24de1`; porcelain `!! web/node_modules/` only; containers named 5084: `0` (pipestatus `0 1`). The same at the close.
- **The delta:** `git log --oneline 0909a80e2..f9948b286` lists 14 commits. The numstat for the five web and design files matches the brief: DESIGN.md 1/1, Escalations.test.tsx 32/0, Escalations.tsx 7/1, Holds.tsx 8/2, lexicon.ts 23/0.
- **The export:** `git archive f9948b286` with the three walled paths excluded; walled names in the tar `0`. `npm ci`: `added 167 packages … in 2s`.
- **Read whole:** the maker's round-8 report; ruling 273 (`RULINGS_2026-10-13.md:41`); the round-8 diffs of the five files; round 7's Holds.tsx rows and cases (the cure of my B2); the one-home and `BUILD_AUTHORED` laws in `test_console_lexicon.py`.

## (1) The face
- **What renders.** `Escalations.tsx:343` renders `sentence(\`reason:${e.reason}\`) ?? e.reason`. Then, only when `BUILD_AUTHORED.has(\`reason:${e.reason}\`)`, it renders `<p className="exportnote">DRAFT, not locked</p>` (`:344-349`).
  - The row reads, in DOM order: kicker → who → why → mark → notice meta → act.
  - The console's only narrow-width rule (`console-shell.css:117`) collapses the room grid, not the row's atoms. So at phone width the mark still sits directly under the sentence it marks.
  - The mark is text, so there is no colour-only meaning. `.exportnote` is the console's one mark face (Ledger, Holds, EM-1, J6), at `--fs-fine`, a rung DESIGN.md §3.2 lists.
- **The tests.** The new case asserts the sentence, the token's absence and one mark. Its sibling asserts that a ratified reason (`channel_failed`) carries no mark.
  - **E1, the mark always shown** (export only): `Tests  1 failed | 28 passed (29)`, `× … a ratified reason carries no mark`, `expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1`.
  - **E2, the lexicon entry removed** (the state before minting): `× … renders the DRAFT sentence, never the token, and the mark once`, `expected 'opened_on_request' to be 'A named seat opened this person’s las…' // Object.is equality`. This is verbatim the maker's red, so the case measures what it claims.
  - Both restored; `cmp` of each file against the `f9948b286` blob gives `exit 0`.
- **One home.** The sentence lives only at `lexicon.ts:429-430`. In code, the removed sentences remain only in the register.
- **Length and grade.** By the scanner's own `_syllables`: **12 words**, 17 syllables, FK 5.81. It is under 20 words. The 11 claimed is wrong (A1).
- **The apostrophe.** `lexicon.ts`'s values hold three apostrophes and all are `’`: the two ratified sentences at `:414` and `:432`, and this one. The file carries no escaped straight quote.
  - Under that convention, `’` is the house typesetting of the same word. **These are the words as ruled, set in the file's glyph.** It is not a change of words.
  - SHEET-DRAFTS discloses the difference. A byte-exact pin against the ruling's text would still differ (`pin.py` normalises only `\'`), so the frames and the paste line should carry `’` explicitly.
  - **Voice, for his lock:** the three ratified reasons in this slot begin in lowercase ("their endpoint is suppressed, …"). The ruled sentence begins "A named …". That is his words, so I note it and change nothing.

## (2) The lexicon's laws
- **My own count** (`scripts/lexicon_count.py`, which uses the test's own `parse_lexicon`/`build_authored`): `keys 119 | with a sentence 27 | null 92`. The four reason keys are `channel_failed`, `endpoint_suppressed`, `opened_on_request`, `unreached_timeout`. `BUILD_AUTHORED` holds exactly `['reason:opened_on_request']`. The header's dated re-count is correct.
- `test_console_lexicon`: `Ran 17 tests in 0.462s` / `OK`.
- **L1** — `BUILD_AUTHORED` naming a ratified key as well (`reason:channel_failed`): the lexicon test stays **OK**. The vitest goes red only because its no-mark case happens to use `channel_failed`.
- **L2** — the same with `reason:endpoint_suppressed`: **survives both** — lexicon `OK`, web `Tests  390 passed (390)`. His locked sentence would render "DRAFT, not locked" with every test green (A2).
- The maker's own sabotage (naming another key instead of the right one) reds at the cite-or-mine test, by its account. I did not re-run that exact form; L1 and L2 test the other direction.
- **§11-A20's counts.** `git log -G'TOTAL over [0-9]+ words' -- design/console/DESIGN.md` lists the mintings. In each of the last three (`050027139`, `cc58297ac`, `09d7fd5a2`), the old counts are a `-` line and the new ones a `+` line, with no strike-through: 113→114/118→119, 114→117/119→122, 117→118/122→123.
  - Round 8 follows the pattern exactly: 118→119, reason 3→4, 123→124, and the third column's "124 words in all".
  - But the same row still ends "the `BUILD_AUTHORED` set is **deleted, not emptied** … there is no longer a sentence anywhere on the console that is not his", which is now false (A3).

## (3) The `||` fix (`Holds.tsx:861`)
- **What the wire sends.** `holds.py:192` declares `people: int` — required, no default, `extra="forbid"`. Every hold the read serves carries an integer of 0 or more, never null and never absent. Only the client type is loose (`Holds.tsx:137`, `people?: number`).
- **What the law refuses.** `TheMapIsTheOnlyHome` (`test_console_lexicon.py:900-1028`) treats every `??` on a console surface as a lexicon fallback, by its own measured premise, and requires a bare read on its right. `(h.people ?? 0)` was a numeric default caught by that coarse premise, not prose.
- **Verdict: `||` is the right cure, not merely the one that passes.**
  - For `> 0`, `||` and `??` agree on 0, undefined and null; on NaN one gives 0 and the other NaN, and both compare false.
  - `x || <default>` is already the console's idiom for non-lexicon defaults: `detail || …` at Holds.tsx:338 and :670, CaseRoom, Dispatch, ConsoleShell.
- Optional, cleaner: type `people: number` as the wire does, and write `h.people > 0`.

## (4) The two round-7 row sentences
- `git grep -E 'carries a shape|derivation refuses|no ruled reason word|reason vocabulary waits'` over `packages` and `web`:
  - at `0909a80e2`: `correction.py:842`, `:847` and the witness `:722`;
  - at `f9948b286`: only `restore_reach.py:260`, an unrelated pre-existing comment.
- They were server refusals rendered in the row, never lexicon keys, so no lexicon orphan exists. They survive only in `CHECKER_CHANGES.md`'s append-only history, which is correct.

## (5) Runs (from the export)
| run | result |
|---|---|
| `npm --prefix web test` (exit 0) | `Test Files  11 passed (11)` / `Tests  390 passed (390)` / `Duration  30.85s` |
| `tsc --noEmit -p web` | `exit 0` |
| `test_console_lexicon` | `Ran 17 tests` / `OK` |
| E1 / E2 / L1 / L2 | red / red / lexicon green but vitest red / all green (above) |

## My round-4 refusal, at this tip
- **B1, cured.**
  - `_unreached_members` drops a person whose every row is their own `declaration_revoked` (`correction.py:718-726`). That is the hand's ruling 259 class 2 decision, and ruling 273's question put it to him.
  - `open_task_on_request` writes `opened_on_request` on the task row and the seal (`restore_reach.py:853`, `:865`), with `derived_reason` beside it.
  - The DRAFT sentence is true of every task the act opens: the opener is the witnessed seat, and the route requires a reason.
- **B2, cured** (round 7).
  - The lead reads "Opens one task for each person this hold stands on.", which is true (`.get(hold)`).
  - Each row names its hold (`LAST_INCH_WHICH`): 11, 11 and 15 words, all inside the marked row.
  - Round 7's cases pin the mark once per row with and without a seat (my A1), two rows with two marks, "the record keeps …" (A3), and no act for 0 people (A5).
- **Carried, as the brief says:** A2 (pin.py and frames) and A4 (the opening seal's actor is the machine while the small line says "opened by ‹seat›"). The new sentence's "A named seat opened …" sits on the same fact.

## Close
- **W:** HEAD `f9948b286…`; porcelain unchanged.
- **Containers:** `0`.
- **Export:** deleted with its `node_modules`, and the tar too (`rm exit=0`).
- **Left in `<S>/5084/r5/`:** pristine copies, `vitest-whole.log`, and the E1, E2, L1 and L2 logs. Scripts are in `<S>/5084/scripts/`.

## BLOCKING
**None.**

## Advisory
- **A1. The DRAFT sentence is 12 words, and two records say "Eleven words".**
  - "A named seat opened this person’s last inch and gave the reason." counts 12 by whitespace tokens and 12 by letter-words (A·named·seat·opened·this·person’s·last·inch·and·gave·the·reason).
  - The claim stands at `exchange/SHEET-DRAFTS.md` (the new section, "Eleven words.", the line addressed to his paste) and `exchange/CHECKER_CHANGES.md:1066`. The maker's report says "11/11", and the brief relayed 11.
  - No bar is crossed. But this campaign's records doors refuse a wrong count, and both files are append-only. **Correct it before landing with a dated line in each.**
- **A2. The `BUILD_AUTHORED` law cannot see a ratified sentence declared DRAFT** (L2 survives every test).
  - Add to `test_the_sentences_that_are_NOT_his_are_named_as_such` that a declared key carries no ratification cite (no `A35-RAT …`/`L…` in its block).
  - Or make the vitest no-mark case loop over all three ratified reasons.
  - This is a checker change, so it needs a register entry.
- **A3. Stale "nothing is build-authored" claims beside the new truth.**
  - DESIGN.md §11-A20's last column still ends "the `BUILD_AUTHORED` set is deleted, not emptied … no longer a sentence anywhere on the console that is not his."
  - `Escalations.tsx`'s WHY comment (`:329-340`) still says "so nothing here is build-authored any more." The round-8 comment right beneath contradicts it.
  - `test_console_lexicon.py`'s `build_authored` docstring still says "It is gone".
  - `lexicon.ts`'s header shows the cure: a dated line ("true of 2026-08-14 and false from here"). One such line in A20 follows the in-place precedent the counts already use. Whether it is the hand's line or his (canon text, ruling 236) is the hand's call.
- **A4. For his lock and the frames:** carry the sentence as rendered (`’`, capital "A"), name the ruling's straight `'` beside it as SHEET-DRAFTS does, and render one escalation row with `opened_on_request` under its mark. Round 7's three which-hold sentences are also DRAFT under the row's mark and belong in the same frames.

## Could not verify
- **Nothing was rendered in a browser.** Phone-width order and contrast are read from the DOM order and the stylesheet, not measured.
- **Backend runs** (migration 0129, the apply-harness probe, AC-15, the witnesses) are the maker's and the other doors' lanes; I read only what the face depends on.
- **The ratified sheets are walled.** I cannot see the glyph his sheet uses for the two ratified apostrophes; the convention is read from `lexicon.ts`.
- **Doors 5060 and 5061 on this tip** I have not seen.
- **Token cost** was not measured.
- **Walls and slips, disclosed:**
  - No walled path was opened; the export excluded all three (count 0).
  - I read the rulings file and SHEET-DRAFTS (the hand's and the branch's records, not walled), and wrote nothing outside `<S>/5084/`.
  - The harness refused nothing. No `cd` in any chain, no `&`, no shell variable named `path`.

SAFE
