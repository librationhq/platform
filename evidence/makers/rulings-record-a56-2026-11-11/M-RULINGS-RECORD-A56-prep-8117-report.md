*Saved verbatim from the report of maker 8117 on RULINGS-RECORD-A56; nothing below this line is added or removed.*

#8117 — MAKER: rulings-record-prep. RULINGS-RECORD-A56's landing prep on its head 6a4df7293: the one cut in row 33's act, the record's saves and its `[records]` table, two commits on `claude/rulings-2026-11-10-8096`

Status: COMPLETE at NEWHEAD `3e8b1c419` on main `d7baec247` (the last line). Root copies the saves, dries on the day of landing, pins and launches the signing door.

Times are from `date -u` or the scripts' `date -u +%FT%TZ`. The clock started at `2026-11-10T20:47:21.053866+00:00` (W/8117/STARTED). W is the campaign's review folder the brief names; P is the prep folder `rulings-record-prep-8117` under the worktrees root; C = P/clone (my fresh clone, the branch's only home); S = P/s (stand-ins, MT, scratch). HEAD0 = `6a4df72938272ded9e5b49fa2fd1c4d08ecc7bf2`; B = `709cbb9e2bb9dc7e0265e23fb9f7d14fc06ebf60`; MAIN = `d7baec24739ff19233c8516f7fa805589f31a323`. Evidence is under W/8117/ev/ and W/8117/tests/; every figure below is copied from those files.

## 0. Main, the clone, the stack

- **Main at start** (ev/main-start.txt, 20:48:40Z): `d7baec24739ff19233c8516f7fa805589f31a323	refs/heads/main`, `ls-remote rc=0`.
- **Main before the module runs** (ev/main-before-runs.txt, 21:25:21Z): `d7baec24739ff19233c8516f7fa805589f31a323	refs/heads/main`, `ls-remote rc=0`.
- **Main before the final dries and at finish:** section 12.
- **The clone** (ev/clone.txt, ev/clone-setup.txt): `git clone --no-checkout --reference <H's object store>` of the GitHub URL → `clone rc=0`; `fetch origin main claude/rulings-2026-11-10-8096` → `fetch rc=0`; origin/main `d7baec247…`, origin's branch `6a4df72938272ded9e5b49fa2fd1c4d08ecc7bf2` = HEAD0; local branch created at HEAD0, `checkout rc=0`, porcelain `0`. The clone's alternates name H's object store, read only.
- **Stack check** (ev/stack.txt; all 591 origin heads fetched into C as remote refs): HEAD0's five commits over main are `6a4df7293`, `5639f3c9c`, `a136ba5ca`, `d6878795c`, `1f2e24a2d` (the last with parent B); `git branch -r --contains` for each prints `origin/claude/rulings-2026-11-10-8096` and nothing else; `git for-each-ref --contains 1f2e24a2d` prints `refs/heads/claude/rulings-2026-11-10-8096` and `refs/remotes/origin/claude/rulings-2026-11-10-8096`. No other head stacks on these commits.

## 1. NEWHEAD and its two commits

NEWHEAD = **`3e8b1c4190d48bbb2da5bad96d35821f5e76639f`** on `claude/rulings-2026-11-10-8096` in C. Not pushed (the brief says root pushes).

- Commit (a) `2bc69a20d8b3359a33920d482d9774f5d98bdc29`, parent HEAD0, subject `exchange/T3_TRAIL.md: the last row's act is cut to its first clause, which ends on the rulings it names`; it changes exchange/T3_TRAIL.md alone, numstat `1 1`.
- Commit (b) `3e8b1c4190d48bbb2da5bad96d35821f5e76639f`, parent (a), subject `tools/landing: the record's manifest names its final maker, the report it carries and the reports it holds back, with the reason for each`; it changes tools/landing/manifests/rulings-record-a56.toml alone, numstat `13 2`.

- Each message is the subject line, one empty line and the brief's two trailer lines; `git interpret-trailers --parse` prints exactly `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_01BemyGLTurcBMVsMK6kagpj` for each (ev/commit-a.txt, ev/commit-b.txt). Author and committer `Claude Opus 5.5 <noreply@anthropic.com>`, as HEAD0's. My harness's attribution lines are the same two lines.
- `commit rc=0` and porcelain `0` after each; no amend, rebase or reset.

Files changed, HEAD0 → NEWHEAD:

| path | lines | bytes | sha256 (16) |
|---|---|---|---|
| exchange/T3_TRAIL.md | 64 → 64 | 13047 → 13003 | `1784a6ec77675af6` → `9d61a4f26bb95da8` |
| tools/landing/manifests/rulings-record-a56.toml | 37 → 48 | 1966 → 3814 | `8092d0290117c3d6` → `42de8ce449579a1e` |

- **Revert** (nothing is pushed or landed): `git -C <C> branch -f claude/rulings-2026-11-10-8096 6a4df72938272ded9e5b49fa2fd1c4d08ecc7bf2` after checking out another ref in C, or delete C; if root pushes NEWHEAD, `git revert 3e8b1c419 2bc69a20d` on the branch takes both commits back. After a landing, the reversal is the reviewed-reversal form the engine generates.
- **Branch sha pushed:** none.

## 2. Item 1: the one cut (commit a)

**The writer** is my copy of W/8096/tools/trail_row.py (W/8117/scripts/trail_row.py; its change is listed in scripts/SOURCES.txt): it requires C's trail to hold HEAD0's bytes and main's trail to be their byte prefix, loads main's verifier (blob-equal in C), splits HEAD0's last row by main's `FIELDS` (and `row()` of the fields gives the line back), cuts the act to its first 136 bytes, takes captured from `date -u +%F`, takes seq and prev from main's chain, copies the other fields by program, and writes the file through a temp file and `os.replace`. Run (ev/trail_row-run.txt, 20:54:38Z), verbatim:
- `HEAD0 rows 33 MAIN rows 32 HEAD0 last row sha256 2f4e2a3c47c9f261b378bf0201688ffbe0c416a9ebfc231e79c359be1e94fcdb`
- `seq on MAIN's chain 33 (HEAD0 33, equal True); prev on MAIN's chain 30083e93c2bc5abe107b59aec4a81b5584403941832de27a7ce70fcdf4bbf6bc (equal to HEAD0's True)`
- `act bytes old 180 new 136; new is a byte prefix of old: True; cut tail bytes 44; trailing space: False`
- `date -u +%F printed: 2026-11-10`
- `row sha256: 37e961d91d06f8963b7180c90b83765a7576ae3fa3a60f7300d3d843d4116088`, `trail_row exit=0`; `git diff --numstat` → `1	1	exchange/T3_TRAIL.md`.

**Old and new row, field by field** (ev/item1.txt, scripts/item1_8117.py: HEAD0's and NEWHEAD's row 64 split by main's `FIELDS`, main's verifier loaded from `git show` of main):

| field | HEAD0 | NEWHEAD | |
|---|---|---|---|
| seq | 33 | 33 | equal |
| act date | 2026-11-10 | 2026-11-10 | equal |
| captured | 2026-11-10 | 2026-11-10 | equal (`date -u` gave the same date) |
| actor | the founder | the founder | equal |
| cliff | 6 | 6 | equal |
| act | 180 bytes | 136 bytes | the only field that differs |
| citation | the two ranges of HEAD0 | the same | equal |
| record | null | null | equal |
| prev | `30083e93c2bc5abe…` | `30083e93c2bc5abe…` | equal |

Witnesses, each verbatim from ev/item1.txt (`ITEM1 failures 0`, `item1 exit=0`):
- `fields that differ: ['act']`; `ok   new act == first 136 bytes of the old, 136 bytes long, no trailing space`; `captured: HEAD0 2026-11-10 NEWHEAD 2026-11-10 (the same date)`.
- `ok   lines 1-63 of NEWHEAD's trail byte-equal to HEAD0's and to MAIN's`; `ok   MAIN's trail (12662 bytes) is a byte prefix of NEWHEAD's (13003 bytes), one extra line ending in LF`.
- Hashes by `shasum -a 256` over the line's bytes without its LF: `shasum of NEWHEAD line 64 without its LF: 37e961d91d06f8963b7180c90b83765a7576ae3fa3a60f7300d3d843d4116088`; `shasum of line 63 without its LF: 30083e93c2bc5abe107b59aec4a81b5584403941832de27a7ce70fcdf4bbf6bc`; `ok   row hash by shasum == MAIN's row_hash(line 64)`; `ok   prev field == shasum(line 63) == MAIN's row_hash of MAIN's last row`.
- **The verifier, red then green** (cwd the tree, by incwd.py): at HEAD0 (ev/t3-HEAD0.txt) `t3_trail: exchange/T3_TRAIL.md verifies: 33 row(s), last row sha256 2f4e2a3c47c9f261b378bf0201688ffbe0c416a9ebfc231e79c359be1e94fcdb`; at NEWHEAD (ev/item1.txt) `t3_trail: exchange/T3_TRAIL.md verifies: 33 row(s), last row sha256 37e961d91d06f8963b7180c90b83765a7576ae3fa3a60f7300d3d843d4116088`; on MT (ev/mt.txt) the same line with `37e961d91d06f896…`; each `exit=0`.
- **Four trail plants** rebuilt from NEWHEAD's row (my copy of plant_trail.py, under W/8117/plants/ only; ev/item1-plants.txt), each through main's verifier, each `exit=1`:
  - p1 `t3_trail: REFUSED — <plants>/trail-p1-prev.md: row 33: prev does not match the hash of row 32 (an edit, drop, reorder or insertion above it)`
  - p2 `t3_trail: REFUSED — <plants>/trail-p2-seq.md: row 33 carries sequence '34' (a gap, drop, reorder or insertion)`
  - p3 `t3_trail: REFUSED — <plants>/trail-p3-empty.md: row 33: field 'act' is empty, padded or holds `|``
  - p4 `t3_trail: REFUSED — <plants>/trail-p4-backdated.md: row 33: captured 2026-11-09 is earlier than its act 2026-11-10`
  - the captured probe: `2026-11-08` and `2026-11-09` refused; `2026-11-10`, `2026-11-11`, `2027-01-01`, `2099-12-31`, `9999-12-31` accepted.
- **8098's row witness** on NEWHEAD's row (ev/item1-plants.txt): seven `ok` lines, among them `ok   the act shares no 24-character run with his message (0 windows shared)` and `ok   the act holds no option label whole (0 of 33 labels held)`, then `ROW WITNESS GREEN`, `row_witness exit=0`. Its four plants rebuilt from NEWHEAD's row, each `ROW WITNESS RED: 1 failures`, `row_witness exit=1`: (w1) `FAIL act date 2026-11-09 equals the stamps' UTC date ['2026-11-10']`; (w2) `FAIL exchange/RULINGS_2026-11-10.md:6-156 opens and closes where this unit says`; (w3) `FAIL the act holds no option label whole (2 of 33 labels held)`; (w4) `FAIL the act shares no 24-character run with his message (34 windows shared)`.

**Check 6 under main's own checker** (ev/check6.txt; my copy of 8105's landing_shapes.sh in the stand-in clone S/cl checked out at MAIN, so `python3 S/cl/evals/check_landing.py` is main's; every landing-shaped commit has tree `062f71ab5fa4853b008451023ba240af24836bcf` = `git merge-tree --write-tree MAIN NEWHEAD`, parent MAIN, and the land-msg.txt of the interim stand-in-i dry under main's engine, copied to ev/land-msg-interim-i-main.txt; `clone porcelain: 0` after):
- (i) landing-shaped `7f6db43c6f24f927e6af6c53a3024df5305e8dd6`: `• T3 trail: ✓ chain verifies over 33 row(s) at head (32 at base, its bytes kept as a prefix); 1 governed path(s) touched`, `check_landing: ✓ all six checks clean`, `exit=0`.
- (ii) the same with exchange/T3_TRAIL.md at main's bytes, `7024e08ba42a77d94825ae79ae7f1bbcf0f7402d`: `• T3 trail: ✗ REFUSED — 1 governed path(s) touched, and the trail holds 32 row(s) at base and 32 at head: a governed change brings its trail row in the same range` / `  ✗ governed, touched: exchange/RULINGS_2026-11-10.md` / `check_landing: ✗ REFUSED — check(s) 6`, `exit=1`; no other ✗.
- (iii) the four plants, each in a landing-shaped commit, each `check_landing: ✗ REFUSED — check(s) 6`, `exit=1`, no other ✗: p1 `1c1b7fe4661f…` `• T3 trail: ✗ REFUSED — the chain does not verify at head: TrailError: row 33: prev does not match the hash of row 32 (an edit, drop, reorder or insertion above it)`; p2 `528414d3eada…` `… TrailError: row 33 carries sequence '34' (a gap, drop, reorder or insertion)`; p3 `713e2e20f56d…` `… TrailError: row 33: field 'act' is empty, padded or holds `|``; p4 `48be0703bee4…` `… TrailError: row 33: captured 2026-11-09 is earlier than its act 2026-11-10`.
- B..NEWHEAD as committed (`7 commit(s)  4 path(s)`): `• trailers: ✗ REFUSED 7 commit(s)` (each commit has no landing-basis trailer; KNOWN-ROOT on a maker head), `• T3 trail: ✓ chain verifies over 33 row(s) at head (32 at base, its bytes kept as a prefix); 1 governed path(s) touched`, `check_landing: ✗ REFUSED — check(s) 3`, `exit=1`: check 3 is the only ✗.
- The land message used is an interim dry's (section 8); it carries no byte of the cut row, and the final dries (COMPLETION.json) are over the final save.

