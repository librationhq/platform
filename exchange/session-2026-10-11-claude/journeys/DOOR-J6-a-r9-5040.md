*Saved verbatim by the orchestrating hand from door 5040's round-9 SubagentHandback message (the ordinary door over J6's round 10: SAFE, no advisory; its round-8 A1 cured by the note quoting each door's own line; the presence assertion red at :956 with the row rendering nothing, the pre-hold sabotage re-driven and the note's account of it confirmed, green 389/389, build 0; the note append-only and true; the guard over 28 lines []; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:19 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. J6 is fully doored at 07cbe0da2; the hand pushes the branch as its backup.*

# DOOR 5040, round 9: the ordinary door over J6's round 10 (`claude/j6-recut3-4956`, `0b219cdfe..07cbe0da2`)

Worker 5040, report-only. I built none of J6. I made no edit, commit, push or fetch in W, H or any other repository, and used no `gh`.

**Verdict: SAFE.** My round-8 A1 is cured, the new presence assertion bites exactly where the maker says, every sentence of the note checks against the bytes, and I have no advisory.

## Opening and close (measured)

- **Clock (`date`, IST):** started Wed Oct 14 03:14:53, finished 03:18:36.
- **W:** `/Users/deepankerseth/Work/.libration-platform-worktrees/j6-recut2-4956`, branch `claude/j6-recut3-4956`.
  - HEAD `07cbe0da2bcccdad282adb5672b4c4f576316bf9` at the start and at the close.
  - `git status --porcelain | wc -l` → `0` both times; `--ignored` shows only `!! web/node_modules/`.
- **Containers named 5040:** `0` at the start and at the close. No Python ran.
- **Load (`uptime`, 1-minute):** 5.47 at the start, 4.57 at the close. It never rose above 10, so no wait was needed.
- **Export:** under `<S>/5040/r9/`.
  - Made with `git archive 07cbe0da2` excluding `:!sheets :!exchange/founder-lane :!exchange/sealed-lane :!*DOSSIER* :!crucible/ANSWERS*` and `.env`; the tar listing holds 0 walled names.
  - I kept a pristine copy and a working copy. After each sabotage I restored the file and checked it with `cmp` (exit 0). The tree then compared equal to pristine, leaving out `node_modules` and the build output.
  - All of `r9/` is deleted (`ls` → "No such file or directory").
- **Walls:** I opened no walled path.

## 1. My round-8 A1: cured

The round-10 note quotes each door's own figure, with its line.

**Door 5040, over the whole suite.**
- `DOOR-J6-a-r7-5040.md:70` is the table row `` | `!smsOnly` | H-1 and J6-H10, **not H-2** | — | `2 failed \| 386 passed (388)` | ``. The note quotes "H-1 and J6-H10, **not H-2**" and `2 failed \| 386 passed (388)`.
- `:127` contains "Dropping `!smsOnly` fails H-1 and J6-H10, not H-2 (`2 failed | 386 passed (388)`)."; that string occurs once in the file (`grep -c -F` → 1).

**Door 5041, over `Holds.test.tsx` alone.** `DOOR-J6-b-r7-5041.md:59` contains "Holds web tests: `Tests  2 failed | 46 passed (48)`. **H-1 and J6-H10** failed; **H-2 stayed green**." (`grep -c -F` → 1).

**The rest of the correction.**
- It points back to line 1474. Line 1474 is indeed the round-9 sentence crediting both doors with `2 failed | 386 passed (388)`.
- It says the two failures are the same and the counts differ.
- It names the hand's brief as the error's source, and says the maker's round-9 report repeats the error. That report does say "(both doors: `2 failed | 386 passed (388)`)".

## 2. The J6-H13 presence assertion

**The bytes.**
- `Holds.test.tsx:950-953` is a dated comment.
- `:954-956` is `expect(queryAllByText(/^A named human recorded an attempt to reach this person\. /)).toHaveLength(1)`.
- `:957` is the unchanged absence assertion.

