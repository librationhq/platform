*Saved verbatim by the orchestrating hand from door 5042's round-9 SubagentHandback message (the ruling-147 design door on J6's round 10, read first under §4.8b: SAFE, nothing blocking; its round-8 A1 cured — W-2's first sentence the right presence for the texted contact_attempted row, the pin re-driven to fail at :956 with the row rendering nothing; A1 carried, the two shared strings for his lock list; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:17 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5042, round 9: the ruling-147 design door on J6's pin, read first under §4.8b (`claude/j6-recut3-4956`, `0b219cdfe..07cbe0da2`)

Worker 5042. Report-only. I built none of this. I wrote nothing in W or H; my writes were under `<S>/5042/r9/` only. I made no commit, push or git fetch, ran no `gh`, and started no container.

**Verdict: SAFE, nothing blocking.**
- **My round-8 A1 is cured.** J6-H13 now asserts the texted row's own sentence before it asserts the mark is absent.
- **The new assertion bites on its own.** I re-drove the maker's red: with `OverlayRow` rendering nothing, J6-H13 fails at `:956`, the presence assertion.
- **The register note is accurate and append-only.**
- **My A2 is unchanged, and nothing else moved.**

## Opening, measured

- **Clock** (`date`): started Wed Oct 14 03:14:45 IST 2026, closed 03:16:12 IST.
- **Load** (`uptime`, 1 / 5 / 15 min): 5.63 / 5.94 / 8.01 at the start, then 4.40 before `npm ci`, 4.88 before the red run, 5.05 before the green run, and 4.49 at the close. It was at or below 10 before every run.
- **W** (the `j6-recut2-4956` worktree):
  - HEAD `07cbe0da2bcccdad282adb5672b4c4f576316bf9` at the start and at the close.
  - `GIT_OPTIONAL_LOCKS=0 git status --porcelain --ignored` printed only `!! web/node_modules/` both times.
  - 0 containers named 5042 (pipestatus `0 1`).
- **What I read:** the maker's round-10 report, whole; the round-10 diff; the source lines the maker cites; and the register's round-10 note (`:1488-1508`).
- **The export:**
  - `git archive 07cbe0da2 -- web` only, so no walled path is in it.
  - `npm ci` exit 0, a registry read.
  - Deleted with its tar (`rm` exit 0 each). Left in `<S>/5042/r9/`: `scripts/empty_row.py` and `logs/`.
- **Walls:** no walled path was opened, and I read no PNG.

## 1. My round-8 A1: is W-2's first sentence the right presence?

**The source chain, read at `07cbe0da2`:**
- `:211` reads `const RELEASABLE_OVERLAY = 'contact_attempted'`, and `releasable = overlay === RELEASABLE_OVERLAY` in `OverlayRow`.
- `:445` opens the texted branch: `{smsOnly ? (`.
- `:458-459` render `{releasable` / `? ATTEMPT_RECORDED`. The other arm is W-1, for `engaged`.
- `:403-405` define `ATTEMPT_RECORDED`, W-2: "A named human recorded an attempt to reach this person. A named human confirms the person reached the emergency channel — or records another attempt."

**Exactly this state, on this row.**
- On the texted row, W-2 renders at `contact_attempted` and at no other overlay: `engaged` renders W-1.
- `grep` finds `ATTEMPT_RECORDED` used at `:459` (the texted branch) and at `:486`, the web branch at `contact_attempted` with an attempt open. That second use is a different card's state, and J6-H13's payload is texted (`sms_only` true), so only `:459` can render here.
- W-2 is a seated sentence (ruling 267), so asserting it asserts the very row whose unmarked state the pin exists to hold. It is the right presence for this state.

**The assertion's shape.**
- `queryAllByText(/^A named human recorded an attempt to reach this person\. /)` must have length 1.
- The regex is anchored at the start, and the trailing space after the full stop requires W-2's second sentence to follow, so it matches the one `.escmeta` element carrying W-2.
- The dated comment at `:950-953` names its source (`Holds.tsx:459`, `ATTEMPT_RECORDED` at `:403`) and its purpose: "the absence below cannot pass on a row that failed to render". That is accurate.

