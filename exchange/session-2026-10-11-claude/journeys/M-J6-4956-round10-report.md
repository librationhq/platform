*Saved verbatim by the orchestrating hand from maker 4956's round-10 SubagentHandback message (J6: the dated register line giving each round-7 door its own figure, naming the hand's brief as the source; the J6-H13 presence assertion on W-2's first sentence, red when the row renders nothing and green restored at 389/389; tip 07cbe0da2, not pushed; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:14 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The three round-8 doors read the delta next.*

MAKER 4956, J6, round 10: both cures are committed as `07cbe0da2bcccdad282adb5672b4c4f576316bf9` on `claude/j6-recut3-4956`, porcelain 0. J6-H13 now fails at its new presence assertion when the row renders nothing, and the whole suite is green at 389/389 with the build passing.

Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/j6-recut2-4956`. Nothing pushed, no fetch, no `gh`, nothing written in H. No container named 4956 is left.

**Change 1: the register (`exchange/CHECKER_CHANGES.md`, +21 −0, hunk `@@ -1487,0 +1488,21 @@`)**
- Before: the round-9 note at line 1474 says "doors 5040 and 5041 each measured `2 failed | 386 passed (388)`".
- After: a dated round-10 note at lines 1488–1508 points back to line 1474. It gives each door its own figure, quoted from the lines printed with `sed -n`:
  - door 5040, whole suite: `DOOR-J6-a-r7-5040.md:70` (H-1 and J6-H10, not H-2, `2 failed | 386 passed (388)`) and `:127`;
  - door 5041, `Holds.test.tsx` alone: `DOOR-J6-b-r7-5041.md:59`, `Tests  2 failed | 46 passed (48)`.
- It names the source as your brief, which relayed one figure as both doors'. My round-9 report repeated it.
- The same note also records cure 2, the runs below, the doors owed and the revert line.

**Change 2: J6-H13 (`web/src/console/Holds.test.tsx`, +7 −0, hunk `@@ -949,0 +950,7 @@`)**
- Before: J6-H13 held only the absence assertion, at `:950`.
- After: a dated comment at `:950-953`, then the presence assertion at `:954-956`:
  ```
  expect(queryAllByText(
    /^A named human recorded an attempt to reach this person\. /))
    .toHaveLength(1)
  ```
  The unchanged absence assertion is now at `:957`.
- Why this sentence: it is W-2's first sentence, which the code renders for this exact state.
  - The texted branch of `OverlayRow` opens at `Holds.tsx:445` (`{smsOnly ? (`).
  - At `:458-459` it renders `{releasable` / `? ATTEMPT_RECORDED`.
  - `releasable` is `overlay === RELEASABLE_OVERLAY`, and `RELEASABLE_OVERLAY = 'contact_attempted'` is at `:211`.
  - `ATTEMPT_RECORDED` is defined at `:403-405`.
- `Holds.tsx` and `packages/` are untouched: `git diff --stat 0b219cdfe HEAD -- packages/ web/src/console/Holds.tsx` prints nothing.

**Runs** (after "heavy ok"; `uptime` read before each)

1. Red: `OverlayRow` renders nothing inside its card (`  return (` → `  return null && (`). Load ` 3:11 … load averages: 4.04 5.49 8.34`.
   ```
    × src/console/Holds.test.tsx > a texted card at contact_attempted with the attempt open > J6-H13 carries no mark 3ms
    Test Files  1 failed | 10 passed (11)
         Tests  24 failed | 365 passed (389)
    FAIL  src/console/Holds.test.tsx > a texted card at contact_attempted with the attempt open > J6-H13 carries no mark
       AssertionError: expected [] to have a length of 1 but got +0
       ❯ src/console/Holds.test.tsx:956:8
   restored True
   ```
   - It is the presence assertion that fails: `:956` is the `.toHaveLength(1)` of `:954-956`, and the absence assertion is never reached.
   - `git diff --quiet HEAD -- web/src/console/Holds.tsx` returned exit 0 after the restore.
2. Green, the whole suite. Load ` 3:12 … load averages: 7.11 6.14 8.44`.
   ```
    ✓ … J6-H13 carries no mark 5ms
    Test Files  11 passed (11)
         Tests  389 passed (389)
   exit=0
   ```
3. Build, `npm --prefix web run build`. Load ` 3:12 … load averages: 6.30 6.07 8.33`.
   ```
   ✓ 117 modules transformed.
   ✓ built in 115ms
   exit=0
   ```
   Its ignored `web/dist/` and `web/tsconfig.tsbuildinfo` were removed; `--ignored` shows only `web/node_modules/`.

**The red run before the hold.** At 02:45, before I read the hold, I ran a red with the overlay card itself removed. It cannot count for the new assertion, because J6-H13 failed inside `withActs`'s wait for `.esccard` before reaching any of its own assertions. The note records this.

**Bytes are the ones that ran.** The test file's blob when the runs used it (`33e459093…`) equals `HEAD:`'s.

**Per-file diff, `0b219cdfe..07cbe0da2`**

| File | +/− | sha256 (16 hex) |
|---|---|---|
| `exchange/CHECKER_CHANGES.md` | +21 −0 | `c44f422bac28dc7e` |
| `web/src/console/Holds.test.tsx` | +7 −0 | `c58cd7cdf4b867f5` |

**Doors owed:** 5040, 5041 and 5042 over `0b219cdfe..07cbe0da2`. Door 5042 reads first, on the pin (THE_HANDOFF §4.8b).

**Revert:** `git revert 07cbe0da2` (not run). It undoes the cure and the note together; round 9 then reverts as its note says.

Tip (not pushed): `07cbe0da2bcccdad282adb5672b4c4f576316bf9`, porcelain 0.
