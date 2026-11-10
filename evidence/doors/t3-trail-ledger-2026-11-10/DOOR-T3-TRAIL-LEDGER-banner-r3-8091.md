*Saved verbatim from the report of door 8091 on T3-TRAIL-LEDGER; nothing below this line is added or removed.*

#8091 — DOOR (banner, the signing door; third reading): T3-TRAIL-LEDGER's dry package on main 116644f8e, tip 59337b088 — SAFE

PACKAGE 234c47e579c062a2

Worker 8091, the signing door for T3-TRAIL-LEDGER in stream L under root 6319. I built none of this unit. In this session I was also worker 8043, whose report, saved in the record as `DOOR-T3-TRAIL-LEDGER-banner-r2-8043.md`, read the earlier head 7ec54e5f6 on main d8cb12a7d; it does not sign this head or this main, and this report stands alone. Before reading the brief, `shasum -a 256` of W/8091/BRIEF.md printed `7673e85359b31cf19abcbf7d2ac816fa498f9d103fc728899cfb48d2463df631`, the given value. STARTED records `2026-11-10T11:57:47.130919+00:00`; mandatory stop 15:57:47Z. Times are UTC from the system clock.

Names: W the campaign folder; E root's ceremony folder (read only); H the hand's checkout (read only; REC is its `exchange/session-2026-10-11-claude/`); TIP `59337b088c45c9f4b3e51bc873fa6b1b18f3ac5f`; T2 `7ec54e5f6f32d1c3a13bfd87e83c63c982d996d5` (the head 8043 read); N `116644f8ee4e3e65f35e19599694a978b2ae3b4d` (main); N2 `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657` (8043's main); M `2f2f1ef9f1f56589470fb041146738baefaf373d` (the manifest's base and the merge base); X `efdf3efad3eca7d104d9e813879218957f51ad27` (the head precheck 7215 and doors 7221 and 7222 read); K my clone (`door-8026/clone` under the worktrees folder, fetched at the start); G3 a worktree of K holding my local merge of N and TIP (commit `309721edc85d`, tree `93e1bab01624a80e799f7207f345139ed51828d9`, never pushed); G2 8043's merge of N2 and T2 (commit `dec89151e281`); F a fresh clone of main, fast-forwarded to N. man:n is a line of the manifest at TIP (E/t3-trail-ledger.toml is byte-equal to it: `cmp` SAME); msg:n a line of E/out/land-msg.txt. Scripts, evidence and logs are under W/8091; copied scripts are byte copies, their sha256 in W/8091/evidence/script-sources.txt (sources: W/8043/scripts and W/8026/scripts, the same bytes).

## The final maker's report

The manifest's `final_maker` is `exchange/session-2026-10-11-claude/M-T3-TRAIL-LEDGER-prep-r6-8053-report.md` (man:122), file name `M-T3-TRAIL-LEDGER-prep-r6-8053-report.md`. What I checked of it:
- It is in REC: 25,273 bytes, sha256 `2a7fccc2eacfa2ebb2ee78bc8cd1812d8c2a365fb35402d59f5c52f0424ecad9`, the value my dry and root's pin (`FINAL MAKER: … at sha256 2a7fccc2eacfa2eb, pinned at this dry run`).
- Its first line is the unit's save line for maker 8053, then one empty line, then W/8053/FINAL.md's bytes exactly (scripts/records_8091.py, item 6); W/8053/FINAL.md's sha256 is `661c2e1583b281d876fe5b1402c5a1b4a68f9ab0b3a7f1876c4e400a576d5f5f`, the admitted value.
- N's `carry.report` reads it as maker 8053, round 6, and `carry.guard` passes on its carried form (evidence/guard.txt); the installed screen over that form: item 4.
- I read it whole, as claims, and re-derived the ones this verdict rests on: its commit is the manifest alone (item 8); its cut-only proof, re-run by me (`CUT-ONLY: paths 1 MISMATCH 0`); its item (1) and item (2) cures, by my own programs (item 6); its ten `which ends SAFE, and ` cuts (item 8); its three pins (item 6); its W-4 count (item 4). Its dries were on N2, not N; mine is on N (item 2).

