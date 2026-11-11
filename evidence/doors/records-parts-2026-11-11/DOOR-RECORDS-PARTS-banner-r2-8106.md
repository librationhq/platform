*Saved verbatim from the report of door 8106 on RECORDS-PARTS; nothing below this line is added or removed.*

#8106 — DOOR (banner, the signing door; second reading, for the date alone): RECORDS-PARTS's package dried again on 2026-11-11 on main 91a942c5d at head 9927b2255 — only the date and what is derived from it moved; nothing blocks

Worker 8106, banner door (signing), stream L, root 6319. The brief's sha256 was `13c891edf657c734a94658c820fc202f3c09731b59f47c7373700dc11965b7ea`, equal to the pin (`shasum -a 256`, at 00:09:56 IST on 2026-11-11 by `date`). Started 2026-11-10T18:40:03.575666+00:00 (W/8106/STARTED), which is 00:10 IST on 2026-11-11. I built none of this unit. Earlier in this session I was worker 8103. My first reading, W/8103/FINAL.md (sha256 `aad7b3db…`, equal to ADMITTED-SOURCES.json), is a working read of the 2026-11-10 package PACKAGE 776a3da736a0ed95, which could not run once the date changed. I name it here once and carry its rows below, each marked as such.

The package line, as root's dry printed it and as my own dry today reproduced it (item 2):

PACKAGE ea553a98c4026663

The final maker's report: `M-RECORDS-PARTS-prep-r3-8075-report.md` (the manifest's `final_maker`, `exchange/session-2026-10-11-claude/M-RECORDS-PARTS-prep-r3-8075-report.md`). What I checked of it is in item 6.

Names: TIP = `9927b2255afbfd22387d5ce84e2ea5cd94317474`; MAIN = `91a942c5dbdc40b1add8c03ec5065c0e6563836f`; MB = `d8cb12a7d`; KEPT = E/prev-776a3da736a0ed95-dated1110/. `<CHK>` is my own shared clone on `main` at MAIN, origin URL GitHub's, made as 8103 under `<session scratchpad>/8103/` (porcelain 0 before and after). `<MT>` is a detached worktree at MAIN under `<session scratchpad>/8106/` (main's engine). The merged tree is `merged-8103`, made as 8103 (the unit's engine). Scripts and evidence are under W/8106/scripts and W/8106/evidence. W/8106/evidence/script-sources.txt records the sha256 of the two scripts I copied from my 8103 scratch folder (`saves_8103.py`, `guard_8103.py`). The rest are new.

## The verdict's grounds, in brief

- **Nothing moved** (item 1). Main is 91a942c5d and the branch is 9927b2255 at start and at close (`git ls-remote`). `cmp` of E/records-parts.toml with KEPT's copy is equal.
- **Root's package is the engine's** (item 2). My `dry` today on `<CHK>` prints `PACKAGE ea553a98c4026663` under main's engine and under the unit's, and E/out's 14 files are byte-equal to mine, DRY-STAMP.json included.
- **Only the date moved** (item 3). There are 80 differing lines, counting both sides, over 14 files, equal to root's count. 54 are the date token alone and 26 are the stamp's digests of dated texts (12 text digests, the package id, and their old values). None is OTHER. Every hand sentence is byte-equal, by program.
- **Nothing the date made false** (item 4).
- **Ruling 241** (item 5): 14 of 14 runs exit 0 and hold the pin line, with no NEW row.
- **The record checks** (item 7) hold: no `[[decisions]]` row, and 20 of 20 saves open in the unit form.

## BLOCKING

**None.**

## Advisory

- **A1. LEDGER, carried (run by me as 8103 on 2026-11-10, main and head unmoved): `tools/landing/__main__.py:337`, the `--limit` help string "records --joint: a limit below carry.JOINT_LIMIT"; class: too narrow.**
  - The code admits a limit equal to the constant (`0 < limit <= min(carry.JOINT_LIMIT, cap)` in `joint`). This is a usage hint, not a claim about a safety property. The blob is unmoved (TIP unmoved).
- **A2. Carried (as 8103, unmoved): precheck 8088's report is in no record of this unit.** It read TIP after the prep commit, so the manifest cannot name it, and the generated texts say so truly. REC today holds 20 saves under the unit's glob, none of them 8088's, and there is no banner save, because root withdrew 8103's (`ls` of REC: `-RECORDS-PARTS-` 20 names, `RECORDS-PARTS-banner` none). Saving 8088's report under the glob before `run` would make `checks.inputs` refuse, which fails closed. The route is root's choice.
- **A3. Carried (as 8103, unmoved): "at its pin" holds on the ordinary path.**
  - The pin is compared once, in `checks.inputs`. `carry.report` then reads the file again, and `carry.put` compares against that second read. So a writer in the hand's checkout between the two reads would be carried at its new bytes.
  - `checks.py` and `carry.py` are unmoved. This is door 8067's A1.
- **A4. Carried (as 8103 on 2026-11-10; origin not re-read today beyond main and this branch): for root's ordering.**
  - REGISTER-LINES (`claude/register-lines-8003` 5b4aba8ec, `-8044` d6ed0297e) changes `__main__.py` and `texts.py`. `merge-tree` with TIP auto-merges those and conflicts in the register and the engine's test module.
  - No `claude/gate-to-ci-1-*` or `claude/carry-1-*` head was on origin.
  - `check` under this unit's engine and under main's gave identical results:
    - SUITE-SPEED passes;
    - PROOF-TENANT-CHECKPOINT and REGISTER-LINES refuse alike on an unsaved final maker.
  - SUITE-SPEED also reads entry 51 next.
- **A5. Carried (as 8103, unmoved):** the joint form's skip of a unit whose lane part holds a report over the limit alone is disclosed only in code (door 8067's A5). No hand sentence claims the contrary.

