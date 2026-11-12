*Saved verbatim from the report of maker 8144 on PROOF-TENANT-CHECKPOINT; nothing below this line is added or removed.*

#8144 — records after the head's readers: PROOF-TENANT-CHECKPOINT on claude/ptc-prep-8084 gains one commit over c95597d84 that changes only the manifest's [records] table, naming the check and the two doors that read the unit's final head and the previous prep's report; nothing else moves

**Status: COMPLETE.** Branch `claude/ptc-prep-8084` in `<F>/clone` at NEWHEAD `9c6662a3b1550f4f1ad5433eccd2fb540ae50ba7`, exactly one commit over HEAD `c95597d84b68abd6cfae816dfef12c3de12674a1` (its parent). `git diff --name-only c95597d84 NEWHEAD` names `tools/landing/manifests/proof-tenant-checkpoint.toml` alone, and every key that differs is under `records`. Nothing was pushed. **Branch sha pushed: none** (root scans and pushes 71c63bf32..NEWHEAD).

Names: W the campaign folder; `<F>` = the folder `libration-worktrees/ptc-records-8144` beside the other worktrees: `<F>/clone` (my clone, `--reference` to the hand's common store, read only through alternates), `<F>/s/m-wt` (a worktree of my clone detached at main d7baec247), `<F>/s/nh-wt` (detached at NEWHEAD), `<F>/s/hand` (the stand-in hand), `<F>/s/eng-M` (main's `tools/landing`, archived), `<F>/origin-i.git`, `<F>/origin-ii.git`, `<F>/fresh-i`, `<F>/fresh-ii` (the stand-ins). `scripts/…`, `evidence/…`, `runs/…`, `screen/…`, `msgs/…`, `saves/…` are under W/8144. HEAD2 = `71c63bf3292686c8a627c61c7056a1c5ee35ef26`; N' = `51288eb0f6697747e0b863a98fdacf76293cf41c`. The brief's sha256 was checked before my first write; STARTED reads `2026-11-11T07:35:21.199729+00:00`. Every time is from the system clock.

## Main, three readings (`git ls-remote https://github.com/librationhq/platform.git refs/heads/main refs/heads/claude/ptc-prep-8084`)

- At my start, 07:36:39Z (`evidence/main-start.txt`): `d7baec24739ff19233c8516f7fa805589f31a323	refs/heads/main`, `71c63bf3292686c8a627c61c7056a1c5ee35ef26	refs/heads/claude/ptc-prep-8084`, `ls-remote rc=0`.
- Before the first dry, 07:46:43Z (`evidence/main-before-first-dry.txt`): the same two lines.
- Before the final dries: read by `scripts/completion_8144.py` after this file's last byte, in `evidence/main-before-final-dries.txt` and COMPLETION.json (`main_before_final_dries`); the final pair runs only if main is still d7baec247.
Every check and dry of mine ran on main d7baec247 or on stand-in ii built on it; that is the newest main I measured.

## The clone and the stack check

- `git clone -q --reference <the hand's common store> https://github.com/librationhq/platform.git <F>/clone` → `clone rc=0`; fetch of origin's main and branch → `fetch rc=0`, `origin/main` = `d7baec24739ff19233c8516f7fa805589f31a323`, `origin/claude/ptc-prep-8084` = `71c63bf3292686c8a627c61c7056a1c5ee35ef26` (HEAD2, as required).
- `git fetch -q <8118's clone> refs/heads/claude/ptc-prep-8084:refs/heads/claude/ptc-prep-8084` → `fetch8118 rc=0`, tip `c95597d84b68abd6cfae816dfef12c3de12674a1` (HEAD); `git merge-base --is-ancestor 71c63bf32 c95597d84` → `ancestor rc=0`. Checked out: `checkout rc=0`, porcelain `0`.
- `git log --oneline d7baec247..HEAD | wc -l` → `33`; over N' → `33`.
- Stack check (`evidence/stack-check.txt`): `git fetch -q origin '+refs/heads/*:refs/origin-heads/*'` → `fetch-all rc=0`, 591 refs; then `for-each-ref --contains` for each of the eight prep commits (`bf09d275a`, `34d31c5b8`, `07208a780`, `2fa8c8784`, `8109f33de`, `71c63bf32`, `cf128cc79`, `c95597d84`): the first six are contained by `refs/origin-heads/claude/ptc-prep-8084` alone, the last two by no origin head. **No other origin head contains any of them.** The unit's older round heads on origin, named and not stops: `claude/p-proof-tenant-checkpoint-7625` beea991e9, `-7627` 4fbebfe58, `-7643` 434e72f27, `-7650` 8b4d009f2, `-7654` 8c54b49fe, `-7655` ebbadc81f. This search reads origin's heads only; it does not reach other makers' separate clones.

## The commit