## Main and the tip, as I read them

- 11:57:49Z `git ls-remote https://github.com/librationhq/platform.git`: `refs/heads/main` 116644f8ee4e…, `refs/heads/claude/t3-prep-7249` 59337b088c45… (= TIP), `refs/heads/claude/t3-trail-ledger-7026` efdf3efad3ec… (= X).
- `git log N2..N`: two commits, `51288eb0f` (parent N2, WP0-RECUT, #371) and `116644f8e` (parent `51288eb0f`, BARE-APPEAL-END, #372). `git log T2..TIP`: one commit, `59337b088`, parent T2. `git merge-base N TIP` → M.
- 13:34:40Z `git ls-remote`: main N, `claude/t3-prep-7249` TIP, `claude/t3-trail-ledger-7026` X: nothing moved during my run.

## 1. What moved

`git diff --stat N2 N`: 27 files, 2,573 insertions, 56 deletions: `ARCHITECTURE_MAP.md`; eight evidence files of the two landings' records (their door and maker reports and READMEs); `exchange/CAPABILITY_LEDGER.md`, `exchange/CAPABILITY_LEDGER_IDS.txt`; `exchange/CHECKER_CHANGES.md` (+67); `fix_plan.md`; `packages/spine/api/console_api.py`, `packages/spine/appeal.py`, `packages/spine/console/holds.py`, `packages/spine/escalation.py`, `packages/spine/triage/handoff.py`, `packages/spine/triage/release.py`; `packages/spine/tests/test_capability_ledger.py`, `packages/spine/tests/test_overlay_release.py`; `session/HANDOFF_LOG.md`; `tools/landing/manifests/bare-appeal-end.toml`, `tools/landing/manifests/wp0-recut.toml`; `tools/stranger_sources.json`; `web/src/console/Holds.test.tsx`, `web/src/console/Holds.tsx`.
- Among the unit's 9 paths: `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md`, the two the manifest gives merge rows (item 3).
- The engine: no `tools/landing/*.py` and no `evals/` path moves; two manifests are added to `tools/landing/manifests/`.
- Inputs of the rows I ran: the register, the map, fix_plan.md and the session log (my dry); the manifests folder (`test_landing_engine`); the tracked tree (`test_fictional_register`, `test_pii`, `test_capability_ledger`, which runs `git ls-files`); the map (`test_archmap`); `test_capability_ledger.py` itself. No governed path: no rulings file, none of clause (c)'s four files, not tools/session.py and none of the twelve SEALED paths is among the 27.

## 2. The texts

- **My own dry on N** (F at N, `git status --porcelain` 0 lines before and after; `tools.landing dry --manifest E/t3-trail-ledger.toml --clone F --hand H --out W/8091/dry-out --tip TIP`, through `runpy`, F first on the path), rc 0: `FINAL MAKER: exchange/session-2026-10-11-claude/M-T3-TRAIL-LEDGER-prep-r6-8053-report.md at sha256 2a7fccc2eacfa2eb, pinned at this dry run (the manifest says at-dry)`; `TIP: 59337b088c45c9f4b3e51bc873fa6b1b18f3ac5f, …`; the two merge-row lines; `PACKAGE 234c47e579c062a2`. `diff -rq E/out W/8091/dry-out` → no difference, rc 0: every file byte-equal to root's package, DRY-STAMP.json and dry/land-msg.txt included. E/check-console.txt: `CHECK: every pre-merge refusal passed for T3-TRAIL-LEDGER on main at 116644f8e; register entry 49 is next; nothing written`.
- **Against the package I read before** (E/prev-5018c3ad9c429c15/out; `diff -rq` against my own 8043 dry, W/8043/dry-out, shows only root's extra `run` folder there), by `git diff --no-index --word-diff`: README-records-1-doors, -1-makers, -2-doors and -2-makers byte-equal; every other difference is one of:
  - a generated line or field: the tip (`7ec54e5f6` → `59337b088`), the commit count (45 → 46), the added total (+1,831 → +1,825) and the manifest's (+456 → +450), the base (`d8cb12a7d` → `116644f8e`), the entry number (47 → 49) and the provisional-entry list (gaining `47 (WP0-RECUT #371) and 48 (BARE-APPEAL-END #372)`), the door counts (9 → 10 carried, 23 → 25 named, 4 → 5 SAFE) and the carried door list gaining 8043's report by its own heading and last line (msg:59), the final maker (`prep-r5-8037` → `prep-r6-8053`, 25,273 bytes, `2a7fccc2eacfa2eb`), the records counts (14 → 16 reports, 36 → 39 others, part 3 from 3 to 5 files with 8037's and 8043's saves), the not-carried list gaining `DOOR-CI-370-libration-door.md` with its reason, the advisory-row count (26 → 25), the manifest digest (`2398fcff…` → `350c0de0…`), the banner-wrapped reflow, and DRY-STAMP.json;
  - a cut named in item 8: the ten held reasons' `which ends SAFE, and ` (msg:62); the 7206 advisory row (msg:85 at the earlier package); 7266 A10's clause (msg:108).
  Every hand sentence in the new texts is byte-equal to one in the texts I read before, less a span item 8 names.
- **Hand sentences that speak of main, a base or a number, re-read against N:** "The rows end at the thirty-second, so an act after that row's is not among them" (man:170): governed paths on main since the trail's genesis base (`git log 029dfb7f..N` over every rulings file, the four files clause (c) adds, tools/session.py and the twelve SEALED paths) are still `ead2fdcb2` and `5d5786a19` alone, rows 26 and 32; neither new landing touches one. The law list's cites (msg:29-48) pass `check` on N, and no rulings file or exchange/STANDING_AUTHORITY.md moved. The register entry's late-row count and its two rulings-file rows: unchanged and true on N. merge_note's last sentence says nothing of the other side by design.

## 3. The merged tree

`git rev-parse <G2|G3>:<path>` for the unit's 9 paths: `.github/workflows/door.yml`, `evals/check_landing.py`, `evals/t3_trail.py`, `exchange/T3_TRAIL.md`, `packages/spine/tests/test_check_landing.py`, `packages/spine/tests/test_t3_trail.py` EQUAL; `tools/landing/manifests/t3-trail-ledger.toml` moved by the unit (item 8); `exchange/CHECKER_CHANGES.md` and `ARCHITECTURE_MAP.md` moved by both sides. Their rows, re-derived:
- The register (byte comparison in Python): the unit's addition over M is 14 lines, the same bytes at T2 and TIP; G3's register = N's file + that addition → True; `git merge-tree --write-tree N TIP` conflicts in the register alone, which the row resolves, as my dry's merge line says (main's file whole, then the unit's 14 lines over `2f2f1ef9f`, no line dropped).
- The map: N moves it by its own row and count (`git diff -U0 N2 N -- ARCHITECTURE_MAP.md`: the symbol count 522 → 523 and one row for `bare_appeal`); G3's map against N's adds the unit's one row (`- `test_t3_trail.py``) and the module count 173 → 174 / 164 → 165, exactly the unit's own change over M; `python3 -I -B G3/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.

check_landing over the landing range on G3 (`python3 -I -B G3/evals/check_landing.py --base N --head 309721edc85d`), macOS 3.14 and the 3.12 venv: `• sealed set: ✓ none of the 12 sealed paths touched`, `• append-only: ✓`, `• digests: ✓`, `• person-data: ✓ clean over 1825 added line(s) in 9 file(s)`, `• T3 trail: ✓ chain verifies over 32 row(s) at head (0 at base, its bytes kept as a prefix); 0 governed path(s) touched`, `• trailers: ✗ REFUSED 47 commit(s)`, `check_landing: ✗ REFUSED — check(s) 3`, rc 1 each: check 3 alone, on maker commits and my local merge commit, KNOWN-ROOT. The verifier at G3: `verifies: 32 row(s), last row sha256 30083e93c2bc5abe107b59aec4a81b5584403941832de27a7ce70fcdf4bbf6bc`.

## 4. Ruling 241

The installed screen: `shasum -a 256 W/6319/tools/r241_screen.py` → `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf`, the signed value; the pin file `W/6319/pins/t3-116644f8e-234c47e579c062a2.pin-20307180d4ef83c8.json` → `20307180d4ef83c83190db33f9e48b38eff706639d9f41dca64dd17432911b4b`, the brief's. Each run: `python3 -I W/6319/tools/r241_screen.py K N --textfile <file> --pin-manifest <pin> --pin-sha256 <its sha256>` (scripts/screens_8091.sh; evidence/screens/summary.txt), and the range run `K TIP --frm M` with the same pin flags.
57 runs, each rc 0 and each holding the line `pin: manifest sha256 20307180d4ef83c83190db33f9e48b38eff706639d9f41dca64dd17432911b4b founder files 23` (`grep -c` 1 on every row; `ls W/6319/FOUNDER-*.md | wc -l` → 23):
- the package: banner-wrapped 5 PRIOR; banner 7; land-msg 13; log-entry 4; README-doors 5; README-makers 1; each README-records-k-doors/makers 1; DRY-STAMP.json 0; dry/land-msg 13; the manifest 12; the land-msg with the bridge paragraph joined 13. NEW 0 on every row. **No NEW row in the package.** This report itself, screened as written: NEW 0, and the guard passes.
- the range, `K TIP --frm M`: `FAILING HITS: 27 | by class: {'BRANCH-MESSAGE': 5, 'PRIOR': 22}`, NEW 0.
- the 40 carried saves (N's `carry.carried_bytes`): the 16 lane saves and the final maker's read NEW 0, so the lane sentence (man:6-8) holds on this corpus with 8037's and 8043's saves in the lane; of the 23 held, the installed screen reads a NEW run in two, `M-T3-TRAIL-LEDGER-7026-report.md` (NEW 1) and `DOOR-CI-370-libration-door.md` (NEW 1), both held for exactly that reason. The other held reasons that name a new run say "read at this unit's base": the base-set copy (the old screen with `M =` set to M) read NEW 1 to 10 in each of those eleven at my reading as 8043 (04:43Z), and every save's sha256 is unchanged since (`shasum -a 256` of each of 8043's 37 rows against its evidence: 37 same); the CI review's base-set row is in item 6. None of these is a NEW row in a text entering main (held saves do not land). No span was printed.

The two counts, by `scripts/w4_8043.py K M TIP` over `git -c core.quotePath=false diff -U0 --no-renames M TIP`, read by hunk position: `W-4 2f2f1ef9f..59337b088: added lines 1825; added lines beginning with a plus sign 0; quoted-path header lines 0; numstat added total 1825` — root's 0 of 1,825 and 0. The script's red control (a throwaway commit over T2, unreferenced, adding a file whose name holds a double quote and a line beginning with a plus sign): `added lines 1833; added lines beginning with a plus sign 1; quoted-path header lines 2`.

## 5. Runs

Every module of my last reading, re-run, since an input of each moved (the manifest, the register, the map, the manifests folder, the tracked tree), and two more for this reading: `test_archmap` (it reads the map, which both sides move) and `test_capability_ledger` (main moves it, and it walks the tracked tree with `git ls-files`). On G3, macOS `/opt/homebrew/bin/python3` 3.14.3 unless named, SPINE_TEST_WORKER=8091, PYTHONDONTWRITEBYTECODE=1, one module at a time per stream. Results (each `exit 0`; load1 at each start from the runner's record):
- `test_t3_trail`: `Ran 17 tests in 0.368s`, `OK` (161.56); under the 3.12 venv: `Ran 17 tests in 0.046s`, `OK`.
- `test_archmap`: `Ran 13 tests in 109.555s`, `OK` (161.03).
- `test_capability_ledger`: `Ran 3 tests in 17.256s`, `OK` (208.90).
- `test_landing_control`: `Ran 46 tests in 585.147s`, `OK` (231.96).
- `test_fictional_register`: `Ran 13 tests in 162.777s`, `OK` (214.23).
- `test_pii`: one run red, then green. Its run at 12:28:52Z (runs/test_pii-mac314.log) read `Ran 13 tests in 42.743s`, `FAILED (errors=1)`, the error in `PiiPipelineTest.setUpClass` at `db_util.start_db` line 78, a migration step of the fixture's Postgres container; it began six seconds after my runner had killed that module's first start and removed my container (below). The one re-run, at 13:24Z (runs/test_pii-rerun-mac314.log): `Ran 18 tests in 131.269s`, `OK` (142.94). I read the red as the host (my own container's removal racing its restart), not a defect: the unit touches no migration and no `packages/spine` code, and the re-run is green.
- `test_check_landing`: `Ran 103 tests in 779.792s`, `OK` (58.84).
- `test_landing_engine`, whole (classes `Stub` and `LandingEngine`; `LandingEngine` reads the manifests folder): `Ran 127 tests in 1396.087s`, `OK` (58.84).

How the runs went (evidence/gate-waits.txt, runs/*.txt). GATE-ACTIVE was absent at every read (11:57Z, 12:01Z, 12:09Z, 12:17Z, 12:34Z, 12:43Z, 13:34Z) and at every poll. My first runner (run1_8091.py, 8043's with the worker id changed) also polled the oracle check during each module and killed it on a hit; between 12:14Z and 12:41Z it killed modules eleven times. A read-only sampler (scripts/oraclewatch_8091.sh, evidence/oraclewatch.txt) showed what the check was counting: short-lived processes of another worker's folder, a Python executable running `tools/landing/delegate.py` with the oracle's script as an argument, one or two seconds each, and at 12:56Z one that ran for about fifteen minutes. I stopped my own two streams by their PIDs and relaunched the unfinished modules with run1b_8091.py, which checks the oracle before each start and the marker before and during each run (one changed line against run1_8091.py by `diff`), and each stream waited for the test-agent count to fall under 12. The oracle check held both from 12:57:07Z to 13:11:16Z (14 min 9 s); they ran from 13:11Z to 13:34:29Z. Containers named for 8091 after the runs: 0.

## 6. The bridge paragraph, the saves, the record checks, KEEP-BRANCH

- **Bridge:** `shasum -a 256 W/6319/tools/bridge_a44.py` → `27b94fe59ce5eeda60b54622f03ec8246908efbcfba6e46b9fc92449d6b3468c`, as before. Its sources do not move on N (no `evals/` or workflow path among the 27); the unit touches no workflow but door.yml, comment lines only. For this unit no sentence of it would be false when the bridge runs; one reading is advisory (A1). Joined before the trailer block of the new land-msg (scripts/join_8026.py): item 4's bridged row.
- **The two record checks, by program** (scripts/records_8091.py H E/t3-trail-ledger.toml W; evidence/records.txt):
  - `(1) decisions rows 44; each with a DOOR- save of that number and round: all`. The same program over T2's manifest reads `DECISIONS MISMATCH door 7206 round 8: DOOR- saves []`, `NOT all`: the check bites, and the cure answers the CI door's G2.
  - `(2) save line stated in the manifest's comments: 0 line(s)`; and, stated or not, `glob saves 39; unit form, empty line, W/<n>/FINAL.md bytes: 39 of 39`, 8043's save included. The manifest now states no save line (the sentence was cut), and every save the glob matches opens with the unit's form anyway, so the CI door's G1 is answered both ways.
  - `(3) rows 40; missing or pin mismatch 0; glob saves not in rows []; rows outside the glob ['DOOR-CI-370-libration-door.md']`, the CI review, named by path under not_carried. `RECORDS: OK 0 0 0`.
- **The CI review's save** (REC's `DOOR-CI-370-libration-door.md` against root's fetched W/6319/ci-records-door-pr370-review.md, sha256 `9cc01983…`, the admitted value): its header line, one empty line, then the fetched copy less one empty line (`difflib` over lines: one delete of one empty line), as its own header line says. It is held, with the reason that the screen reads a new run in it: the base-set screen over its carried form reads `{'NEW': 1, 'PRIOR': 5}` (evidence/ci370-mset.out), and the installed screen's row is in item 4.
- **The guards at N's engine** (G3's `tools/landing`, equal to N's but for the unit's manifest: `git diff --stat N HEAD -- tools/landing` → 1 file, 450 insertions): `carry.guard` over the 16 lane saves' and the final maker's carried forms → `GUARD: 17 refused 0`; over every E/out text, the manifest and the trail, with a private-path scan → `TEXTS: 16 bad 0`; the lane saves' carried forms: temporary, home and leading-tilde paths 0 in each but 7222's (L11); the not_carried reasons' mechanical classes (evidence/notcarried.txt) equal to my last reading's but for the new row `DOOR-CI-370-libration-door.md: reason classes ['NEW']; guard passes; tmp 0; tilde 0`. Fictional data only; no address or value printed.
- **The revert line:** msg:114 opens `Reversal: Open a reviewed reversal PR for T3-TRAIL-LEDGER`, the reviewed-reversal form.
- **KEEP-BRANCH:** `claude/t3-prep-7249` (= TIP) and `claude/t3-trail-ledger-7026` (= X) are on origin (the 11:57:49Z read). Every hex token in E/out, the manifest, the trail and the unit's added lines that resolves to a commit (`git cat-file -t`) is on main or on `origin/claude/t3-prep-7249` (`59337b088`, `7ec54e5f6`, `6828c6e8c`), except `04bd4dad17e7` inside door 7165's quoted heading (msg:80), a door's bench commit (A2). Every unit commit a squash leaves off main is on origin.

## 7. Anything the landings made false

Where I looked: every hand sentence and docstring line the unit adds (`git diff -U0 M TIP`) for anything about the capability ledger, appeals, release, holds, the stranger-source list, how the register is numbered or the map; the dispositions that speak of bytes or paths "here" (7221 A1, 7221 A2, 7215 A4, 7266 A8); and item 2's main, base and number sentences. 7266 A8 ("a test comment outside the unit's paths, and no byte of it moves here"): `test_landing_engine.py` is not among N2..N's paths and not among the unit's. The engine's own sentence that the unit leaves the stranger-source contract and the capability ledger as main has them (msg:27) is the engine's measure on N. **No sentence the unit carries is made false by WP0-RECUT's or BARE-APPEAL-END's landing.**

## 8. The head moved, by the manifest alone

- `git diff --name-only T2 TIP` → `tools/landing/manifests/t3-trail-ledger.toml`; `git diff --stat T2 TIP` → `1 file changed, 15 insertions(+), 21 deletions(-)`. Every code and test path of the unit is blob-equal at T2 and TIP (`git diff --name-only 0c2c855b7 TIP` names the manifest alone too), so the code rows of my earlier readings carry (below).
- Maker 8053's cut-only proof, run by me (`cutproof_8053.py K T2 TIP`, sha256 `190df96b…`): `CUT-ONLY tools/landing/manifests/t3-trail-ledger.toml: opcodes {'equal': 29, 'delete': 13}; deleted 683 characters; other opcodes 0`, the four admitted rows `insert 1 whole line at head line 138: lane row for 8037's save`, `… 139: lane row for 8043's save`, `… 164: not_carried row for the CI review`, `replace 1 whole line at head line 122: final_maker path`; `CUT-ONLY: paths 1 MISMATCH 0`; `CODE: files 2 MISMATCH 0`; rc 0.
- I read `git diff T2 TIP` whole. The changed hand words: the header's save-line sentence (two comment lines and a separator) deleted; the 7206 decisions block deleted; 7266 A10's disposition cut to `taken up by the hand`; ten not_carried reasons lose `which ends SAFE, and `. Each kept reason reads whole (7054 still names three causes for "each count", 7215 two for "both counts"); 7266 A10's disposition stays true (its advisory concerned the save's header form, and every save now opens with the unit line); the lane sentence (man:6-8) and 7266 A9, which points at it, stand. The additions are engine fields only: the final maker's path, the lane rows for 8037's save (sha256 `d5869f4c…`) and 8043's (`c4783959…`, `last = "SAFE"`), and the not_carried row for the CI review. Nothing is left false, orphaned or wider by these cuts.
- The CI records check's two grounds against #370 (read in REC's `DOOR-CI-370-libration-door.md` and in W/6319/ci-records-door-pr370-review.md): G1 (a save line the manifest states and a save that did not open with it) and G2 (a decisions row naming maker 7206 as a door). Both answered at TIP by the record checks of item 6. Its advisory A1 (held reasons giving SAFE endings) is answered by the ten cuts; its A2 and A3 concern texts outside the manifest's hand fields (the door account and the bridge), carried as A1 and A2 below.

