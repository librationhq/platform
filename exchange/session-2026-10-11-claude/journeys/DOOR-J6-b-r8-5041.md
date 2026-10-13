*Saved verbatim by the orchestrating hand from door 5041's round-8 SubagentHandback message (rulings 64(b)/89/235 and 123 over J6's landing round: SAFE; its A1 cured and re-measured — red 3 of 389 with the term dropped, green 389/389; ruling 123 not engaged; one advisory, A1, a figure in the round-9 note attributed to both doors that only door 5040 recorded; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:42 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's note: the mis-attribution came from the hand's brief to the maker ('both doors: 2 failed | 386 passed (388)'), which relayed door 5040's figure as both doors' — the figure was the hand's summary, not copied from door 5041's report, whose :59 reads '2 failed | 46 passed (48)'; the cure is a dated line in the register pointing back, in the maker's next round.*

# DOOR 5041, round 8: ruling 64(b)/89/235/123 re-read of J6's landing round (`claude/j6-recut3-4956`, `96c551829..0b219cdfe`)

Worker 5041. I built none of this and worked report-only. Nothing was written in H or W; there was no fetch and no `gh`. Writes went only under `<S>/5041/r8/`, now deleted.

## Opening (measured)

- **Clock** (`date`): opened Wed Oct 14 02:38:15 IST 2026, closed 02:41:39 IST.
- **W** (`j6-recut2-4956`, branch `claude/j6-recut3-4956`): HEAD `0b219cdfead17cb69a2ae750c046067b79a3027a` at the opening and at the close.
  - `git status --porcelain | wc -l` gave 0 both times; the only ignored path is `!! web/node_modules/`.
  - `git log 96c551829..0b219cdfe` lists one commit, `0b219cdfe`.
  - Numstat: `exchange/CHECKER_CHANGES.md` 27/0, `web/src/console/Holds.test.tsx` 13/0, `web/src/console/Holds.tsx` 4/0.
  - `git diff --stat 96c551829 0b219cdfe -- packages/ tools/` prints nothing.
- **Load** (`uptime`, 1/5/15 min):
  - at the opening 21.50 / 18.40 / 16.86;
  - 14.23 after `npm ci`;
  - 9.77 at the end of my bounded wait at 02:40:01;
  - at the close 9.96 / 13.90 / 15.24.
- **Export**:
  - `git archive 0b219cdfe -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'`.
  - A grep for walled paths in the tar listing counted 0. **No walled path was opened.**
  - All 1768 archived files were byte-equal to the export before deletion.
- **Containers named 5041**: 0 at the opening and at the close.
- **Read**: the maker's round-9 report, whole.

## (1) My A1, as cured: J6-H13

- At the tip, `Holds.test.tsx:941-952` is J6-H13, exactly as briefed. It renders `{ ...TEXTED('contact_attempted'), attempt_open: true } as CardHolds` and asserts `expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)`.
- **EM-1's `TEXTED` fixture is untouched**: `:561-562` is byte-identical between `96c551829` and the tip (`diff` exit 0).
- **Red**, in my export with `!smsOnly && ` dropped from `showsUnlockedJ6Words`, the whole web suite at a 1-minute load of 9.31:
  - `Test Files  1 failed | 10 passed (11)` / `Tests  3 failed | 386 passed (389)`.
  - The failures are H-1 (`AssertionError: expected 1 to be +0 // Object.is equality`), J6-H10 (`AssertionError: expected [ <p class="exportnote"></p>, …(1) ] to have a length of 1 but got 2`) and J6-H13 (`AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1`).
  - Then restored: `cmp` against `git show 0b219cdfe:web/src/console/Holds.tsx` exits 0.
