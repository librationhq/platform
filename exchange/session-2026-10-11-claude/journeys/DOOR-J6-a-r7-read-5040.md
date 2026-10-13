*Saved verbatim by the orchestrating hand from door 5040's round-7 interim SubagentHandback message (DOOR-J6-a round 7, the read before the two long modules, held while RULINGS-1's gate holds the host; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:48 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The full round-7 report follows in its own file after the hand's heavy-ok word.*

# READ — awaiting heavy ok

# DOOR 5040, round 7 (interim): the ordinary door over J6 at `96c551829` (`claude/j6-recut3-4956`, delta `dc0adf8ee..96c551829`)

**Interim result: no blocking finding so far, three advisories.** Everything the mandate asks for is done except `test_overlay_release` and `test_governed_handoff`, which I am holding for your `heavy ok`.

Worker 5040, report-only. I built none of J6. I made no edit, commit, push or fetch in W, H or any other repository, and ran no `gh`.

## Opening, and the state at this interim (measured)

- **Clock (`date`, IST):** started Tue Oct 13 21:30:51; interim at 21:47:03.
- **W:** `/Users/deepankerseth/Work/.libration-platform-worktrees/j6-recut2-4956`, branch `claude/j6-recut3-4956`.
  - HEAD `96c5518296a07546927ff3a469517e323ac5f622` at the start and at the interim.
  - `git status --porcelain | wc -l` → `0` both times; `--ignored` shows only `!! web/node_modules/`.
- **Containers named 5040:** `0` at the start and at the interim. `test_stale_clock` leaked my `spine-intake-test-pg-5040`; I removed it by name with `docker rm -f -v` (exit 0) and recounted `0`.
- **Load (1-minute):** 32.35 at the start, 6.80 at the interim.
- **Export:** under `<scratchpad>/5040/r7/`.
  - Made with `git archive 96c551829` excluding `:!sheets :!exchange/founder-lane :!exchange/sealed-lane :!*DOSSIER* :!crucible/ANSWERS*` and `.env`; the tar listing holds 0 walled names.
  - Three copies: pristine, working, and an indexed copy (`git init` plus `git add -A` in scratch, 1768 files, 0 walled, never committed).
  - After every sabotage I restored the file and checked it with `cmp` (exit 0). `diff -r -q -x node_modules` of working against pristine exits 0.
  - **The export stays in place for the two held modules.**
- **Walls:** I opened no walled path.
- **Slip:** one read-only command wrote `"$r:web/…"`. zsh's colon modifier ate it and git printed an error. I re-ran it as `"${r}:web/…"`. Nothing was written.

## 1. The replay

**The 50 picks.** `rev-list dc0adf8ee..96c551829` holds 51 commits: the 50 picks `a6632eef3..5b8cf4f01`, then the round-8 note `96c551829`.
- Every pick carries `-x`.
- Taking each pick's last "(cherry picked from commit …)" line, the 50 sources equal `rev-list --reverse fcbbc7b9f..12496217a` in order (`True`).
- File by file, **all 50 picks change exactly the same added and removed lines as their round-7 originals** (50 of 50).

**The one conflict, `bb1adae15`, from `bf44e3208` (the register).**
- The register at its parent is `cmp`-equal to `dc0adf8ee`'s (exit 0).
- At the pick, the first 954 lines equal `dc0adf8ee`'s file whole (exit 0).
- The appended lines equal the original's 14 added lines (exit 0). The pick is 14/0 there (8/0 on `PROVISIONAL_SETTINGS.md`).

**The two web files: same J6 lines over both bases.** I compared the `+`/`−` lines of `git diff -U0 fcbbc7b9f 12496217a` with those of `git diff -U0 dc0adf8ee 5b8cf4f01`.
- `Holds.tsx`: 162 lines on each side, `cmp` exit 0.
- `Holds.test.tsx`: 309 lines on each side, `cmp` exit 0.
- The round-8 note changes no web file (`diff --quiet 5b8cf4f01 96c551829 -- web/` exit 0).

## 2. The mark condition: pins and every term

**The condition** (`Holds.tsx:438-439`):
```
const showsUnlockedJ6Words =
  !smsOnly && (attemptOpen || renderedLate || !releasable)
```
- The mark at `:538` is gated on it; the attempt act stays on `attemptable`.
- Its dated comment (`:428-437`) names exactly these states: S1 with WEB_REACH, or S2, at `engaged`; S3 after a late render; W-2 on a web row with the attempt open.
- The comment's reason ("`attempt_open` is true for every texted card") matches the product: `holds.py` serves `attempt_open = texted or …`.

