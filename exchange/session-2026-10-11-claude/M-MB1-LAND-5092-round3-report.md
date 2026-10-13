*Saved verbatim by the orchestrating hand from maker 5092's round-5 SubagentHandback message (M-MB1-LAND round 3 — the package's third round; the agent's fifth round in all — MB-1's package on 659efeedd with the rulings file as the 41st path); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:53 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5092, round 5: MB-1's package now carries the rulings file (41 paths)

MB-1's package now carries `exchange/RULINGS_2026-10-13.md` as its 41st path. Your three decisions are applied, and the window's dry run passes every refusal.

**Base:** `main` at `659efeedd` (`659efeedd75dd62cc3b7788e26a494ca2550ed14`), in `<S>/mb1-land/clone2`, where `<S>` is the session scratchpad. Staged and uncommitted.

No push, no commit, no gate. The only `gh` call was one `gh pr list` read inside the dry run. Nothing was written in H or under `/tmp`, and no walled path was opened. H's porcelain moved from 0 to 1 line during the round; that is the hand's own work.

**One slip of mine:** at the start of the round I ran `git -C clone2 ls-remote --exit-code origin main | head -0`. That is an unneeded read of the remote: nothing was fetched or written, and the output was discarded. `head` rejected `-0`. I mention it because the brief allowed no network act.

## Clock and state
- **Clock (`date`):** start `Tue Oct 13 12:43:40 IST 2026`, close `Tue Oct 13 12:48:52 IST 2026`.
- **At the start:** HEAD `659efeedd`, porcelain 40, `cmp`-equal to round 4's list. The texts matched round 4's digests.
- **At close:** HEAD `659efeedd` on `main`. **Porcelain 41** (29 `A`, 12 `M`), 0 unstaged, 0 ignored. `git diff --cached --shortstat`: `41 files changed, 7164 insertions(+), 148 deletions(-)`.
- **Containers named 5092:** 0.

**The 41 paths, sorted (status `A` or `M`):**
- `A` evidence/doors/mb-1-2026-10-12/: DOOR-MB1-a-5087.md, DOOR-MB1-a-r2-5087.md, DOOR-MB1-b-5088.redacted.md, DOOR-MB1-b-r2-5088.md, README.md
- `A` evidence/doors/mb1-receipt-door-2026-10-01/: BYPASS-4819.md, DESIGN-4820.md, DOOR-4818.md, PLAN-DOOR-4740-v2-recheck.md, PLAN-DOOR-4740.md, README.md
- `A` evidence/makers/mb-1-2026-10-12/: INV-MB1-STATUS-5073.redacted.md, M-MB1-RECUT-5080-report.redacted.md, M-MB1-RECUT-5080-round2-report.md, README.md
- `A` evidence/makers/mb1-receipt-door-2026-10-01/: BUILDER-4795.md, codex-finite-cure/MANIFEST.md, codex-finite-cure/STATIC.json, the six CODEX-MB1-*-2026-10-02.md files, PLAN-INV-4732-v2.md, PLAN-INV-4732.md, README.md, WITNESS-MAKER-4766.md
- `A` exchange/RULINGS_2026-10-13.md
- `A` packages/spine/api/receipt_door.py
- `A` packages/spine/tests/test_member_door.py
- `M` ARCHITECTURE_MAP.md, exchange/CAPABILITY_LEDGER.md, exchange/CHECKER_CHANGES.md, packages/spine/api/app.py, packages/spine/tests/test_deflection_channel.py, packages/spine/tests/test_disposition_preflight.py, packages/spine/tests/test_journey_1_member_reports.py, tools/stranger_sources.json, web/src/a11y.test.tsx, web/src/ReportPage.tsx

## Decision 1: the rulings file is carried
- `cp` of H's `exchange/RULINGS_2026-10-13.md` to `clone2/exchange/RULINGS_2026-10-13.md`, then `cmp` → exit 0.
- 45 lines, 13,854 bytes, sha256/16 **`1ad36a6e443eacf2`**. Rulings 259–274 in four batches.
- In H the file is tracked on the hand's local branch at `36d6b11c8` and clean in the porcelain, so it is the current file.
- Staged numstat: `45 0`.
- **Person-data check:** `[]` with and without the exemption. `grep -c '@'` → 0, so the attribution email is absent.
- I read batches 1–4 whole. They name no person, and their quoted text is option text as offered and selected.
- **The other 40 staged digests are unchanged from round 4.** Of the branch's 30 paths, 28 still equal the tip. The map is `575728388d791e14`, the register `6bb0a508aaa57f98`, the ledger `4029e04ebed11732`, and the nine evidence files are as listed in round 4.