**The pin now stands alone, re-driven.**
- **The sabotage:** in a web-only export, `scripts/empty_row.py` changed `OverlayRow`'s own `  return (` to `  return null && (`. It checks that the `return` belongs to `OverlayRow`, so the card wrapper still renders.
- **J6-H13 alone, `-t 'J6-H13'`:** `× … J6-H13 carries no mark`, `AssertionError: expected [] to have a length of 1 but got +0`, at `src/console/Holds.test.tsx:956:8`, `Tests  1 failed | 48 skipped (49)`. Line `:956` is the presence assertion's `.toHaveLength(1)`, so the absence assertion is never reached. This matches the maker's red.
- **The restore:** the file is `cmp`-equal to the tip's blob (exit 0).
- **The green:** `Holds.test.tsx` alone gives `Tests  49 passed (49)`, with J6-H13 `✓`.

**The earlier sabotage was rightly set aside.** It removed the whole overlay card, so J6-H13 failed inside `withActs`'s wait for `.esccard` before any assertion of its own. The maker disclosed it as unable to show the new assertion's bite, and the note records it that way.

## 2. The register's round-10 note (`exchange/CHECKER_CHANGES.md:1488-1508`)

- **Append-only:** the diff's only hunk is `@@ -1485,3 +1485,24 @@`, with no `-` lines. The stat is `+21`.
- **On my A1** ("Cure, door 5042's round-8 A1: J6-H13 gains one presence assertion"):
  - It quotes the assertion as committed.
  - It places the comment at `:950-956` and the absence assertion at `:957`.
  - It cites the source lines `:445`, `:458-459`, `:211` and `:403-405`, each as I read them above.
  - It says `Holds.tsx` and `packages/` are untouched, which I confirm in §4.
- **On the runs:**
  - The set-aside red is described as "a red that cannot count", with its reason.
  - The counting red (`Tests  24 failed | 365 passed (389)`, J6-H13 at `:956:8`) matches mine in its failing line and message. My run was J6-H13 alone, so my counts differ by construction.
  - The green (`389 passed (389)`) and the build (exit 0) are the maker's claims. I ran `Holds.test.tsx` alone, not the whole suite.
- **The correction** gives door 5040's figure (whole suite, `2 failed | 386 passed (388)`) and door 5041's (`Holds.test.tsx` alone, `2 failed | 46 passed (48)`) their own lines. It names the hand's brief as the source of the shared figure. That is not my finding to judge, and the note's citations are to those doors' reports.

## 3. My A2: unchanged

The round-10 change is a texted-state test and a register note. No web row's words or mark moved. Two strings still render under the mark on web rows: WEB_REACH's third sentence (word for word W-1's third) and W-2 reused as is. Both should be named in their web context on his next lock list.

## 4. Nothing else moved

- `git diff --stat 0b219cdfe 07cbe0da2` gives two files, 28 insertions: `exchange/CHECKER_CHANGES.md` +21 and `web/src/console/Holds.test.tsx` +7.
- The same stat over `packages web/src/console/Holds.tsx tools db evals scripts verifier` prints nothing.

## BLOCKING

**None.**

## Advisory

- **A1. Carried, unchanged:** the two shared strings on web rows (§3) belong on his next lock list in their web context, so that the mark comes off them there by his word.

## Could not verify

- **The whole web suite and the build at this tip:** I ran `Holds.test.tsx` only (49 of 49) plus the targeted red. The maker's `389 passed (389)` and its build exit 0 are its claims.
- **The figures in the correction's door citations:** I did not open `DOOR-J6-a-r7-5040.md` or `DOOR-J6-b-r7-5041.md` this round, so those figures are not re-checked by me.
- **The ratified sheets** are walled.

SAFE