**Green at the tip.** vitest gave `Test Files  11 passed (11)` / `Tests  388 passed (388)`. S-1, S-2, S-3, H-1, H-2, J6-H10, J6-H11 and J6-H12 are all ✓. Load was 16.90 at launch, after a bounded minute.

**Red on the old condition, reproduced on this base.** I put back `(attemptable || renderedLate || !releasable)`. Result: `Tests  3 failed | 385 passed (388)`:
- H-1: `AssertionError: expected 1 to be +0 // Object.is equality`
- H-2: `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1`
- J6-H10: `AssertionError: expected [ <p class="exportnote"></p>, …(1) ] to have a length of 1 but got 2`

These are the maker's messages, and 385 + 3 = 388 here against 382 + 3 = 385 on round 7's base. S-1, S-2 and S-3 stay green under it.

**J6-H12's own bite, reproduced.** The task row's mark is dropped whenever the overlay row is an unlocked (non-texted) row. Only J6-H12 fails: `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of 2 but got 1`, `Tests  1 failed | 387 passed (388)`.

**Each term, one at a time.** Every sabotage was restored byte for byte (`cmp` exit 0):

| Term dropped | Fails | Message | Total |
|---|---|---|---|
| `attemptOpen` | J6-H2 alone | `expected [] to have a length of 1 but got +0` | `1 failed \| 387 passed (388)` |
| `renderedLate` | J6-H3 alone | `expected +0 to be 1 // Object.is equality` | `1 failed \| 387 passed (388)` |
| `!releasable` | J6-H4 alone | `expected +0 to be 1 // Object.is equality` | `1 failed \| 387 passed (388)` |
| `!smsOnly` | H-1 and J6-H10, **not H-2** | `expected 1 to be +0` and `…length of 1 but got 2` | `2 failed \| 386 passed (388)` |

Advisory A1 below covers the `!smsOnly` row.

## 3. The files and the registers

**The eight J6 files.** Each is byte-equal to `12496217a`'s (`diff --quiet` exit 0) and to `76468cbbe`'s (exit 0):
- `release.py`, `handoff.py`, `holds.py`, `escalation.py`, `console_api.py`
- `test_overlay_release.py`, `PROVISIONAL_SETTINGS.md`, `ARCHITECTURE_MAP.md`

**The one differing Python file.** `git diff --stat 12496217a 96c551829 -- packages/ tools/` lists only `packages/spine/tests/test_console_panel_sentences.py` (+4 −1).
- It is byte-identical to `dc0adf8ee`'s (exit 0).
- Its change is EM-1's `fb897e66d`.

**Append-only.** `CHECKER_CHANGES.md` is 506/0 and `PROVISIONAL_SETTINGS.md` 14/0. Each tip file begins with EM-1's file at `dc0adf8ee` byte for byte (`cmp` exit 0 each). No line carrying ⚑ or ⌁ is added or removed (`grep -c` → 0).

**The round-7 note (`5b8cf4f01`) holds,** apart from one claim (A1):
- Three reds and three term reds: same messages as mine.
- 126 TSX statements and 39 `it(` lines at `12496217a`, against 85 and 27 at `fcbbc7b9f`: my own walk agrees.
- `test_overlay_release.py` unchanged since round 6: true.

