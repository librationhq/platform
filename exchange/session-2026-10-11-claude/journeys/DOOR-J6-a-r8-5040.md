*Saved verbatim by the orchestrating hand from door 5040's round-8 SubagentHandback message (the ordinary door over J6's landing round: SAFE; its A1, A2 and A3 cured or resolving; the suite 389/389 and the sabotage red 3 of 389 re-measured in its own export at load ≤ 10; the build 0; the note append-only and true but for one figure credited to door 5041 (A1, P3); the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:43 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's note: the mis-credited figure came from the hand's brief, as door 5041's round-8 report also found; the cure is a dated line in the maker's next round.*

# DOOR 5040, round 8: the ordinary door over J6's landing round (`claude/j6-recut3-4956`, `96c551829..0b219cdfe`)

Worker 5040, report-only. I built none of J6. I made no edit, commit, push or fetch in W, H or any other repository, and used no `gh`.

**Verdict: SAFE, no blocking finding.** All three of my round-7 advisories are cured or now resolve. The new pin is green at 389/389 and goes red with the `!smsOnly` term dropped, and the web build exits 0. The register note is append-only, and every sentence in it holds against the bytes except one figure it credits to door 5041 (A1, P3).

## Opening and close (measured)

- **Clock (`date`, IST):** started Wed Oct 14 02:38:15, finished 02:42:11.
- **W:** `/Users/deepankerseth/Work/.libration-platform-worktrees/j6-recut2-4956`, branch `claude/j6-recut3-4956`.
  - HEAD `0b219cdfead17cb69a2ae750c046067b79a3027a` at the start and at the close.
  - `git status --porcelain | wc -l` → `0` both times; `--ignored` shows only `!! web/node_modules/`.
- **Containers named 5040:** `0` at the start and at the close. I ran no Python module, so I started none.
- **Load (1-minute):** 21.50 at the start, 8.09 at the close.
- **Export:** under `<S>/5040/r8/`.
  - Made with `git archive 0b219cdfe` excluding `:!sheets :!exchange/founder-lane :!exchange/sealed-lane :!*DOSSIER* :!crucible/ANSWERS*` and `.env`; the tar listing holds 0 walled names.
  - I kept a pristine copy and a working copy. After the sabotage I restored the file and checked it with `cmp` (exit 0); the whole tree then compared equal (`diff -r -q -x node_modules` exit 0).
  - All of `r8/` is deleted, including `node_modules` and the build output (`ls` → "No such file or directory").
- **Walls:** I opened no walled path.

## 1. My A1 and A3: cured

**A1, the pin: J6-H13 at `Holds.test.tsx:941-952`.**
- It renders `{ ...TEXTED('contact_attempted'), attempt_open: true }`, a texted card at `contact_attempted` as the read actually serves it.
- It makes one assertion: `expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)`.
- EM-1's `TEXTED` fixture (`:561-562`, `sms_only: true` and no `attempt_open`), H-1 and H-2 are untouched. The test file is +13 −0.
- This is exactly the state the fixture left unexercised.

**A1, the note's corrected sentence.**
- It quotes the round-7 sentence verbatim: "`!smsOnly` dropped is the replay's own condition (the red below)". The round-7 note's "red below" is H-1, H-2 and J6-H10, `3 failed | 382 passed (385)`.
- It then gives the term's measured red: H-1 and J6-H10, 2 of 388, with H-2 green because of the fixture.
- It says why the three-failure red belonged to the old condition: there `attemptable` (`smsOnly || attemptOpen`) stood in for `attemptOpen`.
- All of that is true. The one inexact figure is A1 below.

**A3, the dated comment: `Holds.tsx:544-547`.**
- Four `//` comment lines inside J6's mark block, after its existing lines and before `<p className="exportnote">`.
- They read: "(2026-10-14, J6 round 9: the struck lines above speak of the texted row; on a web card this row still adds J6's unlocked words, so the mark returns for those states only — `showsUnlockedJ6Words`, above.)"
- EM-1's struck block (`:527-537`) is unchanged. `Holds.tsx` is +4 −0, all comment lines, so no code moved.

## 2. My A2 as recorded: true

