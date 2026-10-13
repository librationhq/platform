*Saved verbatim by the orchestrating hand from maker 4956's round-9 SubagentHandback message (J6's landing round: the J6-H13 count-0 pin on a texted contact_attempted card with attempt_open true, red with the term dropped and green restored at 389/389; door 5042's dated comment line; the round-9 note correcting the round-7 red sentence; tip 0b219cdfe, not pushed; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:37 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's note: the brief said main's line 27 opens '**Ruling 267'; it opens '**267 — Item 48,' — the maker read the bytes and recorded the fact; the hand's literal was wrong. The three round-7 doors read the delta next.*

MAKER 4956, J6, round 9: both cures are in, in one commit, `0b219cdfead17cb69a2ae750c046067b79a3027a` on `claude/j6-recut3-4956`. The new pin fails with the `!smsOnly` term dropped and passes restored, the whole web suite is green at 389/389, and the web build exits 0. Porcelain is 0.

**Boundaries.** Before starting I confirmed W (`/Users/deepankerseth/Work/.libration-platform-worktrees/j6-recut2-4956`): HEAD `96c551829`, porcelain 0. Nothing pushed, no fetch, no `gh`, no `cd` in chains, nothing in H or EM-1's worktree. I read the three round-7 door reports in H whole and changed nothing there. No container named 4956 is left.

**Main's line 27 does not open `**Ruling 267`.**
- `git show 89416c7b7:exchange/RULINGS_2026-10-13.md | sed -n 27p` opens `**267 — Item 48,`. That is ruling 267's entry; the file opens every entry as `**NNN — `.
- So door 5040's A2 now resolves on main, but your literal check does not match.
- The file is not in this branch: `96c551829` lacks it. The cite at `Holds.tsx:431` and `Holds.test.tsx:897` will resolve here once the branch carries main's file.
- The round-9 note says all of this.

**Change 1: doors 5041's and 5040's A1 (`web/src/console/Holds.test.tsx`)**
- Before: no pin covered a texted card at `contact_attempted` with `attempt_open: true`. EM-1's `TEXTED` fixture (`:561-562`) leaves `attempt_open` unset, so dropping `!smsOnly` failed H-1 and J6-H10 but not H-2 (both doors: `2 failed | 386 passed (388)`).
- After: J6-H13 at `:941-952`, rendering `{ ...TEXTED('contact_attempted'), attempt_open: true }`, with one assertion: `expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)`. EM-1's fixture, H-1 and H-2 are untouched.

**Change 2: door 5042's A1 and 5040's A3 (`web/src/console/Holds.tsx`)**
- Before: EM-1's struck block (`:527-537`) was followed directly by J6's mark block (`:538-545`), with nothing in between explaining why the mark returns.
- After: four comment lines at `:544-547`, appended inside J6's block after its existing lines and before `<p className="exportnote">`. They read: "(2026-10-14, J6 round 9: the struck lines above speak of the texted row; on a web card this row still adds J6's unlocked words, so the mark returns for those states only — `showsUnlockedJ6Words`, above.)"
- EM-1's struck words are untouched.

**Change 3: the register (`exchange/CHECKER_CHANGES.md`), round-9 note, +27 −0, append-only**
- The two cures, with the red and green runs and their counts.
- The correction of the round-7 sentence "`!smsOnly` dropped is the replay's own condition (the red below)". The measured red is H-1 and J6-H10, 2 of 388. The three-failure red belonged to the old condition, where `attemptable` stood in for `attemptOpen`.
- Door 5040's A2 resolving on main, as above.
- That nothing else changed.

**Runs** (one per shell call; 1-minute load read before each)

R-1's gate held the host at 22.71 at 02:20 IST. I waited with a bounded until-loop and did not run anything until the load read 9.88 at 02:32.

Red, with `!smsOnly && ` dropped (load 9.97; restored byte for byte, `restored True`):
```
FAIL … H-1 at ENGAGED … AssertionError: expected 1 to be +0 // Object.is equality
FAIL … J6-H10 … AssertionError: expected [ <p class="exportnote"></p>, …(1) ] to have a length of 1 but got 2
FAIL … J6-H13 carries no mark  AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1
Test Files  1 failed | 10 passed (11)
Tests  3 failed | 386 passed (389)
```

Green, the whole web suite with the term restored (load 9.46). The same command is `npm --prefix web test`:
```
✓ … J6-H13 carries no mark 4ms
Test Files  11 passed (11)
Tests  389 passed (389)
exit=0
```
It was 388 before; J6-H13 is the one new case.

Web build, `npm --prefix web run build` (load 8.15):
```
✓ 117 modules transformed.
✓ built in 450ms
exit=0
```
Its ignored `web/dist/` and `web/tsconfig.tsbuildinfo` were removed afterwards, so `--ignored` shows only `web/node_modules/`.

**The runs used the committed bytes.** The two web files' blob ids at run time (`49099d650…`, `9fafa1974…`) equal `HEAD:`'s.

**Python untouched.** `git diff --stat 96c551829 HEAD -- packages/` prints nothing.

**Per-file diff over `96c551829..0b219cdfe`**

| File | +/− | sha256 (16 hex) |
|---|---|---|
| `exchange/CHECKER_CHANGES.md` | +27 −0 | `ed727109fd192728` |
| `web/src/console/Holds.test.tsx` | +13 −0 | `15490dc1778de053` |
| `web/src/console/Holds.tsx` | +4 −0 | `130e044cba5bcb2f` |

**Not done:** I did not run the person-data guard, `tsc` alone or any Python module, because the brief did not list them. The build runs `tsc -b` before `vite build`, and it exited 0.

**Doors owed:** 5040, 5041 and 5042 over `96c551829..0b219cdfe`. Door 5042 goes first, on the comment (THE_HANDOFF §4.8b).

**Revert:** `git revert 0b219cdfe` (not run). It undoes both cures and the note together; round 8 then reverts as its note says.

Tip (not pushed): `0b219cdfead17cb69a2ae750c046067b79a3027a`, porcelain 0.
