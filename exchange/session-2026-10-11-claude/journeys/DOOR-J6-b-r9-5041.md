*Saved verbatim by the orchestrating hand from door 5041's round-9 SubagentHandback message (rulings 64(b)/89/235 and 123 over J6's round 10: SAFE, no advisory; its round-8 A1 cured exactly by an append-only note quoting each door's own line; the presence assertion red at :956 with the row rendering nothing and the absence assertion red at :957 with the term dropped, both green restored at 389/389; ruling 123 not engaged; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:18 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5041, round 9: ruling 64(b)/89/235/123 re-read of J6 round 10 (`claude/j6-recut3-4956`, `0b219cdfe..07cbe0da2`)

Worker 5041. I built none of this and worked report-only. Nothing was written in H or W; there was no fetch and no `gh`. Writes went only under `<S>/5041/r9/`, now deleted.

## Opening (measured)

- **Clock** (`date`): opened Wed Oct 14 03:14:52 IST 2026, closed 03:17:52 IST.
- **W** (`j6-recut2-4956`): HEAD `07cbe0da2bcccdad282adb5672b4c4f576316bf9` at the opening and at the close.
  - `git status --porcelain | wc -l` gave 0 both times; the only ignored path is `!! web/node_modules/`.
  - `git log 0b219cdfe..07cbe0da2` lists one commit.
  - Numstat: `exchange/CHECKER_CHANGES.md` 21/0 and `web/src/console/Holds.test.tsx` 7/0. Nothing else.
- **Load** (`uptime`, 1/5/15 min): 5.47 / 5.89 / 7.97 at the opening; under 10 before every run (quoted per run below); 4.18 / 5.15 / 7.26 at the close.
- **Export**:
  - `git archive 07cbe0da2 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'`.
  - A grep for walled paths in the tar listing counted 0. **No walled path was opened.**
  - All 1768 archived files were byte-equal to the export before deletion.
- **Containers named 5041**: 0 at the opening and at the close.
- **Read**: the maker's round-10 report, whole.

## (1) My round-8 A1, as cured: the round-10 note

- **Append-only**: `git diff -U0 0b219cdfe 07cbe0da2 -- exchange/CHECKER_CHANGES.md` is one hunk, `@@ -1487,0 +1488,21 @@`, at the end of the file (1487 → 1508 lines). The note is lines 1488–1508.
- **It points back to line 1474.** `sed -n 1474p` at the tip reads "… doors 5040 and 5041 each measured `2 failed | 386 passed (388)`. …". The note quotes exactly that.
- **Each door's figure, checked against `sed -n` of its line.** Every quotation is a verbatim substring of its source line (`True`, checked by script, and present in the note):
  - `DOOR-J6-b-r7-5041.md:59`: "Holds web tests: `Tests  2 failed | 46 passed (48)`. **H-1 and J6-H10** failed; **H-2 stayed green**.", attributed to door 5041, "over `Holds.test.tsx` alone". Exact.
  - `DOOR-J6-a-r7-5040.md:70`: "H-1 and J6-H10, **not H-2**" and `2 failed \| 386 passed (388)`, from the `!smsOnly` table row, attributed to door 5040, "over the whole web suite". Exact.
  - `DOOR-J6-a-r7-5040.md:127`: "Dropping `!smsOnly` fails H-1 and J6-H10, not H-2 (`2 failed | 386 passed (388)`)." Exact.
- **Complete.**
  - The only register lines carrying the joint figure are 1474 (the error, unedited) and 1492 (the note quoting it).
  - The note says the two failures are the same and the counts differ, and it names the hand's brief as the source and the maker's round-9 report as repeating it.
  - **The correction is exact and complete as far as the bytes go.** I could not verify the hand's brief itself (see Could not verify).

## (2) J6-H13's presence assertion

- At the tip, `Holds.test.tsx:950-953` is a dated comment and `:954-956` is `expect(queryAllByText(/^A named human recorded an attempt to reach this person\. /)).toHaveLength(1)`. The unchanged absence assertion is at `:957`.
- **Red: `OverlayRow` renders nothing.** I asserted line 419 is `function OverlayRow(` and changed its line 440 from `  return (` to `  return null && (`. Load before: `3:15 … load averages: 4.87 5.63 7.76`.
  - Whole web suite: `Test Files  1 failed | 10 passed (11)` / `Tests  24 failed | 365 passed (389)`.
  - J6-H13: `AssertionError: expected [] to have a length of 1 but got +0` at `❯ src/console/Holds.test.tsx:956:8`, the presence assertion's `.toHaveLength(1)`.
  - Restored: `cmp` against `git show 07cbe0da2:web/src/console/Holds.tsx` exits 0.
- **Green, restored.** Load before: `3:16 … 4.56 5.45 7.59`. Whole suite: `✓ … J6-H13 carries no mark 5ms` / `Test Files  11 passed (11)` / `Tests  389 passed (389)`, exit 0.
- **My round-8 sabotage again, `!smsOnly && ` dropped.** Load before: `3:17 … 5.17 5.50 7.50`.
  - `Test Files  1 failed | 10 passed (11)` / `Tests  3 failed | 386 passed (389)`: H-1, J6-H10 and J6-H13.
  - **J6-H13 fails on its absence assertion**: `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1` at `❯ src/console/Holds.test.tsx:957:49`. The presence assertion at `:954-956` passed, because the row rendered.
  - Restored, `cmp` 0.
- **Conclusion**: J6-H13 now distinguishes a row that is present and unmarked from a row that failed to render, and it still holds the `!smsOnly` term.

## (3) Ruling 123

- `git diff --name-only 0b219cdfe 07cbe0da2` names `exchange/CHECKER_CHANGES.md` and `web/src/console/Holds.test.tsx` only.
- Their intersection with the 14 bound files is `[]`. `tools/stranger_sources.json` is unchanged (`git diff --quiet` exit 0).
- `git diff --stat 0b219cdfe 07cbe0da2 -- packages/ tools/ web/src/console/Holds.tsx` prints nothing.
- **The delta re-binds nothing.**

RULING 123: not engaged (measured)

## (4) The person-data guard

The tip's `pii.py` over the delta's added lines: **28** lines in 2 files, per line `[]`, per file `[]`.

## BLOCKING

**None.**
- The figure is corrected exactly, by an append-only note that quotes each door's own line verbatim.
- J6-H13's presence assertion bites when the row renders nothing (red at `:956`), and its absence assertion still bites the `!smsOnly` drop (red at `:957`). Both are green restored at 389/389.
- Nothing is re-bound.

## Advisory

**None.**

## Could not verify

- **The hand's brief to the maker**, which the note names as the error's source. It is not in the branch, and I did not locate it.
- I have no CI (Python 3.12) evidence; the delta touches no Python.
- I did not run the maker's `npm run build`.
- The pin's wording belongs to door 5042.

SAFE
