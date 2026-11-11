*Saved verbatim from the report of maker 8133 on RULINGS-RECORD-A56; nothing below this line is added or removed.*

#8133 — MAKER: rulings-record-recut. RULINGS-RECORD-A56 built again as one commit on main d7baec247, the withheld phrase marked in place, on `claude/rulings-record-a56-recut-8133`

Status: COMPLETE at NEW `ef2f0a96b` on main `d7baec247` (the last line). Root scans and pushes, copies the two saves, dries, pins and launches a fresh signing door; one question for root first (section 16, item 1).

Times are from `date -u` or the scripts' `date -u +%FT%TZ`. The clock started at `2026-11-11T05:35:59.476248+00:00` (W/8133/STARTED). W is the campaign's review folder the brief names; P is the folder `rulings-recut-8133` under the worktrees root; C = P/clone (my fresh clone, the branch's only home); S = P/s (OLD's scratch files, the stand-in hand, stand-ins, scratch). RC is root's clone the brief names (read only, `GIT_OPTIONAL_LOCKS=0`). M = `d7baec24739ff19233c8516f7fa805589f31a323`; OLD = `3e8b1c4190d48bbb2da5bad96d35821f5e76639f`; NEW = `ef2f0a96bb13e1603b2e284dd7c2eff86135d732`. Evidence is under W/8133/ev/ and W/8133/tests/; every figure below is copied from those files. "The withheld phrase" is the brief's name for the bytes item 1 replaces; this report gives only its length.

## 0. Main and the clone

- **Main at start** (ev/main-start.txt, 05:36:53Z): `d7baec24739ff19233c8516f7fa805589f31a323	refs/heads/main`, `ls-remote rc=0`. It equals the M root read.
- **Main mid-run** (ev/main-mid.txt, 05:55:24Z): the same line. **Main before the final dries and at finish:** COMPLETION.json (written after this file's last byte).
- **The clone** (ev/clone.txt): `git clone --no-checkout --single-branch --branch main --reference <H's object store>` of the GitHub URL, `clone rc=0`; origin/main = M; the local branch `claude/rulings-record-a56-recut-8133` created at M, porcelain `0`. Only main was fetched; nothing was fetched from RC or from any other ref.
- **OLD's four files** were read only by `git -C RC show "OLD:<rel>"` into S/old/ (blob ids printed at the read: dialog `3d2c56c1da6e982ddda1c54b5386452f31ecc790`, rulings `b324b77a9f2ff456a1827ca5598b5261407d937f`, trail `87eb091e0f56ec145010b2ca6df520ca24984545`, manifest `638c18b680c4b03e5ce6cf85e6eb9b1c6fa53d04`); S/old/ is deleted at the close (section 19).

## 1. NEW

NEW = **`ef2f0a96bb13e1603b2e284dd7c2eff86135d732`** on `claude/rulings-record-a56-recut-8133` in C. Not pushed.

- Parent M; tree `f363498831d8d0d226f5fed437cba44fa77e1dac`; author and committer `Claude Opus 5.5` at the vendor's no-reply address (as OLD's commits); `commit rc=0`, porcelain `0` after (ev/commit.txt).
- Subject: `exchange: set down the founder's answers of 2026-11-10 as rulings 326 to 337 with their source document, one phrase of an option he did not choose withheld and marked in place, one T3 trail row and the record's manifest`. Then one empty line and the brief's two trailer lines; `git interpret-trailers --parse` prints exactly those two lines (the Co-Authored-By line and the Claude-Session line). The message holds no worker id, private path, clock, round, door or A-series label (W/8133/commit-msg.txt; ev/commit-message.txt is `git log -1 --format=%B` of NEW).
- `git rev-list --count M..NEW` → `1`; `git diff --name-status M NEW` → `A exchange/DIALOG_2026-11-10.md`, `A exchange/RULINGS_2026-11-10.md`, `M exchange/T3_TRAIL.md`, `A tools/landing/manifests/rulings-record-a56.toml`; numstat `857 0`, `156 0`, `1 0`, `51 0`.

