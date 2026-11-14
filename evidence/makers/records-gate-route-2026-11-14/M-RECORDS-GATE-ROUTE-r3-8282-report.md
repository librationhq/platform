*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 1 time; the original's sha256 is `3c972caff0b9ee79`, as this directory's README records.*

*Saved verbatim from the report of maker 8282 on RECORDS-GATE-ROUTE; nothing below this line is added or removed.*

#8282 — MAKER: RECORDS-GATE-ROUTE, round 3 (the record)

## Status

**COMPLETE**, with one placement root should read before signing (below, "Door 8292's first reading is held back"). One commit on top of `90892ccc5`, the manifest only: head `73a5087fbbafcf96740a5eb7e4d17f74dc91a6c1`. Nothing pushed. Main is `4f1b81572e5e10cb492abbdc722f722e8a2d0bd7` at each of my readings this round (22:58:13Z, 23:01:11Z, and the close's, in `COMPLETION.json`), no pull request open; every dry ran on that main, local date 2026-11-14. Main did not move, so no path the unit touches moved and no replay is owed this round (the replay after the exact-endings cure lands is still owed).

## The commit

| commit | subject | files |
|---|---|---|
| `73a5087fbbafcf96740a5eb7e4d17f74dc91a6c1` | landing: the manifest's record names this round's final maker and places the unit's earlier reports | `tools/landing/manifests/records-gate-route.toml` (+10 −5; 95 lines; sha256 `6ae0b8cfd820874f`) |

`git diff --name-only 90892ccc5 73a5087fb` → `tools/landing/manifests/records-gate-route.toml` only. Revert (local; the commit is unpushed): `git -C <HOME>/Work/libration-worktrees/records-gate-route-8282/wt reset --keep 90892ccc53ab6d2d53b16aeac89c468e1d44e976`.

## The record

`[records]`: `final_maker` = `exchange/session-2026-10-11-claude/M-RECORDS-GATE-ROUTE-r3-8282-report.md`, `sha256 = "at-dry"` (the save of this file, made by the close program). Each report of the unit's history placed by the lane test main's precedents use (`scripts/lane.py`, 8280's copy, its temporary folder re-pointed: the carried form screened at the manifest's base by the installed screen with the one-line change of the base, the same copy W/8290 used, sha256 `57da57c514031775…`; `carry.guard`; the home, tilde and temporary-folder counts; main's engine, `F/wt-base`; `r3-lane.txt`):
- `DOOR-RECORDS-GATE-ROUTE-ordinary-8291.md`: `screen rc 0 ["FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0"] | NEW 0 | guard passes | home 0 | tilde 0 | tmp 0 | placed lane`, last `SAFE`;
- `DOOR-RECORDS-GATE-ROUTE-bypass-8292.md`: `["FAILING HITS: 6 | by class: {'NEW': 2, 'PRIOR': 4} …"] | NEW 2 | guard passes | … | placed not_carried`, last `REFUSED`;
- `DOOR-RECORDS-GATE-ROUTE-bypass-r2-8292.md`: `["FAILING HITS: 4 | by class: {'PRIOR': 4} …"] | NEW 0 | guard passes | … | placed lane`, last `SAFE`;
- `M-RECORDS-GATE-ROUTE-8282-report.md` (round 1): `["FAILING HITS: 23 | by class: {'NEW': 3, 'PRIOR': 20} …"] | NEW 3 | guard passes | … | placed not_carried`, last `COMPLETE`;
- `M-RECORDS-GATE-ROUTE-r2-8282-report.md`: `["FAILING HITS: 4 | by class: {'PRIOR': 4} …"] | NEW 0 | guard passes | … | placed lane`, last `COMPLETE`.

So `lane` = the ordinary door's report, the round-2 maker report and the bypass door's second reading (each with its sha256 and `last`), and `not_carried` = the round-1 maker report and the bypass door's first reading, each with the reason W/8290's manifest gives in the same case ("read at this unit's base, the ruling-text screen classes at least one run in its bytes as new, so the hand keeps it back").

### Door 8292's first reading is held back

Root's message expected door 8292's first report, which ends `REFUSED` and holds its B1 heading, to be carried, so that the engine quotes the heading in the banner. By the lane test it is not carried (the screen classes two runs in it as NEW), and so the banner does not quote B1: it names the report and says that it is not carried and ends REFUSED and is not quoted (banner lines 68-69 of the interim dry (i): "`DOOR-RECORDS-GATE-ROUTE-bypass-8292.md`, not carried, ends REFUSED and is not quoted"; and lines 76-77 name it with the round-1 report as not carried). I did not override the precedent's test. If root rules the report carried, the row moves from `not_carried` to `lane` (its sha256 `0135fb39f92e7545eb5e5d40e33bdcaaf9468ef360bf650241b562fafdc4c1ad`, `last = "REFUSED"`), the screen's two NEW rows in it go to root's ruling-241 reading, and the dries are owed again. I did not print or read out the two NEW spans.

## The saves

`scripts/mksaves3.py` (`r3-saves.txt`): each save made once with `open(…, 'xb')` in the unit form (header line naming the writer's role and number, one empty line, the report's bytes), checked equal to header + source by bytes, with a control (one byte changed) that differs; each copied into my stand-in hand `F/s/hand` only, never into the hand's record folder:
- `DOOR-RECORDS-GATE-ROUTE-ordinary-8291.md` ← `W/8291/FINAL.md`, made, 19,048 bytes, sha256 `138c12d58d2b8097…`, `True`, control `True`;
- `DOOR-RECORDS-GATE-ROUTE-bypass-8292.md` ← `W/8292/FINAL.md`, made, 19,851 bytes, `0135fb39f92e7545…`, `True`, `True`;
- `DOOR-RECORDS-GATE-ROUTE-bypass-r2-8292.md` ← `W/8292/FINAL-r2.md`, made, 8,531 bytes, `c5aca5aa2d99ef78…`, `True`, `True`;
- `M-RECORDS-GATE-ROUTE-8282-report.md` ← `W/8282/FINAL.md`, kept (it existed; not re-made), 53,617 bytes, `81398fe21af9f1a5…`, `True`, `True`;
- `M-RECORDS-GATE-ROUTE-r2-8282-report.md` ← `W/8282/FINAL-r2.md`, made, 13,021 bytes, `2a8caefebe0706df…`, `True`, `True`;
- `SAVES 5 FAIL 0`. This round's save, `M-RECORDS-GATE-ROUTE-r3-8282-report.md`, and its check: `COMPLETION.json` (`savecheck`).
No save name holds a long receipt-like run: the longest name is 41 characters in all.

## Check and the dries

Main read immediately before (`r3-main.txt`): `4f1b81572e5e10cb492abbdc722f722e8a2d0bd7 refs/heads/main`, `ls-remote rc 0`, 23:01:11Z, `gh pr list` printing nothing, `gh rc 0`. `scripts/dries.py` (its final-maker name re-pointed to this round's save) at `73a5087fb`, main's engine and the head's, stand-ins (i) main and (ii) main plus one fictional register entry, the stand-in hand `F/s/hand` (the record folder's byte copy plus my saves). The interim pair, over an interim save of 205 bytes (`r3-dries.log`), local date 2026-11-14:
- `stand-in i engine main check: exit 0 | CHECK: every pre-merge refusal passed for RECORDS-GATE-ROUTE on main at 4f1b81572; register entry 61 is next; nothing written`
- `stand-in i engine main dry: exit 0 | DRY RUN — nothing written in <clone>. Would insert 80 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1921. The code PR: its diff, measured as the CI door measures it, is 78,158 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 3 reports in 1 part(s). | PACKAGE 7f1ebd5d5f81f4ba`; landing message 11,539 bytes
- `stand-in ii engine main check: exit 0 | CHECK: every pre-merge refusal passed for RECORDS-GATE-ROUTE on main at c79c8dad8; register entry 62 is next; nothing written`
- `stand-in ii engine main dry: exit 0 | … is 77,249 bytes, … The records lane: 3 reports in 1 part(s). | PACKAGE 8f57b3e4e4da2ec2`; landing message 11,551 bytes
- the head's engine: the same CHECK lines and PACKAGE `7f1ebd5d5f81f4ba` and `8f57b3e4e4da2ec2`; every dry's texts `guard … rc 0 | … guard passed over 10 texts`; `END 2026-11-13T23:02:38Z worst 0`.

The banner, read as the records door reads it (`scripts/bannercheck3.py`: each line's `> ` taken off, the lines joined by one space; each report's text read from its own file), on (i) under each engine and (ii) under the head's: `B1 heading (113 characters) whole in the joined banner: False` (above: the report is held back); `8291/FINAL.md last line 'SAFE' in the joined banner: True`; `8292/FINAL.md last line 'REFUSED' in the joined banner: True`; `8292/FINAL-r2.md last line 'SAFE' in the joined banner: True`; `banner lines 80; longest line 78 characters`. The two endings are bare verdict words, so these three `True` lines show only that the words occur; what places them is the doors count quoted above ("of the carried, 3 ending SAFE"; the held report "ends REFUSED"), which matches the three files' last lines and the signing placeholder's. No banner line is over 78 characters, the wrap's width.

The final pair runs after this file's last byte, over the save of these bytes, by `scripts/close3.py`; its lines, the local date, main read immediately before, each landing message's byte length and the banner check on each are in `COMPLETION.json` (`final_dries`). The PACKAGE moves with this report's final bytes.

## Scans

Over `4f1b81572..73a5087fb` (`r3/scans/`):
- the installed screen, range mode: `FAILING HITS: 12 | by class: {'BRANCH-MESSAGE': 4, 'PRIOR': 8} | T1 4 T2 8 | messages 7`, `r241 exit 0`, no NEW row; PRIOR at `exchange/CHECKER_CHANGES.md:3620`, `:3623`, `packages/spine/tests/test_landing_engine.py:2324` (two), `tools/landing/__main__.py:267`, `tools/landing/manifests/records-gate-route.toml:39` and `:81` (two; `:81` is the not-carried reason, W/8290's words); BRANCH-MESSAGE in four commit messages;
- `push_scan.py`: `push set 4f1b81572..73a5087fb: 56 objects {'commit': 7, 'tree': 34, 'blob': 15}; commits 7`, `walled paths: 0`, `hits by class: {'person-data:email': 7}`, one per commit message (the trailer's no-reply address), `push_scan exit 0`;
- `wall_paths.py`: `wall paths: 0 of 6 changed paths; control-character paths: 0`, `wall_paths exit 0`;
- `person_terms.py` range: `person terms: NEW 0, INHERITED 0, over 56 new object(s) of 4f1b81572..73a5087fb`, `exit 0`;
- `person_terms.py --file` over the five history saves: `person terms: NEW 0 in 5 file(s)`, `exit 0`; over this report and every save, at the close: `COMPLETION.json` (`person_terms_file_mode`).

## Not done or not established

- No door has read `73a5087fb` (the doors read `47b5f745c` and `90892ccc5`).
- Door 8292's B1 heading is not in the banner (above); a ruling of root's would change that.
- No test was run this round: the commit changes the manifest only, which `check` and the dries read.

## Commands and result lines

- `git ls-remote …` → main `4f1b81572…`, branch `90892ccc5…` (root's push), `claude/banner-copies-endings-cure-8290` `c55d9c0fc…`; `gh pr list … --state open` → nothing, `gh rc 0` (22:58:13Z).
- `git -C F/clone fetch -q origin +refs/heads/claude/banner-copies-endings-cure-8290:refs/remotes/origin/claude/banner-copies-endings-cure-8290` → `fetch rc 0` (to read its manifest's row forms).
- `scripts/mksaves3.py` → `SAVES 5 FAIL 0`; `scripts/lane.py` ×5 → `rc 0` each; the manifest edit by inline Python asserting its old text once → `ok`, `tomllib` → `3 2` rows; `git … commit -q -F W/8282/msgs/c7.txt` → `commit rc 0`.
- `scripts/dries.py … 73a5087fb … dries/interim-save-r3.md r3/dries r3` → `rc 0`; `scripts/bannercheck3.py` ×3 → above; scans → above.
- Close: `scripts/close3.py COMPLETE 73a5087fbbafcf96740a5eb7e4d17f74dc91a6c1` → `COMPLETION.json` (round 1's kept under `round1`), then `scripts/index.py` → `INDEX.json`.

COMPLETE
