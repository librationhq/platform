*Saved verbatim by the orchestrating hand from door 5077's round-4 SubagentHandback message (DOOR-EM1-b round 4: rulings 64(b)/89/235 and 123 over EM-1's `fcbbc7b9f..dc0adf8ee`); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 21:25 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5077, round 4: rulings 64(b), 89, 235 and 123 over EM-1's `fcbbc7b9f..dc0adf8ee`

**Verdict: SAFE.** Nothing is weakened and nothing bound moves; my round-3 A1 and A3 are cured. Three advisories (A1–A3) are below.

## Opening (measured)
- **Who:** door 5077, Claude Opus 5.5, worker 5077, report-only. I built none of round 5, spawned no agents, and wrote nothing in W, H or C. Writes went only under `<S>/5077/r4/`. I re-used my round-1 `cs.py` and `piiscan.py` read-only.
- **Clock** (`date`, IST): started Tue Oct 13 21:20:12 2026, closed 21:23:42.
- **W at start:** HEAD `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2`. `status --porcelain --ignored` shows only `!! web/node_modules/`. Containers named 5077: 0.
- **The delta:**
  - `git log fcbbc7b9f..dc0adf8ee` lists five commits: 58f6ba137, 781d63be7, fb897e66d, 3ebaf99fc, dc0adf8ee.
  - `--stat`: `4 files changed, 106 insertions(+), 6 deletions(-)`, all four modified (`M`).
- **Export:** `git -C W archive … ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` of `dc0adf8ee`. Walled names: `0`. It has 1768 files.
- **Read whole:** the maker's round-5 report and my round-3 report.

## 1. Nothing weakened

### `Holds.test.tsx`
| | `fcbbc7b9f` | `dc0adf8ee` |
|---|---|---|
| `expect(` on code lines (lines starting `//` excluded) | 85 | **93** |
| `expect(` raw (struck comments included) | 87 | 95 |
| `^\s*it\(` | 27 | **30** |
| `it.each` | 2 | 2 |
| `.skip/.only/.todo/xit/xdescribe` | 0 | 0 |

- **No code line was removed.** `git diff -U0` with `//` lines excluded prints no removed line.
- **The hunks are `-591 +591`, `-593 +593,2` and `-601,0 +603,55`.** The first two are comment lines inside H-2: the round-2 comment struck in place, plus a dated line. The third is a pure addition after H-2's closing `})`: the `SEATED` table and S-1, S-2 and S-3.
- **The new assertions:** 6 in S-1, 1 in S-2 and 1 in S-3, each an exact `.toBe` or `.toEqual` on a whole rendered text. That makes 85 + 8 = 93.
- **H-1's and H-2's code is unchanged.**

### `test_console_panel_sentences.py` (AST over git objects)
- There are 53 top-level nodes at both ends. The only differing node is `UNRULED_SURFACES`.
- The dict has 6 keys at both ends, in the same order. Only the value of `Holds.tsx` differs: one literal gains the parenthetical that points to where PANEL-SITTING-1 is docketed.
- Every tooth, `TABLE`, `SITTINGS` and every function and class is byte-identical.
- Round 3 showed that only the keys are read by code. The delta adds no `.tsx` file, so `ruled_surfaces()` is unchanged.

### `Holds.tsx`
- I stripped all comments (`{/*…*/}`, `/*…*/`, `//`) and diffed the code at both revisions with my `strip.py` (adapted from round 3).
- Result: **453 → 453 code lines, no differing line.**
- The raw diff is one comment block, struck in place with a dated line.

### The register
- `git diff -U0` gives two hunks:
  - `@@ -867 +867 @@`, the one in-place line;
  - `@@ -915,0 +916,39 @@`, the round-5 note, appended.
- With line 867 removed from both, the base's other 914 lines are byte-equal to the tip's first 914 (`cmp` rc=0). Nothing else above the note changed.
- The note's citations of the round-3 door reports check out in H:
  - mine: `DOOR-EM1-b-r3-5077.md:94` "**NO.**", `:120` "SAFE";
  - 5079's: `:151` "SAFE";
  - 5078's: `:166` "SAFE".

## 2. My round-3 A3, judged against ruling 241 (`RULINGS_2026-10-11.md:29`) and ruling 267 (`RULINGS_2026-10-13.md:27`)

**Line 867 is cured.**
- It now quotes one span. That span is a verbatim substring of ruling 267's line 27 (checked by `in`: `True`). It is the clause that seats the eight sentences and takes the mark off at their landing, which is exactly what rounds 3 to 5 rest on.
- None of the following remains on the line (`False` for each): the option label, the hand's "(Recommended)" tag, the clause about J6 and next week's frames, or "why not".
- The rest is cited by reference to `RULINGS_2026-10-13.md:27`, and the hand's `renders-5096/` annotation is out of quote marks.
- This is what ruling 241 asks: the operative clause that is a landing's basis is kept, and every other span is withheld and cited by reference.

