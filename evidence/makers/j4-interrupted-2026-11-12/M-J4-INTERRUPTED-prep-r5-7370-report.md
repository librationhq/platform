*Saved verbatim from the report of maker 7370 on J4-INTERRUPTED; nothing below this line is added or removed.*

#7370 — finishing maker for J4-INTERRUPTED: the recut verified, its owed runs made, one manifest commit on a new branch

**Status: COMPLETE. Every item of the brief is done: HEAD7361 verified by my own programs; the module green on 3.12 and 3.14 on main merged with the head; S1 and S2 red as failures at line 245; the five owed 3.14 rows run, each green (one red of `test_pipeline` classed by its re-run and its matched run at main, both green); one manifest-only commit `1fe109a740cc8aa5de5cf2f899b20772a7b92519` on `claude/j4-interrupted-recut-7370`; `check` and two dries on one local date on the newest main `c6663adb0`; main's check 6 clean; the screen and the three scans clean. No stop for root was met (S1 to S6: none). Not run and named as CI's: two rows I added beyond the brief after J3-STALE landed (`test_crucible_boot` and `test_pipeline` again on 3.14 on the `c6663adb0` landing tree; each is green on 3.14 at N with the head). Not established: the module on my head merged with LOGIN-LOG-1 (that head imports `bcrypt`, which neither interpreter here holds).**

Worker 7370 (Opus 5.5, high), stream C, under root 6319. The brief's sha256 matched before I read it (section 14). `STARTED` holds `2026-11-12T03:59:13.740701+00:00`; the mandatory stop is 300 minutes later plus any gate wait. Every time is UTC from the system clock unless it says IST.

