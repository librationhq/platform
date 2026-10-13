*Saved verbatim by the orchestrating hand from maker 5092's round-4 SubagentHandback message (M-MB1-LAND round 2: MB-1's package re-made on main `659efeedd` with the hand's three decisions applied; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:42 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5092, round 4: MB-1's landing package re-made on `659efeedd`

MB-1's package is re-made on `659efeedd` with your three decisions applied. It sits staged and uncommitted: 40 paths. The window's dry run passes every refusal and writes nothing.

**One thing needs your word before the gate: the new Landing-Basis cites ruling 265, whose file is not on `main` (rule 36).** It is the first decision below.

Nothing was pushed, there were no `gh` writes (one `gh pr list` read, inside the dry run), and no walled path was opened. I wrote nothing in H. H's porcelain moved during the round from 0 to 5 lines, which is the hand's own work.

## Start and close
- **Clock (`date`):** start `Tue Oct 13 12:28:49 IST 2026`, close `Tue Oct 13 12:40:46 IST 2026`.
- **Containers named 5092:** 0.
- **`claude/mb1-recut-5080`:** still `db89321a77e298cbfa467c5c88e9bcd054e9a361`. `mb1.diff` is unchanged (sha256/16 `05846b11bee95dba`). `clone/` from round 3 was left as it was.

## The clone
- `git clone --branch main …/platform.git <S>/mb1-land/clone2`, then `core.abbrev 9`.
- HEAD = `origin/main` = `659efeedd75dd62cc3b7788e26a494ca2550ed14`, one parent `e397136c5`. Subject: `land: the RI hardener names its catalogs and pins its search_path — HARDENER-1 (rulings 64 89 235) (#327)`. Branch `main`.
- **Slip:** I piped the clone into `grep`, which hid its exit status. I re-established the state by direct reads: HEAD, parent, `origin/main`, porcelain 0.
- **#327's paths:** 12 (your list). Of them, only `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md` are among MB-1's 30.

## How the two overlapping paths were handled
- **The other 28 paths:** `git apply --index --check --exclude=ARCHITECTURE_MAP.md --exclude=exchange/CHECKER_CHANGES.md mb1.diff` → exit 0, then the same without `--check` → exit 0. 28 paths staged, and all 28 have the tip's blobs.
- **The map, regenerated.** `python3 -P tools/archmap.py` went to a side file, which was then moved into place. `--check` gives `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
  - Against main it is +17 −5, and its change equals the branch's 22 changed lines except one: the test-file count line reads `164 files`→`165 files` / `155`→`156` here, where the branch has 163→164 / 154→155. HARDENER-1 added a test module.
- **The register, built by appending (no `git apply`):** main's 760 lines, then the branch's lines 726–928 (203 lines, starting with a blank line), then my 19-line integration block. In total, 982 lines, +222 −0.
  - `cmp` checks: lines 1–760 = main (exit 0); 761–963 = the branch's 203 (exit 0); 964–982 = the block (exit 0).
  - Headings: `## 32 (provisional)` (HARDENER-1) at line 727; `## 32a … (provisional, MB-1 (i))` through `32e` at lines 774–865, unchanged.
- **Two sentences of the integration block changed from round 3** (it is 19 lines both times):
  - "prepared in a fresh clone of `main` at `e397136c5` for the hand to land." → "prepared in a fresh clone of `main` at `e397136c5` and re-made on `659efeedd`, after HARDENER-1's landing (#327), for the hand to land."
  - "carrying the branch's 30 paths and the seven records with their two READMEs." → "carrying the branch's 30 paths (the map regenerated on this base, this register built by appending), the seven records with their two READMEs, and the capability ledger's rows (ruling 125)."
  - Its line "MB-1 lands after HARDENER-1, whose register entry is 32. So these five entries are 33a–33e" is now true of the tree.