**The cited source lines are correct.**
- `Holds.tsx:445` is `{smsOnly ? (`.
- `:458-459` are `{releasable` / `? ATTEMPT_RECORDED`.
- `:211` is `const RELEASABLE_OVERLAY = 'contact_attempted'`.
- `:403-405` define `ATTEMPT_RECORDED`, which opens "A named human recorded an attempt to reach this person."

**Runs, in my export.** Each was taken after a load reading of 10 or below:

| Run | Load at launch | Result |
|---|---|---|
| `npm --prefix <export>/web test`, whole | 4.88 | `Test Files  11 passed (11)` / `Tests  389 passed (389)`, exit 0; J6-H13 ✓ |
| Red: `OverlayRow`'s `return (` → `return null && (` | 4.56 | `Tests  24 failed \| 365 passed (389)`, exit 1 |
| `npm --prefix <export>/web run build` (restored tree) | 4.84 | `✓ 117 modules transformed.` / `✓ built in 405ms`, exit 0 |

**Under the red,** J6-H13 fails with `AssertionError: expected [] to have a length of 1 but got +0`, at `❯ src/console/Holds.test.tsx:956:8`. Line 956 is the presence assertion's `.toHaveLength(1)`, so the absence assertion is never reached. This matches the maker exactly, and I restored the file (`cmp` exit 0).

**The pre-hold sabotage, re-driven to check the note's account of it.**
- The sabotage: `{data && overlayHolds && false && (`.
- Result: `Tests  24 failed | 365 passed (389)`.
- J6-H13 sits in the group failing with `AssertionError: expected null to be truthy` at `❯ src/console/Holds.test.tsx:113:54`. That line is `withActs`'s `waitFor` on `.esccard`, so J6-H13 failed before any assertion of its own ran.
- The note says exactly this, and is right that this sabotage cannot show the presence assertion's bite.
- Restored (`cmp` exit 0).

## 3. The note: append-only and true

- **Append-only.** The register goes from 1487 to 1508 lines. Its first 1487 lines are byte-identical to `0b219cdfe`'s (`cmp` exit 0).
- **One hunk.** The register's single hunk is `@@ -1487,0 +1488,21 @@`, 21 additions and 0 deletions. The note spans 1488–1508, as stated.
- **True against the bytes:**
  - The round-8 doors were each SAFE: the last line of `DOOR-J6-a-r8-5040.md`, `-b-r8-5041.md` and `-c-r8-5042.md` is `SAFE`.
  - The correction (§1) holds.
  - The cure's line ranges and source lines (§2) hold.
  - The red's count and its failure at `:956`, and the pre-hold sabotage's account, match my runs.
  - "It changes nothing in `Holds.tsx` and nothing under `packages/`" holds (§5).
  - The revert line holds.

## 4. The person-data guard

I ran main `89416c7b7`'s `non_fictional_pii`, which is byte-equal to the tip's, over one `git diff --no-renames --text -U0 0b219cdfe..07cbe0da2 -- <path>` per path. It scanned 2 paths and **28** added lines (register 21, `Holds.test.tsx` 7). Per line `[]`, per file `[]`.

## 5. Nothing else moved

- `git diff --name-status 0b219cdfe 07cbe0da2` lists two files, both `M`: `exchange/CHECKER_CHANGES.md` (+21 −0) and `web/src/console/Holds.test.tsx` (+7 −0).
- `git diff --quiet 0b219cdfe 07cbe0da2 -- web/src/console/Holds.tsx packages/` → exit 0.
- No line carrying ⚑ or ⌁ is added or removed (`grep -c` → 0).

## BLOCKING

**None.**

## Advisory

**None.**

## Could not verify

- **The hand's brief.** Its own wording, which the note names as the error's source, is not in front of me. I verified the figures against the door reports, not the brief.
- **The maker's load readings** (4.35, 4.04, 7.11, 6.30) are the maker's. Mine are above.
- **Rendering.** Nothing was rendered in a browser.
- **The web suite in W.** It ran in my export of the same tip bytes, not in W.

SAFE