Files changed (M → NEW; OLD for comparison; sha256 16 hex of the file's bytes):

| path | NEW lines / bytes / sha256 | OLD lines / bytes / sha256 |
|---|---|---|
| exchange/DIALOG_2026-11-10.md | 857 / 31597 / `9481a20a1efa4803` | 857 / 31478 / `59105b31dbeb3556` |
| exchange/RULINGS_2026-11-10.md | 156 / 5759 / `1debb6d92f7cc988` | 156 / 5738 / `45dae9197e13cb80` |
| exchange/T3_TRAIL.md | 64 / 13003 / `9d61a4f26bb95da8` (M: 63 / 12662) | 64 / 13003 / `9d61a4f26bb95da8` |
| tools/landing/manifests/rulings-record-a56.toml | 51 / 4454 / `90217cee19561341` | 48 / 3814 / `42de8ce449579a1e` |

- **Revert** (nothing is pushed or landed): delete C, or in C check out another ref and `git branch -D claude/rulings-record-a56-recut-8133`. If root pushes NEW, a reviewed pull request reverting `ef2f0a96b` takes it back; after a landing, the reversal is the reviewed-reversal form the engine generates (its land message's Reversal paragraph).
- **Branch sha pushed:** none.
- **What no object here holds** (ev/scans.txt): the old dialog blob `3d2c56c1d…` is reachable from no ref of C (`reachable from any ref of the clone: 0`); C's own store is 11 loose objects and no pack (NEW and one scratch commit of the same tree, 5 trees, 4 blobs), none of them that blob; OLD itself is absent from C. The blob IS visible to C through the borrowed store named in C's alternates (ev/ci-precedent.txt: `H holds the old dialog blob 3d2c56c1d: blob`, `H holds OLD 3e8b1c419: no`). A push of NEW sends only objects reachable from NEW that origin lacks, so that blob is not among them; root decides whether H's store matters for its pushes.

## 2. Item 1: line 798

ev/edit.txt (scripts/edit_8133.py; the brief's strings taken from W/8133/BRIEF.md by scripts/strings_8133.py into W/8133/strings.json after checking the brief's sha256, never typed):
- `item 1: OLD line 798 opens with the 14-byte anchor True | ends with the 19-byte anchor True | withheld phrase bytes 14 | line bytes 47`.
- New line 798 is the brief's string, 79 bytes (witness b).

## 3. Item 2: the head line

- `item 2: OLD line 3 bytes 105 | opens with the brief's words True | sentences ending '. ' 0 | ends with a full stop True` (one sentence of 105 bytes, as the brief says).
- New line 3 = OLD's line 3, one space, the brief's sentence: 192 bytes. `dialog: lines 857 bytes 31478 -> 31597 | new line 3 bytes 192 | new line 798 bytes 79`. No cited line number moves: the file keeps 857 lines and every other line is byte-equal (witness b).

## 4. Item 3: the rulings label

- The search first (the brief's order): `git grep -n "Full text as shown"` over M's tree with the walled exclusions → no line, `rc=1`. Over W/8098/tools/ and W/8105/scripts/ (and 8117's copies): witness.py (`CITE` and the cite-line filter), plant.py (plant g's cite, on ruling 330), cites.py, row_witness.py and trail_row.py parse the label. I adapted only my own copy of witness.py (section 6); plant.py's plant g acts on ruling 330, whose label is unchanged, so my copy runs as copied; cites.py, row_witness.py and trail_row.py were not copied (the row is OLD's byte for byte, item 5; the cites are re-checked by witness.py).
- `item 3: OLD line 144 equals the brief's OLD label True | lines holding that label 1`; `rulings: lines 156 bytes 5738 -> 5759`.

## 5. Item 4: the manifest

`[unit]` and `[substance]` by scripts/edit_8133.py: `item 4: what_it_is holds the words once True`; `manifest: lines 48 bytes 3814 -> 3897 | lines changed [4, 6, 47]` (branch, base, what_it_is). Then `[records]` by scripts/records_write_8133.py (ev/records-write.txt): `records block: old 17 lines, new 20 lines; lane 3, not_carried 8`, `manifest bytes 4454 sha256 90217cee19561341…`, `records_write exit=0`.

**The lane test, re-run at M** (ev/lane-all.txt, 05:41:08Z to 05:42:57Z; scripts/lane_8133.py is 8080's lane test through 8117's copy: `carry.report` and `carry.carried_bytes` of M's engine (an archive of M's tools/landing), the installed screen in `--textfile` mode with M as its reference commit, `carry.guard` over a clone at M; then scripts/paths_8133.py's leading-tilde and temporary-folder line counts over the carried form). The stand-in hand is a byte copy of REC (`REC files 1765 hand files 1765`, `diff -rq rc=0`) plus W/8133/saves/. Every screen run printed `screen rc 0`; every tilde and temporary count is 0; the guard's class for the two refusals (ev/guard-why.txt, masked): `… holds N receipt-shaped string(s) that name nothing in the tree's code`.

| save | bytes | sha256 (16) | read as, last | screen at M | guard | placed |
|---|---|---|---|---|---|---|
| M-RULINGS-RECORD-A56-8078-report.md | 35745 | `9977b12c0bdd998b` | maker 8078, STOPPED | NEW 2, PRIOR 18 | REFUSED, receipt-shaped | not_carried (unchanged) |
| M-RULINGS-RECORD-A56-8087-report.md | 36104 | `c6f61ca4fe7c0fc7` | maker 8087, COMPLETE | NEW 1, PRIOR 8 | passes | not_carried (unchanged) |
| DOOR-RULINGS-RECORD-A56-precheck-8092.md | 35186 | `f0a09c9ec1e17d55` | door 8092, REFUSED | NEW 3, PRIOR 12 | passes | not_carried (unchanged) |
| M-RULINGS-RECORD-A56-8096-report.md | 40190 | `4c1b3324ea9132e4` | maker 8096, INCOMPLETE | NEW 2, PRIOR 14 | passes | not_carried (unchanged) |
| M-RULINGS-RECORD-A56-8098-report.md | 46085 | `5f5af5a3702cf0c0` | maker 8098, COMPLETE | NEW 2, PRIOR 16 | passes | not_carried (unchanged) |
| DOOR-RULINGS-RECORD-A56-precheck-r2-8105.md | 37977 | `071a26021edfc495` | door 8105 round 2, SAFE | NEW 4, PRIOR 11 | passes | not_carried (unchanged) |
| DOOR-RULINGS-RECORD-A56-ordinary-8112.md | 82336 | `013f79d4a78c97a3` | door 8112, SAFE | PRIOR 14 | REFUSED, receipt-shaped | not_carried (unchanged) |
| DOOR-RULINGS-RECORD-A56-bypass-8113.md | 68993 | `1124bd02822bd512` | door 8113, SAFE | PRIOR 18 | passes | lane (unchanged) |
| M-RULINGS-RECORD-A56-prep-8117-report.md | 42938 | `2d9d185a66dfe15b` | maker 8117, COMPLETE | PRIOR 10 | passes | lane (was final_maker) |
| DOOR-RULINGS-RECORD-A56-banner-8123.md | 32138 | `d8044748234f3782` | door 8123, SAFE | PRIOR 8 | passes | lane, `last = "SAFE"` (new row) |
| DOOR-CI-376-libration-door.md | 16332 | `04af8ed54a58afa9` | the CI door, RECORDS SAFE | NEW 1, PRIOR 6 | passes | not_carried (new row) |

- No row OLD's manifest has moved: the eight it names stand as they were, and the lane test at M places each where OLD placed it.
- 8117's save leaves `final_maker` and is a lane row with no `last` (a maker row); 8123's save is a lane row with its `last`; the CI save is a `not_carried` row with the screen's reason in main's wording, placed last in the list as main's t3-trail-ledger.toml places its own (its path stands outside the unit's glob, as that precedent's does; `globs` is unchanged as the brief says).
- `final_maker` = `exchange/session-2026-10-11-claude/M-RULINGS-RECORD-A56-recut-8133-report.md`, `sha256 = "at-dry"`. The engine's name rule admits it: `carry.door_of` reads the agent from the name's `-8133-report.md` and finds no round (`-recut-` is not `-r<digits>-`); every dry's `check` passed with it (section 8).

**The `[records]` diff against OLD's** (by `diff`, OLD's scratch manifest against NEW's): line 32 `final_maker`'s path from `…-prep-8117-report.md` to `…-recut-8133-report.md`; two lane rows added after line 34, 8117's save (its sha256, no `last`) and 8123's save (its sha256, `last = "SAFE"`); one `not_carried` row added after line 43, the CI save. Outside `[records]`: line 4 (`branch`), line 6 (`base`), line 47 (`what_it_is`, the brief's clause inserted after the words the brief names). `[basis]`, `[deps]`, `[merge]`, `id`, `title`, `tip`, `rulings` and `what_it_does_not_do` are byte-equal (witness b). No comment line; no `[[decisions]]` row.

## 6. Item 5: the trail

- `item 5: M's trail bytes 12662 lines 63 | equal to OLD's first 63 lines True | OLD lines 64`; NEW's trail = M's trail plus OLD's line 64, asserted byte-equal to OLD's whole file. M's trail has not grown: no stop.
- M's trail verifies 32 rows (ev/iteme-trail.txt): `t3_trail: exchange/T3_TRAIL.md verifies: 32 row(s), last row sha256 30083e93c2bc5abe107b59aec4a81b5584403941832de27a7ce70fcdf4bbf6bc`, `exit=0`.

## 7. Witnesses

**a.** `rev-list --count M..NEW` `1`; name-status exactly the four paths; porcelain `0` (section 1).

**b.** ev/itemb.txt (scripts/itemb_8133.py; the strings from W/8133/strings.json; NEW's files by `git show NEW:`; OLD's trail blob id from `git -C RC rev-parse "OLD:exchange/T3_TRAIL.md"`):
- `ok   dialog: lines differing [3, 798] (want [3, 798]); NEW lines 857`
- `ok   dialog line 798 equals the brief's string (79 bytes)`
- `ok   dialog line 3 equals OLD's line 3 (105 bytes), one space, the brief's sentence (192 bytes)`
- `ok   rulings: lines differing [144] (want [144]); NEW lines 156`; `ok   rulings line 144 equals the brief's new label`
- `ok   trail blob at NEW 87eb091e0f56ec145010b2ca6df520ca24984545 equals OLD's 87eb091e0f56ec145010b2ca6df520ca24984545`
- `manifest keys differing OLD -> NEW: 11: records.final_maker.path, records.lane[1].path, records.lane[1].sha256, records.lane[2].last, records.lane[2].path, records.lane[2].sha256, records.not_carried[7].path, records.not_carried[7].why, substance.what_it_is, unit.base, unit.branch`; `ok   manifest: keys differing outside unit.branch, unit.base, substance.what_it_is and records: []`; `ok   manifest: every line outside [records] and the three keys byte-equal to OLD's, no comment line`
- `ITEM B failures 0`, `itemb exit=0`.
- Control (ev/itemb-control.txt, `--plant`: one byte appended to the dialog, the rulings file and the trail; for the manifest a comment line, since one stray byte stops `tomllib`): `FAIL dialog: lines differing [3, 798, 858]`, `FAIL rulings: lines differing [144, 157]`, `FAIL trail blob at NEW aa538b39b7f9377a52f4a5caf2683a6c21558a52 equals OLD's …`, `FAIL manifest: every line outside [records] …`, `ITEM B failures 4`, `itemb control exit=1`.

**c. The source witness.** The derived source (ev/derive.txt, scripts/derive_8133.py): `extraction bytes 42796 sha256 b0b25dae994853a13af1a671625d06df93fb3c29ae4367f210a61912c47a8f52` (the brief's); `phrase bytes 14 | strings holding it 1 | occurrences in that string [1] | occurrences in the raw bytes 1`; `derived by raw substitution | bytes 42828 sha256 5f42eaf4631b82c2… | byte difference 32 | strings 144 | differing strings 1 | the differing string is the original with one substitution True | key path ['sets', '2', 'questions', '2', 'options', '1', 'preview']`; `derive exit=0`. Written to W/8133/source-withheld.json; the extraction was never copied unchanged.
- My copy of 8098's witness.py (through 8117's) over NEW's two exchange files (written by `git show NEW:` to W/8133/files/) and the derived source, first ruling 326 (ev/itemc.txt): `WITNESS GREEN`, `witness exit=0`. The same over the underived extraction: `FAIL dialog A58 'Pace': option 2 preview not a contiguous run in its block`, `WITNESS RED: 1 failures`, `witness exit=1`.
- **How the witness was adapted** (scripts/SOURCES.txt): (1) its rulings-line-3 check, which required the rulings file's line 3 to equal the dialog's, now requires the dialog's line 3 to equal the rulings file's line 3, one space, the brief's head sentence; (2) its cite pattern admits the brief's withheld-phrase label, and a new check requires that label exactly on the one cite whose range holds the dialog's token line and nowhere else; (3) cite lines are found by their common opening words. Nothing else of it changed.
- 8098's nine plants (a)-(i) rebuilt by my copy of plant.py under W/8133/plants/ from NEW's files and the derived source, each red (ev/itemc-plants.txt), each `witness exit=1`: (a) `FAIL dialog A57 'Gate': option 1 preview not a contiguous run in its block` / `WITNESS RED: 1 failures`; (b) `FAIL dialog: message found 0 times, not once` / `1 failures`; (c) `FAIL dialog A57 'Gate': question not a contiguous run in its block` / `1 failures`; (d) `FAIL dialog A57 'Gate': option 2 description not a contiguous run in its block` / `1 failures`; (e) `FAIL rulings 330: description not a contiguous run in its ruling`, `FAIL rulings line 62: says what the dialog file does not` / `2 failures`; (f) `FAIL rulings: a not-chosen description appears (A57 'Gate')` / `1 failures`; (g) `FAIL rulings 330: the cite does not open on its header and hold its selection line in its block` / `1 failures`; (h) `FAIL rulings line 69: says what the dialog file does not` / `1 failures`; (i) four `FAIL dialog A57 'Gate': …` lines, eight `FAIL rulings 33x: the cite does not open …` lines (330 to 337) and `FAIL rulings line 64: …` / `WITNESS RED: 13 failures`.
- Three plants of my own for the adaptations, each red: (j) the head sentence dropped from the dialog's line 3 → `FAIL rulings: the whose-words line is not the dialog file's line 3 less its head sentence`; (k) line 144 back to the plain label → `FAIL rulings 336: the withheld-phrase label stands where the token is not, or is missing where it is`; (l) the withheld label moved to ruling 326's cite → the same line for 326 and 336, `WITNESS RED: 2 failures`.
- The plants and W/8133/files/ hold his words; they are removed before COMPLETION.json (section 19).

**d. The phrase is gone** (ev/scans.txt, ev/person-terms-*.txt; root's W/6319/tools/person_terms.py, run in place, never copied):
- `person_terms.py <C> M NEW`: `person terms: NEW 0, INHERITED 0, over 10 new object(s) of d7baec247..ef2f0a96b`, `exit=0`.
- File mode over the commit message, this report, every save under W/8133/saves/ and source-withheld.json: COMPLETION.json (run at the close, over the final bytes, since this file cannot carry a run over itself).
- Control: `person_terms.py RC M OLD`: `NEW exchange/DIALOG_2026-11-10.md:798` / `person terms: NEW 1, INHERITED 0, over 47 new object(s) of d7baec247..3e8b1c419` / `exit=1` (ev/person-terms-control.txt): one NEW location, the one root measured.

**e. Trail and check 6** (ev/iteme-trail.txt, ev/check6.txt):
- At NEW (cwd C by incwd.py): `t3_trail: exchange/T3_TRAIL.md verifies: 33 row(s), last row sha256 37e961d91d06f8963b7180c90b83765a7576ae3fa3a60f7300d3d843d4116088`, `exit=0`; OLD's row 33 hashed by `shasum -a 256` over its line without the LF gives the same digest.
- Check 6 under M's own evals/check_landing.py, in the stand-in clone S/cl checked out at M (my copy of 8105's landing_shapes.sh; the land message is the interim2 stand-in-i dry's under M's engine, ev/land-msg-interim2-i-main.txt; `merge-tree MAIN HEAD: f363498831d8d0d226f5fed437cba44fa77e1dac rc=0`, NEW's own tree):
  - landing-shaped `b33886112ca8…` (NEW's tree, parent M): `• T3 trail: ✓ chain verifies over 33 row(s) at head (32 at base, its bytes kept as a prefix); 1 governed path(s) touched`, `check_landing: ✓ all six checks clean`, `exit=0`;
  - the same with the trail at M's bytes, `23a26e3efca8…`: `• T3 trail: ✗ REFUSED — 1 governed path(s) touched, and the trail holds 32 row(s) at base and 32 at head: a governed change brings its trail row in the same range`, `check_landing: ✗ REFUSED — check(s) 6`, `exit=1`; check 6 alone;
  - M..NEW as committed: `• trailers: ✗ REFUSED 1 commit(s)` (no landing-basis trailer on a maker head, KNOWN-ROOT), the trail ✓, `check_landing: ✗ REFUSED — check(s) 3`, `exit=1`.
  - The four trail plants of 8117's item 1 were not rebuilt (the brief does not ask them; the row is OLD's byte for byte); landing_shapes.sh printed `MISSING plant …` for each and ran nothing for them. `clone porcelain: 0`.

**f. Dries:** section 8. **g. Tests:** section 9. **h. Saves and records:** section 10. **i. The sweep:** section 11. **j. Scans:** section 12.

## 8. Dries

Engines: archives of M's tools/landing and of NEW's (the same bytes, manifests aside). Stand-ins by my copy of standin.sh (stand-in ii adds one single-parent `land:` commit appending a fictional register entry, identity at example.edu, dates fixed at 2026-11-10T12:00:00Z); the stand-in hand is the REC copy plus W/8133/saves/ plus the save of this report as it stood at each dry.
- **Interim, over a draft save, on a scratch commit of NEW's tree** (`d16461747…`, never a ref; ev/dries-interim-scratch.txt, 05:44Z), to drive item 4 before committing: i `check exit=0: CHECK: every pre-merge refusal passed for RULINGS-RECORD-A56 on main at d7baec247; register entry 52 is next; nothing written`, `PACKAGE e0c6925074d25206` under both engines; ii `… on main at e2e19b120; register entry 53 is next; nothing written`, `PACKAGE 5e0c4356a79a7fd3` under both; porcelain 0; guard_texts `guard passed over 10 texts`, `guard rc=0` each.
- **Interim2, over a draft save, at NEW** (ev/dries-interim2.txt): i the same CHECK line, `PACKAGE c7179391fb89fe7e` under both engines; ii the same CHECK line on `e2e19b120`, `PACKAGE 6e996463d2b07bc3` under both; `the two engines print the same PACKAGE line` for each; porcelain 0 and `guard passed over 10 texts` each. Its land message is the one check 6 used.
- **Final pair:** COMPLETION.json (`final_dries`), over the real save of this report.

## 9. Tests (witness g)

On C at NEW (NEW is one commit on M, so its tree is the merged tree; porcelain 0 before and after: `2026-11-11T06:41:27Z porcelain after 0`), `SPINE_TEST_WORKER=8133 PYTHONDONTWRITEBYTECODE=1`, one module per process, my copy of 8098's run_tests.sh (through 8117's) under nohup; 3.14 = `python3` (Python 3.14.3), 3.12 = W/6406/venv312 (Python 3.12.14). Before each module the driver checked DRAIN, GATE-ACTIVE, the oracle count and a one-minute load under 100, and polled the markers every 10 s while it ran; each exit status is `wait` on the test's own PID. Rows (ev/test-rows.txt, from tests/<module>-<py>.txt by scripts/rows_8133.py: interpreter, module, start and load 1/5/15, the `Ran` and verdict lines verbatim, end):

| interpreter | module | start (load) | Ran | verdict | end |
|---|---|---|---|---|---|
| Python 3.14.3 | the isolated wording test | 05:48:19Z { 15.89 16.35 16.11 } | `Ran 1 test in 5.425s` | `OK` | 05:48:29Z exit=0 |
| Python 3.12.14 | the isolated wording test | 05:48:29Z { 16.89 16.55 16.18 } | `Ran 1 test in 7.464s` | `OK` | 05:48:39Z exit=0 |
| Python 3.14.3 | test_t3_trail | 05:48:39Z { 16.93 16.58 16.20 } | `Ran 17 tests in 0.027s` | `OK` | 05:48:49Z exit=0 |
| Python 3.14.3 | test_pii | 05:48:49Z { 15.01 16.18 16.06 } | `Ran 18 tests in 40.842s` | `OK` | 05:49:39Z exit=0 |
| Python 3.14.3 | test_fictional_register | 05:49:39Z { 16.09 16.12 16.03 } | `Ran 13 tests in 33.277s` | `OK` | 05:50:20Z exit=0 |
| Python 3.12.14 | test_t3_trail | 05:50:20Z { 16.21 16.16 16.05 } | `Ran 17 tests in 0.046s` | `OK` | 05:50:30Z exit=0 |
| Python 3.12.14 | test_pii | 05:50:30Z { 15.09 15.93 15.97 } | `Ran 18 tests in 45.112s` | `OK` | 05:51:20Z exit=0 |
| Python 3.12.14 | test_fictional_register | 05:51:21Z { 19.50 16.94 16.34 } | `Ran 13 tests in 51.568s` | `OK` | 05:52:21Z exit=0 |
| Python 3.12.14 | test_landing_engine | 05:52:26Z { 27.85 19.76 17.43 } | `Ran 134 tests in 748.093s` | `OK` | 06:04:58Z exit=0 |
| Python 3.12.14 | test_corpus | 06:04:58Z { 27.01 27.23 23.53 } | `Ran 53 tests in 120.248s` | `OK` | 06:07:09Z exit=0 |
| Python 3.12.14 | test_capability_ledger | 06:07:09Z { 27.43 26.62 23.76 } | `Ran 3 tests in 2.246s` | `OK` | 06:07:19Z exit=0 |
| Python 3.12.14 | test_check_landing | 06:07:19Z { 27.66 26.70 23.82 } | `Ran 103 tests in 533.990s` | `OK` | 06:16:22Z exit=0 |
| Python 3.14.3 | test_capability_ledger | 06:16:22Z { 66.29 57.22 41.71 } | `Ran 3 tests in 3.143s` | `OK` | 06:16:32Z exit=0 |
| Python 3.14.3 | test_corpus | 06:16:32Z { 67.56 57.80 42.09 } | `Ran 53 tests in 280.276s` | `OK` | 06:21:24Z exit=0 |
| Python 3.14.3 | test_check_landing | 06:21:24Z { 75.73 67.55 50.98 } | `Ran 103 tests in 407.661s` | `OK` | 06:28:15Z exit=0 |
| Python 3.14.3 | test_landing_engine | 06:28:16Z { 57.28 61.45 55.09 } | `Ran 134 tests in 787.263s` | `OK` | 06:41:27Z exit=0 |

- `python3 -B tools/archmap.py --check` on C at NEW: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `rc=0`.
- No output holds a `FAIL:` or `ERROR:` line or a `skipped=` count; no module was stopped by a marker; no container of mine was created (`docker ps -a --filter name=8133` lists 0).
- **The module list, by my own search at NEW** (ev/modsearch-NEW.txt; my copy of 8098's modsearch.sh, every `git grep` with the walled exclusions): `count 92` files naming a changed path or its family, `count 57` Python files with a tree walker, 51 test modules in either; their hit lines read. On the list, with the line that puts it there: test_landing_engine (manifests read by name :792, :811, :1901; `(REPO / "tools/landing").rglob("*")` :813; `ls-files -z` :88), test_t3_trail (the real trail), test_corpus (`root.rglob("*")` :2932), test_fictional_register (`ls-files -z` :400, :549), test_capability_ledger (`ls-files -z` :352), test_pii (by the brief), and test_check_landing, whose benches copy the checker and the trail verifier (its TRAIL at :267); it is on 8117's left-off list and I ran it. 8117's list (the wording test, test_t3_trail, test_pii, test_fictional_register, test_landing_engine, test_corpus, test_capability_ledger) is all run here, on both interpreters. Left off, by their lines: test_archmap (archmap's walks are packages, tests and migrations; `--check` ran instead); the other 43 modules' hits are comments, other exchange files or walkers over other roots (console, web, packages). No SQL is added, so test_tenancy_guard and test_suite_integrity are not owed.

## 10. Saves and records (witness h)

The saves root copies into REC (W/8133/saves/ → exchange/session-2026-10-11-claude/):

| save | bytes | sha256 | cmp | first line | lane test |
|---|---|---|---|---|---|
| DOOR-CI-376-libration-door.md | 16332 | `04af8ed54a58afa978d52ca46ff1768fed336e16e9de3176b30909e70a037f21` | equal | the precedent's form, naming pull request #376 and RULINGS-RECORD-A56 | not_carried (NEW 1 at M) |
| M-RULINGS-RECORD-A56-recut-8133-report.md | COMPLETION.json | COMPLETION.json | COMPLETION.json | the unit form, maker 8133 | COMPLETION.json |

- The CI save: header line, one empty line, then W/6319/ci-records-door-pr376-review.md (16110 bytes) less one empty line after its last line, as REC's DOOR-CI-370-libration-door.md is to W/6319/ci-records-door-pr370-review.md (ev/ci-precedent.txt: `body==src False | body==src[:-1] True | source ends with two LF True`). scripts/savecheck_8133.py: `cmp equal | first line the form True`, `SAVES 1 FAIL 0`; control, one byte changed: `cmp DIFFERS`, `SAVES 1 FAIL 1 (control)`, exit 1.
- REC already holds 8117's and 8123's saves (sha256 `2d9d185a66dfe15b…` and `d8044748234f3782…`, the pins above); root copies only the two saves in W/8133/saves/.
- Records check (ev/itemh.txt; scripts/records_8133.py, W/8100's check through 8117's copy, adapted for a named row outside the glob; scripts/item3_8133.py drives it), NEW's manifest over the stand-in hand: `(a) decisions rows 0`; `(b) files under the glob 11; opening in the unit form 11`; `(c) lane rows 3, door rows with last 2` (every pin equals its save's sha256, every door row's `last` its save's last line); `(e) named outside the glob: DOOR-CI-376-libration-door.md: present, in the CI save form`; `(d) glob files 11 named under the glob 11 equal True unnamed [] missing []; named outside the glob 1`; `RECORDS: failures 0`, exit 0. The eleventh file under the glob is the draft of my own save.
- Controls, each exit 1: an unnamed save under the glob → `(d) glob files 12 named under the glob 11 equal False unnamed ['DOOR-RULINGS-RECORD-A56-ordinary-r2-9999.md']`; a `[[decisions]]` row naming maker 8098 → `decisions row door 8098: NO DOOR- save`; a save with another first line → `(b) M-RULINGS-RECORD-A56-8087-report.md: NOT in the unit form`; a lane pin changed by one hex digit → `(c) …bypass-8113.md: pin or last DIFFERS`; the CI save with another first line → `(e) … MISSING or NOT in the CI save form`; a door row's `last` changed → `(c) … pin or last DIFFERS`.

## 11. The sweep (witness i)

Every sentence of NEW's four files, the commit message and the interim2 dry's texts (land-msg.txt, banner.txt, banner-wrapped.txt, log-entry.txt, the four READMEs) that says or implies the source document is whole, exact, verbatim, as written, as shown or unchanged, found by a keyword pass (verbatim, byte for byte, byte-equal, as written, as shown, as he sent, as he was shown, exact, unchanged, whole, in full, word for word, full text, complete, withheld; printed as path, line and keyword only) and then read, judged against the files as they now stand. Nothing was edited beyond items 1 to 4.

| where | what it says, in brief | judgment |
|---|---|---|
| DIALOG:3 | whose words the file holds, then that one phrase of one unchosen option is withheld and marked at line 798 | true (witness b and c) |
| DIALOG:5 | the founder's message follows as he sent it | true: the message is found once, unchanged (witness c, plant b) |
| DIALOG:8, 9 (his message) and 20, 49, 149, 163, 232, 243, 247, 254, 259, 270, 289, 293, 331, 396, 412, 458, 572, 591, 620, 622, 627, 629, 638, 675, 687, 808, 812 | his message, and words of the questions, options and selections he was shown; they speak of other things (his rulings' road into the repository, landing proofs, the decision log, a ruling kept as written) | not claims about this file; not judged as such |
| RULINGS:3 | whose words the file holds | true; it claims no wholeness |
| RULINGS:15, 28, 41, 54, 67, 80, 93, 106, 119, 132, 156 | "full text as shown" at a cited range of the dialog | true: none of the eleven ranges holds a withheld byte (the token's line, 798, lies only in 757-804) |
| RULINGS:144 | the same label with the withheld phrase said, range 757-804 | true |
| RULINGS:112, 114 (ruling 334) | the label he selected and its description, on how his rulings reach the repository | not false: the withheld phrase is root's text inside an unchosen option; his message, selections and rulings are byte-equal to OLD's |
| T3_TRAIL:64 (row 33) | the act names his answers and the rulings that set them down; the citation covers DIALOG:14-857 | not false: it claims no wholeness; the cited range still opens and closes on the same lines |
| manifest:3 `title` | his answers "as he was shown them in a source document" | not false (his answers and what he chose are whole); a wording point: one phrase of what he was shown is now withheld |
| manifest:50 `what_it_is` | "holds, as written, …, with one phrase of an option he did not choose withheld and marked in place" | true; a wording point: "as written" and "withheld" stand in one sentence |
| manifest:51 `what_it_does_not_do` | no ruling restates more than its header, first sentence, choice and unchosen labels | true; no wholeness claim |
| commit message subject | the source document with one phrase of an unchosen option withheld and marked in place | true |
| land-msg:1, banner:1, banner-wrapped:1, log-entry:2, each README:5 | the title, as manifest:3 | as manifest:3 |
| land-msg:3, banner:1, banner-wrapped:4-5, log-entry:4 | `what_it_is`, as manifest:50 | as manifest:50 |
| land-msg:6, banner-wrapped:11 | `what_it_does_not_do` | true |
| land-msg:31, log-entry:6, README-doors:9, README-makers:11, README-records-1-doors:9, README-records-1-makers:9 | "No carried report is a save with withheld spans" and a table column of spans withheld | true in the engine's sense (no carried file is a disclosed-substitution save); a wording point: a reader may take "withheld" here for the dialog's withheld phrase |
| README-records-1-doors:5, README-records-1-makers:5 | the carried files are the hand's saves "byte for byte" but for a disclosed redaction | true of the saves; not about the dialog file |
| banner:1 "3 carried door reports read it"; land-msg:26-28 | the carried door reports (8113, 8123 and the signing door's place) and their headings | not false (each heading names the head it read, and land-msg quotes both headings), but too wide: 8113 read 6a4df7293 and 8123 read OLD 3e8b1c419; neither read NEW, whose dialog differs from theirs in lines 3 and 798. This widens 8123's own A2 (and the CI review's G3.2), now that 8123's report is carried too |

Found false about what the record holds, or about behaviour, data or safety: **none**. The wording points go to 'For root'.

## 12. Scans (witness j), counts and locations only

ev/scans.txt (05:46:24Z), root's tools run in place: person_terms.py sha256 `2187bec73edf7ae0…`, push_scan.py `9e80d041a1f4b4c9…`, wall_paths.py `ec76e45ba034bf66…`, r241_screen.py `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf` (the brief's, whole).
- `push_scan.py <C> M NEW <C> M`: `push set d7baec247..ef2f0a96b: 10 objects {'commit': 1, 'tree': 5, 'blob': 4}; commits 1` / `walled paths: 0` / `hits by class: {'person-data:email': 1}` / `person-data:email: 1 at ['message ef2f0a96b']`, `push_scan exit=0`. addr.py (8105's, through 8117's copy): `ef2f0a96b: message lines with an address 1; of them the Co-Authored-By trailer 1`.
- `wall_paths.py <C> M NEW <C>`: `wall paths: 0 of 4 changed paths; control-character paths: 0`, `wall_paths exit=0`.
- person_terms: witness d.
- u0.py (8105's, through 8117's copy) over `git -c core.quotePath=false diff -U0 M NEW`: `added lines 1065 | added lines whose text begins with a plus sign 0 | quoted header path lines 0 | diff --git lines 4`, `u0 exit=0`. (My first call passed a diff file where the program takes a tree and two revisions; it stopped on its usage and printed nothing else.)
- For root's ledger only, r241_screen.py `--textfile` over NEW's commit message (ev/commit-message.txt): `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0 | …`, `r241 exit=0`.

## 13. Programs

Every program under W/8133/scripts/ by lines and sha256 (16 hex; the full digests are in ev/scripts-sha.txt and INDEX.json), generated by scripts/close_8133.py. Each copy's first line names its source and the source's sha256; every change beyond worker ids, trees, branch and paths is in scripts/SOURCES.txt. Root's tools (person_terms.py, push_scan.py, wall_paths.py, r241_screen.py) ran in place and were not copied.

| program | lines | sha256 (16) |
|---|---|---|
| scripts/SOURCES.txt | 30 | `38df2cececc19f66` |
| scripts/addr.py | 13 | `9efff39dbafcb496` |
| scripts/close_8133.py | 36 | `c991314ea87b12e8` |
| scripts/copy_8133.py | 36 | `5f1126d7cc1af4b1` |
| scripts/derive_8133.py | 44 | `4c6db938d9bd1696` |
| scripts/dries_8133.sh | 36 | `96bc4beb30c3f0ab` |
| scripts/dry.sh | 19 | `4644c8d93a1340d9` |
| scripts/edit_8133.py | 69 | `97c9adefdb743d68` |
| scripts/guard_texts.py | 23 | `3b8d7dc2fcd5ae72` |
| scripts/guardwhy_8133.py | 12 | `c7fcb8030ad5d7e9` |
| scripts/incwd.py | 7 | `536c31a19c78eb2a` |
| scripts/item3_8133.py | 59 | `a356eaf38d3160df` |
| scripts/itemb_8133.py | 56 | `6283bab3cf4c8c2e` |
| scripts/landing_shapes.sh | 46 | `ed7e51e4de108c92` |
| scripts/lane_8133.py | 31 | `49e6c4b622eedf57` |
| scripts/lane_all_8133.sh | 19 | `3e787a7b322f3195` |
| scripts/mksaves_8133.py | 26 | `1ad5e288265e22fd` |
| scripts/modsearch.sh | 38 | `d2ad6d036dbd3315` |
| scripts/paths_8133.py | 14 | `09893c15ec53ecc4` |
| scripts/plant.py | 49 | `0f4c8466edf1e454` |
| scripts/records_8133.py | 47 | `252839e30d1fb2cd` |
| scripts/records_write_8133.py | 61 | `acf3742c8703a089` |
| scripts/rows_8133.py | 14 | `3b6cc2fa2d912508` |
| scripts/run_tests.sh | 69 | `7e0c86ae777786f4` |
| scripts/savecheck_8133.py | 39 | `8b9629bc10f6defd` |
| scripts/standin.sh | 29 | `9e1a567c4e6f358f` |
| scripts/strings_8133.py | 28 | `ba256fbc24045b8f` |
| scripts/u0.py | 19 | `3d6755efd946086c` |
| scripts/witness.py | 152 | `76993ebf40e862fc` |

## 14. What the brief asked that I did not do, and why

- No push, no pull request, no copy into REC, no registration: root's.
- 8117's four trail plants and 8098's row witness were not rebuilt: the row is OLD's byte for byte (witness b's trail blob), where 8117 ran them; this brief's witness e asks only the two check-6 shapes.
- cites.py, headings.py, dialog_headings.py, row_witness.py, trail_row.py and numbering.py were not copied: witness.py re-checks the cites and headings against the derived source, and the trail and numbering are OLD's (the brief's base check is that M's trail is OLD's first 63 lines, which holds).

## 15. Not established

- That CI's Linux 3.12 passes; the macOS runs are required evidence, not proof of CI.
- The real landing commit: no `run`; check 6's commits are landing-shaped, with an interim dry's message.
- Whether the carried and held reports pass the CI records door on the new pull request.
- Whether a text that describes the withheld phrase's subject by class, without its words, falls under the brief's rule: the saved CI review holds such a sentence (For root, item 1). person_terms.py reads that save as 0 lines.

## 16. For root

1. **A question before the saves are copied (not a stop I can rule).** The CI review that the brief orders saved verbatim (W/6319/ci-records-door-pr376-review.md, its section 5, the person-data paragraph; line 174 of the review, line 176 of the save) names the withheld phrase's subject by its class, without its words. The brief's rule forbids describing the phrase by its subject in anything I write; the brief also orders that save's body to be the review's bytes. I made the save as ordered and did not cut it. The lane test holds it back (`not_carried`, a NEW screen run at M), so as the manifest stands its bytes do not land in main; they would sit in REC once root copies them. If root wants it withheld there too, the engine's disclosed-substitution save form (ruling 320, `carry.SAVE_HEAD`) is the route; that is root's call.
2. **No stop otherwise.** M did not move while I worked (section 0; the final reads are in COMPLETION.json); M's trail is OLD's first 63 lines and verifies 32 rows; no both-sides path (the unit adds three new files and appends one row to the trail, which main has not changed since its base); every module run is green (section 9).
3. **The carried door reports read earlier heads.** 8113's report names 6a4df7293 and 8123's names OLD; neither read NEW. Their sentences about the dialog file (its blob, its line count, its match to the extraction) are true of the head each names and differ from NEW at lines 3 and 798. The engine's texts quote both headings, and its banner says "3 carried door reports read it" (section 11). The fresh signing door is the only reader of NEW's bytes among them.
4. **The commits those headings name are off origin's branches.** 6a4df7293 and OLD were reachable on origin only through the two branches root deleted under the founder ruling DECISIONS records at 2026-11-11 11:00 IST (heading "FOUNDER RULING A59"); a landing's texts still name them. 8123's own advisory A6 asked that this branch be archived by tag before deletion; root's entry keeps the old tips in its local clones and on no origin name. Both the old commits hold the withheld phrase.
5. **H's object store holds the old dialog blob** (section 1): not reachable from any ref of C and not in C's own store; visible to C only through the borrowed store.
6. **Wording ledger points (to list, not to act on):** manifest:3 `title` (and its copies at land-msg:1, banner:1, log-entry:2, the READMEs' line 5): "as he was shown them" beside a withheld phrase of what he was shown; manifest:50 `what_it_is` (and land-msg:3, banner:1, log-entry:4): "as written" and "withheld" in one sentence; land-msg:31, log-entry:6 and the READMEs: "No carried report is a save with withheld spans" beside a record that withholds a phrase; banner:1 "3 carried door reports read it" (item 3; 8123's A2 widened); the earlier ledger items that still stand on these bytes: 8112 L1 (manifest `what_it_does_not_do`, now :51), 8112 L4 and 8105 A2, 8113 L1 (`[basis].statement`, :19), 8123 A1, A3, A4 and A5 (the held reasons' "at this unit's base", whose base is now M), and the CI review's G3.1 to G3.5.

## 17. Gate waits

None. STREAMS/GATE-ACTIVE and STREAMS/DRAIN were absent at every check (before the dries, before the driver and every 10 s while a module ran, and in my waits); tests/gate-waits.txt holds no line (no gate, oracle or load wait). Total 0:00:00; my stops stay at 2026-11-11T08:55:59Z (mandatory) and 09:05:59Z (hard).

## 18. Slips, disclosed

- A `cd` in a command chain at my first measuring command (into my own ev folder, before `date` and `ls-remote`); it wrote only ev/main-start.txt there.
- I typed two sha256 values into the first lines of two of my copies (mksaves_8133.py, savecheck_8133.py), the first 16 hex digits right and the rest wrong; each was replaced by program with the digest of its source, before either program ran for evidence (scripts/SOURCES.txt says so).
- The zsh colon modifier ate `$NEW:exchange/…` in one pair of `git show` reads (`fatal: ambiguous argument`); the witness then failed on empty files, and both runs were redone with braced variables; only the braced runs are reported.
- One person_terms check of saves in a pipe printed a status from `PIPESTATUS`, which zsh does not set; the counts it printed were read, the status was not, and every reported run takes its status from the command itself.
- A zsh glob over an empty pack folder stopped one line of the own-store check; the counts were taken again with `find`.
- My first edit of the item3 copy cut the wrong span (it duplicated the header and kept part 1); it failed before any check ran, and the copy was repaired by deleting the duplicated lines.
- In my own tool output (never in a file) I printed the founder's message lines and one commit's author line while reading; nothing of either is in any file I wrote.

## 19. Close

- After this file's last byte, by program: the final maker's save (scripts/mksaves_8133.py 8133), its cmp and lane test; person_terms.py in file mode over the commit message, this report, both saves and source-withheld.json; main re-measured; the final pair of dries over the real save, under both engines, with guard_texts; then W/8133/plants/, W/8133/files/ and S/old/ removed (they hold his words or OLD's bytes), with the `ls` that shows each gone; the stand-in folder S is kept until then and removed after the dries. All of it is in COMPLETION.json; INDEX.json is written last.
- C stays: it holds NEW.

COMPLETE