## 3. Item 2: no other byte of the two exchange files moved

ev/item2.txt:
- `diff --quiet HEAD0 NEWHEAD -- the two files: exit=0`.
- `exchange/DIALOG_2026-11-10.md blob HEAD0 3d2c56c1da6e982ddda1c54b5386452f31ecc790 NEWHEAD 3d2c56c1da6e982ddda1c54b5386452f31ecc790`; `exchange/RULINGS_2026-11-10.md blob HEAD0 b324b77a9f2ff456a1827ca5598b5261407d937f NEWHEAD b324b77a9f2ff456a1827ca5598b5261407d937f`.
- The source (ev/source.txt): sha256 `b0b25dae994853a13af1a671625d06df93fb3c29ae4367f210a61912c47a8f52`, `42796` bytes, as the brief names.
- The two files written by `git show NEWHEAD:` to W/8117/files/ (sha256 `59105b31dbeb3556…` and `45dae9197e13cb80…`); my copy of 8098's witness.py over them and the source: `WITNESS GREEN`, `witness exit=0`.
- The nine plants (plant.py, under W/8117/plants/witness/ only), each `exit=1`: (a) `FAIL dialog A57 'Gate': option 1 preview not a contiguous run in its block` / `WITNESS RED: 1 failures`; (b) `FAIL dialog: message found 0 times, not once` / `WITNESS RED: 1 failures`; (c) `FAIL dialog A57 'Gate': question not a contiguous run in its block` / `WITNESS RED: 1 failures`; (d) `FAIL dialog A57 'Gate': option 2 description not a contiguous run in its block` / `WITNESS RED: 1 failures`; (e) `FAIL rulings 330: description not a contiguous run in its ruling` / `FAIL rulings line 62: says what the dialog file does not` / `WITNESS RED: 2 failures`; (f) `FAIL rulings: a not-chosen description appears (A57 'Gate')` / `WITNESS RED: 1 failures`; (g) `FAIL rulings 330: the cite does not open on its header and hold its selection line in its block` / `WITNESS RED: 1 failures`; (h) `FAIL rulings line 69: says what the dialog file does not` / `WITNESS RED: 1 failures`; (i) four `FAIL dialog A57 'Gate': …` lines, eight `FAIL rulings 33x: the cite does not open …` lines (330 to 337) and `FAIL rulings line 64: says what the dialog file does not` / `WITNESS RED: 13 failures`.
- The plants and the written files hold his bytes; they are removed after the screens and before COMPLETION.json (section 12).

