*Saved verbatim from the report of maker 7427 on RP-1; nothing below this line is added or removed.*

#7427 MAKER: RP-1's W4 for the tree where BARE-HELP-DANGER has landed, and the record

## For root

1. **Head and branch:** `claude/rp-1-w4-7427` at `037e15c9c3658dea16d67151b978c1a2ef130757` in R/clone only (not pushed), two commits over `3964e010e`: `7ca6cd58d` (the cure) then `037e15c9c` (the record).
2. **The diff:** `packages/spine/tests/test_reply_thread.py` +1 −1 (`:356`, `False` to `True`, W4's third response assertion); `tools/landing/manifests/rp-1-recut.toml` +8 −5 (branch, final maker, maker 7420's lane row, a `line-for-line` row for `packages/spine/api/app.py`, and the cut of the comment sentence that row made false).
3. **W4 before and after, on Y:** at `3964e010e` 3.12 `FAILED (failures=1)`, the one failure W4 at `test_reply_thread.py` line 354 (expectation at `:356`); at my head 3.12 `OK` (Ran 10) and 3.14 `OK` (Ran 10). On main merged with my head WITHOUT BARE-HELP-DANGER, W4 is red at line 354 (3.12): expected, and why this unit lands second.
4. **CHECK and PACKAGE (DRAFT, stand-in main = main with BARE-HELP-DANGER landed first):** `CHECK: every pre-merge refusal passed for RP-1 on main at ea58b92d6; register entry 59 is next; nothing written`; `PACKAGE dbb965eea3199588` over a DRAFT save. The final pair over my final save is in `evidence/LAST-dries.txt` (with `evidence/close.txt`), run after this file's last byte. RP-1 takes register entry 59 there.
5. **The saves root copies into REC** (REC holds no RP-1 file at my read): the 24 under W/7427/saves carried from W/7420/saves (`cmp` equal, `evidence/saves-carried.txt`), and mine, `M-RP-1-w4-r7-7427-report.md`, made after this file's last byte.
6. **Scans over 3964e010e..037e15c9c:** `walled paths: 0`; `wall paths: 0 of 2 changed paths; control-character paths: 0`; `person terms: NEW 0, INHERITED 0, over 12 new object(s) of 3964e010e..037e15c9c`.
7. **ONE STEP BEYOND THE BRIEF'S LIST, for root's ruling:** the record adds a `[[merge.file]]` row for `packages/spine/api/app.py` (`strategy = "line-for-line"`, the one precedent on main, `pg-1-recut.toml`) and cuts the comment sentence that said the file has no row. Without it main's engine refuses the dry on the stand-in (control `bc`: `REFUSE: changed on both sides and declared by no manifest row: ['packages/spine/api/app.py']`); the manifest's own comment at `3964e010e` said the unit's next dry brings that row. If root rules it out, the brief's stop "the engine refusing the manifest" stands instead.
8. **The order:** main's engine itself refuses this head on main without BARE-HELP-DANGER (`dry m`: `REFUSE: declared line-for-line, but not changed on both sides: ['packages/spine/api/app.py']`), so no landed sentence needs to state the order, and I added none.
9. **Stops:** none met, given item 7. The engine's wording test on Y at my head: `OK` on 3.12 and 3.14 (after a six-minute wait on a gate oracle).

## Evidence

`W` is the campaign's codex-reviews folder, `R` my folder under the worktrees folder (`R/clone` my clone, `R/s` its scratch trees). Every time is UTC from `date -u`. Started 2026-11-13T08:37:48Z (W/7427/STARTED, written by `date -u` rather than the brief's one-line program: same content, a different form; a slip, item 10).