**The three spans the maker kept are each lawful:**
1. **Ruling 235's selected label** (`RULINGS_2026-10-11.md:5`, the option he took second). It is the rule these entries exist under: the maker writes them in the landing branch. That makes it the basis of the entries' authorship, so it is an operative clause. Lawful.
2. **Ruling 123's second-door charge, in 32b.** It is the condition the re-binding rests on. It is also already public: `main` carries it 3 times in `CHECKER_CHANGES.md` and in `RULINGS_2026-09-30.md` (`git grep -c` at `a2eed0dfb`). Lawful.
3. **The mark's own words in `Holds.tsx`'s comments.** These are a ruled product string, not a quotation of a command. `main` already carries it as code and tests in `ride_back.py`, `Ledger.tsx`, `Ledger.test.tsx` and `test_verification.py`. Lawful.

**One residue in the note**, at the round-5 note's `:920`: describing the removed text, it uses a three-word fragment of the withheld clause. It is descriptive, not a quotation. See A2.

## 3. Ruling 123
- **The delta touches nothing bound or sealed.**
  - It contains four files: the register, the panel checker, `Holds.test.tsx` and `Holds.tsx`.
  - Intersected with the 14 bound files plus `tools/stranger_sources.json` (15 paths): `[]`.
  - Intersected with `tools/session.py`'s `SEALED` (12 paths, read by AST from the export): `[]`.
- **The contract still equals the re-binding:** `git diff --quiet cb3d32905 dc0adf8ee -- tools/stranger_sources.json` gives rc=0.
- **Journey 1's digest is unchanged:** `shasum -a 256` gives `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105`.
- **`check_source`** (module path from the export): `PASS: 14 files, required_ids 6 reviewed_base ac26388c`, rc=0.

## 4. Runs at the tip, one per call

| run | 1-minute load before | result |
|---|---|---|
| `test_console_panel_sentences` (`-v`) | — (runs under 10 s) | `Ran 16 tests in 0.100s` / `OK`, 16 `ok`, rc=0 |
| `test_stranger` | 6.47 (21:22:18) | `Ran 34 tests in 4.735s` / `OK`, rc=0 |
| `test_console` | 6.72 (21:22:28) | `Ran 54 tests in 16.880s` / `OK`, rc=0 |
| `npm --prefix <export>/web test` | 5.95 (21:22:55) | `Test Files  11 passed (11)` / `Tests  376 passed (376)`, rc=0; H-1, H-2, S-1, S-2 and S-3 each `✓` |
| person-data guard: the 106 added lines, plus the three code files whole | — | `[]` for each |

- **How they ran:** each Python module as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5077 PYTHONPATH=<export> python3 -P -m unittest …`.
- **The load rule held:** every reading was under 10, so no wait was needed.
- **The web run** used a copy of W's `web/node_modules` made inside my export. The lock files' sha256 are equal (`b30a76703eeea7bf`). Vitest's cache was written only into that copy.

## My round-3 A1 is cured
- All eight seated sentences are now pinned whole, by exact equality, on the state that renders each one. The suite at the tip is green with them (376).
- The maker's red-first (one word of W-6 drifted, S-1 red) is the maker's measurement. I did not re-drive it.

## Close
- **W:** HEAD `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2`; porcelain `!! web/node_modules/` only, unchanged.
- **Docker:** containers named 5077: `0`; volumes `0`.
- **Deleted:** the export, its node_modules copy, and the tar.

## RULING 123
**NO.** This delta binds no bytes and touches no part of the instrument:
- no bound file, contract or sealed file is in it;
- journey 1 is still `c3284e34…`;
- `check_source` passes;
- `test_stranger` is 34 OK.

## BLOCKING
**None.**

## Advisory
- **A1. The in-place edit at line 867 departs from the register's own law, and only an in-place edit could comply with ruling 241.**
  - The register's preamble (`:3`) says a wrong entry "is corrected by a later dated entry pointing back". An appended entry cannot withhold a span already printed above it.
  - The line carries an in-line marker, and the round-5 note discloses the edit.
  - Git history keeps the earlier form at `4464fef93`, which is on the remote branch. The commit messages of `21754d229` and `4464fef93` also carry the option label with its tag.
  - A landing that merges the commits as they are would carry those messages into `main`'s history; a squash would not. Whether that matters under ruling 241 is for the hand or the records door.
- **A2. The round-5 note's `:920` uses a short fragment of the withheld clause when describing what was removed.** It is descriptive, not a quotation. Under ruling 241's letter it could read "its third clause, cited by reference".
- **A3. Carried forward:**
  - The reason string and the notes now cite `exchange/session-2026-10-11-claude/STATE-2026-10-11.md` (stated as landing "with the session's records"), as well as `RULINGS_2026-10-13.md` and `RULINGS_2026-10-11.md`. None of the three is at the tip or on `main` (round 3: `cat-file` rc=128 for both rulings files). The records landing must come first, or arrive with this one.
  - No commit carries a `Landing-Basis` trailer.

## Could not verify
- **Not re-driven by me:** the S-1 drift red; the maker's.
- **Rendered frames:** door 5078's to judge.
- **The remote branch's contents:** taken from the maker's report and the round-5 note. I ran no fetch.
- **CI:** not run. Every figure here is local.

SAFE