## Could not verify

- The CI door's reading, CI's Linux 3.12, `run`, the gate, the bridge and the landing: not run by me (as in my first reading). No test is owed today: no input to any test moved (item 6), and I ran none.
- Origin's in-flight heads (A4) were not re-read today. The `check` results under the two engines are 8103's of 2026-11-10.
- Whether root's `run` will meet the date again: the engine binds the landing to 2026-11-11 (`DRY-STAMP.json` `"date": "2026-11-11"`), so a `run` after the next midnight refuses again.

## Item 1 — nothing moved

- `git ls-remote https://github.com/librationhq/platform.git refs/heads/main refs/heads/claude/records-parts-8036` at 18:40:14Z (00:10 IST) read `9927b2255afbfd22387d5ce84e2ea5cd94317474 refs/heads/claude/records-parts-8036` and `91a942c5dbdc40b1add8c03ec5065c0e6563836f refs/heads/main` (evidence/lsremote-start.txt). At 18:46:44Z it read the same (evidence/lsremote-close.txt).
- `cmp E/records-parts.toml E/prev-776a3da736a0ed95-dated1110/records-parts.toml`: exit 0. The copy's sha256 is `cfa1f3951c327cc8…`, the TIP manifest's sha256 I measured as 8103.
- E's `dry-console.txt` (private paths cut) names the same final maker pin, `e8a258ec6b0410bd`, the same TIP, the same merge rule for `exchange/CHECKER_CHANGES.md`, a code PR of 123,878 bytes, and `PACKAGE ea553a98c4026663`.

## Item 2 — root's package is the engine's

At 18:40:36Z, with `date +%Y-%m-%d` reading `2026-11-11`, I ran `dry --manifest <copy named records-parts.toml> --clone <CHK> --hand H --tip TIP --out <mine>` under `<MT>` (main's engine) and under the merged tree (the unit's). The results were `main rc=0 PACKAGE ea553a98c4026663` and `unit rc=0 PACKAGE ea553a98c4026663` (evidence/dry-main-console.txt and dry-unit-console.txt, paths cut). `<CHK>`'s porcelain was 0 after. `cmp` of each of E/out's 14 files against each of my two outputs (evidence/item2-cmp.txt): `main: E/out files 14, differing from my dry 0`, `unit: E/out files 14, differing from my dry 0`. Each output holds 14 files, the same set.

## Item 3 — only the date moved

- **The count:** for each of the 14 files, `diff KEPT/out/<f> E/out/<f> | grep -c '^[<>]'`, summed, is `total 80`. The file sets are equal. The split per file: DRY-STAMP.json 28; banner-wrapped.txt 6; banner.txt 2; each of the other 11 files 4.
- **The classes** (W/8106/scripts/dateonly_8106.py, difflib pairing, which prints file, line and class but no text; evidence/dateonly.txt): `DIFFERING LINES (both sides) 80 | by class (both sides): {'DATE': 54, 'DERIVED': 26}`. No line is unpaired or OTHER.
  - DATE: the line equals its kept twin once `2026-11-11` is read as `2026-11-10`. That token appears both as the date and inside the dated evidence directory name `records-parts-2026-11-1x`. The 27 new-side DATE lines are:
    - DRY-STAMP.json line 2 (`"date"`);
    - each README's lines 1 and 3 (16 lines);
    - banner-wrapped.txt lines 1, 110 and 111;
    - banner.txt line 1;
    - the two land-msg.txt files' lines 56 and 58;
    - log-entry.txt lines 2 and 6.
  - DERIVED: DRY-STAMP.json lines 7 (`package`) and 9 to 20 (the 12 `texts` digests), new and old sides. Main's engine prints them at `tools/landing/__main__.py:148-150` (`"package": pkg`, `"texts": {k: sha256(v) …}`), with `pkg` from `package_digest` (`:36`) over those texts. W/8106/scripts/stamp_8106.py recomputes them from the files with main's `package_digest`: `texts 12 digests equal 12; date 2026-11-11; package ea553a98c4026663 recomputed ea553a98c4026663`. For KEPT it gives `texts 12 digests equal 12; date 2026-11-10; package 776a3da736a0ed95 recomputed 776a3da736a0ed95` (evidence/stamp.txt). The stamp's `base`, `tip`, `final_maker` and `manifest` lines did not differ.