- **Green**, the whole web suite at a load of 8.17: `✓ … J6-H13 carries no mark` / `Test Files  11 passed (11)` / `Tests  389 passed (389)`.
- **Conclusion**: the cure measures the state my A1 named (texted, `contact_attempted`, `attempt_open` true, the read's shape), and the `!smsOnly` term is now held at both overlays.

## (2) The round-9 note

- **Append-only**: `git diff -U0 96c551829 0b219cdfe -- exchange/CHECKER_CHANGES.md` is one hunk, `@@ -1460,0 +1461,27 @@`, at the end of the file (1460 → 1487 lines), 27/0.
- **The corrected sentence names the round-7 sentence it corrects.**
  - At `96c551829`, register line 1399 reads "`!smsOnly` dropped is the replay's own condition (the red below)".
  - The red below it, at line 1400, is the old-condition red: "H-1 …; H-2 …; J6-H10 …; `Tests  3 failed | 382 passed (385)`".
  - The note's account is true against the bytes: the term's own red is H-1 and J6-H10, and the three-failure red belonged to the old condition, where `attemptable` stood in for `attemptOpen`.
- **Door 5040's A2 sentence is true.**
  - `git show 89416c7b7:exchange/RULINGS_2026-10-13.md | sed -n 27p` opens `**267 — Item 48,`.
  - The file is absent from both `96c551829` and `0b219cdfe` (`git cat-file -e` exits 128 for each).
  - The tip's `Holds.tsx:431` and `Holds.test.tsx:897` both cite `exchange/RULINGS_2026-10-13.md:27`, which resolves on main and will resolve here once the branch carries main's file.
- **One figure is mis-attributed (A1 below).** The note says "doors 5040 and 5041 each measured `2 failed | 386 passed (388)`". My round-7 report recorded the same two failures but over the Holds file alone: `Tests  2 failed | 46 passed (48)` (`DOOR-J6-b-r7-5041.md:59`). Only door 5040 recorded `2 failed | 386 passed (388)` (`DOOR-J6-a-r7-5040.md:70`, `:127`). The maker's report repeats it ("both doors").

## (3) Ruling 123

- The delta touches three files: the register, `Holds.test.tsx` and `Holds.tsx`.
- None of them is among `tools/stranger_sources.json`'s 14 bound files: those are Python tests, `tools/stranger.py` and `verifier/verify_libration_export.py`. The json is not in the delta, and `packages/` and `tools/` are untouched.
- **The delta re-binds nothing**, and none of its files is a SEALED path.

RULING 123: not engaged (measured)

## (4) The comment, and EM-1's struck block

- `Holds.tsx:544-547` at the tip consists of four `//` line comments inside `{showsUnlockedJ6Words && ( … )}`, before `<p className="exportnote">`. They are part of the JSX expression's source, not rendered text. **No person reads them.**
- **EM-1's struck block `:527-537` is byte-identical** between `96c551829` and the tip (`diff` exit 0). The only hunk in `Holds.tsx` is `@@ -543,0 +544,4 @@`.

Also run: the person-data guard (the tip's `pii.py`) over the delta's added lines found **44** lines in 3 files, per line `[]` and per file `[]`.

## BLOCKING

**None.**
- My A1 is cured by J6-H13, red with the term dropped (3 of 389) and green restored (389 of 389), both measured by me.
- The register is append-only, and its corrections are true against the bytes.
- The delta re-binds nothing, and the comment is a comment.

## Advisory

- **A1. A figure in the round-9 note is attributed to me that I did not record.**
  - The note says doors 5040 and 5041 "each measured `2 failed | 386 passed (388)`". I measured the same two failures (H-1 and J6-H10, not H-2) over the Holds file alone, `2 failed | 46 passed (48)`. The 388-count figure is door 5040's.
  - This is a records error (§3.18: figures copied, never summarised), not a behaviour finding. A dated line pointing back to it cures it.

## Could not verify

- I have no CI (Python 3.12) evidence. I ran no Python module, because none was in the charge and the Python is unchanged.
- I did not run the maker's `npm run build`.
- The comment's wording belongs to door 5042.

SAFE