| | sha | parent | subject |
|---|---|---|---|
| HEAD2 (origin) | `71c63bf3292686c8a627c61c7056a1c5ee35ef26` | | |
| HEAD (8118's clone) | `c95597d84b68abd6cfae816dfef12c3de12674a1` | `cf128cc79` | |
| **NEWHEAD** | `9c6662a3b1550f4f1ad5433eccd2fb540ae50ba7` | `c95597d84b68abd6cfae816dfef12c3de12674a1` | The manifest's final maker names this prep's report, and the previous prep's report and the head's check and doors join the lane |

The message (`msgs/records.txt`) is that one line, an empty line and the two trailer lines the brief gives (the same two my harness gave); screened before the commit, in its own step: `msg screen rc=0`, `FAILING HITS: 0 | by class: {}`. Then `git commit -q -a -F msgs/records.txt` → `commit rc=0`, porcelain `0`. The author is the host's configured identity, as on all 34 commits of N'..NEWHEAD (one identity, by `git log --format`).

Files changed, HEAD → NEWHEAD (`evidence/commit.txt`; lines and sha256 of NEWHEAD's blob, 16 hex):

| path | numstat | lines | sha256 |
|---|---|---|---|
| `tools/landing/manifests/proof-tenant-checkpoint.toml` | +5 -1 | 115 | 429c1f0a06aee180 |

`git diff -U0 c95597d84 NEWHEAD` (whole):

```
@@ -73 +73 @@ globs = ["exchange/session-2026-10-11-claude/*-PROOF-TENANT-CHECKPOINT-*"]
-final_maker = { path = "exchange/session-2026-10-11-claude/M-PROOF-TENANT-CHECKPOINT-prep-r3-8118-report.md", sha256 = "at-dry" }
+final_maker = { path = "exchange/session-2026-10-11-claude/M-PROOF-TENANT-CHECKPOINT-prep-r4-8144-report.md", sha256 = "at-dry" }
@@ -93,0 +94,4 @@ lane = [
+  {path = "exchange/session-2026-10-11-claude/M-PROOF-TENANT-CHECKPOINT-prep-r3-8118-report.md", sha256 = "72ca6796bbb1189cebe00ce065b4a26f6581664b762ec8ccd8244eb8d6f2169c"},
+  {path = "exchange/session-2026-10-11-claude/DOOR-PROOF-TENANT-CHECKPOINT-precheck-r8-8131.md", sha256 = "b4148fec8843813b03bb1baa5a1d313148a45d09299f1e6c930954a7cdaf47ab", last = "SAFE"},
+  {path = "exchange/session-2026-10-11-claude/DOOR-PROOF-TENANT-CHECKPOINT-ordinary-r8-8134.md", sha256 = "45bc858f9b3cb6a177da362f341442d463b5a5fbda4895c0d117862b1b5033f8", last = "SAFE"},
+  {path = "exchange/session-2026-10-11-claude/DOOR-PROOF-TENANT-CHECKPOINT-bypass-round8-8135.md", sha256 = "131d29c1e2e72b6670db05f1fecaa9fac707fa57049fca64e46b1731f1154ab1", last = "SAFE"},
```

No `not_carried` row and no `[[decisions]]` row was added: every new save entered the lane by the lane test, and `check` passes without a decisions row (the DRAFT check below). `door_tag`, `globs` and the existing 19 lane rows and one `not_carried` row are byte-equal.

Revert of this round: `git -C <F>/clone branch -f claude/ptc-prep-8084 c95597d84b68abd6cfae816dfef12c3de12674a1` after removing the two worktrees (`git -C <F>/clone worktree remove --force <F>/s/m-wt`, the same for `<F>/s/nh-wt`), or `rm -rf <F>`; the commit lives only in that clone. Nothing was written in the hand's checkout, REC or origin.

## 1. The record

### History (`scripts/hist_own_8144.py W/8144/saves W`, 8131's program widened to the branch name and REGISTRATION.json; `evidence/history.txt`)

`HIST: rows 32 with FINAL 24`, `hist rc=0`. The rows (worker | role | vantage | head named | FINAL bytes | sha256 16 | last line | STARTED | save):

| worker | role | vantage | head | FINAL bytes | sha256 (16) | last | STARTED | save |
|---|---|---|---|---|---|---|---|---|
| 7625 | maker | - | 029dfb7f1 | 39287 | b92d920394b70136 | (a list line) | 2026-10-31T17:12:12Z | M-…-7625-report.md |
| 7627 | maker | - | beea991e9 | 49749 | 1c173ca64c4bfbc2 | (a list line) | 2026-10-31T19:00:31Z | M-…-7627-report.md |
| 7630 | precheck | precheck | 4fbebfe58 | none | - | - | 2026-10-31T21:55:31Z | none (no FINAL.md) |
| 7632 | precheck | precheck | 4fbebfe58 | 60082 | d8703af40340f0b5 | REFUSED | 2026-11-02T21:48:56Z | DOOR-…-precheck-r2-7632.md |
| 7634 | maker | precheck | 4fbebfe58 | none | - | - | 2026-11-03T08:18:30Z | none (no FINAL.md) |
| 7637 | maker | precheck | 4fbebfe58 | none | - | - | - | none (no FINAL.md) |
| 7638 | maker | precheck | 4fbebfe58 | 120801 | 64e8df94e58f4569 | (a list line) | 2026-11-03T14:55:48Z | M-…-7638-report.md |
| 7640 | precheck | precheck | fd45c813d | none | - | - | - | none (no FINAL.md) |
| 7642 | precheck | precheck | fd45c813d | 29785 | 85e670f5b8fe6e94 | REFUSED | 2026-11-04T15:22:47Z | DOOR-…-precheck-r3-7642.md |
| 7643 | maker | precheck | fd45c813d | 46549 | 50307e96f17ec993 | (a sentence) | 2026-11-04T19:10:45Z | M-…-7643-report.md |
| 7644 | precheck | precheck | 434e72f27 | 43497 | 66d4129fefea80e7 | SAFE | 2026-11-05T00:44:09Z | DOOR-…-precheck-r4-7644.md |
| 7645 | door | ordinary | 434e72f27 | none | - | - | 2026-11-05T09:31:05Z | none (no FINAL.md) |
| 7646 | door | bypass | 434e72f27 | none | - | - | 2026-11-05T09:39:55Z | none (no FINAL.md) |
| 7647 | door | ordinary | 434e72f27 | 57104 | 7dd66288315abae4 | REFUSED | 2026-11-09T07:13:12Z | DOOR-…-ordinary-r4-7647.md |
| 7648 | door | bypass | 434e72f27 | 64386 | f52fd2345f0d0a34 | REFUSED | 2026-11-09T07:13:14Z | DOOR-…-bypass-round4-7648.md |
| 7649 | maker | - | 434e72f27 | 49056 | 385513d019e33daa | (a list line) | 2026-11-09T10:51:49Z | M-…-7649-report.md |
| 7650 | maker | - | 7f58df379 | 46483 | 9fce47db327c4bdb | (a list line) | 2026-11-09T14:03:01Z | M-…-7650-report.md |
| 7651 | precheck | precheck | 8b4d009f2 | 46549 | 6136411340767781 | SAFE | 2026-11-09T15:38:29Z | DOOR-…-precheck-r6-7651.md |
| 7652 | door | ordinary | 8b4d009f2 | 57868 | 7514020b47ef3bc0 | REFUSED | 2026-11-09T17:57:11Z | DOOR-…-ordinary-r6-7652.md |
| 7653 | door | bypass | 8b4d009f2 | 68342 | 62288aaa9dda0177 | REFUSED | 2026-11-09T17:57:11Z | DOOR-…-bypass-round6-7653.md |
| 7654 | maker | - | 8b4d009f2 | none | - | - | 2026-11-09T19:11:27Z | none (no FINAL.md) |
| 7655 | maker | - | 8c54b49fe | 96954 | a678a201fc6268af | (a list line) | 2026-11-09T20:53:58Z | M-…-7655-report.md |
| 7656 | precheck | precheck | ebbadc81f | 52929 | b0df8e396aff27bf | REFUSED | 2026-11-10T02:26:27Z | DOOR-…-precheck-r7-7656.md |
| 7657 | door | ordinary | ebbadc81f | 64104 | 185e46bdc3e888f8 | SAFE | 2026-11-10T07:22:20Z | DOOR-…-ordinary-r7-7657.md |
| 7658 | door | bypass | ebbadc81f | 47498 | a40d2dd9d9d2ea35 | SAFE | 2026-11-10T07:22:23Z | DOOR-…-bypass-round7-7658.md |
| 8084 | maker | - | (none in its first line) | 66249 | 3d5b42dd07e3fd4c | INCOMPLETE | 2026-11-10T11:00:33Z | M-…-prep-8084-report.md |
| 8100 | maker | - | 2fa8c8784 | 39167 | c6cf24815642f8e2 | INCOMPLETE | 2026-11-10T17:00:03Z | M-…-prep-r2-8100-report.md |
| 8118 | maker | - | 71c63bf32 | 54059 | d35d07ca7a59cfd6 | COMPLETE | 2026-11-10T20:57:07Z | M-…-prep-r3-8118-report.md |
| 8131 | precheck | precheck | c95597d84 | 54648 | b17f9dd3d815230a | SAFE | 2026-11-11T02:27:05Z | DOOR-…-precheck-r8-8131.md |
| 8134 | door | ordinary | c95597d84 | 74536 | cf6ea22b25a2934d | SAFE | 2026-11-11T05:42:50Z | DOOR-…-ordinary-r8-8134.md |
| 8135 | door | bypass | c95597d84 | 78144 | 92f741d1eb600452 | SAFE | 2026-11-11T05:42:51Z | DOOR-…-bypass-round8-8135.md |
| 8144 | maker | - | c95597d84 | (this report) | | | 2026-11-11T07:35:21Z | M-…-prep-r4-8144-report.md, made after this file's last byte |

(`…` is `PROOF-TENANT-CHECKPOINT`; the program prints the first 40 characters of a last line, and where that line is prose the table says so in place of copying it.) Of the 24 with a FINAL.md, each has its save; the eight without one (7630, 7634, 7637, 7640, 7645, 7646, 7654, and mine until the close) have none, because each wrote no report. 6743 (access-logging's maker) is not on these first lines, as 8131 found; it carries no save. The 8131, 8134 and 8135 reports read the HEAD c95597d84 (their brief first lines and their reports' own heads). After 8118, two briefs name the unit or its branch in their body only, not on their first line: 8122 and 8138; neither is a registration of this unit (each a different unit's worker, by its own first line), so neither is a row. Control: a planted root holding one brief naming the unit lists it, `9991 | DOOR | - | head None | no FINAL.md | … | save NONE`, `HIST: rows 1 with FINAL 0`, `hist control rc=0`.

### The saves (`evidence/saves-copy.txt`, `evidence/mksaves.txt`, `evidence/saves-list.txt`)

- The 21 of W/8118/saves copied with `cp -p`, each `cmp equal`; `copied: 21`.
- The three new door saves, made by `scripts/mksaves_8144.py` (8118's mksaves, rows re-pointed): `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r8-8131.md 54768 b4148fec…47ab body == source: True`, `DOOR-PROOF-TENANT-CHECKPOINT-ordinary-r8-8134.md 74656 45bc858f…33f8 body == source: True`, `DOOR-PROOF-TENANT-CHECKPOINT-bypass-round8-8135.md 78264 131d29c1…4ab1 body == source: True`. The three FINAL.md files were re-hashed before use and equal the brief's pins (54648 b17f9dd3…f2e7, 74536 cf6ea22b…5f5c, 78144 92f741d1…91cd; each last line `SAFE`); 8118's FINAL.md and its save also equal their pins.
- Mine, `M-PROOF-TENANT-CHECKPOINT-prep-r4-8144-report.md`, made by `scripts/completion_8144.py` after this file's last byte; its bytes, sha256, cmp, lane test and person-terms line are in COMPLETION.json.
- Per-save list (`scripts/saveslist_8144.py W/8144/saves`): each save against the unit-form line + an empty line + its writer's FINAL.md, and its first line against the unit form; 24 rows, each `cmp equal | first line unit form`; `SAVES: saves 24 not equal 0`, `saveslist rc=0`. The table of the 24 (name, bytes, sha256) is "For root" 1 below. Control: 8134's save with one byte changed: `CONTROL DOOR-PROOF-TENANT-CHECKPOINT-ordinary-r8-8134.md | 74656 | 408adaea… | cmp DIFFERS`, `SAVES: control 1 not equal 1`, `saveslist control rc=1`. The list over all 25, mine included, runs after the close (COMPLETION.json `saves_list_final`).

### Each new name, as the engine reads it (`evidence/names.txt`, main's `carry.door_of`, the receipt guard's 43-character run, `carry.guard_name`)

| name | door_of (agent, round) | stem | 43-character runs | guard_name |
|---|---|---|---|---|
| `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r8-8131.md` | (8131, 8) | 45 | 0 | passes |
| `DOOR-PROOF-TENANT-CHECKPOINT-ordinary-r8-8134.md` | (8134, 8) | 45 | 0 | passes |
| `DOOR-PROOF-TENANT-CHECKPOINT-bypass-round8-8135.md` | (8135, 8) | 47 | 0 | passes |
| `M-PROOF-TENANT-CHECKPOINT-prep-r4-8144-report.md` | (8144, 4) | 45 | 0 | passes |
| control: 8135's name with `-r8-` in place of `-round8-` (in `evidence/names.txt`) | (8135, 8) | 43 | 1 | passes |

The control shows why the bypass vantage keeps the `-roundN-` form: the `-rN-` form makes the stem a 43-character run, which `carry.guard` refuses in a landing text (so this report does not spell that name).

### The lane test, under main's engine (`scripts/lane_8144.py`, 8118's copy: `carry.report` and `carry.carried_bytes` from `<F>/s/eng-M`, the installed screen in `--textfile` mode with reference main d7baec247, `carry.guard` over the carried bytes with main's worktree as the tree; plus the lines holding a leading-tilde path and a temporary-folder path, `person_terms.py --file`, and the home-substitution count; `evidence/lane-new.txt`; load at the start 41.35, marker absent)

| save | its row | lane test line (verbatim fields) |
|---|---|---|
| `M-…-prep-r3-8118-report.md` | lane, maker row (no `last`) | `read as maker 8118 3 | last COMPLETE | screen rc 0 ["FAILING HITS: 13 | by class: {'PRIOR': 13} …"] | NEW 0 | guard passes | tilde-path lines 0 [] | temp-folder lines 0 [] | person_terms rc 0 ['person terms: NEW 0 in 1 file(s)'] | home substitutions at carry 1 | placed lane` |
| `DOOR-…-precheck-r8-8131.md` | lane, `last = "SAFE"` | `read as door 8131 8 | last SAFE | screen rc 0 ["FAILING HITS: 12 | by class: {'PRIOR': 12} …"] | NEW 0 | guard passes | tilde-path lines 0 [] | temp-folder lines 1 [390] | person_terms rc 0 ['person terms: NEW 0 in 1 file(s)'] | home substitutions at carry 1 | placed lane` |
| `DOOR-…-ordinary-r8-8134.md` | lane, `last = "SAFE"` | `read as door 8134 8 | last SAFE | screen rc 0 ["FAILING HITS: 27 | by class: {'PRIOR': 27} …"] | NEW 0 | guard passes | tilde-path lines 0 [] | temp-folder lines 1 [324] | person_terms rc 0 ['person terms: NEW 0 in 1 file(s)'] | home substitutions at carry 0 | placed lane` |
| `DOOR-…-bypass-round8-8135.md` | lane, `last = "SAFE"` | `read as door 8135 8 | last SAFE | screen rc 0 ["FAILING HITS: 13 | by class: {'PRIOR': 13} …"] | NEW 0 | guard passes | tilde-path lines 0 [] | temp-folder lines 1 [259] | person_terms rc 0 ['person terms: NEW 0 in 1 file(s)'] | home substitutions at carry 0 | placed lane` |

Each `lane rc=0`. Each door row's `last` is its save's last line as `carry.report` reads it (`last SAFE`). The temporary-folder lines are each report's own slip line (8131's slip 1, 8134's slip 2, 8135's slip 1), each naming a folder under the system's temporary root with no account name in it. What the engine does with each, read at main: `carry.redact` rewrites only the account's home path and its dash-encoded form (`tools/landing/carry.py:42-50`), so these lines are carried as written; `carry.guard` (`:385-406`) refuses person data, a 43-character receipt-shaped run, a digest-claim line and the account name, none of which these lines hold; so the engine admits each save and the lane test places it in the lane. Root's ruling of 2026-11-10 22:47 IST (door 7216's save) keeps a save with such a folder name in the lane; I followed the engine and that ruling (For root 4). The home path in 8118's and 8131's saves is written `<HOME>` at carry, once each, as the engine discloses in the README it generates.

**Placement and order:** all four in `lane`; none in `not_carried`, so no reason was chosen (main's `not_carried` reasons were not needed). Appended after the 8100 row in their writers' STARTED order: 8118 2026-11-10T20:57:07Z, 8131 2026-11-11T02:27:05Z, 8134 05:42:50Z, 8135 05:42:51Z. 8118's save leaves `final_maker` and takes a maker row with no `last`; `final_maker` names my save with `sha256 = "at-dry"`.

### The record checks (`scripts/records_8144.py <NEWHEAD's manifest> <F>/s/hand`, 8118's copy unchanged; the hand holding a 204-byte DRAFT of my save; `evidence/records-draft.txt`)

`(a) decisions rows 0`; `(b) files under the glob 25; opening in the unit form 25`; `(c) lane rows 23, door rows with last 14` and no `pin or last DIFFERS` line; `(d) glob files 25 named 25 equal True unnamed [] missing []`; `RECORDS: failures 0`, `records rc=0`. Controls in one run on a scratch manifest and a scratch hand (removed after): 8131's pin's last hex digit changed and 8135's `last` made REFUSED → two `pin or last DIFFERS`; a `[[decisions]]` row naming maker 8118 → `decisions row door 8118: NO DOOR- save`; a planted save with another first line → `(b) DOOR-PROOF-TENANT-CHECKPOINT-planted-r9-9901.md: NOT in the unit form`; that save and a planted unnamed maker save → `unnamed ['DOOR-PROOF-TENANT-CHECKPOINT-planted-r9-9901.md', 'M-PROOF-TENANT-CHECKPOINT-9902-report.md']`; `RECORDS: failures 5`, `records control rc=1`. The same checks over the hand with my real save run after the close (COMPLETION.json `records_final`).

## 2. Nothing else moves (`scripts/nothing_8144.py`, `scripts/recdiff_8144.py`; `evidence/nothing-else.txt`)

- `git diff --name-only c95597d84 NEWHEAD` → `tools/landing/manifests/proof-tenant-checkpoint.toml` alone. Full `ls-tree -r` comparison: `TREE: paths old 2125 new 2125; added 0 removed 0 changed ['tools/landing/manifests/proof-tenant-checkpoint.toml']; outside the manifest []`, `tree rc=0`. Control (one byte appended to `README.md` in a scratch clone, committed, removed after): `changed ['README.md', …]; outside the manifest ['README.md']`, `tree control … rc=1`.
- tomllib, flattened to key paths: `KEYS: old 100 new 111; differing 12, under records 12, outside records 0 []`, `keys rc=0`; the twelve are `records.final_maker.path` and the path, sha256 and `last` of `records.lane` items 19 to 22 (item 19 has no `last`). Control (`[merge].mechanics` changed in a copy): `outside records 1 [('merge', 'mechanics')]`, `keys control … rc=1`.
- By line position: `[records] old lines 70-98, new lines 70-102; changed lines 6, outside [records] 0`, `recdiff rc=0`. Control (one space added in `[merge]`): `changed lines 8, outside [records] 2`, `recdiff control (one space in [merge]) rc=1`. No comment line moved.

On this proof the module rows of check 8131 and of doors 8134 and 8135 carry; I ran none of them.

## 3. The engine, under main's engine

- **Stand-in hand** `<F>/s/hand`: a byte copy of REC (`cp -Rp`, `cp rc=0`; `diff -rq` against REC printed nothing, `diff rc=0`; REC's own files matching the unit's glob: `0`) plus the 24 saves of W/8144/saves and, for the DRAFT runs, the 204-byte DRAFT of mine. `find` for `*DOSSIER*`, `.env` and `*.env` under it: `0`.
- **Stand-ins** (`scripts/standin_8144.sh`, `evidence/standin.txt`): `i main d7baec24739ff19233c8516f7fa805589f31a323 parents 91a942c5d… ls-remote d7baec24739f porcelain 0`; `ii main e0cd2acb39ac814face7b734250860101cdf489d parents d7baec24739ff19233c8516f7fa805589f31a323 ls-remote e0cd2acb39ac porcelain 0`. ii's main is one single-parent `land:`-form commit (`scripts/landcommit_8144.sh`: identity `standin-8144` at example.edu, date 2026-11-10T00:00:00Z, one fictional entry appended to the register; `1 file changed, 4 insertions(+)`), scanned before any update-ref (`evidence/scan-standin-ii.txt`): `push set d7baec247..e0cd2acb3: 4 objects …; commits 1`, `walled paths: 0`, `hits by class: none`, `push_scan rc=0`; `wall paths: 0 of 1 changed paths; control-character paths: 0`, `wall_paths rc=0`.
- **The both-sides set** (`scripts/both_8144.sh`, 8131's, `LC_ALL=C comm -12` of the two name lists; `evidence/both-sides.txt`): on d7baec247, merge base N', `main paths 65 head paths 19`, both-sides `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `packages/spine/worker.py`, `tools/stranger_sources.json`, each `row`, `both-sides without a row: 0`; on stand-in ii the same four, each `row`, `0`. Main has not moved since d7baec247, so it has not changed `packages/spine/worker.py` since 8131's AST intersection; that check was not owed and I did not run it.
- **DRAFT check and dry** (labelled DRAFT; over the 204-byte DRAFT of my save, not final; `scripts/final2_8144.sh DRAFT …`, local date 2026-11-11; `evidence/dries-DRAFT/dries.txt`):
  - (i) d7baec247: `DRAFT-i-main check exit=0: CHECK: every pre-merge refusal passed for PROOF-TENANT-CHECKPOINT on main at d7baec247; register entry 52 is next; nothing written`; `DRAFT-i-main dry exit=0: PACKAGE f304d33be645a777`; `FINAL MAKER: exchange/session-2026-10-11-claude/M-PROOF-TENANT-CHECKPOINT-prep-r4-8144-report.md at sha256 f4603eba4800140b, pinned at this dry run (the manifest says at-dry)`; `i clone porcelain after: 0`.
  - (ii) e0cd2acb3: `DRAFT-ii-main check exit=0: CHECK: every pre-merge refusal passed for PROOF-TENANT-CHECKPOINT on main at e0cd2acb3; register entry 53 is next; nothing written`; `DRAFT-ii-main dry exit=0: PACKAGE 35d70b7d96ee706a`; the same FINAL MAKER line; `ii clone porcelain after: 0`.
  The dry carried every lane row through `carry.report` and `carry.guard` and refused nothing, so the four new lane rows hold under the engine as well as under the lane test.
- **The final pair over my real save**: made after this file's last byte; its CHECK, FINAL MAKER and PACKAGE lines, labelled (i) and (ii) with each local date, and the stand-ins' porcelain after, are in `evidence/final-dries.txt` and COMPLETION.json (`final_dries`, `standin_porcelain_after`), since a file cannot carry the package of a dry over its own save.

## 4. The wording test, at NEWHEAD's tree (`<F>/s/nh-wt`), SPINE_TEST_WORKER=8144

By `scripts/driver_8144.sh` and `scripts/run1_8144.py` (8118's, the child run as `python -E -s -B -m unittest -v packages.spine.tests.test_landing_engine.LandingEngine.test_every_generated_text_copies_no_ruling_in_its_own_words`, cwd the tree; `PYTHONDONTWRITEBYTECODE=1` set and `-B` added because `-E` ignores it), one process at a time, each launched under `nohup` and waited on by PID; logs `runs/wording/`; `evidence/wording-test.txt`. Before the first: oracle count `0`, unittest processes `3`, marker absent.

| interpreter | start (UTC) | end (UTC) | load1 at start | result (verbatim) | test exit (run1's wait on the child) | driver.txt |
|---|---|---|---|---|---|---|
| `Python 3.12.14` (W/6406's venv) | 2026-11-11T07:49:13Z | 2026-11-11T07:49:33Z | 40.69 | `Ran 1 test in 14.672s` `OK` | `exit 0 wall 20.1s` | `rc=0` |
| `Python 3.14.3` (/opt/homebrew/bin/python3) | 2026-11-11T07:49:33Z | 2026-11-11T07:49:49Z | 43.51 | `Ran 1 test in 12.318s` `OK` | `exit 0 wall 15.0s` | `rc=0` |

My shell's `wait` on each driver's PID returned `rc=0` for both; that is the driver's own status, and the test's is run1's line above (slip 7). My containers: `docker ps -a --filter name=8144` printed 0 lines after.

## 5. The three scans, from my clone (which holds main); counts and locations only (`evidence/scans.txt`)

Tools by sha256, read before use: `r241_screen.py` e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf, `push_scan.py` 9e80d041a1f4b4c92505a91b52104cd0912a19f872ef174ae0fa46cb4d501439, `wall_paths.py` ec76e45ba034bf6605eab872f424f9a8b2c12edecc8599299bd1f77df9b251fc, `person_terms.py` 2187bec73edf7ae048cf3f741d030b946c84ee056477559568d5f4af46d096db (each equal to the brief's pin). Engine tree: `<F>/s/m-wt` (main).

**71c63bf32..NEWHEAD, the range root pushes:**
- `push_scan.py <F>/clone 71c63bf32 NEWHEAD <F>/s/m-wt d7baec247` → `push set 71c63bf32..9c6662a3b: 18 objects {'commit': 3, 'tree': 12, 'blob': 3}; commits 3`, `walled paths: 0`, `hits by class: {'person-data:email': 3}` (at the three commit messages), `push_scan rc=0`.
- `wall_paths.py` → `wall paths: 0 of 1 changed paths; control-character paths: 0`, `wall_paths rc=0`.
- `person_terms.py <F>/clone 71c63bf32 NEWHEAD` → `person terms: NEW 0, INHERITED 0, over 18 new object(s) of 71c63bf32..9c6662a3b`, `person_terms rc=0`.
- Address hits (`scripts/a3class_8144.py`): `messages 3; with a hit outside the Co-Authored-By lines 0; every trailer address in the engine's set 3`, `a3class rc=0`.

**N'..NEWHEAD:** `push set 51288eb0f..9c6662a3b: 247 objects {'commit': 34, 'tree': 138, 'blob': 75}; commits 34`, `walled paths: 0`, `hits by class: {'person-data:email': 34}` (one per message), `push_scan rc=0`; `wall paths: 0 of 19 changed paths; control-character paths: 0`, `wall_paths rc=0`; `person terms: NEW 0, INHERITED 0, over 247 new object(s) of 51288eb0f..9c6662a3b`, `person_terms rc=0`; `messages 34; with a hit outside the Co-Authored-By lines 0; every trailer address in the engine's set 34`, `a3class rc=0`.

**Control:** a throwaway commit in a scratch clone adding one fictional file under a walled folder: `wall paths: 1 of 1 changed paths; control-character paths: 0`, `wall_paths control rc=1`; push_scan printed `walled paths: 1` (its printed line read, not its exit status); the scratch clone removed (`scratch clone removed: yes`).

**person_terms.py `--file`:** over each of the four new or moved saves, `person terms: NEW 0 in 1 file(s)` (the lane test above); over every save under W/8144/saves (25 with mine) after the close, and over this file before my save is made: COMPLETION.json (`person_terms_saves`) and `evidence/person-terms-saves.txt`.

**For root's wording ledger only (the installed screen):** the commit message, `--textfile`, before the commit: `msg screen rc=0`, `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`; range mode over HEAD..NEWHEAD (`r241_screen.py <F>/clone NEWHEAD --frm c95597d84`): `range screen rc=0`, `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 1`. No span is printed anywhere here.

## Self-check

- A byte outside `[records]` moved: no (item 2: tree, keys and line position, each with a control that bites).
- An existing row moved: no (recdiff: the only removed line is `final_maker`; the 19 old lane rows and the `not_carried` row are outside the diff).
- A save not byte-equal to its report: no (24 of 24 `cmp equal`; mine in COMPLETION.json).
- A save header in a date form: no (each first line is the unit form, by program).
- A save name the receipt guard refuses or `door_of` misreads: no (names table; the `-rN-` bypass control shows the refused form).
- A glob file unnamed: no (`glob files 25 named 25`).
- A row's `last` not its save's last line, a pin not its save's sha256: no (record check (c), controls red).
- A decisions row naming a non-door: none added (`(a) decisions rows 0`).
- Rows out of STARTED order: no (8118, 8131, 8134, 8135 by STARTED, after the existing rows).
- A dry over a draft save presented as final: no; the DRAFT lines are labelled, the final pair is in COMPLETION.json and `evidence/final-dries.txt`.
- A both-sides path with no row: no (0 on both mains).
- A hand sentence asserting main's state: none in the manifest or the message; this report states main only by its `ls-remote` lines.
- A module rerun claimed where the rows carry: none run but the wording test.
- A ruling's words or a failing span printed into a file: no; rulings are cited by date and time only.
- The person-terms pattern copied anywhere: no.
- An engine verb, screen batch or test run while GATE-ACTIVE existed: one, about fifteen seconds of the completion run's lane test (slip 8), killed; no engine verb and no test. Otherwise I read the marker absent before the lane test, before the DRAFT dries (the w2 runner also holds on it), before each test run, and again at 07:56:17Z after the scans and screens; the scans and the two screens ran without a reading of their own just before them, so for those minutes its absence is read at the ends, not throughout. The drain marker never appeared at any reading.

## What I could not establish

- CI's Linux result: not run; the local 3.12 venv reproduces CI's interpreter, not CI.
- The final pair, the lane test of my own save and the person-terms run over all 25 saves happen after this file's last byte; their lines are in COMPLETION.json and `evidence/`, not here.
- Main after d7baec247: if it moved before the final pair, `scripts/completion_8144.py` records the reading and runs no final dry on a stale stand-in; COMPLETION.json says which.
- Whether any other maker's separate clone holds a stack on these commits: the stack check reads origin only.

## For root

1. **The saves root copies into REC** (REC holds none of them now: REC's own files matching the unit's glob `0`; COMPLETION.json `rec_holds_now` reads it again at the close), 25 in all, from W/8144/saves:

| file | bytes | sha256 |
|---|---|---|
| `DOOR-PROOF-TENANT-CHECKPOINT-bypass-round4-7648.md` | 64506 | b91915ce8d1f1d0ac4b09c6092fb9d0cbdfc13791748535c8cac3df50580793b |
| `DOOR-PROOF-TENANT-CHECKPOINT-bypass-round6-7653.md` | 68462 | f0d662c2a7848e250067833a2ee1571a1efac80b8c3233cc307fed10dc27c608 |
| `DOOR-PROOF-TENANT-CHECKPOINT-bypass-round7-7658.md` | 47618 | 547f59f55e0c13b04ea801d8e5d82dcfea9f65fcbdeed98286516e07d8299ff2 |
| `DOOR-PROOF-TENANT-CHECKPOINT-bypass-round8-8135.md` | 78264 | 131d29c1e2e72b6670db05f1fecaa9fac707fa57049fca64e46b1731f1154ab1 |
| `DOOR-PROOF-TENANT-CHECKPOINT-ordinary-r4-7647.md` | 57224 | 4beb8237f758b19204dbfc9f4fb2f304d74119c9a72894e7a063bd8159667d88 |
| `DOOR-PROOF-TENANT-CHECKPOINT-ordinary-r6-7652.md` | 57988 | 9974ee0c5258bc19ba811449dffb450a40ad6da11e805b18a8c3bc6de6c0b5bf |
| `DOOR-PROOF-TENANT-CHECKPOINT-ordinary-r7-7657.md` | 64224 | abb53f8db3ab8b06d20131c852884539a7335d14789b3cb6feef0d0d00643fe2 |
| `DOOR-PROOF-TENANT-CHECKPOINT-ordinary-r8-8134.md` | 74656 | 45bc858f9b3cb6a177da362f341442d463b5a5fbda4895c0d117862b1b5033f8 |
| `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r2-7632.md` | 60202 | f71062ac93f69773744a82c1da110b5f688df649a503c1c00e574f4107804814 |
| `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r3-7642.md` | 29905 | e57bbd4b7704f8c8169110c39060bc3ed315e2c0ebbdbe17edd5841cc7716044 |
| `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r4-7644.md` | 43617 | 6867227eb2e41bdacada2cb44b336c862e3c9d9b54350cde5ade944d13508551 |
| `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r6-7651.md` | 46669 | f092142605432f26357420f7aab7eac7018402ebc598c285ed0ec9c5a3946ac9 |
| `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r7-7656.md` | 53049 | e0aa70dd2337a0d8434b5ae553b74a1a28ec031f28eb71f1314806803b59336d |
| `DOOR-PROOF-TENANT-CHECKPOINT-precheck-r8-8131.md` | 54768 | b4148fec8843813b03bb1baa5a1d313148a45d09299f1e6c930954a7cdaf47ab |
| `M-PROOF-TENANT-CHECKPOINT-7625-report.md` | 39408 | 776f991839135b608da58e789c6f95208d31d77640c8c861005d41e5ad631502 |
| `M-PROOF-TENANT-CHECKPOINT-7627-report.md` | 49870 | ff39adb9cb9646ffb9060891b028ba6fdb675c4caf9d50c1de1674f5f525ff78 |
| `M-PROOF-TENANT-CHECKPOINT-7638-report.md` | 120922 | 62ad11c3cffc0304f7c7b10fd94955969500aac4c1104d420a037283e6c0a835 |
| `M-PROOF-TENANT-CHECKPOINT-7643-report.md` | 46670 | 5260e9e04a668e2d8345a1b427f434b540279cf311b9d49d1b230d4c90b12257 |
| `M-PROOF-TENANT-CHECKPOINT-7649-report.md` | 49177 | 871b2602e95053ca27d929b522f0947acf230bd9a69ede9a4ef958250da0784e |
| `M-PROOF-TENANT-CHECKPOINT-7650-report.md` | 46604 | b455d3eb60384d9efa2b6e9bfa749bf0aa9bc182afb59d9ef38d96648c95955a |
| `M-PROOF-TENANT-CHECKPOINT-7655-report.md` | 97075 | 1b98d53b18f1192cf3a51409373f219a24d8c6e31698a4bcaf8b353d9e4f49ce |
| `M-PROOF-TENANT-CHECKPOINT-prep-8084-report.md` | 66370 | 66d7a0ef74c5702fc830918685d1dea40de25b534825d69232111fcd49984516 |
| `M-PROOF-TENANT-CHECKPOINT-prep-r2-8100-report.md` | 39288 | 09844ff6e3d072c285199800e66d65f00e633c8b9044cb2d1696b7cc48b690d7 |
| `M-PROOF-TENANT-CHECKPOINT-prep-r3-8118-report.md` | 54180 | 72ca6796bbb1189cebe00ce065b4a26f6581664b762ec8ccd8244eb8d6f2169c |
| `M-PROOF-TENANT-CHECKPOINT-prep-r4-8144-report.md` | in COMPLETION.json (`final_save`, `saves_root_copies_into_REC`) | in COMPLETION.json |

2. **KEEP-BRANCH:** `claude/ptc-prep-8084` at NEWHEAD `9c6662a3b1550f4f1ad5433eccd2fb540ae50ba7` in `<F>/clone` only, a fast-forward of origin's HEAD2 (`71c63bf32` → `cf128cc79` → `c95597d84` → NEWHEAD). The range root pushes is 71c63bf32..NEWHEAD; its three scan lines: `walled paths: 0` (hits `person-data:email` 3, each a trailer), `wall paths: 0 of 1 changed paths; control-character paths: 0`, `person terms: NEW 0, INHERITED 0, over 18 new object(s) of 71c63bf32..9c6662a3b`. HEAD c95597d84 exists only in 8118's clone and mine until root pushes.
3. **Listed for root and not acted on:** door 8134's LEDGER L1, L2 and L3; door 8135's LEDGER L1 and L2; check 8131's advisory A1; door 8134's A3; door 8135's A4 and A2.
4. **Where my method chose between readings:**
   - Round numbers: each reader of the prep head takes its vantage's next number (main's records-parts precedent: the doors after prep 8036 are `-r4`, after prep-r2 8056 `-r5`): precheck after r7 → `precheck-r8`; ordinary after r7 → `ordinary-r8`; bypass after round7 → `bypass-round8` (the `-roundN-` form, as the 43-character control shows); my report after 8118's prep-r3 → `prep-r4`. `door_of` reads each as its writer and that round (names table).
   - Placement: all four in the lane, the engine's own reading (lane test NEW 0, guard passes). The three door saves each hold one temporary-folder path in a slip line; the engine neither redacts nor refuses it, and root's 22:47 ruling of 2026-11-10 keeps such a folder name in the lane; I did not hold them back. If root reads these lines otherwise, the cure is three moves from `lane` to `not_carried` inside `[records]`.
   - No `why` was taken (nothing new is not carried); no decisions row (check passes without one).
   - The history's rows are matched on the first line of BRIEF.md or FINAL.md, or anywhere in REGISTRATION.json; 8122 and 8138 name the unit only in their briefs' bodies and are not rows.
5. **Stops:** none.

## Gate waits, loads, oracles

- Gate waits (`evidence/gate-waits.txt`, from `date -u`): one, `2026-11-11T07:57:58Z wait start marker` to `2026-11-11T08:35:01Z wait end` (present at 08:34:47Z, absent at 08:35:01Z); total 37 minutes 3 seconds, which extends my stops. The marker appeared just before my completion run (slip 8). Every reading of mine before 07:57:25Z found it absent. Main read `d7baec24739ff19233c8516f7fa805589f31a323` at 08:35:06Z, after the wait.
- Loads at each start: lane test 41.35; DRAFT dries 37.81; wording test 40.69 and 43.51; all under 100. Oracle count `0` before the test runs.
- My containers: none created by these runs (`docker ps -a --filter name=8144` → 0 lines).

## Slips

1. The stack-check fetch, by the brief's refspec, brought 51 `codex/*` heads into my clone's refs; I deleted those refs with `update-ref --stdin` before any search (`codex refs fetched: 51`, `delete rc=0`, then `0`), and read, listed or diffed none of them; their objects stay in my clone's store until the clone is removed.
2. One command reading 8118's scripts began with a `cd` into the system's temporary folder, in a chain; it wrote nothing there.
3. Once I wrote an `echo` of a run of equals signs in zsh; zsh printed a not-found line and nothing else happened.
4. My first copy command passed a command held in a variable; zsh did not split it and fifteen lines failed with no file written; re-run through a function.
5. My first `final2_8144.sh` missed the dry's FINAL MAKER lines (they are indented and my grep was anchored); I fixed the grep and appended the DRAFT runs' lines from their outputs, each marked "added after the run".
6. The stack-check command held one loop line that did nothing (a leftover); its output is unaffected.
7. My shell's `wait` on the driver's PID reports the driver's status, not the test's; the test's exit status is run1's own wait on its child (the `# … exit 0` line in each log and `rc=0` in driver.txt).
8. **I started work under the marker.** At 07:57:25Z I launched `scripts/completion_8144.py` in the same command that read the marker, and that reading printed `MARKER` (the marker's birth time by `stat` is 13:27:21 IST, 07:57:21Z, four seconds earlier); my command did not gate on its own reading. The run wrote my save from this file's earlier bytes and began the lane test (the person-terms run and the installed screen) before I killed it and its child at 07:57:31Z and 07:57:40Z, about fifteen seconds in all; no check, dry or test ran and no container was started. Then I waited out the gate and re-ran the completion after the marker cleared, which re-made the save from this file's final bytes. From then on, the launch command itself refuses to start while the marker exists.

## Commands and result lines

- `shasum -a 256 W/8144/BRIEF.md` → `06bdf5f38c35e3783141ba92cf187d12c8de2bad6343e19e23776dd30029ddb6`
- STARTED written → `rc=0`
- clone, fetch, fetch from 8118's clone, ancestor, checkout: as in "The clone and the stack check"
- `git commit -q -a -F msgs/records.txt` → `commit rc=0`, `9c6662a3b1550f4f1ad5433eccd2fb540ae50ba7 c95597d84b68abd6cfae816dfef12c3de12674a1`, porcelain `0`
- `git worktree add -q --detach <F>/s/m-wt d7baec247` → `wt rc=0`; `… <F>/s/nh-wt NEWHEAD` → `wt rc=0`, porcelain `0`
- every other command: in items 1 to 5 with its evidence file. Scripts and their sources: `scripts/SOURCES.txt` (each copied script's source path and sha256, every change).

COMPLETE