- **The hand sentences are byte-equal** (W/8106/scripts/hand_8106.py; evidence/hand.txt):
  - `(a) files 14, equal under the date token 13 (DRY-STAMP.json apart)`. Every text but the stamp equals its kept twin once the date token is read back, so no wrap moved.
  - `(b) hand units 14 over 13 texts, counts moved 0; hand fields holding a date token: []`. Each of the 14 lines of the manifest's title and prose fields, past its first letter, occurs exactly as often in each new text as in its kept twin, and no hand field holds the date.

## Item 4 — anything the date made false

- **Where I looked:** a case-insensitive sweep of E/out and the manifest copy for `today`, `yesterday`, `tomorrow`, `tonight`, `this morning`, `this evening`, `day(s)`, `hours ago`, `since 2026`, and the tokens `2026-11-0x`, `2026-11-10` and `2026-11-11` (evidence/datewords.txt, 31 hits).
  - It finds no relative-time word.
  - `2026-11-11` (27 hits outside the stamp) appears as the landing's date (banner heading, log heading, README "at landing" line) and inside the dated evidence directories, `evidence/doors/records-parts-2026-11-11/` and `evidence/makers/records-parts-2026-11-11/`. Each is true of a landing made on 2026-11-11, and the engine refuses `run` on any other date.
  - `2026-11-09` (4 hits) is the quoted provisional heading of the unit's register entry ("45 (provisional, records-parts) · 2026-11-09"). It is unchanged, is history, and is true by TIP's register lines.
- **Sentences that order events:** these stay true dated 2026-11-11, because main, TIP and REC are unmoved and the counts are generated from them:
  - "a report written after this commit … is not counted";
  - "in 3 pull requests after this one";
  - "lands as entry 51, the next number in main's register at this base".
- No sentence is false today that was true yesterday.

## Item 5 — ruling 241

W/6319/tools/r241_screen.py has sha256 `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf`, and the pin W/6319/pins/recparts-91a942c5d-ea553a98c4026663.pin-20307180d4ef83c8.json has sha256 `20307180d4ef83c83190db33f9e48b38eff706639d9f41dca64dd17432911b4b` (`shasum -a 256`, at 18:42:48Z). All 14 E/out texts differ from KEPT, so I screened all 14 in file mode against `<C>` at MAIN, with cwd W/8106/evidence/screen, from 18:42:48Z to 18:46:36Z (evidence/screen/summary.txt and out-1..14.txt). Each output's first line opens `pin: manifest sha256 20307180d4ef83c83190db33f9e48b38eff706639d9f41dca64dd17432911b4b founder files 23` (`pin=1` in 14 of 14), and each exit status is 0:

| text | result |
|---|---|
| banner-wrapped.txt | `FAILING HITS: 0 \| by class: {}` |
| banner.txt | `FAILING HITS: 2 \| by class: {'PRIOR': 2}` |
| DRY-STAMP.json | `FAILING HITS: 0 \| by class: {}` |
| dry/land-msg.txt | `FAILING HITS: 5 \| by class: {'PRIOR': 5}` |
| land-msg.txt | `FAILING HITS: 5 \| by class: {'PRIOR': 5}` |
| log-entry.txt | `FAILING HITS: 2 \| by class: {'PRIOR': 2}` |
| README-doors.md | `FAILING HITS: 2 \| by class: {'PRIOR': 2}` |
| README-makers.md and the six README-records-*.md | `FAILING HITS: 1 \| by class: {'PRIOR': 1}` each |

No output holds a NEW row (`grep -l NEW` over the 14: 0 files). The classes equal the 2026-11-10 package's, file for file, in my first reading. Carried (as 8103, unmoved): the manifest copy screened `{'PRIOR': 3}`, and the range `TIP --frm MB` screened `{'BRANCH-MESSAGE': 1, 'PRIOR': 16}`, NEW 0. The count is 0 of 654 added lines beginning with a plus sign, with 0 quoted paths.

## Item 6 — carried, on the proof of items 1 to 3

Every row below is marked **run by me as 8103 on 2026-11-10, main and head unmoved**. Its inputs (MAIN, TIP, the manifest's bytes and REC's 20 saves) are unmoved by items 1 and 7, and items 2 and 3 show the package's only change is the date.