**The round-8 note (`96c551829`) holds:**
- The base move and its 50 picks, the one conflict, and the identical web lines.
- 42 `it(` lines = EM-1's 30 + J6's 12 (measured 30 → 42; TSX statements 93 → 134, the same +41 as on round 7's base).
- The one Python file is EM-1's `fb897e66d`.
- Revert order: `c67f1f0d8` is the replay of `b323f9adc`, and `030c1dd67` of `c5c602ff5`.

## 4. Runs so far

One per shell call, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5040`, from the pristine export. I read the 1-minute load before each module and waited up to a bounded minute while it was above 10.

| Run | Load before → at launch | Result |
|---|---|---|
| `npm ci`, then `npm test`, in the export's `web/` | 19.15 → 15.93 (after the bounded minute) | `Test Files  11 passed (11)` / `Tests  388 passed (388)` |
| `<export>/web/node_modules/.bin/tsc --noEmit -p <export>/web` | 14.27 → 12.63 (after the bounded minute) | exit 0, 0 bytes |
| `test_console` | 13.04 → 8.99 | `Ran 54 tests in 17.458s` / `OK` |
| `test_console_lexicon -v` | 6.91 | `Ran 17 tests in 0.425s` / `OK`, 17 `ok` |
| `test_console_panel_sentences` | 6.91 | `Ran 16 tests in 0.099s` / `OK` |
| `test_deflection_channel` | 6.91 | `Ran 12 tests in 17.917s` / `OK` |
| `test_stale_clock` | 7.20 | `Ran 21 tests in 17.514s` / `OK`; container removed by name |
| `test_human_act_actor` | 7.25 | `Ran 10 tests in 17.351s` / `OK` |
| `test_journey_1_member_reports` | 6.91 | `Ran 1 test in 21.595s` / `OK` |
| `test_tenancy_guard` | 8.29 | `Ran 11 tests in 18.378s` / `OK` |
| `test_suite_integrity` | 7.73 | `Ran 6 tests in 40.174s` / `OK` |
| `test_fictional_register` (indexed copy) | 12.27 → 8.97 | `Ran 13 tests in 12.674s` / `OK` |
| `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` | — | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| main `659efeedd`'s `non_fictional_pii` (byte-equal to the tip's), one `git diff --no-renames --text -U0 dc0adf8ee..96c551829 -- <path>` per path | — | 11 paths, **2374** added lines; per line `[]` and per file `[]` on every path |

**Ruling 123.**
- I ran the export's own `tools/stranger.check_source` over the export: PASS, 14 bound files, 6 `required_ids`, `reviewed_base ac26388c7d8173a6d0942dbbfb351a58ace913b3`.
- Changed (11) ∩ bound = `[]`; the contract file itself is not in the delta.
- `git diff --quiet dc0adf8ee..96c551829 -- tools/stranger_sources.json <14 bound>` → exit 0.
- **EM-1's re-binding holds byte for byte:** `tools/stranger_sources.json` and `test_journey_1_member_reports.py` equal `dc0adf8ee`'s (exit 0) and `cb3d32905`'s (exit 0). Journey 1's sha256 is `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105`, as EM-1's report gives it.

**Held for `heavy ok`:** `test_governed_handoff` (91) and `test_overlay_release` (33). Both are unrun.

## BLOCKING (so far)

**None.**

## Advisory (so far)

- **A1. The `!smsOnly` term is held only at `engaged`, and the round-7 note misstates its red (witness gap and records, P3).**
  - **What I measured.** Dropping `!smsOnly` alone fails H-1 and J6-H10, not H-2 (`2 failed | 386 passed (388)`).
  - **Why H-2 stays green.** The `TEXTED` fixture (`Holds.test.tsx:561-562`) does not set `attempt_open`. The product always serves it true for a texted card. So at `contact_attempted` the fixture never exercises the term.
  - **What that leaves unguarded.** Under that sabotage, a product-shaped texted card at `contact_attempted` (`attempt_open: true`) would carry the mark, and nothing would catch it. Door 5042's capture shows 0 marks on the real code, but no test pins it.
  - **The record.** The round-7 note says "`!smsOnly` dropped is the replay's own condition (the red below)", and the maker's report says dropping it "fails H-1, H-2 and J6-H10". That three-failure red belongs to the old condition, where `attemptable` (`smsOnly || attemptOpen`) stands in for `attemptOpen`. It is not the red of dropping `!smsOnly`.
  - **The cure, for the landing round:** one count-0 pin on a texted card at `contact_attempted` with `attempt_open: true`, as J6-H10's fixture already sets. Then correct the note's sentence.
- **A2. The comment's ruling citation does not resolve in the tree yet (P3).**
  - `Holds.tsx:431` and `Holds.test.tsx:897` cite `exchange/RULINGS_2026-10-13.md:27`. That file is in no commit: not `96c551829`, not main `659efeedd`. It exists only in the hand's checkout.
  - EM-1's register line 867 says so ("in the hand's checkout and not yet on …"). J6's two comments do not.
  - The citation resolves once the session's records land.
- **A3. Door 5042's A1 stands:** the struck EM-1 block and J6's unstruck block at `Holds.tsx:527-545` need one dated line, for the landing round. I agree with the reading.

## Could not verify (so far)

- **The two heavy modules** are not run, pending `heavy ok`.
- **CI's interpreter.** CI pins Python 3.12; I ran 3.14.3 locally.
- **vitest and `tsc` in W.** Both ran in my export, not in W.
- **Rendering.** Nothing was rendered in a browser.
- **The conflict itself.** That the replay met exactly one conflict is the maker's account. I verified its resolution, not the event.

No verdict yet. I hold the export and wait for `heavy ok`, then run `test_governed_handoff` and `test_overlay_release` (each after a load reading under 10) and hand back the full report.

READ — awaiting heavy ok