## Your decision 1: the ledger, now the 40th path
- **What I did:**
  - copied maker 5080's drafted file over `exchange/CAPABILITY_LEDGER.md`;
  - on line 230 (J-1.interrupted), extended the evidence cell from `evidence/doors/mb1-receipt-door-2026-10-01/DOOR-4818.md` to `evidence/doors/mb1-receipt-door-2026-10-01/DOOR-4818.md; evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md`. `; ` is the ledger's own separator: 60 rows use it.
- **The result:** against main, +5 −5 on lines 113–114 (`state AMBER: 61`, `state RED: 62`), 222, 230 and 238. Against the drafted file, only line 230 differs.
- **`test_capability_ledger` on the staged package:** `Ran 3 tests in 0.762s` / `OK`, exit 0.
- **Matrix row M and 3.1.1 (door 5087's A1) are owed.** Maker 5080 drafted them only as text in its report, and for `design/ACCESSIBILITY_MATRIX.md`, which is not under `exchange/`.

## Your decision 2: the three labelled copies stand
They are byte-equal to round 3's. The four verbatim records are `cmp` 0 against H's files, and the originals still hash `d0c67f90…`, `302a34a7…`, `9da9f3d5…`.

**The two READMEs had to change, or they would have been false.** Round 3's said the landing carries the branch's 30 paths with the tip's blobs except the register, and that the ledger rows were "in its scratch, not in this landing's tree". The new sentences:
- **Both READMEs, header:** "…at `e397136c5`, and re-made on `659efeedd` after HARDENER-1's landing (#327), as part of MB-1's landing package."
- **Both READMEs, the carry sentence:** "The landing carries 28 of the branch's 30 paths with the tip's git blobs. `ARCHITECTURE_MAP.md` is regenerated on the landing's base and differs from the tip's in one count line only, because HARDENER-1 added a test module. `exchange/CHECKER_CHANGES.md` is `main`'s file, then the branch's 203 lines, then a dated integration block naming the doors, the carried paths and the numbering. The landing also moves the capability ledger's rows (ruling 125)."
- **Doors README only:** "Both doors read maker 5080's drafted ledger rows (sha256 `4c1673778ab28a3f…`). Neither read the evidence-cell addition made under door 5087's A6, the integration block or the two READMEs." It also adds "This landing applies the rows." after door 5088's ledger quote.
- **Makers README only:** "This landing applies the rows it drafted (sha256 `4c1673778ab28a3f…`), with door 5087's round-2 report added to J-1.interrupted's evidence cell under that door's A6. Both doors measured the drafted rows."
- New digests: doors README `95a4db348553f9e4` (was `1747c43db19527cb`); makers README `21bf176fe245c4c0` (was `749ac1b73f90f3ad`).

## Your decision 3: the texts, line by line
Round 3's texts were unchanged when I started (`54cdd9da…`, `aa35e215…`). They are kept as `banner-mb1.round3.txt` and `land-msg-mb1.round3.txt`.

**`banner-mb1.txt`**, now 1 line, 3894 bytes, sha256/16 `dcc80b98b655b0bc`. Its only placeholder is replaced:
- old: `__HAND_WRITES__ (the capability ledger: rows J-1, J-1.interrupted and J-1.outsider move at this landing under ruling 125, or the ledger's own test stays red — say which rows moved, and the counts AMBER 60 → 61 and RED 63 → 62 if maker 5080's drafted rows are applied; and the matrix row M and 3.1.1, door 5087's A1).`
- new: `The capability ledger moves at this landing under ruling 125: rows J-1, J-1.interrupted and J-1.outsider from maker 5080's drafted rows, with door 5087's round-2 report added to J-1.interrupted's evidence cell; the counts AMBER 60 → 61 and RED 63 → 62; matrix row M and 3.1.1 (door 5087's A1) owed to the next ledger round.`
- Nothing else in the banner depended on the base.
- It now sits under the heading "WHAT DOES NOT CHANGE", where the placeholder was. You may want to move it.

**`land-msg-mb1.txt`**, now 25 lines, sha256/16 `c34d0a19b6413206`. Lines 5, 17, 21 and 23 changed (`diff`: `5c5 17c17 21c21 23c23`).

- **Line 5, two changes:**
  - "applied to main at e397136c5 as one change." → "applied to main at 659efeedd as one change."
  - The old closing sentences: "This landing adds 19 lines at the register's end under a dated integration header and 9 files of evidence: 39 paths staged, +7114 −143 (git diff --cached --shortstat). The branch's 29 paths other than the register carry db89321a7's git blobs; the register's first 928 lines equal db89321a7's, and its first 725 equal main's. No migration."
  - Their replacement: "On this base the two paths HARDENER-1 also changed are built by hand: ARCHITECTURE_MAP.md is regenerated (+17 −5 against main; its change equals the branch's except the test-file count line, 164 → 165 here where the branch has 163 → 164, because HARDENER-1 added a test module), and exchange/CHECKER_CHANGES.md is main's 760 lines, then the branch's 203 appended after entry 32, then 19 lines under a dated integration header (+222 −0). This landing also moves the capability ledger's rows (exchange/CAPABILITY_LEDGER.md, +5 −5) and adds 9 files of evidence: 40 paths staged, +7119 −148 (git diff --cached --shortstat). The branch's 28 paths other than the map and the register carry db89321a7's git blobs; the register's first 760 lines equal main's, and its next 203 equal lines 726–928 of db89321a7's. No migration."
- **Line 17, two changes:**
  - "the two READMEs, and the three labelled copies' first lines." → "the two READMEs, the three labelled copies' first lines, the regenerated map's count line, and the evidence-cell addition in the ledger."
  - "A1 (matrix row M and the 3.1.1 correction) and A6 (door 5087's report in J-1.interrupted's evidence cell) are __HAND_WRITES__;" → "A1 (matrix row M and 3.1.1) owed to the next ledger round, and A6 (door 5087's round-2 report in J-1.interrupted's evidence cell) applied in this landing's ledger change;"
  - **This is not your exact sentence.** Yours ends "…applied, both in this landing's ledger change". With A1 owed, "both" would be false, so I split the clause. Restore yours if A1 is applied instead.
- **Line 21:** "…the person-data rule 0 refused over 7114 staged lines in 39 files; test_capability_ledger __HAND_WRITES__ (on the staged package it is FAILED (failures=1), …; with maker 5080's drafted ledger in a throwaway copy, 3 OK)." → "…the person-data rule 0 refused over 7119 staged lines in 40 files; test_capability_ledger 3 OK on the staged package with the ledger rows applied (the by-design J-1.outsider refusal lifted by the row's change)." The other figures on the line were re-run and are the same.
- **Line 23, the basis, replaced whole with your words:** `Landing-Basis: founder 2026-09-30 · ruling 144 (exchange/RULINGS_2026-09-30.md:154) · landed unattended under his delegation of 2026-10-13 (ruling 265) on ruling 13's three conditions — the oracle's verdict in the gate's capture, two checkers that built none of it signed (doors 5087 and 5088 at db89321a7, carried under evidence/doors/mb-1-2026-10-12/), and the basis declared here`. The two trailers are unchanged and contiguous.
- **Shape checks:**
  - `git interpret-trailers --parse` gives exactly `Landing-Basis:`, `Claude-Session: https://claude.ai/code/session_01Chhd87BjKWtsAk8BrQpneN` and `Co-Authored-By: Claude Fable 5.1 <…>`.
  - `python3 -P clone2/evals/check_landing.py --message land-msg-mb1.txt` printed the declaration, exit 0.
  - Placeholders left: 0 in each text.
  - Person-data: the banner (as `fix_plan.md`) gives `[]`, and the message's lines 1–24 give `[]`.

## The window: `free-tree-window-mb1.sh`
- 136 lines, sha256/16 `058b4b196b1af2d9`, +19 −17 against round 3. Round 3's copy is kept as `.round3.sh`. `bash -n` → exit 0.
- **What changed:**
  - `D` → `clone2`;
  - `SHA=659efeedd`;
  - EXPECT is the 40 porcelain lines;
  - SUMS has 40 digests;
  - the anchor is `THE RI HARDENER NAMES ITS CATALOGS AND PINS ITS SEARCH PATH`, which sits on one line of the banner at line 19 of `fix_plan.md`;
  - read-back residue expected is 41.
- **Unchanged:** all the refusals, the insertion-only assertion and `DRY_RUN`.

**Dry run, verbatim** (`DRY_RUN=1 BANNER=…/banner-mb1.txt LANDMSG=…/land-msg-mb1.txt`, at 12:39:49):
```
DRY RUN — nothing written. Would insert 53 banner lines + 1 blank (+54 -0) at fix_plan.md line 19, above HARDENER-1's banner; longest line 78 chars
  first: > **⟢ 2026-10-12 · THE RECEIPT'S DOOR OPENS ONE REPORT'S STATUS AND NOTHING
  last:  > ran — its A1, measured, and not a weakening relative to `main`.
DRY RUN — every refusal passed; the window was not opened
window dry-run exit 0
```

**Controls** (stream-edited copies; afterwards `fix_plan.md` = HEAD blob `bf53143391137d81`, and the porcelain is the 40 lines, `cmp` 0):

| control | output | exit |
|---|---|---|
| `SHA=e397136c5` | `REFUSE: HEAD 659efeedd != e397136c5` | 1 |
| EXPECT without the ledger | `REFUSE: dirty set is not the expected one:` | 1 |
| main's ledger digest | `REFUSE: exchange/CAPABILITY_LEDGER.md is not the packaged file (e8deb960ce026f76)` | 1 |
| the branch tip's map digest | `REFUSE: ARCHITECTURE_MAP.md is not the packaged file (ca6a32381020a397)` | 1 |
| a `__HAND_WRITES__` message | `REFUSE: placeholder left` | 1 |
| round 3's anchor phrase | `AssertionError: HARDENER-1's banner must sit directly below the anchor` | 1 |

## Checks in clone2
Each ran with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5092 python3 -P` and a `chdir` wrapper, one per call.

| check | exit | result line |
|---|---|---|
| test_capability_ledger | 0 | `Ran 3 tests in 0.762s` / `OK` |
| test_fictional_register | 0 | `Ran 13 tests in 15.013s` / `OK` |
| test_stranger | 0 | `Ran 34 tests in 5.106s` / `OK` |
| `check_source` (read-only) | 0 | `PASS: 14 files, required_ids 6 reviewed_base ac26388c` |
| test_migrations | 0 | `Ran 10 tests in 0.446s` / `OK` |
| test_suite_integrity | 0 | `Ran 6 tests in 42.426s` / `OK` |
| journey 1 | 0 | `Ran 1 test in 26.825s` / `OK` |
| journey 5 | 0 | `Ran 1 test in 22.230s` / `OK` |
| `tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| person-data, check 5's rule over the staged diff | 0 | `TOTAL files=40 lines=7119 refused-under-check5=0` (also 0 with no exemption) |

Digest-claim lines 0; sealed ∩ staged = `[]`; walled paths staged 0; ignored files 0.

## The clone at close
HEAD `659efeedd` on `main`. **40 paths:** 28 `A`, 12 `M`, 0 unstaged. `git diff --cached --shortstat`: `40 files changed, 7119 insertions(+), 148 deletions(-)`.

**sha256/16 of every staged path (staged = disk for all 40):**
- **Not equal to the tip (3 paths):**
  - ARCHITECTURE_MAP.md `575728388d791e14` (tip `ca6a32381020a397`)
  - exchange/CHECKER_CHANGES.md `6bb0a508aaa57f98` (tip `86e49037fc2d66aa`)
  - exchange/CAPABILITY_LEDGER.md `4029e04ebed11732` (main/tip `e8deb960ce026f76`)
- **Equal to the tip (28 paths):**
  - app.py `4b65f9979e11edb5`
  - receipt_door.py `8aac02bcb12a0c46`
  - test_deflection_channel `219d540e871494bb`
  - test_disposition_preflight `e1608515498b74e5`
  - journey 1 `3daaecf52295e689`
  - test_member_door `adbc5c6ded93f765`
  - stranger_sources.json `017b8655f8e225c7`
  - a11y.test.tsx `885b595ba0535f3e`
  - ReportPage.tsx `087435666efe6234`
  - the branch's 19 records under `evidence/*/mb1-receipt-door-2026-10-01/`, at round 3's digests: BYPASS-4819 `e17c01213bbfe16d`, DESIGN-4820 `2b4ed1def5c1770e`, DOOR-4818 `7dc609ec749c30ac`, PLAN-DOOR-4740-v2-recheck `5427d1adbb8bd416`, PLAN-DOOR-4740 `13aabe8591372e31`, README `a548065eec5e2576`, BUILDER-4795 `3b5cb01e144ada18`, MANIFEST `e34ae2edddf98edf`, STATIC.json `af290d37a7465df2`, CHECKPOINT `b9367d3a00fecde4`, HANDBACK `189c1b28485c8b63`, PREPARATION `c33d063b18d586e1`, REVIEW `e5e2dec93ddf4f20`, VERDICT `5eee1f2f2f080f5d`, PROPOSAL `3760084adc84e912`, PLAN-INV-4732-v2 `c201f71130bacd82`, PLAN-INV-4732 `9fde9eb2c5984b19`, README `da01c1ff2c2b1e4b`, WITNESS-MAKER-4766 `fc83a2cd0b90b640`
- **New (9 paths):**
  - INV-5073.redacted `c8c3cdd5453f7426`
  - M-5080-report.redacted `663b0e9131671df8`
  - M-5080-round2 `25c184570cf69e73`
  - makers README `21bf176fe245c4c0`
  - DOOR-5087 `8decc157c99763fe`
  - DOOR-5087-r2 `cd1bc5fa6a08d0ce`
  - DOOR-5088.redacted `37ee1977d601c7be`
  - DOOR-5088-r2 `ff86250b9b87fb1c`
  - doors README `95a4db348553f9e4`

## Decisions for you
1. **Rule 36 and ruling 265.** Your basis cites "ruling 265". It is recorded only in `exchange/RULINGS_2026-10-13.md`, which is not on `main` at `659efeedd` (`ls-tree` count 0). Rule 36 (`STANDING_AUTHORITY.md:143`) allows a ruling to be cited only from a rulings file at or before the landing's base, or from a GitHub comment of his. `check_landing` does not check this; it exited 0. Door 5087's A7 raised the same ground for ruling 235 before #326 carried its file.
   - Ruling 13 is on main: `exchange/RULINGS_2026-09-12.md:262`.
   - Ruling 144 is on main.
   - **Options:** land the 2026-10-13 rulings file first (as #326 did for 2026-10-11), or change the basis.
2. **Line 17's split clause**, described above.
3. **Where the banner's ledger sentence sits**, described above.

## Not done, and why
- **The window and the gate were not run,** only the dry run, as the brief says. No commit, no push.
- **Matrix rows:** owed, as above.
- **`test_tenancy_guard` and the web suite were not run.** Neither is in the brief; the gate runs both.
- **Slip:** I wrote one stray file outside the scratchpad, `/tmp/claude-501-mb1-tipdiff.tmp`, holding map diff lines only. I removed it at once, and `ls` confirms it is gone.

**Revert:** `git -C <S>/mb1-land/clone2 reset --hard 659efeedd && git -C <S>/mb1-land/clone2 clean -fd`, or delete `clone2/`. The `.round3` copies restore the texts and the window.