| row | result as 8103 |
|---|---|
| the prep: `git diff --stat 353f3f86b TIP` | one file, the manifest, `6 insertions(+), 1 deletion(-)`: five lane rows and the final maker's path. The six other paths are blob-equal at 353f3f86b and TIP, so doors 8066 (`DOOR-RECORDS-PARTS-ordinary-r5-8066.md`, SAFE) and 8067 (`DOOR-RECORDS-PARTS-bypass-r5-8067.md`, SAFE, ruling 64(b) NO) carry |
| both sides, by two name lists | `exchange/CHECKER_CHANGES.md` alone. The merge resolution is main's register whole, then the unit's 22 lines. Engine-adjacent files are blob-equal at MB and MAIN |
| `check_landing.py` at MAIN over MAIN..merged | every check passes but check 3 (KNOWN-ROOT); `T3 trail: ✓ … 0 governed path(s) touched`; person-data clean over 654 added lines |
| the drive: two joint parts over FD1-RECUT and AC-1-ENTRANCE on my stand-in | 13 of 13 reports at their carried bytes, once each; then empty refuses, and `--part 1`/`--part 2` refuse as already on main |
| every hand sentence, re-derived against the code | none false (A1 LEDGER) |
| the bridge paragraph (W/6319/tools/bridge_a44.py, sha256 `27b94fe5…`) | read, and no sentence false for this unit on its own preconditions; its stamp date check binds it to the run's date as the engine does |
| KEEP-BRANCH | every commit the texts name that is off main is on an origin head (`claude/records-parts-8036`, `-7291`, `-7272`, `-7255`) |
| tests: `packages.spine.tests.test_landing_engine` whole on the merged tree, worker 8103 | 3.14.3 `Ran 134 tests in 1226.410s` `OK`; 3.12.14 `Ran 134 tests in 1304.989s` `OK`. No test input moved, so none is owed today and I ran none |

**The final maker's report, `M-RECORDS-PARTS-prep-r3-8075-report.md`.**
- Re-checked today: its save in REC is its header line, one blank line and W/8075/FINAL.md, with sha256 `e8a258ec6b0410bd…`. That equals today's dry pin (`"final_maker": "e8a258ec…"` in DRY-STAMP.json, unchanged from KEPT).
- Carried as 8103: its commit claims hold. They are `9927b2255` over `353f3f86b`, tree `39321b1cd4b2…`, the numstat `6 1` on the manifest alone, and the manifest at 128 lines, 10,426 bytes, sha256 `cfa1f3951c327cc8`.

## Item 7 — the saves and the two record checks

- **The saves, re-run today** (W/8106/scripts/saves_8103.py, copied, sha256 `5fbf6518…`; evidence/saves.txt): `glob 20 rows 19 not_carried 1 glob==rows|nc True` and `BAD 0`. Each of the 20 saves is its header line, one blank line and its W/<n>/FINAL.md bytes. Each carried save's sha256 equals its row, and the final maker equals the dry's pin.
- **The guard, re-run today** (W/8106/scripts/guard_8103.py, copied, sha256 `aceccc17…`; main's engine at `<MT>`; evidence/guard.txt): over the carried forms of the 19 carried saves, E/out's 14 texts and the manifest copy, `GUARD BAD 0 of 34`.
- **The two record checks, by program** (evidence/recordchecks.txt):
  - `decisions rows 0 | with a DOOR- save 0`: there is no `[[decisions]]` row, so no door number lacks a save;
  - `saves under the glob 20; opening in the unit form, with its own id and kind 20`: each save's first line is "*Saved verbatim from the report of door|maker NNNN on RECORDS-PARTS; nothing below this line is added or removed.*", with NNNN its own file's id and the kind matching its DOOR- or M- prefix.
- Fictional data only, and the revert line is in the reviewed-reversal form. Both are carried as 8103, and the texts' prose is byte-equal (item 3).

## Gate waits and deadline

GATE-ACTIVE was absent at start and at close (18:46:44Z). I waited 0 minutes and ran no test. The clock started at 18:40:03Z, and its mandatory stop is 20:40:03Z. The report was written before 19:00Z, on 2026-11-11 IST, the package's date.

## Slips, disclosed

- None in this reading.
- My clone and stand-in are the ones I made as 8103 under `<session scratchpad>/8103/`, not new ones under W/8106. They are mine, unchanged since and clean, and the dry ran on `<CHK>`, which was on `main` at MAIN with porcelain 0 before and after.

## Close

Main at close is 91a942c5d and the branch is 9927b2255 (18:46:44Z). No run of mine is going. I pushed nothing, ran no `run`, gate, `land.sh` or bridge, created no container, and wrote nothing in E, H or W outside W/8106. Draft kept at W/8106/FINAL.draft until this was final.

SAFE