- **On main.** `89416c7b7` exists locally and is the local `origin/main`. I did no fetch; it was already in the object store. It is "land: the rulings of 2026-10-13 join main — RULINGS-1 (#329)", and `659efeedd` is its ancestor (exit 0).
- **Line 27** of `exchange/RULINGS_2026-10-13.md` there opens `**267 — Item 48, the weekly lock.**`.
- **The note's description of the file holds.** It has 19 lines matching `^\*\*NNN — ` and none matching `^\*\*Ruling N`.
- **Not in the branch.** `0b219cdfe` lacks the file (`cat-file -e` exit 128). The cites at `Holds.tsx:431` and `Holds.test.tsx:897` therefore resolve on main and in the merged state.
- **The note states this exactly**, including "will resolve here once the branch carries main's file".

## 3. The runs (export of `0b219cdfe`)

Before each run I waited with a bounded loop (one reading every 20 s, at most 27 readings) until the 1-minute load was ≤ 10:

| Run | Load readings, then load at launch | Result |
|---|---|---|
| `npm --prefix <export>/web test`, whole | 13.65, 11.67, 9.77 → 9.31 | `Test Files  11 passed (11)` / `Tests  389 passed (389)`, exit 0; J6-H13 ✓, the one new case (388 → 389) |
| Sabotage: `!smsOnly && ` dropped, whole suite | 8.17 → 8.17 | `Tests  3 failed \| 386 passed (389)`, exit 1 (details below) |
| `npm --prefix <export>/web run build` (restored tree) | 9.95 → 9.95 | `✓ 117 modules transformed.` / `✓ built in 422ms`, exit 0 |

The three failures under the sabotage:
- H-1: `AssertionError: expected 1 to be +0 // Object.is equality`
- J6-H10: `AssertionError: expected [ <p class="exportnote"></p>, …(1) ] to have a length of 1 but got 2`
- J6-H13: `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1`

These are the maker's reds exactly. The sabotaged file was restored and checked with `cmp` (exit 0).

**No Python this round.** `git diff --stat 96c551829 0b219cdfe -- packages/` prints nothing.

## 4. The note: append-only and true

- **Append-only.** The register goes from 1460 to 1487 lines. Its first 1460 lines are byte-identical to `96c551829`'s (`cmp` exit 0). The diff is one hunk (`grep -c '^@@'` → 1) of 27 additions and 0 deletions.
- **True against the bytes, sentence by sentence:**
  - The three round-7 doors were each SAFE: the last line of `DOOR-J6-a-r7-5040.md`, `-b-r7-5041.md` and `-c-r7-5042.md` is `SAFE`.
  - J6-H13's line range, fixture and assertion match the file.
  - The red and the green match my reproductions.
  - The round-7 sentence and its red are quoted correctly, and the explanation of the old condition is correct.
  - Cure 2's line ranges (`:544-547` and `:527-537`) are correct.
  - Main `89416c7b7` and line 27 are as stated.
  - "Nothing else changed" holds (§6).
- **One exception:** "doors 5040 and 5041 each measured `2 failed | 386 passed (388)`" (A1).

## 5. The person-data guard

I ran main `89416c7b7`'s `non_fictional_pii`, which is byte-equal to the tip's, over one `git diff --no-renames --text -U0 96c551829..0b219cdfe -- <path>` per path. It scanned 3 paths and **44** added lines (register 27, `Holds.test.tsx` 13, `Holds.tsx` 4). Per line `[]`, per file `[]` on every path.

## 6. Nothing else moved

- `git diff --name-status 96c551829 0b219cdfe` lists exactly three files, all `M`: `exchange/CHECKER_CHANGES.md` (+27 −0), `web/src/console/Holds.test.tsx` (+13 −0) and `web/src/console/Holds.tsx` (+4 −0).
- Nothing under `packages/` changed.
- No line carrying ⚑ or ⌁ is added or removed (`grep -c` → 0).

## BLOCKING

**None.**

## Advisory

- **A1. The note credits door 5041 with a figure it did not measure (records, P3).**
  - The note, and the maker's report, say "doors 5040 and 5041 each measured `2 failed | 386 passed (388)`".
  - Mine was that whole-suite figure.
  - Door 5041's round-7 report records `Tests  2 failed | 46 passed (48)` (`DOOR-J6-b-r7-5041.md:59`). That is `Holds.test.tsx` alone: the same two failures, H-1 and J6-H10, over a different count.
  - The finding is the same; the figure is not 5041's. A dated line can give each door's own figure.

## Could not verify

- **The maker's own load readings** (22.71, 9.88, 9.97, 9.46, 8.15) are the maker's. I give my own.
- **Rendering.** Nothing was rendered in a browser.
- **The web suite in W.** It ran in my export of the same tip bytes, not in W.

SAFE