Notation: `W` is the campaign folder; `C` is my clone (`libration-worktrees/j4-interrupted-recut-7370/clone`, borrowing the hand's object store through `objects/info/alternates`); `S` is `libration-worktrees/j4-interrupted-recut-7370/s`; `M` is `ee6dc5920ca41ce9c4236c26bcf76e5783ea3b33`; `N` is `35041a28b5212fe436c6e97336a378472e3c6539` (main after #384); `MB` is `7d9185acef112b0da5b3123350f9de6e9428066c`; `T` is `945413d6ee3142730097d3d6b7dd3759d2323f32`; `D` is `52fda7eafa8d05b247ae6f96b5d7eef6b14457d8`; `HEAD7361` is `2f0913fb0e6f8e8402086ad8c91944f0845bf4d7`; my head is `1fe109a740cc8aa5de5cf2f899b20772a7b92519`. `scripts/…`, `evidence/…`, `msgs/…`, `saves/…` are under `W/7370`.

**In one paragraph.** Maker 7361's three commits verify by my own programs: the three paths over M, each commit's tree equal to its scratch tree in 7361's clone, the module at the doored blob `20706c4889801735a633d6ba40707e807fc5baa4` (equal to T's and D's, and equal by docstring-stripped syntax tree on 3.12 and 3.14 with both controls biting), every assert matched, the map the generator's lines, and no commit held by any head outside the unit's own history. The module is green on 3.12 and 3.14 on main merged with the head, and both founding sabotages read `FAILED (failures=1)` at line 245, as 7361 measured. Main moved twice while I worked: #384 (the A43 rulings record, nine record paths) and #385 (J3-STALE, which also regenerated the map). Neither changed a path the module or a module it borrows from reads, so the runs carry; the map is the one both-sides path and the manifest's `regenerate-map` row takes it; the final dries ran on the newest main, `c6663adb0`. One commit, `1fe109a74`, changes the manifest alone: my branch, my save as final maker, and a `not_carried` row for 7361's save, whose bytes the screen finds four new runs in. `check` and both dries exit 0 on one local date; main's check 6 is clean on the engine-built landing tree; the three scans are clean over both ranges.

## 1. Main, at the start and at the final dries; what landed since M

- At the start, `date` `Thu Nov 12 09:29:52 IST 2026`, `date -u` `Thu Nov 12 03:59:52 UTC 2026`: `ee6dc5920ca41ce9c4236c26bcf76e5783ea3b33	refs/heads/main` (`evidence/preflight-remote.txt`).
- First dries, `date` `Thu Nov 12 09:50:13 IST 2026`, `date -u` `Thu Nov 12 04:20:13 UTC 2026`: `35041a28b5212fe436c6e97336a378472e3c6539	refs/heads/main`; open pull requests `[]` (`evidence/pre-dries-1.txt`; those dries are kept in `evidence/dries-35041a28b/`).
- At the final dries, `date` `Thu Nov 12 10:55:05 IST 2026`, `date -u` `Thu Nov 12 05:25:06 UTC 2026`: `c6663adb0052e9f73a803e6d7faa188678e1d136	refs/heads/main`; open pull requests `[]`, `gh rc=0` (`evidence/pre-dries-2.txt`).
- What landed since M (`git log --format='%H %s' M..main`, `evidence/main-moved-1.txt`, `evidence/main-moved-2.txt`), two commits:
  - `35041a28b… land: the founder's answers of one sitting, set down as numbered rulings — RULINGS-RECORD-A43 (rulings 275) (#384)`, parent M. Nine paths: four under `evidence/…/rulings-record-a43-2026-11-12/`, `exchange/RULINGS_2026-10-31.md`, `exchange/T3_TRAIL.md`, `fix_plan.md`, `session/HANDOFF_LOG.md`, `tools/landing/manifests/rulings-record-a43.toml`. Shared with the unit's three paths: none.
  - `c6663adb0… land: a new end-to-end test refuses journey three's forged approvals: … — J3-STALE (rulings 64 241) (#385)`, parent `35041a28b`. Nine paths: `ARCHITECTURE_MAP.md`, four under `evidence/…/j3-stale-2026-11-12/`, `fix_plan.md`, `packages/spine/tests/test_journey_3_failure_stale_approvals.py` (its blob `7624fc41f84f…`, equal to J3-STALE's head's), `session/HANDOFF_LOG.md`, `tools/landing/manifests/j3-stale-recut.toml`. Shared with the unit's three paths: `ARCHITECTURE_MAP.md` alone. Commits that changed the unit's module path since `35041a28b`: `0`.

## 2. Preflight and digests

`evidence/preflight-digests.txt` (`shasum -a 256`, read before anything rested on the files): every digest of the brief's Names equal: W/7370/BRIEF.md `d964968b…c2c3e613`; W/7361/FINAL.md `5b7407af…c04742036` (`75454` bytes); W/7361/BRIEF.md `e806c4d8…b37`; W/7194/FINAL.md `5a81de1d…058e`; W/6805/FINAL.md `9c575707…94c`; push_scan.py `9e80d041…501439`; wall_paths.py `ec76e45b…251fc`; person_terms.py `2187bec7…096db`; r241_screen.py `e7128348…f60bcf`. No digest differed.

`git ls-remote` at 03:59:52Z (`evidence/preflight-remote.txt`): `2f0913fb0e6f…	refs/heads/claude/j4-interrupted-recut-7361`, `945413d6ee31…	refs/heads/claude/j4-prep-7194`, `52fda7eafa8d…	refs/heads/claude/j4-r241-6943`, `0afd0d0f77c2…	refs/heads/land-a-standing-worker-whose-database-restarts-under-it-take`, `4b1884074…	refs/heads/land-ten-decisions-the-founder-took-in-one-sitting-written-d`, `94f6e241b81a…	refs/heads/claude/j3-stale-recut-7358`; `ls-remote rc=0`. `gh pr list --state open`: `[{"headRefName":"land-the-founder-s-answers-of-one-sitting-set-down-as-number","headRefOid":"398575089463…","number":384}]`, `gh rc=0` (it merged as #384 at about 04:17Z; no dry ran while it was open). GATE-ACTIVE and DRAIN: `No such file or directory` each (the lead's read had GATE-ACTIVE present; it was gone at mine). Load `{ 18.10 19.59 35.35 }`; swap `total = 7168.00M  used = 5751.12M  free = 1416.88M`. Interpreters: the venv printed `python 3.12.14`, homebrew `python 3.14.3` (byte proof); psycopg imported on both (every module row). `docker ps -a --format '{{.Names}}' | grep -c -- '-7370$'`: `0`.

Clone: `git init`; alternates to the hand's common object directory (`git -C "$H" rev-parse --git-common-dir` + `objects`); `remote.origin.fetch` set to the three explicit refspecs; `git fetch --no-tags` `fetch rc=0`; `git for-each-ref | grep -c 'refs/remotes/origin/codex/'` `0` (again `0` after each later fetch). `rev-parse origin/main origin/claude/j4-interrupted-recut-7361 origin/claude/j4-prep-7194 origin/claude/j4-r241-6943`: M, HEAD7361, T, D (`evidence/fetched-heads.txt`). Branch `claude/j4-interrupted-recut-7370` created at HEAD7361, porcelain `0`.

## 3. HEAD7361, verified by my own programs

**(a) Paths and commits** (`evidence/head-verify.txt`). `git diff --stat M HEAD7361`: `ARCHITECTURE_MAP.md | 3 +-`, `…test_journey_4_failure_interrupted_sessions.py | 290 +++`, `tools/landing/manifests/j4-interrupted-recut.toml | 95 +++`, `3 files changed, 387 insertions(+), 1 deletion(-)`; `--name-only` the same three. `git log M..HEAD7361`: `2f0913fb0…` parent `607d2724c…`; `607d2724c…` parent `14b5e4f7f…`; `14b5e4f7f…` parent `ee6dc5920…`. Against 7361's clone, read with `GIT_OPTIONAL_LOCKS=0`:

| commit | branch commit's tree | 7361's `refs/scratch/` | its tree | equal |
|---|---|---|---|---|
| c1 | `7926a306a85fb03e7b7bfee0c0066446ad698edf` | `14b5e4f7f…` (the commit itself) | `7926a306a85f…` | True |
| c3 | `324409510010fe6fe50fd0b0f1411f551f82e6e7` | `607d2724c…` (the commit itself) | `324409510010…` | True |
| c4 | `0bd4e9d4996ac090c3ef6d69f9bb60b0a34142ac` | `55bad609d159ece9642c3cd36b2f3bc7b741bace` | `0bd4e9d4996a…` | True |

So c4's scratch commit is another object than the branch commit (as the brief read) and its tree is the same.

**(b) The module's bytes** (`scripts/byteproof_7361.py`, `evidence/byteproof-head.txt`), on both interpreters:

    python 3.12.14
    blob HEAD 20706c4889801735a633d6ba40707e807fc5baa4 | D 20706c4889801735a633d6ba40707e807fc5baa4 | T 20706c4889801735a633d6ba40707e807fc5baa4
    stripped-equal HEAD==D True | HEAD==T True | full-dump HEAD==D True
    control one-byte code change at line 110 col 41: bytes differing 1; stripped-equal False
    control docstring word changed: source differs True; stripped-equal True
    exit=0
    python 3.14.3
    (the same five lines) exit=0

Blob-equal to T's and D's; both controls bite. **Asserts** (`scripts/assert_weaken.py`, `evidence/assert-weaken.txt`): A=D, B=HEAD7361 `asserts at A in functions present at A: 20 | unmatched: 0`, `functions at both revs: 4 | ast-unequal outside [] : []`; A=T the same. Control (`scripts/awctl_7370.py`: a scratch commit `3952a69092f6…` with `said.count(RECONNECTING), 1` made `0`): `NO MATCH … line 259`, `unmatched: 1`. 0 unmatched, 0 weakened, the control red.

**(c) The map** (`evidence/map-check.txt`): `git diff M c1 -- ARCHITECTURE_MAP.md` is two hunks, the count line `**179 files** (… 170 match …)` to `**180 files** (… 171 match …)` and one added list line `- \`test_journey_4_failure_interrupted_sessions.py\``; `git diff c1 HEAD7361 -- ARCHITECTURE_MAP.md` empty. `tools/archmap.py --check` under `-I -B` at HEAD7361: 3.12 `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` `# exit 0`; 3.14 the same. Again at my head and at the merged tree of N (sections 6 and 5): the same, exit 0.

**(d) The manifest** at HEAD7361 read whole (95 lines); its fields are admitted by main's engine through `check` (section 9).

**(e) The stack** (`scripts/stack_7361.py`, widened to further ranges and to origin's heads, `evidence/stack.txt`): `commits in MB..M: 30; patch-ids 30`.

| commit | patch-id (16) | same patch-id in MB..M | origin's refs containing it |
|---|---|---|---|
| `5bb7ca7cd` | `e954cb557c68c3be` | - | j4-interrupted-6805, j4-interrupted-6824, j4-prep-7190, j4-prep-7194, j4-r241-6943 |
| `0f9187b13` | `04dbe027c5a76a10` | - | j4-interrupted-6805, j4-interrupted-6824, j4-prep-7190, j4-prep-7194, j4-r241-6943 |
| `c62808521` | `9007d79c931ef10c` | - | j4-interrupted-6824, j4-prep-7190, j4-prep-7194, j4-r241-6943 |
| `52fda7eaf` | `b443387c0469d7cf` | - | j4-prep-7190, j4-prep-7194, j4-r241-6943 |
| `ba080450f` | `53b5d3fad9e7233f` | - | j4-prep-7190, j4-prep-7194 |
| `a154d2e6f` | `b5b86d5f54845667` | - | j4-prep-7190, j4-prep-7194 |
| `945413d6e` | `90391c7ff0a14078` | - | j4-prep-7194 |
| `14b5e4f7f` | `eb369879f9f95711` | - | j4-interrupted-recut-7361 |
| `607d2724c` | `ba96d1fd7c282358` | - | j4-interrupted-recut-7361 |
| `2f0913fb0` | `77e3788554709c00` | - | j4-interrupted-recut-7361 |

(each ref is `origin/claude/…`; the merge base of T and M is MB.) Every holder is the unit's own history; no `land-*` head holds any (#364's branch is one squashed commit); main gained `35041a28b` later, a records commit whose paths none of these touch. **S4: not met.**

## 4. The runs

**(a) The merged tree.** At the runs main was M: `git merge-tree --write-tree M HEAD7361` printed `0bd4e9d4996ac090c3ef6d69f9bb60b0a34142ac`, exit 0, equal to HEAD7361's tree (`evidence/merged-tree.txt`); the module rows ran on `S/m`, a worktree at HEAD7361, whose module and every file the module reads are byte-equal to my head's (my head changes the manifest alone). When main moved to N, the name lists shared no path, so the landing's tree is `git merge-tree --write-tree N <head>` = `f033a13c8ab457b3f3cd5aa227487c521461e7a4` (exit 0), committed as scratch `fbb1340c6…` (parents N and my head). `scripts/provemerged_7370.py` (`evidence/merged-tree-35041a28b.txt`): `claimed: … paths 2191 | main-only changed 9 | head-only changed 3 | both none | GREEN`; control 1 (one of main's paths at the merge base's bytes) `RED`; control 2 (the head's module removed) `RED`; `tools/archmap.py --check` in that tree on both interpreters `byte-equal to regeneration`, exit 0. The landed unit is #384.

When main moved again to `c6663adb0` (#385, J3-STALE), the map became a path both sides changed, so I built the landing's tree with main's own engine as maker 7356 built T7 (`scripts/build_t.py`, copied from W/7356; an archive of `c6663adb0`'s `tools/landing` as `S/engine-N2`; `merge.merge` with the manifest's rows; `evidence/build-t-c6663adb0.txt`): `entry (facts.register_number on MAIN): 56`; `merge rows: [('ARCHITECTURE_MAP.md', 'regenerate-map', None, True)]`; `ARCHITECTURE_MAP.md: main's side, then regenerated by the tree's own \`tools/archmap.py\`; 1 row(s) the unit added kept`; `unmerged after the engine's merge: []`; `T tree 7770023b21501ab94d246a155752538a3a7781f3`; `T commit e8a12492112f2e8efd57b25a5020584a45bb31cf (refs/scratch/t-c6663adb0, parent c6663adb0)`; porcelain `0`. Its proof (`scripts/provemerged_7370.py` with the map rule, `evidence/merged-tree-c6663adb0.txt`): `rowed ARCHITECTURE_MAP.md (regenerate-map): TR's bytes == the tree's own tools/archmap.py output True (archmap exit 0)`; `claimed: … paths 2197 | main-only changed 15 | head-only changed 2 | both ['ARCHITECTURE_MAP.md'] | GREEN`; control 1 (one of J3-STALE's paths at the merge base's bytes) `RED`; control 2 (the head's module removed) `RED`; `tools/archmap.py --check` in `S/t2` on both interpreters `byte-equal to regeneration`, exit 0. The map was not merged by hand.

**(b), (c), (e), (f) The rows.** One module per process through my copy of `drive.py`: cwd the tree, `SPINE_TEST_WORKER=7370 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<tree>`, `-P -m unittest -v`, exit from `Popen.wait()` on the child; my two containers removed after every row. Trees: `M` = `S/m` (HEAD7361; = M merged with the head); `SAB` = `S/sab` (the same commit, for the sabotages); `T` = `S/t`, first the scratch merge of my head with LOGIN-LOG-1 (`3cfc5d37a…`) then, from `opt-314-workorder` on, the scratch merge of N with my head (`fbb1340c6…`), and for `opt-314-landing-engine` the engine-built landing tree on `c6663adb0` (`e8a124921…`); `X` = `S/x`, first the scratch merge with the alarm's newest head (`521e430bd…`) and, for the matched run `mx-314-pipeline`, N itself (`35041a28b…`, main of the hour without the unit). Each row's `head` column is the tree's commit read at the row's end. Generated by `scripts/runtable_7361.py` from `evidence/progress.txt` and each row's log:

| row | kind, interpreter | tree | target | start (UTC) | load1 start | swap at start | test agents | end (UTC) | load1 end | wall | head | `Ran` line | result line | exit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| j4-312 | v312, 3.12.14 (venv) | M | test_journey_4_failure_interrupted_sessions | 2026-11-12T04:03:21+00:00 | 24.86 | total = 7168.00M  used = 5751.12M  free = 1416.88M | 1 | 2026-11-12T04:04:48+00:00 | 42.14 | 87 s | `2f0913fb0e6f` | `Ran 1 test in 81.480s` | `OK` | 0 |
| j4-314 | m314, 3.14 (homebrew) | M | test_journey_4_failure_interrupted_sessions | 2026-11-12T04:04:49+00:00 | 42.14 | total = 7168.00M  used = 5743.12M  free = 1424.88M | 1 | 2026-11-12T04:06:33+00:00 | 39.64 | 104 s | `2f0913fb0e6f` | `Ran 1 test in 94.678s` | `OK` | 0 |
| sab-S1 | cmd, 3.12.14 (venv), by the row's runner | SAB | S1 | 2026-11-12T04:06:34+00:00 | 39.64 | total = 7168.00M  used = 5743.12M  free = 1424.88M | 2 | 2026-11-12T04:09:01+00:00 | 58.67 | 147 s | `2f0913fb0e6f` | `Ran 1 test in 138.469s` | `FAILED (failures=1)` | 1 |
| sab-S2 | cmd, 3.12.14 (venv), by the row's runner | SAB | S2 | 2026-11-12T04:09:03+00:00 | 58.67 | total = 7168.00M  used = 5711.12M  free = 1456.88M | 3 | 2026-11-12T04:13:18+00:00 | 122.99 | 256 s | `2f0913fb0e6f` | `Ran 1 test in 244.413s` | `FAILED (failures=1)` | 1 |
| hd-ll1 | v312, 3.12.14 (venv) | T | test_journey_4_failure_interrupted_sessions | 2026-11-12T04:17:20+00:00 | 91.89 | total = 7168.00M  used = 6022.44M  free = 1145.56M | 4 | 2026-11-12T04:17:26+00:00 | 91.18 | 6 s | `3cfc5d37a7bc` | `Ran 1 test in 0.000s` | `FAILED (errors=1)` | 1 |
| hd-alarm7367 | v312, 3.12.14 (venv) | X | test_journey_4_failure_interrupted_sessions | 2026-11-12T04:17:27+00:00 | 88.04 | total = 7168.00M  used = 6022.44M  free = 1145.56M | 4 | 2026-11-12T04:20:31+00:00 | 119.71 | 185 s | `521e430bd1ea` | `Ran 1 test in 179.002s` | `OK` | 0 |
| opt-314-pipeline | m314, 3.14 (homebrew) | M | test_pipeline | 2026-11-12T04:22:03+00:00 | 90.46 | total = 7168.00M  used = 6014.44M  free = 1153.56M | 4 | 2026-11-12T04:26:18+00:00 | 101.81 | 255 s | `2f0913fb0e6f` | `Ran 82 tests in 247.415s` | `FAILED (failures=1)` | 1 |
| opt-314-workorder | m314, 3.14 (homebrew) | T | test_workorder | 2026-11-12T04:29:20+00:00 | 96.90 | total = 7168.00M  used = 5910.44M  free = 1257.56M | 4 | 2026-11-12T04:33:01+00:00 | 120.8 | 222 s | `fbb1340c6889` | `Ran 76 tests in 218.453s` | `OK` | 0 |
| rr-314-pipeline | m314, 3.14 (homebrew) | M | test_pipeline | 2026-11-12T04:37:03+00:00 | 80.22 | total = 7168.00M  used = 5870.44M  free = 1297.56M | 5 | 2026-11-12T04:40:29+00:00 | 100.01 | 206 s | `2f0913fb0e6f` | `Ran 82 tests in 200.281s` | `OK` | 0 |
| mx-314-pipeline | m314, 3.14 (homebrew) | X | test_pipeline | 2026-11-12T04:42:01+00:00 | 98.44 | total = 7168.00M  used = 5838.44M  free = 1329.56M | 4 | 2026-11-12T04:45:11+00:00 | 107.94 | 190 s | `35041a28b521` | `Ran 82 tests in 185.357s` | `OK` | 0 |
| opt-314-corpus | m314, 3.14 (homebrew) | T | test_corpus | 2026-11-12T04:59:34+00:00 | 29.18 | total = 7168.00M  used = 5979.44M  free = 1188.56M | 1 | 2026-11-12T05:07:20+00:00 | 93.64 | 466 s | `fbb1340c6889` | `Ran 53 tests in 457.620s` | `OK` | 0 |
| opt-314-crucible-boot | m314, 3.14 (homebrew) | T | test_crucible_boot | 2026-11-12T05:07:20+00:00 | 93.64 | total = 7168.00M  used = 6302.19M  free = 865.81M | 3 | 2026-11-12T05:17:10+00:00 | 135.76 | 589 s | `fbb1340c6889` | `Ran 38 tests in 584.067s` | `OK` | 0 |
| opt-314-landing-engine | m314, 3.14 (homebrew) | T | test_landing_engine | 2026-11-12T05:37:20+00:00 | 302.50 | total = 11264.00M  used = 10025.12M  free = 1238.88M | 6 | 2026-11-12T07:00:53+00:00 | 585.39 | 5013 s | `e8a12492112f` | `Ran 149 tests in 5006.149s` | `OK` | 0 |
| opt-c-314-workorder | m314, 3.14 (homebrew) | T | test_workorder | 2026-11-12T07:21:01+00:00 | 226.48 | total = 9216.00M  used = 8275.88M  free = 940.12M | 6 | 2026-11-12T07:23:40+00:00 | 208.1 | 159 s | `e8a12492112f` | `Ran 76 tests in 151.527s` | `OK` | 0 |
| opt-c-314-corpus | m314, 3.14 (homebrew) | T | test_corpus | 2026-11-12T07:43:47+00:00 | 232.62 | total = 9216.00M  used = 8380.31M  free = 835.69M | 7 | 2026-11-12T07:55:27+00:00 | 313.47 | 700 s | `e8a12492112f` | `Ran 53 tests in 689.460s` | `OK` | 0 |

- LOADWAIT end 2026-11-12T04:17:20+00:00 (started 2026-11-12T04:13:19+00:00) seconds 241 load1 91.89
- LOADWAIT end 2026-11-12T04:22:02+00:00 (started 2026-11-12T04:20:32+00:00) seconds 90 load1 90.46
- LOADWAIT end 2026-11-12T04:29:19+00:00 (started 2026-11-12T04:26:19+00:00) seconds 180 load1 96.9
- LOADWAIT end 2026-11-12T04:37:03+00:00 (started 2026-11-12T04:33:02+00:00) seconds 240 load1 80.22
- LOADWAIT end 2026-11-12T04:42:01+00:00 (started 2026-11-12T04:40:30+00:00) seconds 90 load1 98.44
- LOADWAIT end 2026-11-12T04:46:11+00:00 (started 2026-11-12T04:45:11+00:00) seconds 60 load1 95.29
- WAIT end 2026-11-12T04:59:33+00:00 (started 2026-11-12T04:49:33+00:00) seconds 600 total 600
- LOADWAIT end 2026-11-12T05:37:18+00:00 (started 2026-11-12T05:17:11+00:00) seconds 1207 load1 302.5
- LOADWAIT end 2026-11-12T07:21:00+00:00 (started 2026-11-12T07:00:55+00:00) seconds 1205 load1 226.48
- LOADWAIT end 2026-11-12T07:43:46+00:00 (started 2026-11-12T07:23:42+00:00) seconds 1204 load1 232.62
- KILLED opt-314-corpus m314 test_corpus at 2026-11-12T04:49:32+00:00 on marker; started 2026-11-12T04:46:12+00:00; no result

**(b)** The module: 3.12 `Ran 1 test in 81.480s` `OK`; 3.14 `Ran 1 test in 94.678s` `OK`. No red, no timeout: **S1 not met**, and no re-run or matched run was owed.

**(c) The sabotages** on 3.12, tree `S/sab`, each from 7361's spec copied byte for byte (`specs/S1-M.diff` sha256 `6989885649afe73b00b1e30e74d7f322aec59db99d7e370527193b0cb343f970`, `specs/S2-M.diff` `5c7f3087d85554b7d495f9d5c973a490d2f7a359f5f7835381b1cd59a9490b76`, each equal to 7361's file and to its report). `git apply --check -v` against the tree's `worker.py` (sha256 `178303e0…`): `Checking patch packages/spine/worker.py...` exit 0 each; S1's hunk `@@ -1907,9 +1907,6 @@` cuts lines 1910-1912 (`if conn.closed:` and its `raise psycopg.OperationalError(…)`); S2's hunk `@@ -2498,7 +2498,6 @@` cuts line 2501 (`conn = None`) (`evidence/sab-apply-check.txt`). Run by `scripts/sab_7361.py` (apply, run, `git apply -R`, read back):

| | result | the failing assertion (run file) | restore |
|---|---|---|---|
| S1 | `Ran 1 test in 138.469s`, `FAILED (failures=1)`, exit 1 | `line 245, in test_a_STANDING_worker_…`: `AssertionError: False is not true : its database restarted, the worker never reconnected: the operator's read shows the last beat at 2026-11-12 04:07:52.084840+00:00, the mark read after the restart was 2026-11-12 04:07:52.084840+00:00, for 60 s`; the mark's own error `OperationalError: the connection is closed` 4 times, the reconnect line 0 times | `worker.py after 178303e0… equal-to-before True porcelain 0` |
| S2 | `Ran 1 test in 244.413s`, `FAILED (failures=1)`, exit 1 | `line 245, …`: the same message, last beat and mark `2026-11-12 04:11:56.920571+00:00`, for 60 s; the reconnect line 3 times | the same, `equal-to-before True`, porcelain 0 |

Each is a failure, not an error, at line 245 (⑤'s `beat > down` assertion), the line 7361 named. **S3 not met.**

**(d) Main moved after the module rows** (#384 at about 04:17Z; the module rows ended 04:13:18Z). By the two name lists, #384 changed none of `worker.py`, `db_util.py`, `test_worker_seams.py`, `test_living_loop.py`, `api/app.py`, `api/console_api.py`, `verifier/verify_libration_export.py`, `local_tsa.py` or the map, nor the ledger, the doctrine, `test_process_export.py` or `test_journey_4_maintainer_recovers.py` that the module's sentences cite (`evidence/sweep-35041a28b.txt`: `files the module reads or names … changed since M: none`; no path or basename of the nine is named in the module). `scripts/search.py` at the merged tree of N, base my head, head `fbb1340c6` (the nine paths alone; raw output in `evidence/search-35041a28b/`): `19 A; 0 B; 171 test modules`, and the unit's module is classed `-` (it neither imports, reads nor walks any of them). So the module rows and the sabotages carry onto N, each for that reason. The sweep of the module's sentences (Decisions) finds nothing to read again: no sentence names a file #384 changed.

**#385 (J3-STALE) at 05:22Z**, after every module row and sabotage: by the two name lists it changed the map, its own new test module, its manifest and records, and none of the borrowed or cited files (`evidence/sweep-c6663adb0.txt`: `files the module reads or names changed since M (the map aside): none`; `the module reads the map: False`; `the module names 'journey 3' or 'journey_3': False`). `scripts/search.py` at the engine-built tree `e8a124921`, base my head (`evidence/search-c6663adb0/`): `27 A; 0 B; 172 test modules`, the unit's module classed `-`. The runs carry onto `c6663adb0` for that reason; the landing's tree differs from the runs' tree only in paths the module does not read (the map's count and one row, J3-STALE's files, the A43 records).

**(e) The five owed 3.14 rows**: in the table above. `opt-314-pipeline` ran on `S/m` (M with the head); `opt-314-workorder`, `opt-314-corpus` and `opt-314-crucible-boot` on `S/t` at N with my head (`fbb1340c6`), because #384 changed a manifest and a rulings file that `test_landing_engine` and `test_corpus` may read; `opt-314-landing-engine` on `S/t` re-pointed, while that row was still in its load wait, to the engine-built landing tree on `c6663adb0` (`e8a124921`), so the module that reads every manifest ran on the newest main with J3-STALE's manifest beside mine. Because the search at that tree classes `test_pipeline`, `test_workorder`, `test_corpus` and `test_crucible_boot` as reading paths #385 added (tree walks), I queued each once more on the `c6663adb0` landing tree (rows `opt-c-314-*`): `test_workorder` `Ran 76 tests in 151.527s` `OK` and `test_corpus` `Ran 53 tests in 689.460s` `OK`; `test_crucible_boot` and `test_pipeline` there were taken out of the queue before the driver picked them (section 13). `test_landing_engine` on that tree: `Ran 149 tests in 5006.149s`, `OK`, at load 302 to 585 (its 3.12 wall at 7361's run was 1,703.8 s).

**One red, classed by the test rule.** `opt-314-pipeline` read `Ran 82 tests in 247.415s`, `FAILED (failures=1)`: `test_a_degraded_LATER_round_still_frees_the_card_in_time`, `test_pipeline.py` line 1606, `AssertionError: 1.238880834018346 not less than 1.0 : the card waited 1.2s — a whole round must share ONE first-progress deadline, not serialise four of them` (a wall-clock bound; load 90.46 at its start, 101.81 at its end). Its one re-run on the same tree (`rr-314-pipeline`, `S/m`): `Ran 82 tests in 200.281s`, `OK`. Its one matched run at the main of the hour without the unit (`mx-314-pipeline`, `S/x` at N): `Ran 82 tests in 185.357s`, `OK`. Green on the re-run and at main, so it is not classed as the unit's (the unit changes no code `test_pipeline` drives: a test module, the map and a manifest). Whether the one red was this host's load alone is not established.

**(f) The unlanded heads** (`scripts/heads_7361.py`, `evidence/heads.txt`; pins grep `scripts/pinsgrep_7370.py` over each head's `git diff -U0` from its merge base with M, the strings in `scripts/pins_7370.txt`, `evidence/heads-pins.txt`; detail `evidence/heads-detail.txt`). My paths over M: the map, the module, the manifest.

| head | sha (origin) | shares with mine | the borrowed or driven files it changes | merge-tree exit, conflicted | reading |
|---|---|---|---|---|---|
| the alarm, cure | `3a05af35d` stopped-beat-alarm-cure-7367 | the map | `api/console_api.py` | 1: map, CHECKER_CHANGES | NEW to this reading; its delta over `9ca1d62ca` (an ancestor) is `CHECKER_CHANGES.md`, the alarm's manifest and `web/src/FrontDoor.fixture.tsx`. Run on 3.12 on the merge with my head: `hd-alarm7367` `Ran 1 test in 179.002s` `OK` |
| the alarm, recut | `9ca1d62ca` …-recut-8124 | the map | `console_api.py` | 1: map, CHECKER_CHANGES | unchanged since 7361 read it (its `hd-alarm`, `OK`): carried |
| the alarm, old | `69f8333ff` …-7198 | the map | app.py, console_api.py, test_living_loop.py, worker.py, stranger_sources.json | 1: twelve paths | unchanged; superseded by the recut: carried as read |
| BARE-HELP-DANGER | `c299282a8` …-recut-7350 | the map | `api/app.py` | 0 | unchanged since 7361's `hd-bhd` (`OK`): carried |
| BC2 | `ab4a40f27` beat-clock-2-recut-7349 | the map | app.py, test_living_loop.py, worker.py, stranger_sources.json | 1: map, CHECKER_CHANGES | unchanged since 7361's `hd-bc2` (`OK`): carried |
| RP-1 | `69636f4bd` rp-1-recut-7365; `f84e04e24` -7356; `bde2eca1d` -7351 | the map | `api/app.py`, `tools/stranger_sources.json` | 1: map, CHECKER_CHANGES | 7365 and 7356 NEW; their `app.py` hunks are the same two in `sms_inbound` as 7351's, and `git diff --stat bde2eca1d 69636f4bd -- app.py stranger_sources.json` prints nothing: 7361's reading (read, not run) carries |
| hr2-tell-first | `66cecf910` -7364; `4233faa4d` -7347; `a50f329de` -7346 | the map | none | 1: map | 7364 NEW; none of the named files: read, not run |
| LOGIN-LOG-1 | `62dcfea62` login-log-1-recut-7355; `f710c05e2` -7352 | the map | `api/session.py` (`login`, which `_sign_in` drives) | 1: map, CHECKER_CHANGES | NEW to this reading. Its run on 3.12 on the merge with my head (`hd-ll1`) did not reach a test: `Ran 1 test in 0.000s`, `FAILED (errors=1)`, an `ImportError`: its `session.py` imports `bcrypt`, which neither the 3.12 venv nor homebrew's 3.14 holds (`ModuleNotFoundError: No module named 'bcrypt'` on both). Not a verdict on either unit; not established here |
| ENGINE-ADMITS-CODEX | `22df68cf4` …-recut-8186; `14cc13949` -r2-8174 | none | none | 1: CHECKER_CHANGES (and CATALOGUE_MAP for 8174) | read, not run |
| ENGINE-ADMITS-CODEX, cure | `63028066f` engine-admits-codex-cure-8190 (new at my re-read, `evidence/heads-reread.txt`) | none | none | 1: CHECKER_CHANGES | pin hits 0 (`evidence/heads-2.txt`); read, not run |
| carry-1 | `4fa1325cb` -8193-unreturned; `596fa2305` -8081 | none | none | 1: CHECKER_CHANGES | read, not run |
| GATE-POLL-UNION | `dbe2cd8d5` -8179 | none | none | 1: CHECKER_CHANGES | read, not run |
| the A43 record | `62e3edd80` …-a43-recut-8178; `398575089` (#384's head); `4b1884074` land-ten-… | none | none | 0; 0; 1 (three record files) | landed as #384 (section 1) |
| J3-STALE | `94f6e241b` j3-stale-recut-7358 | the map | none | 0 | its paths: the map, `test_journey_3_failure_stale_approvals.py` (added), its manifest; see For root (d) |

Every `merge-tree` conflict above is in a path main and that head both changed (`exchange/CHECKER_CHANGES.md`, the map) or older-base churn; none in the module. The pins grep found no added or removed line in any head that touches the worker's reconnect (`the world failed`, `reconnecting in`, `conn = None` in `worker.py`, `if conn.closed` in `worker.py`), the health route's body, `POST /api/reports`'s route, the card export route, the verifier, `db_util`'s fixture or the borrowed helpers `_mark`, `_moved`, `_sign_in`, `_report`; its hits are other modules' own tests, records and the alarm's migration and docs (the old alarm head `69f8333ff` touches `conn.closed` in `page_delivery.py`, not the worker).

## 5. The saves

**(a) Carried** (`scripts/copysaves_7370.py`, `evidence/saves-copy.txt`): `REC names holding J4: 16`; `W/7361/saves files: 18`; each copied byte for byte (temp file and `os.replace`); `REC names holding J4 not in W/7361/saves: none`.
**(b) Maker 7361's save** (`scripts/mksaves_7361.py final`, `evidence/save-7361.txt`): `M-J4-INTERRUPTED-prep-r4-7361-report.md 75566 2644a1ce5d0c44566550507f49acde5654eeeef19248354563de00a81c565aa4 | W/7361/FINAL.md sha256 5b7407af340524d1e38e98566203308c11ee087939976929f2e1a58c04742036 | body == W/7361/FINAL.md True`; header `*Saved verbatim from the report of maker 7361 on J4-INTERRUPTED; nothing below this line is added or removed.*`, the form of REC's `M-J4-*` saves (REC's `M-J4-prep-r3-7194-report.md` line 1 read for the form).
**Save check** (`scripts/savecheck_8080.py`, `evidence/savecheck.txt`): `SAVES 19 FAIL 0`, each `cmp equal | first line the unit form True`; control (`--plant M-J4-INTERRUPTED-prep-r4-7361-report.md`) `cmp DIFFERS`, `SAVES 1 FAIL 1 (control)`.
**(d) The lane test over the 19** (`scripts/lanerun_7370.sh`: `lane_8080.py` with main's engine archive `S/engine` against M, then `priv_lane_7361.py`; joined by `scripts/placements_7370.py`, `evidence/lane.txt`, `evidence/lane-priv.txt`, `evidence/placements.txt`): a save is `lane` only with the screen's NEW 0, `carry.guard` passing and no leading-tilde line.

| save | bytes | sha256 (16) | in REC, sha256 equal | NEW | guard | leading-tilde lines | placed | as HEAD7361's manifest |
|---|---|---|---|---|---|---|---|---|
| `DOOR-J4-INTERRUPTED-banner-7207.md` | 33852 | `135e1fa308aef6db` | True | 0 | passes | 0 | lane | same |
| `DOOR-J4-INTERRUPTED-bypass-6819.md` | 26166 | `7644fe681fc829a1` | True | 0 | REFUSED ['phone'] | 0 | not_carried | same, `why` equal |
| `DOOR-J4-INTERRUPTED-bypass-r2-6831.md` | 34167 | `f3ee7a85aa552e37` | True | 3 | REFUSED ['phone'] | 0 | not_carried | same, `why` equal |
| `DOOR-J4-INTERRUPTED-bypass-r3-6978.md` | 35555 | `5c6ff7a957d54408` | True | 0 | passes | 0 | lane | same |
| `DOOR-J4-INTERRUPTED-ordinary-6818.md` | 21266 | `128c15aba91cdfdb` | True | 0 | passes | 3 | not_carried | same, `why` equal |
| `DOOR-J4-INTERRUPTED-ordinary-r2-6830.md` | 34704 | `84fc0be9b5f3ebe7` | True | 0 | REFUSED ['phone'] | 6 | not_carried | same, `why` equal |
| `DOOR-J4-INTERRUPTED-ordinary-r3-6977.md` | 30515 | `592d22e44faa30a3` | True | 0 | passes | 0 | lane | same |
| `DOOR-J4-INTERRUPTED-precheck-6817.md` | 16650 | `fec1245ad777f555` | True | 1 | passes | 0 | not_carried | same, `why` equal |
| `DOOR-J4-INTERRUPTED-precheck-r2-6829.md` | 22924 | `1f726d7dcab15d36` | True | 1 | REFUSED ['phone'] | 3 | not_carried | same, `why` equal |
| `DOOR-J4-INTERRUPTED-precheck-r3-6970.md` | 45062 | `487774c35e21ab27` | True | 0 | REFUSED (other class) | 5 | not_carried | same, `why` equal |
| `DOOR-J4-INTERRUPTED-precheck-r3-7201.md` | 25290 | `996d3af63dc6883c` | not in REC | 0 | passes | 0 | lane | same |
| `INV-J4-INTERRUPTED-sweep-7160.md` | 30040 | `7ae2ffdfe9e1110d` | not in REC | 0 | passes | 0 | lane | same |
| `M-J4-INTERRUPTED-6805-report.md` | 16901 | `6585a98a91380b34` | True | 3 | passes | 0 | not_carried | same, `why` equal |
| `M-J4-INTERRUPTED-prep-7119-report.md` | 32261 | `0030ef4991b57da4` | True | 0 | passes | 0 | lane | same |
| `M-J4-INTERRUPTED-prep-r4-7361-report.md` | 75566 | `2644a1ce5d0c4456` | not in REC | 4 | passes | 0 | **not_carried** | absent at HEAD7361 (it was the final maker there); row added by c5 |
| `M-J4-INTERRUPTED-r2-6824-report.md` | 37130 | `54e51323789f21b9` | True | 1 | REFUSED ['phone'] | 0 | not_carried | same, `why` equal |
| `M-J4-INTERRUPTED-r3-6943-report.md` | 39809 | `298bca4bd9831088` | True | 0 | passes | 0 | lane | same |
| `M-J4-prep-r2-7132-report.md` | 26101 | `9ad5f5afdf00a997` | True | 0 | passes | 0 | lane | same |
| `M-J4-prep-r3-7194-report.md` | 29779 | `0881a161c23b2261` | True | 0 | passes | 0 | lane | same |

Every one of the 18 placements 7361's manifest made is unchanged, and each generated `why` equals its row's. 7361's save: its carried form's screen reads `FAILING HITS: 30 | by class: {'NEW': 4, 'PRIOR': 26}`; the guard passes; no leading-tilde line; so `not_carried` with the `why` generated from those bytes in the other rows' form: "read against this unit's base, the ruling-text screen classes four runs in its bytes as new, so the hand keeps it back". The placement rests on the screen's count over its bytes, not on its INCOMPLETE status.
`person_terms.py --file` over the 19 saves (`evidence/person-terms-saves-19.txt`): `person terms: NEW 0 in 19 file(s)`, exit 0.
**(c) My own save**, `M-J4-INTERRUPTED-prep-r5-7370-report.md`, is made at the close from this report (`scripts/mksaves_7361.py mine`); its bytes and sha256, `carry.guard` and `person_terms.py --file` over it are in COMPLETION.json (a report cannot hold its own save's digest). How main's engine reads the name (`scripts/parse_7370.py`, `carry.report` from `S/engine`, `evidence/parse.txt`): `M-J4-INTERRUPTED-prep-r5-7370-report.md | kind maker | agent 7370 | round 5 | … | glob *-J4-INTERRUPTED-* matches True`; `M-J4-INTERRUPTED-prep-r4-7361-report.md | kind maker | agent 7361 | round 4 | … | glob … True`.

## 6. The commit c5

| sha | parent | subject | files (numstat) | message file sha256 |
|---|---|---|---|---|
| `1fe109a740cc8aa5de5cf2f899b20772a7b92519` | `2f0913fb0e6f8e8402086ad8c91944f0845bf4d7` | landing: j4-interrupted-recut.toml names its branch, its final maker and a saved report it keeps back | `tools/landing/manifests/j4-interrupted-recut.toml` 3 2 | `msgs/c5.txt` `d59241d4c2de48c0f335549b4f90efbc5a7823ecc90a7d604a6ba7192b1151ea` |

Proved first as scratch `refs/scratch/c5` = `a9ce4f5398aa4a354fe7859db413e286193c5ab4` (blob `ea56ddca5efb…`, tree `cc7583b30f48ca366452db47a5841eb78bf7f72d`), rehearsed with `check` and both dries (`evidence/rehearsal-c5/`: on M `check exit=0`, `PACKAGE 5fedd982041e9c2a`; on M plus one entry `check exit=0`, `PACKAGE e9213e8be771cee1`; check 6 `all six checks clean`), then committed with `-F msgs/c5.txt`: `branch tree cc7583b30f48… | scratch c5 tree cc7583b30f48… | equal True`; the raw message read back from `git cat-file commit` `cmp` exit 0 against `msgs/c5.txt`; it ends with the brief's two lines (`evidence/c5-commit.txt`). Author and committer: the clone's configured identity, the same name and address as on 7361's three commits (compared by program, `equal True` each; not reproduced here); I changed nothing.

The manifest's changed lines (`evidence/c5-diff.txt`, generated by `scripts/gen_c5_7370.py`, three exact edits each asserted to match once):

    -branch = "claude/j4-interrupted-recut-7361"
    +branch = "claude/j4-interrupted-recut-7370"
    -final_maker = { path = "exchange/session-2026-10-11-claude/M-J4-INTERRUPTED-prep-r4-7361-report.md", sha256 = "at-dry" }
    +final_maker = { path = "exchange/session-2026-10-11-claude/M-J4-INTERRUPTED-prep-r5-7370-report.md", sha256 = "at-dry" }
    +  {path = "exchange/session-2026-10-11-claude/M-J4-INTERRUPTED-prep-r4-7361-report.md", why = "read against this unit's base, the ruling-text screen classes four runs in its bytes as new, so the hand keeps it back"},

`base` stays M and `tip` stays `"self"`. No `[[merge.file]]` row was added: the both-sides set is empty on M and on N (section 9). Nothing else moved.

**By program** (`evidence/head-c5-proof.txt`): `git diff --name-only HEAD7361 <head>`: the manifest alone; `ls-tree -r` of the two differs in that one entry only (`e9237bcd2fef…` to `ea56ddca5efb…`), every other of the head's 2185 paths blob-equal; `git diff --stat M <head>`: `ARCHITECTURE_MAP.md | 3 +-`, `…test_journey_4_failure_interrupted_sessions.py | 290 +++`, `tools/landing/manifests/j4-interrupted-recut.toml | 96 +++`, `3 files changed, 388 insertions(+), 1 deletion(-)` (the same three paths as section 3(a); main has since moved to N, and over N the head adds the same three); `web/` paths over M: `0`, so the web rule does not reach this unit and it adds or removes no route; files at the head: map blob `b091bc25150d…`, module blob `20706c488980…`, manifest 96 lines, sha256 (16) `127a50db43f12f86`.

**The manifest sweep, wrap-safe** (`scripts/sweep_7370.py` at HEAD7361 and at my head, the comment blocks joined before matching, `evidence/manifest-sweep.txt`). Sentences my change touches or could make false, each tested:
- "the report of the maker whose commit heads the branch" (the final maker): after c5 the final maker is my save and my commit heads my branch: true.
- "Every save opens with one italic line that begins "*Saved verbatim from the report of "…": `saves holding the form 19 of 19`.
- "A save of this unit's history whose name lacks the tag stands in its own row": the two such names (`M-J4-prep-r2-7132-report.md`, `M-J4-prep-r3-7194-report.md`) `each its own row: True`.
- "the saves under not_carried stay out, each for the reason its row gives": `not_carried rows 10, each with a why: True`.
- Every save but the final maker's a row: `lane 9 + not_carried 10 = 19; saves in W/7370/saves 19; … [] missing`.
- `[substance]`, `[basis]`, `[merge]` and every comment line equal before and after (`[substance] equal: True | [basis] equal: True | [merge] equal: True | comments equal: True`), so the `revert` field and the unit's prose are 7361's bytes; the `revert` NEW screen row stays a ledger point (For root).

## 7. `check`, the dries and check 6

`scripts/final_dries.sh <head> <landing tree>` (`evidence/dries-2.log`, `evidence/dries_final.txt`, `evidence/merge_rows.txt`, `evidence/check6_landing_shape.txt`, `evidence/dries-2-detail.txt`), the engine each stand-in clone's own `tools/landing` at its main. The stand-in hand: a byte copy of REC (`REC copy diff -rq exit 0`, `REC names 1863`, `glob matches in REC: [14]`) plus my 19 saves plus a provisional final-maker save of 144 bytes in the unit form, sha256 `fe517105450a44d2b9721d1c05a34de6c9b014384d5980ede1d2604144a37ed3` (`evidence/provisional-save.txt`; root's dry replaces it with my real save). The same pair ran first on N (`evidence/dries-35041a28b/`: (i) `check exit=0`, register entry 56 next, `PACKAGE 6625b255d18276a5`; (ii) `check exit=0`, entry 57, `PACKAGE 2266586433dd8de7`; check 6 `all six checks clean`, `0 governed path(s) touched`; local date 2026-11-12), and the rehearsal on scratch c5 on M (section 6).

- Main at the final dries: `c6663adb0052e9f73a803e6d7faa188678e1d136`; local date `2026-11-12` (IST) for both, read by `date` at `Thu Nov 12 10:58:48 IST 2026`, and each `DRY-STAMP.json` `date 2026-11-12` (with `tip 1fe109a740cc…`, `final_maker fe517105450a…`).
- (i) on `c6663adb0`: `final-i check exit=0: CHECK: every pre-merge refusal passed for J4-INTERRUPTED on main at c6663adb0; register entry 56 is next; nothing written`; `final-i dry exit=0: PACKAGE 9ee4c4f3ef602a37`; merge line `ARCHITECTURE_MAP.md: main's side, then regenerated by the tree's own \`tools/archmap.py\`; 1 row(s) the unit added kept`; stand-in line `DRY: the open pull requests are read only on a real run (this origin is a stand-in)`; `final-i clone porcelain after: 0`.
- (ii) on `c6663adb0` plus one single-parent `land:` commit appending one fictional register entry (`24caf8b0dee24e42ee7288e16b83799ea46976d9`): `final-ii check exit=0: CHECK: every pre-merge refusal passed for J4-INTERRUPTED on main at 24caf8b0d; register entry 57 is next; nothing written`; `final-ii dry exit=0: PACKAGE 2e0bd90e4bfaa611`; the same merge line and stand-in line; `final-ii clone porcelain after: 0`.
- The both-sides set from the two name lists: merge base of `c6663adb0` and the head `ee6dc5920…` (M); `git diff --name-only <merge base> <main>` sixteen paths (#384's nine and #385's); `--name-only <merge base> <head>` the unit's three; `both (comm -12)`: `ARCHITECTURE_MAP.md`; its row: `path = "ARCHITECTURE_MAP.md"` by `regenerate-map`, which the engine applied (the merge line above). **S6: not met.**
- Main's check 6, `evals/check_landing.py` on 3.12 from `S/mainwt`, a worktree at `c6663adb0`: the landing-shaped commit `3317fe2124fa810170f79b763e5965b9ecea7359` (tree `7770023b21501ab94d246a155752538a3a7781f3`, the engine-built landing tree of section 4(a), parent `c6663adb0`, message the dry (i)'s `land-msg.txt`): `check_landing: base c6663adb0052  head 3317fe2124fa  1 commit(s)  3 path(s)`; `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`; `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer`; `• trailers: ✓ 1 commit(s), parsed by \`git interpret-trailers --parse\``; `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`; `• person-data: ✓ clean over 388 added line(s) in 3 file(s) (…)`; `• T3 trail: ✓ chain verifies over 34 row(s) at head (34 at base, its bytes kept as a prefix); 0 governed path(s) touched`; `check_landing: ✓ all six checks clean`; `exit=0`. No T3 trail row is owed.

## 8. The screen and the three scans

The installed screen `W/6319/tools/r241_screen.py` (sha256 `e7128348…f60bcf`, checked in the scan call), never a span (`evidence/screen-range.txt`). Range `<C> <head> --frm M`: `FAILING HITS: 12 | by class: {'BRANCH-MESSAGE': 1, 'NEW': 1, 'PRIOR': 10} | T1 1 T2 11 | messages 4`, `range exit=0`. The NEW row is `tools/landing/manifests/j4-interrupted-recut.toml:96 len 40`, the `revert` field (line 95 at HEAD7361; my added row moved it to 96), the ledger point 7361 named; my own added line 76 holds no hit. The BRANCH-MESSAGE row is c1's message, line 7. `--textfile msgs/c5.txt` against M: `FAILING HITS: 0 | by class: {}`, exit 0. This report with `--textfile`: COMPLETION.json.

The three scans, each tool's sha256 printed in the same call (`9e80d041…`, `ec76e45b…`, `2187bec7…`), engine tree `S/engine-N2` (an archive of `c6663adb0`'s `tools/landing`), main `c6663adb0` (`evidence/scans-final.txt`; the same lines on N with `S/engine-N` are in `evidence/scans-35041a28b.txt`):
- `M..<head>`: `push set ee6dc5920..1fe109a74: 25 objects {'commit': 4, 'tree': 16, 'blob': 5}; commits 4`; `walled paths: 0`; `hits by class: {'person-data:email': 4}` at the four messages; `push_scan exit=0`; `wall paths: 0 of 3 changed paths; control-character paths: 0`, exit 0; `person terms: NEW 0, INHERITED 0, over 25 new object(s) of ee6dc5920..1fe109a74`, exit 0.
- `HEAD7361..<head>` (the push set beyond origin): `push set 2f0913fb0..1fe109a74: 6 objects {'commit': 1, 'tree': 4, 'blob': 1}; commits 1`; `walled paths: 0`; `hits by class: {'person-data:email': 1}` at `message 1fe109a74`; exit 0; `wall paths: 0 of 1 changed paths; control-character paths: 0`, exit 0; `person terms: NEW 0, INHERITED 0, over 6 new object(s) of 2f0913fb0..1fe109a74`, exit 0.
- Each address hit is the trailer (`evidence/email-hits.txt`): for each of the four messages `address lines 1 | trailer lines 1 | every address line the trailer True`.
- `person_terms.py --file`: the 19 saves `NEW 0 in 19 file(s)` (section 5); over this report and my own save: COMPLETION.json.
**S5: not met.**

## 9. What carried, and why

Main moved twice: to N by #384, after the module rows, the sabotages and the head-merge rows; then to `c6663adb0` by #385. The module rows and sabotages carry onto both: neither landing changed a path the module or a module it borrows from reads, and the module search at each merged tree classes the module `-` (section 4(d)). The 3.14 rows of `test_pipeline`, `test_workorder`, `test_corpus` and `test_crucible_boot` do not carry by name lists: the search at the `c6663adb0` landing tree classes each `A` for a tree walk that reads paths #385 added (`evidence/search-c6663adb0/classes.txt`), so each was run again on that tree (`opt-c-314-*` rows); `test_landing_engine` ran on it from the start. The final dries and check 6 ran on `c6663adb0`, where the map is the one both-sides path and its row takes it.

## 10. The CI shard

Main's partition (`evals/statespec_shards.py` `discover`/`partition` loaded from the tree), `SPINE_SHARDS: 6` from `.github/workflows/ai-code-gates.yml` (matrix `shard: [1, 2, 3, 4, 5, 6]`), by `scripts/shard_7361.py` (`evidence/shard.txt`):
- On M with the head (`S/m`): `modules with the unit 171; without 170`; `check_complete with the unit: complete`; **`the unit joins shard 5`**; `modules that move shard because the unit is added: 94`.
- On M plus J3-STALE (`94f6e241b`, which adds `test_journey_3_failure_stale_approvals.py`) plus the head (`S/j3`, the clean merge `b4804f609…`), measured before J3-STALE landed: `modules with the unit 172; without 171`; **`the unit joins shard 6`**; `modules that move shard because the unit is added: 94`. (#384 adds no test module, so N deals as M.)
- **On the main of the hour at the close**, `c6663adb0` with J3-STALE landed (`S/t2`, the engine-built landing tree, `evidence/shard-c6663adb0.txt`): `modules with the unit 172; without 171`; `check_complete with the unit: complete`; **`the unit joins shard 6`**; `modules that move shard because the unit is added: 94`.
- The push runs on main (`gh run list --branch main --event push --limit 3`): at 04:1xZ (`evidence/ci-runs.json`) the newest was `43109291664` on `ee6dc5920`, `success`; at 05:2xZ (`evidence/ci-runs-2.json`) `43160882887` on `c6663adb0` `in_progress` (`conclusion` printed `""`), `43153613835` on `35041a28b` `success`, `43109291664` `success`.
- The newest completed run, `43153613835` on `35041a28b` (`gh run view … --json jobs`, `evidence/ci-run-43153613835-jobs.json`, `evidence/ci-shard-durations-43153613835.txt`), each shard's `Run the oracle` step from the API's `startedAt`/`completedAt`: shard 1 `358.0` s, 2 `301.0`, 3 `463.0`, 4 `991.0`, 5 `592.0`, **6 `747.0`**; jobs 378, 315, 478, 1013, 615, 767 s. The run before it, `43109291664` on `ee6dc5920` (`evidence/ci-shard-durations.txt`): shard 1 `360.0`, 2 `423.0`, 3 `596.0`, 4 `975.0`, 5 `592.0`, 6 `613.0`; jobs 386, 445, 619, 999, 622, 632 s.
- The cap: `evals/run_evals.py:267` `subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=1800)` and `:280` `✗ TIMEOUT`; `timeout-minutes` lines in the workflow: `0`.
- The module's own wall in my runs: `Ran 1 test in 81.480s` (3.12), `94.678s` (3.14), `179.002s` (3.12, on the alarm merge) at load 25 to 120. The shard's duration with the unit added is not on the API (the deal moves 94 modules), so I state none.

## 11. For root

(a) **#364's landing branch** at my last read (`evidence/rec-lacks.txt`, 04:24:44Z): `0afd0d0f77c23657f90557e903d42c34125a7874	refs/heads/land-a-standing-worker-whose-database-restarts-under-it-take`. The branch land.sh derives for this unit, by its own slugifier (`scripts/land.sh` at M, lines 452-459) run on the dry (i)'s `land-msg.txt` first line (`land: a standing worker whose database restarts under it takes a report filed after the restart to a GREEN export — J4-INTERRUPTED (rulings 64 241)`): `land-a-standing-worker-whose-database-restarts-under-it-take` (`evidence/dries-1-detail.txt`). **Equal to #364's.** So the re-gate is refused while that branch exists: land.sh at M refuses a derived branch that exists locally (`scripts/land.sh:471`) or on origin (`:484`, `git ls-remote --exit-code --heads origin "$BRANCH"`), as DECISIONS records for a closed pull request's landing branch; removing it is root's. I did not touch it.
(b) **The signing door's save name.** `DOOR-J4-INTERRUPTED-banner-7207.md` is a fixed `lane` row, so the signing save takes REC's second-reading form, `DOOR-J4-INTERRUPTED-banner-r2-<door>.md` (REC's precedents: `DOOR-J1-AMBIGUITY-banner-r2-7171.md`, `DOOR-J2-UNAVAILABLE-banner-r2-7177.md`, `DOOR-GATE-TO-CI-1-banner-r2-8172.md`). Parsed by main's `carry.report` on a scratch file in `S/parsehand` (never REC; `evidence/parse.txt`): `DOOR-J4-INTERRUPTED-banner-r2-9999.md | kind door | agent 9999 | round 2 | last 'SAFE' | glob *-J4-INTERRUPTED-* matches True` (9999 a stand-in for the door's number). A door report's heading must not hold an upper-case role word with another four-digit number before its own, since `door_of` takes the heading's first `DOOR|MAKER|INVESTIGATOR|WORKER NNNN` before the name's.
(c) **The CI shard**: shard 6 of 6 on the main of the hour at the close (`c6663adb0`, J3-STALE landed); it was shard 5 on M and on N, before J3-STALE's module joined the deal. On the newest completed push run (`43153613835`, on `35041a28b`, before J3-STALE) shard 6's oracle step took 747.0 s against the 1,800 s per-command cap; its membership with J3-STALE's module and this unit's is not on the API. The module's own walls 81.5 s to 179.0 s here (section 10).
(d) **J3-STALE** (`94f6e241b81a65888857cd69872397bf247e4fba` at my reads): by the two name lists against my head, the shared path is `ARCHITECTURE_MAP.md` alone; its other paths are its own module and its own manifest; `git merge-tree --write-tree --name-only` of my head with it exit 0, no conflict. The expectation held. **J3-STALE landed first** (#385, `c6663adb0`, at about 05:20Z); my final dries already ran on it, with the map taken by the `regenerate-map` row (section 7). Root's prep dries again only if main moves again.
(e) **Records owed at prep**: the signing door's save; root's own dry with my real save; REC lacks (listing, `evidence/rec-lacks.txt`): `DOOR-J4-INTERRUPTED-precheck-r3-7201.md` absent, `INV-J4-INTERRUPTED-sweep-7160.md` absent, `M-J4-INTERRUPTED-prep-r4-7361-report.md` absent, `M-J4-INTERRUPTED-prep-r5-7370-report.md` absent; each to be copied byte for byte from `saves/` (sha256s in section 5 and COMPLETION.json). The other 16 are REC's own bytes.
(f) **The head to sign**: `claude/j4-interrupted-recut-7370` at `1fe109a740cc8aa5de5cf2f899b20772a7b92519`, in C only; nothing pushed. Push set beyond origin: one commit (`HEAD7361..<head>`). The final dries' PACKAGE lines (`9ee4c4f3ef602a37` on `c6663adb0`, `2e0bd90e4bfaa611` on its stand-in) are of a provisional save; root's dry gives the real ones (my own dries with the real save are in COMPLETION.json).
(g) **LOGIN-LOG-1 and this module.** LOGIN-LOG-1 changes `login` in `api/session.py`, the route `_sign_in` drives, and imports `bcrypt`, which this host's interpreters lack, so its merge with my head could not run here. Whichever of the two lands second has the module run on its merged tree (CI's shard would do it on Linux).
(h) **Wording-ledger rows** (none blocks): 7361's three stand as written; the `revert` NEW row is still one run (now at line 96, only moved by my added row). I add none: c5's message screens `FAILING HITS: 0`, and my added manifest line has no hit.
(i) **Attribution lines.** The harness gave the same `Co-Authored-By` line and no session line; the brief's two lines govern and c5 ends with them. The harness also names a `/verify` step before a commit; I ran the brief's own proofs (scratch commit, rehearsal dries, check 6) instead and no other check.

## 12. Slips, disclosed

1. **Two `cd`s in command chains.** My first preflight call began `cd /;` (it only read files and printed digests), and one call ran `cd W/7370/scripts && ls | … | xargs rm -f` to remove my own first script copies (slip 3); every later call used absolute paths.
2. **`echo =====`** errored once while I read 7361's scripts; nothing ran under it.
3. **My first copier over-replaced.** It changed every `7361` in the copies to `7370`, which turned "written by worker 7361" comments into false attributions and a save name into mine. I deleted those copies (my own files, seconds old) and re-copied with targeted pairs only; `scripts/SOURCES.txt` lists the pairs and every later edit.
4. **The zsh colon modifier** (`$M:tools/landing` read as `:t`): one tree comparison printed `ambiguous argument`; re-run braced, it printed both trees.
5. **A stale file answered a poll.** My first poll for the final dries found the rehearsal's `check6_landing_shape.txt` at once; I polled again on the dries' own log and waited for its end.
6. **The commit author's name** went into my tool output and an evidence file while I compared identities; I rewrote that file's line to name only the class.
7. **The LOGIN-LOG-1 merge row ran on interpreters that lack `bcrypt`** and errored at import in 6 s; I named it not established rather than install anything.
8. **The range screen and the scans ran with the session's own folder as cwd**; none of the four tools writes to its cwd (read by `grep` of the tools for write and pickle calls), and the folder's newest files predate my run.
9. **Two polls matched the wrong line** while I waited out the gate marker (`WAIT end` inside `LOADWAIT end`, then ` total ` inside the swap field); I then waited on the marker's file with a loop of my own. No row started early: the driver holds its own marker check.
10. **A draft sentence of mine said three 3.14 rows carry onto `c6663adb0` by name lists**; the search at that tree showed they walk paths #385 added, so I cut the sentence before this report was final and queued the rows again (two ran, two are named as CI's).
11. **One label in `evidence/manifest-sweep.txt` overstates its test**: the `[substance].… byte-equal …` lines test presence only; the equality is the separate line after them (`[substance] equal: True …`).

## 13. What I did not do, and what is not established

- **Pushed nothing**; no CI run exists for my head.
- **No re-run or matched run of `test_worker_seams.StandingWorkerReconnects`**: owed only on a red or timeout; none arose.
- **The module on my head merged with LOGIN-LOG-1**: not established (`bcrypt` absent here).
- **Shard 5's (or 6's) duration with the unit added**: not on the API.
- **My own save's sha256, the dries with it, the screen and `person_terms.py --file` over this report**: COMPLETION.json, written after this report's last byte.
- **`test_crucible_boot` and `test_pipeline` on 3.14 on the `c6663adb0` landing tree** (rows `opt-c-314-crucible-boot`, `opt-c-314-pipeline`, which I added when #385 landed): taken out of the queue at about 07:4xZ before the driver picked them, because a twenty-minute load wait (load 230 to 330) and the run would pass the optional rows' clock line; named as CI's. `test_workorder` and `test_corpus` were run again there, each `OK`.

DRAFT operator words added: none.
Words a member reads: none.

## 14. Commands and their result lines

- `shasum -a 256 W/7370/BRIEF.md`: `d964968b595669d0501524e26e4fb7064d4838555558302945517c46a2c3e613`.
- `date`: `Thu Nov 12 09:29:46 IST 2026`; `date -u`: `Thu Nov 12 03:59:46 UTC 2026` (the preflight); the dries' local date `2026-11-12`.
- `sysctl -n vm.loadavg`: `{ 18.10 19.59 35.35 }` at the preflight.
- `git -C C checkout -q -b claude/j4-interrupted-recut-7370 2f0913fb0…`: `checkout rc=0`, porcelain `0`.
- `git -C C worktree add` of `S/m`, `S/sab` (HEAD7361), `S/t`, `S/x`, `S/j3` (scratch merges): `rc=0` each, porcelain `0` each.
- After the driver's last row (`DRIVER DONE 2026-11-12T07:55:28+00:00 net-min 226.2 gate-wait 600s`): `date` `Thu Nov 12 13:25:43 IST 2026`, `date -u` `Thu Nov 12 07:55:43 UTC 2026`; `git ls-remote … refs/heads/main` `c6663adb0052e9f73a803e6d7faa188678e1d136` (unchanged since the final dries); `gh pr list --state open` `[]`; `docker ps -a … | grep -c -- '-7370$'` `0`; every scratch worktree porcelain `0`.
- Every other command and its result line is in the evidence file its section names.

## 15. Self-check

Each checked, each "no" unless it says otherwise: an executable byte of the module changed (no: blob-equal); a byte 7361 committed changed or a commit rewritten (no: one new commit; `ls-tree` differs in the manifest only); a commit touching any path but the manifest (no); a run made on the head where the landing's tree differs (no: at M the merged tree equals the head's tree; at N the runs carry for the stated reason and the later rows ran on N's merged tree); a both-sides path with no merge row (no: empty set on M and N); the map merged by hand (no); an assert weakened (no: 0 unmatched); a sabotage read as an error and called red (no: each `FAILED (failures=1)`); a red called the unit's without its re-run and matched run (no: the one red, `test_pipeline` on 3.14, had both, each `OK`, and is not called the unit's); a verdict a landed or unlanded neighbour moved left unread (section 4(f); LOGIN-LOG-1's merge is named not established); a save re-made where REC holds it (no: 16 carried from 7361's copies, each equal to REC); a save not byte-equal to its source (no); a save placed by its verdict rather than its bytes (no); a manifest sentence my change made false (no: section 6); narration of doors, rounds, counts or rulings in any repository byte or message (no: c5's message and its line name none); a dry with no local date or a pair straddling a date (no: both 2026-11-12); a count typed rather than generated (the tables quote the run files; the per-save table is transcribed from `evidence/placements.txt` and `evidence/saves-copy.txt`); a run claimed from a log without its `Ran` line (no); two database lanes under one worker id (no: one driver, one row at a time); a container restarted that is not mine (no: the module restarts `db_util.CONTAINER`, `spine-intake-test-pg-7370`); a `codex/*` ref in my clone (`0`); a heading token of 60 characters or more, or a temporary or leading-tilde path, in this report (checked by program, COMPLETION.json).

## 16. Waits and re-runs

- **Gate waits** (the GATE-ACTIVE marker; the driver's capture `evidence/gate-waits.txt`, and `evidence/gate-waits-dry.txt` for the dries): 1 driver wait(s), 600 s in all; dry-wait lines 0. Total gate wait 600 s; the deadline moves by that.
- **Pull-request waits**: none; #384 was open at the preflight and merged before any dry, and `gh pr list` printed `[]` before the dries.
- **Load waits** (root's rule: a module starts under load 100, or after twenty minutes at or over it; they count against my clock): 9 ended, 4517 s in all by the capture file's `seconds` fields (each line is in the runs table's list above).

Re-runs: `opt-314-corpus` was killed by the driver when GATE-ACTIVE appeared (04:49:32Z, no result; root's J3-STALE gate) and re-run whole after the 600 s wait (`Ran 53 tests in 457.620s`, `OK`); `rr-314-pipeline` (the re-run of the red `opt-314-pipeline`, same tree, `OK`) and its matched run at main `mx-314-pipeline` (`OK`), section 4(e). `hd-ll1` errored at import and was not re-run (the cause is the interpreter's missing `bcrypt`, not load).

## 17. Revert, and what was pushed

Built on `2f0913fb0e6f8e8402086ad8c91944f0845bf4d7` (HEAD7361). Pushed: nothing (branch sha pushed: none; root pushes). To revert my work, in C: `git checkout --detach 2f0913fb0e6f8e8402086ad8c91944f0845bf4d7` then `git branch -D claude/j4-interrupted-recut-7370`; my scratch refs go with `git for-each-ref --format='%(refname)' refs/scratch/ | xargs -n1 git update-ref -d` and the worktrees under S with `git worktree remove --force <path>`. Nothing of maker 7361's, of origin's or of REC's was changed.