### 1. The clone and the tip
`git init` then one fetch with three explicit refspecs (`main`, `claude/bare-help-danger-record-7421`, `claude/rp-1-record-7420`); refs after it: `73b591f388b9ccf58466e780aa4110e36e1baa6d` (BHD), `3964e010e62d938c92a1acf45f880ca18b215c79` (RP-1), `2b3a7d4f92d64c311796fa0e4f9bb913c04d8dc4` (main), and the tag `crucible-baseline` the fetch followed by default; `codex/` refs: 0. Merge base of main with each branch: `645ff234817c9727cf4f17340fcbe53f467df12e` (the manifest's base, unchanged). Branch `claude/rp-1-w4-7427` cut at `3964e010e`.

### 2. Y and the red
Engine: an archive of main's `tools/landing` at `2b3a7d4f9` (R/s/engine-main); builder W/7427/scripts/build_t.py, a byte copy of W/7420/scripts/build_t.py (its scratch identity left as written).
- MB = main + BHD (`evidence/build-mb.txt`): `entry (facts.register_number on MAIN): 58`; two rows resolved; `unmerged after the engine's merge: []`; tree `f5aeced6630b42753925f91a6c8d61ef97b396ac`, commit `067737fc9`; `build exit=0`.
- Y0 = MB + `3964e010e` (`evidence/build-y0.txt`): `build exit=0`, tree `bb4194f6db29c8a9`. Both-sides by name lists over `645ff2348`: BHD and RP-1 share `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `packages/spine/api/app.py`; the merge of app.py is clean.
- `scripts/runmod.sh` (mine: refuses while GATE-ACTIVE exists or an oracle runs; SPINE_TEST_WORKER=7427; no bytecode written; log under `evidence/runs/`). Y0, 3.12.14 venv: `Y0-312 exit=1 | FAILED (failures=1) | Ran 10 tests in 58.425s`; the one FAIL is W4, `line 354, in test_W4_the_STOP_INFO_and_HELP_floors_run_first`, the dict's `emergency_redirect` `True` where `False` is expected (`:356`); the other nine `ok`.

### 3. The cure (commit `7ca6cd58d030cd871d201b2a8142b75d137dd427`)
One line: `:356` `"emergency_redirect": False})` to `"emergency_redirect": True})`. W4's name (`the_STOP_INFO_and_HELP_floors_run_first`) states no redirect value and it has no docstring or comment, so no other word changed. Proof by program (`scripts/astproof.py`, `evidence/astproof.txt`):
```
functions OLD 20 NEW 20; names equal: True
other functions equal by syntax tree: 19 of 19
module outside test_W4_the_STOP_INFO_and_HELP_floors_run_first equal by syntax tree: True
test_W4_the_STOP_INFO_and_HELP_floors_run_first equal by syntax tree: False (expected False)
paths OLD 2173 NEW 2173; not blob-equal: ['packages/spine/tests/test_reply_thread.py']
AST PROOF CLEAN
astproof exit=0
```
Control (W3 named as the cured function instead): `control exit=1 (expected 1)` (`evidence/astproof-control.txt`).

### 4. Both ways
- Y1 = MB + `7ca6cd58d` (`evidence/build-y1.txt`, `build exit=0`): `Y1-312 exit=0 | OK | Ran 10 tests in 67.808s`; `Y1-314 exit=0 | OK | Ran 10 tests in 71.252s`.
- Y2 = MB + my head `037e15c9c` (`evidence/build-y2.txt`; five rows, the app.py row `line-for-line`; `unmerged after the engine's merge: []`; tree `ae2621e4f71aa802`; `build exit=0`): `Y2-312-reply exit=0 | OK | Ran 10 tests in 74.252s`; `Y2-314-reply exit=0 | OK | Ran 10 tests in 57.016s`.
- X1 = main + `7ca6cd58d`, no BHD (`evidence/build-x1.txt`, `build exit=0`): `X1-312 exit=1 | FAILED (failures=1) | Ran 10 tests in 53.545s`, W4 at line 354 (`False` given, `True` expected). Expected: this unit lands after BARE-HELP-DANGER.
- Interpreters: 3.12.14 (W/6406/venv312, nothing written into it) and 3.14.3.