## 4. Item 3: the record (commit b)

**History** (ev/history.txt; scripts/history_8117.py, 8080's history program with this unit's names: a W folder is the unit's when its BRIEF.md's first line or its FINAL.md's first three lines name `rulings-2026-11-10` or `RULINGS-RECORD-A56`; my own folder excluded). Every W folder whose BRIEF.md names the unit or its branches anywhere was also listed (a wider search): 8081, 8086, 8093, 8097, 8101 and 8102 name it only as another unit's dependency; the ledger W/STREAMS/L/LEDGER.md registers exactly 8078, 8087, 8092, 8096, 8098, 8105, 8112, 8113 and 8117 for it, each launched (each has STARTED and FINAL.md). No registration of the unit was left unlaunched, none was stopped by the drain or retired, and no history says a worker died: 8078 stopped on a red it reported, 8096 ended INCOMPLETE with its report written and its remaining runs listed (W/8096/FINAL.md section 20; 8098 finished them, W/8098/FINAL.md section 0). So all eight carry a report and get a save.

| worker | role | vantage | branch and head it read or built | FINAL bytes | FINAL sha256 | last line | STARTED | finding |
|---|---|---|---|---|---|---|---|---|
| 8078 | maker | — | built `ddbb36e0c` on `claude/rulings-2026-11-10-8078` over 51288eb0f | 35629 | `6fee96893eba3380…` | STOPPED | 2026-11-10T09:12:58.576489+00:00 | yes (the red that stopped it) |
| 8087 | maker | — | read `ddbb36e0c`, built `8b26c4e9d` on `claude/rulings-2026-11-10-8087` | 35988 | `0230770998d8ab78…` | COMPLETE | 2026-11-10T11:10:09.443738+00:00 | yes |
| 8092 | precheck | precheck | `8b26c4e9d` | 35071 | `ed36965123c68790…` | REFUSED | 2026-11-10T13:15:34.243155+00:00 | yes (B1, check 6) |
| 8096 | maker | — | replayed onto 709cbb9e2, built `5639f3c9c` on `claude/rulings-2026-11-10-8096` | 40074 | `75717fd8640f3e0f…` | INCOMPLETE | 2026-11-10T15:09:32.134820+00:00 | yes |
| 8098 | maker | — | read `5639f3c9c`, built `6a4df7293` | 45969 | `800eec293fb9b5d2…` | COMPLETE | 2026-11-10T15:36:10.411664+00:00 | yes |
| 8105 | precheck | precheck (round 2) | `6a4df7293` | 37862 | `d08a87c01f48e382…` | SAFE | 2026-11-10T17:44:27.320836+00:00 | advisories |
| 8112 | door | ordinary | `6a4df7293` | 82221 | `a06afe9cf0ee1662…` | SAFE | 2026-11-10T18:57:05.435700+00:00 | ledger and advisories |
| 8113 | door | bypass | `6a4df7293` | 68878 | `11d00a6849752a78…` | SAFE | 2026-11-10T18:57:05.626288+00:00 | ledger and advisories |

The table's role, bytes, digest, last line and STARTED columns are the program's (`UNITS 8`); the head and finding columns are read from each report's heading and its BLOCKING or status lines. Control (ev/history-control.txt): over a scratch root holding a planted folder 9999 whose brief names the unit and a folder 9998 of another unit, the program prints the row `| 9999 | DOOR | bypass | abc1234de | 20 | … | SAFE | 2026-11-10T00:00:00+00:00 |` and `UNITS 1`: it finds the planted unit and leaves the other out.

**Names** (by the rule of main's manifests and `carry.door_of`, which reads the agent from the name's `-NNNN` and the round from `-rN-`): the lead's eight names hold; the lane test's "read as" column below shows `door_of` reading each as its writer and round (8105 as round `2`, the rest as their first). No name differs between the rule and the engine.

**Saves** (ev/saves.txt; scripts/mksaves_8117.py, 8080's program with this unit's names): each the unit form's line naming the writer's role and number on RULINGS-RECORD-A56, one empty line, then W/<n>/FINAL.md unchanged; `body == source: True` for each. scripts/savecheck_8117.py writes header + empty line + FINAL.md to a scratch file and compares with `cmp`: `SAVES 8 FAIL 0`. Control: the 8112 save with one byte changed → `cmp DIFFERS`, `SAVES 1 FAIL 1 (control)`.

The save list root copies into REC (W/8117/saves/ → exchange/session-2026-10-11-claude/), with the lane test's line for each (ev/lane-all.txt; scripts/lane_8117.py, 8080's lane test: `carry.report` and `carry.carried_bytes` of main's engine, an archive of MAIN's tools/landing; the installed screen in `--textfile` mode with B as its reference commit; `carry.guard` over a clone checked out at MAIN; plus scripts/paths_8117.py's count of leading-tilde and temporary-folder path lines over the carried form):

| save | bytes | sha256 | cmp | first line the unit form | read as | screen at B | guard | tilde / temp lines | placed |
|---|---|---|---|---|---|---|---|---|---|
| M-RULINGS-RECORD-A56-8078-report.md | 35745 | `9977b12c0bdd998b46ff98491521593d85da90e997693e1cb306eccf698ef8c9` | equal | True | maker 8078 None, last STOPPED | `FAILING HITS: 20 \| by class: {'NEW': 2, 'PRIOR': 18}` | REFUSED: receipt-shaped string(s) naming nothing in the tree's code | 0 / 0 | not_carried |
| M-RULINGS-RECORD-A56-8087-report.md | 36104 | `c6f61ca4fe7c0fc7ad50553cc934d9a0025a076ca26496c4c1ec906cb15ed0b2` | equal | True | maker 8087 None, last COMPLETE | `FAILING HITS: 9 \| by class: {'NEW': 1, 'PRIOR': 8}` | passes | 0 / 0 | not_carried |
| DOOR-RULINGS-RECORD-A56-precheck-8092.md | 35186 | `f0a09c9ec1e17d5583d50f8470c1cba8a2cca1682815565fa16cef6d20e69f86` | equal | True | door 8092 None, last REFUSED | `FAILING HITS: 15 \| by class: {'NEW': 3, 'PRIOR': 12}` | passes | 0 / 0 | not_carried |
| M-RULINGS-RECORD-A56-8096-report.md | 40190 | `4c1b3324ea9132e4bbd7f3637a8a28ae432080bba72d4bb2f20a6cceb1eb6467` | equal | True | maker 8096 None, last INCOMPLETE | `FAILING HITS: 16 \| by class: {'NEW': 2, 'PRIOR': 14}` | passes | 0 / 0 | not_carried |
| M-RULINGS-RECORD-A56-8098-report.md | 46085 | `5f5af5a3702cf0c058346a1a7fb9fbdea4970d8de37186443bbdc7435f5ce5f2` | equal | True | maker 8098 None, last COMPLETE | `FAILING HITS: 18 \| by class: {'NEW': 2, 'PRIOR': 16}` | passes | 0 / 0 | not_carried |
| DOOR-RULINGS-RECORD-A56-precheck-r2-8105.md | 37977 | `071a26021edfc4953ab659532063b6228526391c7857c54d5ad0c318a277b75f` | equal | True | door 8105 2, last SAFE | `FAILING HITS: 15 \| by class: {'NEW': 4, 'PRIOR': 11}` | passes | 0 / 0 | not_carried |
| DOOR-RULINGS-RECORD-A56-ordinary-8112.md | 82336 | `013f79d4a78c97a3683c9b3d1a27f9d8ad5589a432ae7e75723b6c146211ab62` | equal | True | door 8112 None, last SAFE | `FAILING HITS: 14 \| by class: {'PRIOR': 14}` | REFUSED: receipt-shaped string(s) naming nothing in the tree's code | 0 / 0 | not_carried |
| DOOR-RULINGS-RECORD-A56-bypass-8113.md | 68993 | `1124bd02822bd51237c8cf609a4ec64cf462e68cc4864a9f2f90319ae6ae8916` | equal | True | door 8113 None, last SAFE | `FAILING HITS: 18 \| by class: {'PRIOR': 18}` | passes | 0 / 0 | **lane** |

- Each screen run printed `screen rc 0`. The guard's class for the two refusals comes from scripts/guardwhy_8117.py, which prints the refusal with every quoted span and digit run masked (ev/guard-why.txt): `… holds N receipt-shaped string(s) that name nothing in the tree's code`. The tilde and temp counter's control (a planted file with one of each) prints `leading-tilde path lines 1 [1] | temporary-folder path lines 1 [3]`.
- My own save (the final maker), its cmp and its lane test go in COMPLETION.json, since it is made after this file's last byte.

**`[records]`, written by program** (scripts/records_write_8117.py, ev/records-write.txt: it keeps `door_tag` and `globs` byte for byte, writes `final_maker` as my save's path with `sha256 = "at-dry"`, one lane row per save the lane test placed in the lane with `last` from `carry.report` of main's engine, and one `not_carried` row per save it held, with the reasons main's t3-trail-ledger.toml uses for the same classes (8078's two reasons joined as that manifest joins its combined rows); rows in STARTED order, asserted; every byte outside the block asserted unchanged): `records block: old 6 lines, new 17 lines; lane 1, not_carried 7`. The diff (`git diff HEAD0 NEWHEAD -- <manifest>`, 13 added and 2 removed lines): `final_maker`'s path from `…-8098-report.md` to `exchange/session-2026-10-11-claude/M-RULINGS-RECORD-A56-prep-8117-report.md`; `lane = []` becomes one row, DOOR-…-bypass-8113.md with its sha256 above and `last = "SAFE"`; a new `not_carried` list of seven rows: 8078 (the screen reads a new run and the guard a receipt-shaped string, "so the hand keeps it back on each count"), 8087, 8092, 8096, 8098 and 8105 (the screen reads at least one run as new at the base), 8112 (the guard refuses a receipt-shaped string). 8098's save leaves `final_maker` and is held by the same test. No `[[decisions]]` row; no comment line.
- **Pre-check before committing** (ev/precheck-records-check.txt): an unreferenced scratch commit of the same manifest bytes over commit (a), on stand-in i (main = MAIN), with a draft save of this report in the hand: `main check exit=0: CHECK: every pre-merge refusal passed for RULINGS-RECORD-A56 on main at d7baec247; register entry 52 is next; nothing written`, and the same line under HEAD0's engine. (A first try passed the manifest under another file name and was refused, `--manifest must be a copy of the committed manifest of its name`; re-run under its own name.)

Witnesses (ev/item3.txt; scripts/item3_8117.py and my copy of W/8100's records check), each with its control:
- `(1) keys differing HEAD0 -> NEWHEAD: 19; outside records: []` (by `tomllib`, tables and arrays of tables flattened); control, NEWHEAD's manifest with `[unit].base` changed: `keys outside records ['unit.base'] -> caught`.
- Records check over NEWHEAD's manifest and the stand-in hand: `(a) decisions rows 0`; `(b) files under the glob 9; opening in the unit form 9`; `(c) lane rows 1, door rows with last 1` (every pin equals its save's sha256, every door row's `last` its save's last line); `(d) glob files 9 named 9 equal True unnamed [] missing []`; `RECORDS: failures 0`, `exit=0`. The ninth file is the draft of my own save, the final maker.
- Controls, each `exit=1`: an unnamed save under the glob → `(d) glob files 10 named 9 equal False unnamed ['DOOR-RULINGS-RECORD-A56-ordinary-r2-9999.md']`; a `[[decisions]]` row naming maker 8098 → `decisions row door 8098: NO DOOR- save`; a save with another first line → `(b) M-RULINGS-RECORD-A56-8087-report.md: NOT in the unit form`; a lane pin changed by one hex digit → `(c) …DOOR-RULINGS-RECORD-A56-bypass-8113.md: pin or last DIFFERS`.

## 5. Item 4: the base

ev/base-start.txt (20:49:25Z, main `d7baec247`):
- merge base of main and HEAD0: `709cbb9e2…` (B).
- `git diff --name-only B MAIN`: 40 paths (ev/names-B-main.txt); `git diff --name-only B HEAD0` (ev/names-B-H0.txt) and B..NEWHEAD: the four paths exchange/DIALOG_2026-11-10.md, exchange/RULINGS_2026-11-10.md, exchange/T3_TRAIL.md, tools/landing/manifests/rulings-record-a56.toml; intersection: empty (the `comm -12` printed nothing). The lead's reading on d7baec247 holds.
- `git merge-tree --write-tree MAIN HEAD0` → `ceda93f83524aee90b72944ba9222a98b98a18e2`, `merge-tree rc=0`; at NEWHEAD (ev/mt.txt) → `062f71ab5fa4853b008451023ba240af24836bcf`, `rc=0`.
- `git diff --quiet B MAIN -- exchange/T3_TRAIL.md` → `rc=0`; evals/check_landing.py, evals/t3_trail.py and tools/session.py → `rc=0`. Main's trail verifies 32 rows (ev/item1.txt `MAIN 32 rows`), and the writer's `seq … equal True`, `prev … equal True` confirm the chain by program. **The contingency did not arise**: main's trail has not grown, so no replay and no new branch.
- Numbering on main (ev/items-4-6-7.txt, my copy of numbering.py): `rulings_at: rulings files 12 numbers 283 highest 325 at ('exchange/RULINGS_2026-10-29.md', 117)`; `HEADING over all tracked files: 2106 files; numbers above 325 headed outside rulings_at: {}`; `NEXT FREE 326`; `numbering exit=0`.
- B..MAIN under exchange/ and tools/landing/: exchange/CHECKER_CHANGES.md, exchange/PROVISIONAL_SETTINGS.md, tools/landing/CATALOGUE_MAP.md, `__main__.py`, `carry.py`, `texts.py`, manifests pg-1-recut.toml and records-parts.toml.

## 6. Item 5: the dries and the tests

**MT** (ev/mt.txt): a `--shared` clone of C under S, detached at MAIN, `git merge --no-ff --no-edit NEWHEAD` → `Merge made by the 'ort' strategy.`, `merge rc=0`; `MT 97b81629a8ee139e63be47c4438a996ed82ce5e0 parents d7baec247… 3e8b1c419… tree 062f71ab5fa4853b008451023ba240af24836bcf` (equal to the merge-tree); porcelain `0`; its origin remote removed; never pushed.

**Interim dries** (ev/dries-interim.txt, 21:26Z; scripts/dries_8117.sh over a 266-byte draft save of this report; interim, not final): engines are archives of MAIN's tools/landing and of NEWHEAD's (equal to B's, `rc=0`, manifests aside; ev/hand-engines.txt). The stand-in hand is a byte copy of REC (`REC files 1756 hand files 1756`, `diff -rq rc=0`) plus the eight saves and the draft.
- i, main's engine: `interim-i-main check exit=0: CHECK: every pre-merge refusal passed for RULINGS-RECORD-A56 on main at d7baec247; register entry 52 is next; nothing written`; `interim-i-main dry exit=0: PACKAGE 97e6d784950f1d47 — …`; NEWHEAD's engine: the same CHECK line and `PACKAGE 97e6d784950f1d47`.
- ii (main `be41bfb755b7…`, MAIN plus one fictional single-parent `land:` register entry at example.edu with a fixed date): `… on main at be41bfb75; register entry 53 is next; nothing written` and `PACKAGE 321482f53aba09c8` under both engines.
- clone porcelain after `0` each; guard_texts (main's carry.guard over MAIN's tree) `guard passed over 9 texts`, `guard rc=0` each; FINAL MAKER pinned at the draft save's digest `6d584b5eed79dc20`.
- The driver's own comparison line printed DIFFERENT for both stand-ins because it compared whole PACKAGE lines, whose out-folder names differ by engine; the digests are equal as quoted above. The comparison now takes the digest only.

**Tests**: section 7.

## 7. Test rows

**The list, by my own search at NEWHEAD** (ev/modsearch-NEWHEAD.txt; my copy of 8098's modsearch.sh over C, every `git grep` with the walled pathspecs excluded, its walker pattern widened to 8105's): `count 91` files naming a changed path or its family, `count 56` Python files with a tree walker, 51 test modules in either, each one's hit lines printed and read. On the list, with the line that puts it there (at NEWHEAD): test_landing_engine (`(root / "exchange").glob("*RULINGS*")` :618; `(REPO / "tools/landing").rglob("*")` :813; `git ls-files -z` :88); test_t3_trail (`REAL = (REPO / T3.PATH).read_bytes()` :36); test_corpus (`for path in root.rglob("*")` :2932); test_fictional_register (`ls-files -z` :400, :549); test_capability_ledger (`ls-files -z` :352); test_pii by the brief (no read of the tree in its lines). Left off, by line: test_check_landing copies the checker, session.py and pii.py (:73, :252) and the verifier (:268, :288) into benches that write their own trail, and reads none of the four paths; test_archmap reads tools/archmap.py and ARCHITECTURE_MAP.md (:112-113), and archmap's walks are packages `*.py`, tests and migrations (tools/archmap.py:105, :145, :166), none of the four paths: `archmap --check` was run instead; the other 43 modules' hits are comments, reads of other exchange files, or walkers over other roots, as 8098 section 5 and 8105 check 9 list them, with the same counts. No SQL is added, so test_tenancy_guard and test_suite_integrity are not owed.

**Runs** on MT (`97b81629a8ee…`), `SPINE_TEST_WORKER=8117 PYTHONDONTWRITEBYTECODE=1`, one module per process, my copy of 8098's run_tests.sh under nohup (pid 15852); 3.14 = `python3` (Python 3.14.3), 3.12 = W/6406/venv312 (Python 3.12.14); a module started only with the one-minute load under 100 (the waits are logged in tests/gate-waits.txt); each exit status taken by `wait` on the test's own PID. Per row, from tests/<module>-<py>.txt: start line (with the load), `Ran` line, verdict, end line.

| interpreter | module | start (load 1/5/15) | Ran | verdict | end |
|---|---|---|---|---|---|
| 3.14.3 | isolated wording test | 21:25:48Z { 29.19 21.24 32.92 } | `Ran 1 test in 22.474s` | `OK` | 21:26:18Z exit=0 |
| 3.12.14 | isolated wording test | 21:26:18Z { 56.60 28.57 35.17 } | `Ran 1 test in 27.833s` | `OK` | 21:26:49Z exit=0 |
| 3.14.3 | test_t3_trail | 21:26:49Z { 68.87 34.37 37.05 } | `Ran 17 tests in 0.144s` | `OK` | 21:26:59Z exit=0 |
| 3.14.3 | test_pii | 21:27:00Z { 75.28 37.48 38.11 } | `Ran 18 tests in 96.725s` | `OK` | 21:28:40Z exit=0 |
| 3.14.3 | test_fictional_register | 21:30:41Z { 90.40 70.24 52.56 } | `Ran 13 tests in 54.685s` | `OK` | 21:31:41Z exit=0 |
| 3.12.14 | test_t3_trail | 21:31:42Z { 91.34 73.14 54.79 } | `Ran 17 tests in 0.068s` | `OK` | 21:31:53Z exit=0 |
| 3.12.14 | test_pii | 21:31:53Z { 93.13 74.13 55.35 } | `Ran 18 tests in 119.438s` | `OK` | 21:34:04Z exit=0 |
| 3.12.14 | test_fictional_register | 21:36:05Z { 92.50 89.30 67.46 } | `Ran 13 tests in 59.617s` | `OK` | 21:37:05Z exit=0 |
| 3.12.14 | test_landing_engine | 21:37:11Z { 99.82 92.19 70.16 } | `Ran 134 tests in 1260.738s` | `OK` | 21:58:18Z exit=0 |
| 3.12.14 | test_corpus | 21:58:19Z { 55.32 57.70 65.63 } | `Ran 53 tests in 205.009s` | `OK` | 22:01:50Z exit=0 |
| 3.12.14 | test_capability_ledger | 22:01:50Z { 81.67 66.46 67.26 } | `Ran 3 tests in 2.599s` | `OK` | 22:02:00Z exit=0 |
| 3.14.3 | test_capability_ledger | 22:02:01Z { 79.24 66.62 67.31 } | `Ran 3 tests in 6.077s` | `OK` | 22:02:42Z exit=0 |
| 3.14.3 | test_corpus | 22:06:44Z { 99.17 99.66 83.62 } | `Ran 53 tests in 202.002s` | `OK` | 22:10:15Z exit=0 |
| 3.14.3 | test_landing_engine | 22:10:16Z { 98.72 99.62 87.13 } | `Ran 134 tests in 918.366s` | `OK` | 22:25:39Z exit=0 |

- `python3 -B tools/archmap.py --check` on MT: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `rc=0`.
- No output holds a `FAIL:` or `ERROR:` line or a `skipped=` count; MT's porcelain `0` before and after (`2026-11-10T22:25:39Z porcelain after 0`). No module was stopped by the gate marker or DRAIN; one start waited on the oracle count (21:34:05Z, `oracle running`), and starts waited on the load at 21:28:41Z-21:29:41Z, 21:35:05Z and 22:02:44Z-22:05:44Z.
- Not run: test_archmap (its inputs are not among the four paths; `archmap --check` ran), test_check_landing (it reads none of the four paths; check 6 ran under main's checker in section 2). Docker: no container of mine was created (`docker ps -a --filter name=8117` lists 0).

## 8. Item 6: by program, before the report

- `[[decisions]]` rows: zero, so the door-save check is vacuous; its control (a planted row naming maker 8098) is refused (section 4).
- Every save under the glob opens in the unit form (section 4, `opening in the unit form 9`); control refused.
- `git diff --name-only HEAD0 NEWHEAD` → `exchange/T3_TRAIL.md`, `tools/landing/manifests/rulings-record-a56.toml`, `name-only exit=0`; every other path blob-equal: `every other path blob-equal (ls-tree -r diff) exit=0; paths at NEWHEAD 2137` (ev/items-4-6-7.txt).
- **The sweep**, read against NEWHEAD and main d7baec247, nothing edited:
  - `[unit].title` (:3): one sitting, a source document, numbered rulings citing it; still true.
  - `[basis].statement` (:19) and the cite's `what` (:27): history of ruling 275 and the later choice; neither the cut nor main's move touches them.
  - `[substance].what_it_is` (:47): its clause on the name keeping the dialog file out of the wording test's files still holds on main (main's test_landing_engine.py:618 still globs `*RULINGS*` at the top of exchange/); its clause that one appended trail row records the sitting holds at NEWHEAD (the row is still one appended row, the trail at main a byte prefix).
  - `what_it_does_not_do` (:48): the four paths are unchanged in kind; still true.
  - The cut row's act against its record: it now names the answers, their three sets, who put the questions, and that they are set down as rulings 326 to 337; the rulings file heads 326 to 337 at its lines 5 to 146 (8105 check 3, the same blob at NEWHEAD). True.
  - Found false about behaviour, data or safety: none.

## 9. Item 7: scans and screens (counts and locations only)

ev/items-4-6-7.txt and ev/item7-controls.txt; root's tools run in place, push_scan.py `9e80d041a1f4b4c9…`, wall_paths.py `ec76e45ba034bf66…`, r241_screen.py `e712834801a0dfbe…` (the brief's sha256, whole: `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf`).
- `push_scan.py <C> HEAD0 NEWHEAD <C> MAIN`: `push set 6a4df7293..3e8b1c419: 10 objects {'commit': 2, 'tree': 6, 'blob': 2}; commits 2` / `walled paths: 0` / `hits by class: {'person-data:email': 2}` / `person-data:email: 2 at ['message 3e8b1c419', 'message 2bc69a20d']`, `exit=0`.
- `push_scan.py <C> B NEWHEAD <C> MAIN`: `push set 709cbb9e2..3e8b1c419: 47 objects {'commit': 7, 'tree': 29, 'blob': 11}; commits 7` / `walled paths: 0` / `hits by class: {'person-data:email': 7}`, `exit=0`. By addr.py (counts only), each of the seven messages: `message lines with an address 1; of them the Co-Authored-By trailer 1`.
- `wall_paths.py <C> HEAD0 NEWHEAD <C>`: `wall paths: 0 of 2 changed paths; control-character paths: 0`, `exit=0`; over B..NEWHEAD: `wall paths: 0 of 4 changed paths; control-character paths: 0`, `exit=0`.
- Control: a throwaway commit in a scratch clone of C adding one fictional line under a walled folder, `642d6812d454…`: wall_paths `wall paths: 1 of 1 changed paths; control-character paths: 0 [<the planted path>]`, `exit=1`; push_scan on the same range prints `walled paths: 1 [<the planted path>]` and exits 0 (its verdict is the printed count, not its exit status); the scratch clone was removed (`scratch clone removed: yes`).
- u0.py over `git -c core.quotePath=false diff -U0`: B..NEWHEAD `added lines 1062 | added lines whose text begins with a plus sign 0 | quoted header path lines 0 | diff --git lines 4`; HEAD0..NEWHEAD `added lines 14 | added lines whose text begins with a plus sign 0 | quoted header path lines 0 | diff --git lines 2`.
- The installed screen, for root's wording ledger only: `--textfile` over commit (a)'s message → `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0 | …`, `screen exit=0`; over commit (b)'s message → `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0 | …`, `screen exit=0`; range mode `<C> NEWHEAD --frm HEAD0` → `FAILING HITS: 2 | by class: {'PRIOR': 2} | T1 0 T2 2 | messages 2 | …`, `screen exit=0`; the two rows are PRIOR at tools/landing/manifests/rulings-record-a56.toml:37 (31 characters) and :43 (30 characters), inside the `not_carried` reasons copied in main's wording. No NEW row, so nothing to cut. The trail row has no row.

## 10. Programs

Every program by path, sha256 (16) and lines: ev/scripts-sha.txt; sources and every change beyond paths and ids: W/8117/scripts/SOURCES.txt (each copy's first line names its source and the source's sha256). Copied and used: witness.py, plant.py, plant_trail.py, row_witness.py, plant_row.py, numbering.py, guard_texts.py, standin.sh, dry.sh, run_tests.sh, modsearch.sh (from W/8098/tools); trail_row.py (W/8096/tools); landing_shapes.sh, incwd.py, addr.py, u0.py (W/8105/scripts); lane, mksaves, history, savecheck (W/8080/scripts, renamed `_8117`); records (W/8100/scripts). My own: copy_8117.py, item1_8117.py, item3_8117.py, paths_8117.py, guardwhy_8117.py, records_write_8117.py, dries_8117.sh. Not copied because a program of mine or another copy covers it: cites.py, headings.py, dialog_headings.py (the two exchange files are blob-equal to HEAD0, where 8105 and the doors ran them), item12.py and scans.sh (item1_8117.py and direct calls), 8105's c4.py (item1_8117.py), 8080's dry, final_dries and completion programs (dries_8117.sh and a completion step of my own).

## 11. For root

1. **Main and the contingency.** Main read `d7baec247` at start and before the runs (section 12 has the later reads). Main's trail has not grown since B, so item 4's contingency did not arise: no seq or prev moved, no replay, no new branch. The SUITE-SPEED gate held STREAMS/GATE-ACTIVE while I worked (`suite-speed gate, root 6319, 2026-11-11 02:21 IST, tip 005e4c2a2…`). Its tip's own changes since its merge base with main (`git diff --name-only d7baec247...005e4c2a2`, ev/suite-speed-names.txt) are 9 paths, none of them the trail, a rulings or dialog file, this manifest, evals/check_landing.py, evals/t3_trail.py, tools/session.py, a governed file or an engine module. So, measured on that tip and not on a landed main, its landing would leave this row chained; root's dry on the day of landing is the measure.
2. **The lane test holds back seven of the eight reports.** Only the bypass door's report (8113) is carried; 8078, 8087, 8092, 8096, 8098 and 8105 each hold at least one run the screen reads as new at B, and 8078 and 8112 each hold a receipt-shaped string the guard refuses (section 4). The ordinary door's report is among those held. This is the brief's lane test as run; whether to carry more by another route (a disclosed-substitution save, say) is root's.
3. **The carried door report describes the row as it stood at HEAD0.** 8113's report gives the act's length as 180 bytes and the 44-byte closing clause; at NEWHEAD the act is 136 bytes. Its sentences are about the head it read and are not false of that head; no reader of NEWHEAD's row should take them as its length.
4. **The two engines print the same PACKAGE** on each interim stand-in (`97e6d784950f1d47` on i, `321482f53aba09c8` on ii), and the final pair is in COMPLETION.json.
5. **push_scan's exit status does not carry a walled path**: on the control range it printed `walled paths: 1 […]` and exited 0, where wall_paths.py exited 1 (section 9). Read its count, not its status.
6. **Wording ledger points (to list, not to act on):** 8112 L1 (`what_it_does_not_do`, manifest :48 at NEWHEAD, :37 at HEAD0, "his choice" read two ways); 8112 L3 (commit a136ba5ca's subject, "register entry"); 8112 L4 and 8105 A2 (the screen's 31 NEW and 8 PRIOR rows on the two exchange files and the manifest); 8113 L1 (`[basis].statement`, manifest :19, the words "by itself,"); and from this prep, the range screen's two PRIOR rows at manifest :37 and :43, inside the `not_carried` reasons copied from main's wording. The cut both doors' L2 named is made (section 2).

## 12. Close

- **Main at finish** (ev/main-close.txt, 22:26:10Z): `d7baec24739ff19233c8516f7fa805589f31a323	refs/heads/main` and origin's `claude/rulings-2026-11-10-8096` still at `6a4df72938272ded9e5b49fa2fd1c4d08ecc7bf2` (nothing pushed), `ls-remote rc=0`; C's branch at `3e8b1c4190d48bbb2da5bad96d35821f5e76639f`, porcelain `0`. Main re-measured before the final dries: COMPLETION.json.
- **Removed:** W/8117/plants and W/8117/files (they held his bytes), after the witnesses and screens and before COMPLETION.json (`plants and files removed: yes`). The stand-in folder S (the REC copy, stand-ins, MT, scratch) is removed after the final dries; COMPLETION.json records it. C stays: it holds NEWHEAD.
- **What the brief asked that I did not do, and why:** no push and no pull request (root pushes); no copy of the saves into REC (root's); test_archmap as a module (section 7); cites.py, headings.py and dialog_headings.py not re-run (the two exchange files are blob-equal to HEAD0, where they ran); the final dries' lines are in COMPLETION.json, since a file cannot hold the PACKAGE of a dry over its own save.

**Not established:**
- That CI's Linux 3.12 passes; the macOS 3.12 venv is required evidence, not proof of CI.
- The real landing commit: no `run`; check 6's commits are landing-shaped, with an interim dry's message.
- What SUITE-SPEED's landing will do to this unit: it had not landed by 22:26:10Z; section 11 item 1 measures its tip only.
- Whether the carried and held reports pass the CI records door: only the engine's checks and the lane test ran here.

**Gate waits** (tests/gate-waits.txt): STREAMS/GATE-ACTIVE (`suite-speed gate, root 6319, 2026-11-11 02:21 IST, …`) appeared at 20:51Z by its file time. My one wait: from `2026-11-10T21:00:36Z` (dry.sh's first `wait dry pre-main-i` line) to `2026-11-10T21:25:21Z` (`wait-end`, my poll seeing the marker gone at 21:25:16Z), 0:24:45. During it I stopped that waiting dry and ran light steps only: the engine's `check` (no `dry`), the two commits, the witnesses of items 1-3 and 6, the scans and screens, the module search; no test, no dry and no container. Total 0:24:45; my stops move to 2026-11-11T02:12:06Z (mandatory) and 02:22:06Z (hard). Load waits under the launch cap are not gate waits and extend nothing.

**Slips, disclosed** (ev/slips.txt):
- The zsh colon modifier ate `$M:evals` in two read-only `git show` reads (`fatal: ambiguous argument`), and no file came of it; every later variable before a colon is braced.
- A `cd /tmp` in a read-only search chain (E-3); it wrote nothing. The inherited run_tests.sh still `cd`s into MT inside itself; dry.sh no longer does (incwd.py).
- The first pre-check of the records table passed the manifest under another file name and was refused by the engine for that reason alone; re-run under its own name.
- The interim dries driver compared whole PACKAGE lines and printed DIFFERENT where the digests are equal (section 6); fixed to compare the digest.
- An `echo` of a separator made of equals signs failed in zsh once (no effect).
- Engine `check` ran while the gate marker stood (light, nothing written); no test and no dry did.
- The first draft of this report shared a 29-character run with a rulings file in a table header (the lane test's screen read it as NEW); the table became a list and the draft was screened again with NEW 0.

COMPLETE