## Every text line that changed, old → new
Round 4's copies are kept as `banner-mb1.round4.txt`, `land-msg-mb1.round4.txt` and `free-tree-window-mb1.round4.sh`.

**`banner-mb1.txt`:** 1 line, 4166 bytes, sha256/16 `dcc80b98b655b0bc` → **`077799a6db730fa6`**.
- `diff` reports `1c1`, the whole one-line banner. Inside it there are two edits, and nothing else changed:
  - **Removed** from "WHAT DOES NOT CHANGE. No migration, no sealed source, no activation. …": the ledger sentence. That span now reads "WHAT DOES NOT CHANGE. No migration, no sealed source, no activation. The receipt opens…".
  - **Appended at the end of WHAT CHANGED**, after "…an integration block names the doors and the carried paths.", and before "THE DOORS.", these two sentences:
    - "The capability ledger moves at this landing under ruling 125: rows J-1, J-1.interrupted and J-1.outsider from maker 5080's drafted rows, with door 5087's round-2 report added to J-1.interrupted's evidence cell; the counts AMBER 60 → 61 and RED 63 → 62; matrix row M and 3.1.1 (door 5087's A1) owed to the next ledger round."
    - "This landing also carries `exchange/RULINGS_2026-10-13.md`, the hand's record of the founder's rulings 259–274 of 2026-10-13, given in session through the question tool and quoted as offered and selected; rule 36 is why it lands here, with the first unit that cites it."

**`land-msg-mb1.txt`:** 25 lines, 9852 bytes, sha256/16 `c34d0a19b6413206` → **`526981a1758c1b26`**. `diff` reports `5c5 7c7 17c17 21c21 23c23`.

- **Line 5:**
  - old: "This landing also moves the capability ledger's rows (exchange/CAPABILITY_LEDGER.md, +5 −5) and adds 9 files of evidence: 40 paths staged, +7119 −148 (git diff --cached --shortstat)."
  - new: "This landing also moves the capability ledger's rows (exchange/CAPABILITY_LEDGER.md, +5 −5), carries exchange/RULINGS_2026-10-13.md (added, +45 −0, sha256/16 1ad36a6e443eacf2) and adds 9 files of evidence: 41 paths staged, +7164 −148 (git diff --cached --shortstat)."
- **Line 7:**
  - old ending: "…and its first line names the original with its sha256."
  - new ending: "…and its first line names the original with its sha256. The rulings file is carried too: exchange/RULINGS_2026-10-13.md, byte-equal (cmp exit 0) to the hand's file of that name in its session checkout (sha256/16 1ad36a6e443eacf2), the hand's record of the founder's rulings 259–274 of 2026-10-13, given in session through the question tool; rule 36 is why it lands with the first unit that cites it."
- **Line 17:**
  - old: "…the regenerated map's count line, and the evidence-cell addition in the ledger. The advisories…"
  - new: "…the regenerated map's count line, the evidence-cell addition in the ledger, and exchange/RULINGS_2026-10-13.md, for the banner door and the records door to read. The advisories…"
  - **One wording choice:** I wrote "for the banner door and the records door to read" rather than "read it", because neither has yet. The split A1/A6 clause stands, as you ruled.
- **Line 21:**
  - old: "…the person-data rule 0 refused over 7119 staged lines in 40 files;…"
  - new: "…the person-data rule 0 refused over 7164 staged lines in 41 files;…"
  - Every other figure on the line was re-run and is unchanged.
- **Line 23, replaced whole with your words:** `Landing-Basis: founder 2026-09-30 · ruling 144 (exchange/RULINGS_2026-09-30.md:154) · landed unattended under his delegation of 2026-10-13 — ruling 265 (exchange/RULINGS_2026-10-13.md, carried by this landing) — on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture, two checkers that built none of it signed (doors 5087 and 5088 at db89321a7, carried under evidence/doors/mb-1-2026-10-12/), and the basis declared here`. The `Claude-Session:` and `Co-Authored-By:` trailers are unchanged and contiguous.

**Shape checks on the texts:**
- `python3 -P clone2/evals/check_landing.py --message land-msg-mb1.txt` → exit 0. It printed the declaration, which begins `founder 2026-09-30 · ruling 144 …`.
- `git interpret-trailers --parse` gives exactly the three trailers.
- Placeholders: 0 in each text.
- Person-data: the banner (as `fix_plan.md`) gives `[]`, and message lines 1–24 give `[]`.