## 9. What landed under it

BARE-APPEAL-END's and WP0-RECUT's 27 paths include none of the unit's code or test paths; the two they share with the unit are the register and the map (item 3). No module the unit adds or changes imports `appeal.py`, `triage/release.py`, `console/holds.py`, `console_api.py`, `escalation.py` or `triage/handoff.py`: every `import` statement of `evals/check_landing.py`, `evals/t3_trail.py`, `test_t3_trail.py` and `test_check_landing.py` (`grep -nE "^\s*(import|from) "`, filtered for those names, 0 lines) names none of them, and the checker loads by path only tools/session.py, packages/spine/pii.py, the fictional register test and the verifier (its door.yml comment and `load()`). What rests on the shared paths was re-run on G3: the merge rows of the register and of the map (item 3, my dry), `test_archmap`, and every module of item 5.

## Carried, inputs unmoved

`git diff --name-only 0c2c855b7 TIP` names the manifest alone, so every proof over the trail, the register entry and the code files carries. Each was run by me as worker 8026 on 2026-11-10 between my stamps 00:25:54Z and 00:33:48Z, with main 477305100:
- maker 8021's delta proof over e93417312..0c2c855b7 `DELTA PROOF: rows 51 OK 49 MOVED-AS-RULED 2 MISMATCH 0` and its four controls, each `control prove rc=1`; `prove_7249.py` `REPLAY PROOF: rows 265 OK 265 MISMATCH 0`; `delta_7254.py` `rows 226 OK 177 MOVED-AS-RULED 49 MISMATCH 0`; `delta_7271.py` `rows 231 OK 207 MOVED-AS-RULED 24 MISMATCH 0`; 8021's cut-only proof `CUT-ONLY: paths 5 MISMATCH 0`, `CODE: files 2 MISMATCH 0`;
- the 32 trail acts against their records (no act false; classes in the LEDGER section), rows 2-5, 26 and 32 against their commits on main;
- the register entry's, the trail header's and the docstrings' sentences, read whole.
As worker 8043, on main d8cb12a7d, I ran maker 8037's cut-only proof over 0c2c855b7..7ec54e5f6 (`CUT-ONLY: paths 1 MISMATCH 0`); its cuts stand unchanged at TIP.