### 5. The record (commit `037e15c9c3658dea16d67151b978c1a2ef130757`)
Program `scripts/edit_manifest7427.py` (five exact-string edits, each required to match once). `tomllib` read after: branch `claude/rp-1-w4-7427`; merge rows CHECKER_CHANGES, PROVISIONAL_SETTINGS, ARCHITECTURE_MAP, stranger_sources, app.py; final maker `M-RP-1-w4-r7-7427-report.md` with `at-dry`; lane 6; not_carried 18. `[unit].base` unchanged: the dry did not demand a move.
- Maker 7420's save, by the lane test (W/7427/scripts/lane.py, W/7420/scripts/lane8239.py re-pointed in two lines; the screen copy of W/7420/screen read at `645ff2348`; guard from main's engine; `evidence/lane-7420.txt`): `M-RP-1-record-r6-7420-report.md | bytes 77088 | sha256 59588976dfe7d49e838697b298a3244d945be8a074afd582ad0f4843dfec44e5 | read as maker 7420 6 | last COMPLETE | screen rc 0 [FAILING HITS: 12, all PRIOR] | NEW 0 | guard passes | home 0 | tilde 0 | tmp 0 | placed lane`. So it goes in `lane`, after 7407's row, with that digest. (A first attempt passed relative paths, the screen could not run, and it read `not_carried`; kept as `evidence/lane-7420-attempt1-relative-paths.txt`.)
- The app.py row and the cut: item 7 of For root. Files at my head: `packages/spine/tests/test_reply_thread.py` 553 lines, sha256 `8c219ca73de22326`; `tools/landing/manifests/rp-1-recut.toml` 177 lines (174 before), sha256 `66ab073f0d918a67`.
- Both commit messages end with the brief's two trailer lines (`msgs/c1.txt`, `msgs/c2.txt`).

### 6. Dries and the wording test
Stand-ins by W/7427/scripts/standin.sh (W/7420's, re-pointed), no fictional entry. MAIN_B = one `land:` commit on main holding MB's tree (`ea58b92d665c54d1d2e55ab24526dba594de4bf3`, identity standin-7427 at example.edu), scanned before any ref named it (`evidence/main-b-scan.txt`): `walled paths: 0`, `hits by class: none`, `wall paths: 0 of 8 changed paths`; its paths equal BHD's eight over `645ff2348`. DRAFT dries (`evidence/DRAFT-dries.txt`, each stand-in clone's own engine), local date 2026-11-13:
```
DRAFT-b check exit=0: CHECK: every pre-merge refusal passed for RP-1 on main at ea58b92d6; register entry 59 is next; nothing written
DRAFT-b dry exit=0: PACKAGE dbb965eea3199588
DRAFT-bc dry exit=1: REFUSE: changed on both sides and declared by no manifest row: ['packages/spine/api/app.py']
DRAFT-m check exit=0: CHECK: every pre-merge refusal passed for RP-1 on main at 2b3a7d4f9; register entry 58 is next; nothing written
DRAFT-m dry exit=1: REFUSE: declared line-for-line, but not changed on both sides: ['packages/spine/api/app.py']
```
(`bc` is the scratch control `2d8b4dc94`, my head's manifest without the app.py row; `m` is main alone. The texts lines of each PACKAGE line are cut here.) The dry's text names app.py among the files that merge clean carrying both sides' patches line for line.
The engine's wording test, by the name maker 7420 ran (in the run logs), on Y2 after the oracle wait: `Y2-312-wording exit=0 | OK | Ran 1 test in 8.144s`; `Y2-314-wording exit=0 | OK | Ran 1 test in 7.864s`.

### 7. Scans (`evidence/scans.txt`)
```
push set 3964e010e..037e15c9c: 12 objects {'commit': 2, 'tree': 8, 'blob': 2}; commits 2
walled paths: 0
hits by class: {'person-data:email': 2}
push_scan exit=0
wall paths: 0 of 2 changed paths; control-character paths: 0
wall_paths exit=0
person terms: NEW 0, INHERITED 0, over 12 new object(s) of 3964e010e..037e15c9c
person_terms exit=0
```
The two email hits are the two commit messages' co-author trailer address, the brief's own line, the same class 7420's scan read on `3964e010e`.

### 8. What I did not do or could not establish
- Linux 3.12 (CI): every run here is macOS.
- No other module that reads the manifest was run (`test_landing_engine` whole, `test_suite_integrity`): CI's; no SQL changed, so the tenancy guard is not owed.
- The final dries read my final save, so their lines are not in this file.
- Nothing pushed.

### 9. Waits
`evidence/waits.txt`: no GATE-ACTIVE at any read; one oracle wait, 08:52:28Z to 08:58:29Z (about six minutes), before the wording test: its first two calls refused to start and wrote no log.

### 10. Slips
- STARTED written by `date -u` before I read the brief's own one-line form; one timestamp either way.
- The first lane run passed relative paths (Evidence 5); re-run with absolute paths.

### Revert
`git -C <a clone holding the branch> branch -D claude/rp-1-w4-7427` (nothing pushed); once landed, `git revert --no-edit 037e15c9c 7ca6cd58d` on a branch restores `3964e010e`'s tree.

COMPLETE