## The window: `free-tree-window-mb1.sh`
- 139 lines, sha256/16 `058b4b196b1af2d9` → **`5baa3a1a200cc68d`**. `bash -n` → exit 0.
- **What changed:** EXPECT now has 41 lines (adds `A  exchange/RULINGS_2026-10-13.md`), SUMS has 41 digests (adds `1ad36a6e443eacf2 exchange/RULINGS_2026-10-13.md`), the read-back residue expected is 42, and two comment lines are updated.
- **Unchanged:** `SHA=659efeedd`, the anchor `THE RI HARDENER NAMES ITS CATALOGS AND PINS ITS SEARCH PATH`, every refusal, the insertion-only assertion and `DRY_RUN`.

**Dry run, verbatim** (`DRY_RUN=1 BANNER=…/banner-mb1.txt LANDMSG=…/land-msg-mb1.txt`, at 12:45:30):
```
DRY RUN — nothing written. Would insert 57 banner lines + 1 blank (+58 -0) at fix_plan.md line 19, above HARDENER-1's banner; longest line 78 chars
  first: > **⟢ 2026-10-12 · THE RECEIPT'S DOOR OPENS ONE REPORT'S STATUS AND NOTHING
  last:  > measured, and not a weakening relative to `main`.
DRY RUN — every refusal passed; the window was not opened
window dry-run exit 0
```

**Controls.** Each is a stream-edited copy piped to `bash`. Afterwards `fix_plan.md` still equals its HEAD blob (`bf53143391137d81`), the porcelain `cmp`-equals the expected 41 lines, and no temporary file is left.

| # | control | output | exit |
|---|---|---|---|
| 1 | `SHA=e397136c5` | `REFUSE: HEAD 659efeedd != e397136c5` | 1 |
| 2 | EXPECT without the ledger | `REFUSE: dirty set is not the expected one:` | 1 |
| 3 | main's ledger digest | `REFUSE: exchange/CAPABILITY_LEDGER.md is not the packaged file (e8deb960ce026f76)` | 1 |
| 4 | the tip's map digest | `REFUSE: ARCHITECTURE_MAP.md is not the packaged file (ca6a32381020a397)` | 1 |
| 5 | a `__HAND_WRITES__` message | `REFUSE: placeholder left` | 1 |
| 6 | round 3's anchor phrase | `AssertionError: HARDENER-1's banner must sit directly below the anchor` | 1 |
| 7 | the rulings file's digest | `REFUSE: exchange/RULINGS_2026-10-13.md is not the packaged file (0000000000000000)` | 1 |

## Checks in clone2
Each ran with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5092 python3 -P` and a `chdir` wrapper, one per call.

| check | exit | result line |
|---|---|---|
| test_capability_ledger | 0 | `Ran 3 tests in 0.787s` / `OK` |
| test_fictional_register | 0 | `Ran 13 tests in 14.163s` / `OK` |
| test_stranger | 0 | `Ran 34 tests in 5.711s` / `OK` |
| `check_source` (read-only) | 0 | `PASS: 14 files, required_ids 6 reviewed_base ac26388c` |
| test_migrations | 0 | `Ran 10 tests in 0.442s` / `OK` |
| test_suite_integrity | 0 | `Ran 6 tests in 41.500s` / `OK` |
| journey 1 | 0 | `Ran 1 test in 24.440s` / `OK` |
| journey 5 | 0 | `Ran 1 test in 20.107s` / `OK` |
| `tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| person-data, check 5's rule over the staged diff | 0 | `TOTAL files=41 lines=7164 refused-under-check5=0`; the rulings file `lines=45 check5=[] no-exemption=[]`; 0 files flagged |

Digest-claim lines: 0. Sealed ∩ staged: `[]` (41 staged). Walled paths staged: 0.

## Not done, and why
- **No window run beyond the dry run, no gate, no commit, no push:** the brief.
- **`test_tenancy_guard` and the web suite were not run.** Neither is in the brief's list; the gate runs both.

**Revert:** `git -C <S>/mb1-land/clone2 rm --cached -q exchange/RULINGS_2026-10-13.md && rm <S>/mb1-land/clone2/exchange/RULINGS_2026-10-13.md` returns the clone to round 4. Copying the `.round4` files back restores round 4's texts and window.