## BLOCKING

**None.**

## LEDGER

Wording findings, none false about what the code does, the data it handles or a safety property; for root's wording ledger (path:line, class, reason). Each carried with its inputs unmoved unless marked re-run.
- **L1.** `exchange/T3_TRAIL.md:41` (row 10) — READ-TWO-WAYS — "now … later" drops the record's usage-cap condition for the key (A42 line 12).
- **L2.** `exchange/T3_TRAIL.md:44` (row 13) — READ-TWO-WAYS — drops the procedural conditions of A42 line 22.
- **L3.** `exchange/T3_TRAIL.md:45` (row 14) — READ-TWO-WAYS — calls the stand-in's choice a "ruling" and the seven days "the time to object".
- **L4.** `exchange/T3_TRAIL.md:50` (row 19) — READ-TWO-WAYS — "prune its worktree manifest" names neither of A43 line 53's two objects exactly.
- **L5.** `exchange/T3_TRAIL.md:54` (row 23) — NOT ESTABLISHED — the reach clause is not in its cited entry (DECISIONS.md:262), and I have no measure of the token's scope; in the tree the secret reaches only `tools/door.py`'s `claude -p` child (`git grep CLAUDE_CODE_OAUTH_TOKEN`), consistent with the clause and no proof of it. Not shown false; listed under Could not verify.
- **L6.** `exchange/T3_TRAIL.md:60` (row 29) — STALE-PRONE — "now" predates A54.2.
- **L7.** `exchange/T3_TRAIL.md:7` — READS-AS-GUARANTEE — the bold heading "It only grows"; the line points at check 6's limits.
- **L8.** `exchange/CHECKER_CHANGES.md:3268` (Revert line) — MECHANISM-NARRATION — names the doors as what keeps a landed row's bytes once check 6 is gone; true as measured (the trail is not in `ALWAYS_APPEND_ONLY`, `evals/check_landing.py:212`, and no test pins a row).
- **L9.** `tools/landing/manifests/t3-trail-ledger.toml:294`, `:306`, `:330` (7181 A7, 7185 A4, 7215 A7) — HISTORY — "this branch re-words …" is true against each door's head; on main the trail arrives whole.
- **L10.** `tools/landing/manifests/t3-trail-ledger.toml:184` (merge_note) — NO-REFERENT — "the unit's original commits" (true by the replay proof) no longer says which commits; the carried reports do.
- **L11.** `tools/landing/manifests/t3-trail-ledger.toml:6-8` (lane sentence) — READING — one line of 7222's carried form quotes the home and tilde prefixes in a count of such paths that finds none (read masked); I read it as no path, so the sentence holds. Re-run.

## Advisory

- **A1. The bridge paragraph states CI's run as green when the pull request opens (bridge_a44.py:160-167). Re-run (sha256 and sources).**
  - Bridge text, no byte of this unit; every other sentence is guarded by the bridge's own checks. The CI door's A3 on #370 read the same.
- **A2. Bench ids in carried words resolve to no origin ref (msg:80's `04bd4dad17e7`, and many in the lane saves' carried bytes).**
  - Doors' and makers' constructed objects (fictional example.edu authors or deliberately malformed objects), never this branch's; 7266's A6 and its disposition stand.

Dropped since 8043's reading: nothing; its advisories are regraded under the founder's answers of 2026-11-10: its A1 is L1-L6, its A2 L9, its A3 L8, its A6 L11, its A7 L10 and its A8 L7 (wording, LEDGER), and its A4 and A5 are A1 and A2 here.

## Could not verify

- CI and the Linux leg: not run; only CI decides on 3.12 Linux.
- Whether the CI door's credential reaches model requests only (row 23, L5).
- The vault commit behind rows 6-8: behind the walls; the W record they cite is TRUE.
- The engine's generated landing note in the register: absent from my merged tree G3, so no test of mine read it.

## Slips, disclosed

1. My first runner killed modules on transient oracle-shaped processes that were not a gate (Runs), costing three re-starts and one red test_pii run whose cause I tie to my own container's removal; the re-run is green and is the row I report.
2. For one minute (12:43Z) my two relaunched streams put the test-agent count at 14, over the ceiling of 12; I stopped both by PID and relaunched them behind a ceiling wait.
3. The driver's line for the red test_pii run reads `exit 0` while that module's own log ends `exit 1`; I report the log.
4. The carried forms I wrote for the screens (W/8091/carried, 40 files, copies of saves already in REC and W) were deleted after the screens ended.
5. I wrote only in W/8091, my scratch folder and my own clones under `door-8026` (G3 is a new worktree of K; F was fast-forwarded to N); nothing in E, H or any other worktree; no push.

SAFE
