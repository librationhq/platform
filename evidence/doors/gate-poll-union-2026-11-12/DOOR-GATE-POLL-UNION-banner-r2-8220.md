*Saved verbatim from the report of door 8220 on GATE-POLL-UNION; nothing below this line is added or removed.*

#8220 — DOOR (signing, banner, the same reader's second reading): GATE-POLL-UNION at ee997c888 on main ba43394a4 — ruling 64(b) NO, bypass NO, every hand sentence byte-equal

Worker 8220, door, stream L under root 6319. I built none of this unit. In this session I was worker 8210 and read the unit whole on main c6663adb0 (W/8210/FINAL.md, SAFE): that report is a working read on a main that is gone; this report stands alone and carries from it only what is proved unmoved below. Abbreviations: E root's ceremony folder for this package (landing-gpu2-6319, read only); E1 the package I read first (E/prev-575709016a89ff94, `cmp`-equal to the first ceremony folder's texts); REC the hand's record folder; TIP ee997c8880d999bb93380ce0078c8207d65c56df; DOORED dbe2cd8d5620d8c84c8dbef1575ed69373dcdcda; BASE a7da1b34d8b838444af227059b50637d62a519a5 (the merge base); OLD c6663adb0052e9f73a803e6d7faa188678e1d136; MAIN ba43394a4a63f9331cbb3c36ef23b7b0de0ace7b; MT1 the merged tree of my first reading (OLD plus the unit, local commit e934aa1); MT2 the new merged tree (MAIN plus the unit in the engine's shape, local commit 2f0c976). Times UTC from `date -u`; nothing pushed.

PACKAGE e203b3d547cfdedd

## Clock and main

- Began 2026-11-12T12:20:04Z (W/8220/STARTED; the brief's sha256 checked equal, 53fba2f0…, first). My call was cut at about 12:27Z by a sign-in (root's message); I resumed under the same clock, my scratch files and running processes intact (the screen driver's PID alive at 12:30:17Z), and repeated nothing.
- Main at start and at close: `git ls-remote https://github.com/librationhq/platform.git` → `ba43394a4a63f9331cbb3c36ef23b7b0de0ace7b refs/heads/main`, `ee997c8880d999bb93380ce0078c8207d65c56df refs/heads/claude/gate-poll-union-8179` (the same two lines at start and at close: branch ee997c888, main ba43394a4, unchanged). Closed 2026-11-12T13:10:40Z (before 23:30 IST).
- No GATE-ACTIVE marker at any check; the oracle count printed 0 before each run. Docker socket reading (item 10), `curl … /containers/json` time_total: 5.746654 s at 12:30Z (saturated by investigator 8214's measure); no row I ran uses the test database or a wall-clock bound that a red could hang on, and none was red.

## The final maker's report

The manifest's `final_maker` is `exchange/session-2026-10-11-claude/M-GATE-POLL-UNION-prep-8201-report.md`. I read W/8201/FINAL.md whole in my first reading. Checked now: its save in REC is its header line, one blank line and W/8201/FINAL.md byte for byte (`header==form True body==FINAL True`), 41,284 bytes, sha256 `e62f6894f3e6658a…`, equal to both dries' FINAL MAKER line; its one commit (TIP over DOORED) touches only the manifest's `[records]` (`git diff -U0 DOORED TIP` → one hunk `@@ -54 +54,9 @@`, inside DOORED's `[records]` at :51 to :55). Its claim that the engine module ran whole on the merged tree I did not carry: I ran it myself (item 8).

## Item 1 · What moved

`git diff --name-status OLD MAIN` (J4-INTERRUPTED, #386), nine paths: M `ARCHITECTURE_MAP.md`; A `evidence/doors/j4-interrupted-2026-11-12/DOOR-J4-INTERRUPTED-banner-r2-8206.md`; A `evidence/doors/j4-interrupted-2026-11-12/README.md`; A `evidence/makers/j4-interrupted-2026-11-12/M-J4-INTERRUPTED-prep-r5-7370-report.md`; A `evidence/makers/j4-interrupted-2026-11-12/README.md`; M `fix_plan.md`; A `packages/spine/tests/test_journey_4_failure_interrupted_sessions.py`; M `session/HANDOFF_LOG.md`; A `tools/landing/manifests/j4-interrupted-recut.toml` (`9 files changed, 1009 insertions(+), 1 deletion(-)`).
- Among this unit's five paths: none.
- The engine: no module (`git diff --quiet OLD MAIN -- tools/landing ':!tools/landing/manifests'` → exit 0); one added manifest under tools/landing/manifests; `evals/check_landing.py` unmoved.
- Inputs of rows I ran: the added manifest (read by the engine module's tests that walk tools/landing), the added test module (read by `test_suite_integrity`, by the ledger form's `git ls-files`, and by the shard deal), `fix_plan.md` and `session/HANDOFF_LOG.md` (read by the dry: banner insertion point and the log's append line), `ARCHITECTURE_MAP.md` (no row of mine reads the tree's map; the engine module's map reads are of its fixture's own tree). Unmoved, by `git diff --quiet OLD MAIN -- evals scripts tools .github packages/spine/tests/test_check_landing.py packages/spine/tests/test_landing_control.py packages/spine/tests/test_landing_engine.py packages/spine/pii.py packages/spine/tests/sqltext.py exchange ':!tools/landing/manifests'` → exit 0.

## Item 2 · The texts

- My own `check` and `dry` on MAIN (a fresh `git clone --single-branch --branch main`, main's engine run from it, `--manifest` TIP's manifest (`cmp`-equal to E/gate-poll-union.toml), `--hand` a byte copy of REC (`diff -rq` → equal, 1,875 files; no walled name in it), `--tip` TIP; 17:52 IST): `check exit 0`, `CHECK: every pre-merge refusal passed for GATE-POLL-UNION on main at ba43394a4; register entry 56 is next; nothing written`; `dry exit 0`, `PACKAGE e203b3d547cfdedd`; the clone's porcelain after: 0 lines. `diff -r <my out> E/out` → no difference: every file byte-equal, DRY-STAMP.json included.
- Against E1: banner.txt, banner-wrapped.txt, log-entry.txt and the three READMEs are byte-equal (`diff` prints nothing). land-msg.txt and its dry copy differ in one line, :14, and in one span of it: `c6663adb0` became `ba43394a4` ("This landing's base is main at …"), a generated base. DRY-STAMP.json differs in `base`, `package` and land-msg.txt's digest only. So every hand sentence (the title, `what_it_is`, `what_it_does_not_do`, `checker_moves`, the revert scope, the basis) stands byte-equal in every text, and the manifest copy is `cmp`-equal to the one I read first.
- Hand sentences that speak of main, a base or a number, re-read against MAIN: "the check-run names the base's workflows give" — main's workflows unmoved (`git diff OLD MAIN -- .github/workflows` empty), 11 names at MAIN as at OLD; "polled on exactly the base's list" — same; "the register … takes this unit's single entry at its end, after every earlier line" — main's register unmoved, MT2's register is MAIN's file plus the unit's 11 lines (`cmp` equal); the provisional "55" in the register heading — main added no register entry, the dry still says entry 56 is next. The generated numbers (4 of the module's 153 tests; 14 stranger-source files, none touched; anchors 113 and 66; migration 0134 last) are byte-equal to E1 and J4 moves none of their inputs (no migration, no stranger source, no change to the module).

## Item 3 · The merged tree

MT2: `git worktree add --detach MT2 MAIN`, the four non-register paths from TIP, the register as MAIN's file then the unit's 11-line tail. `git diff --name-only MT1 MT2` lists exactly J4's nine paths; each of the unit's five paths is blob-equal in MT1 and MT2 (`git rev-parse <tree>:<path>`, all five equal). J4 touched none of the unit's paths, so no merge row moves; the register row (register-append) gives the same result (MT2 register = MAIN's register + tail, `cmp` equal, and MAIN's register = OLD's).

## Item 4 · Ruling 241

The installed screen: sha256 `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf`, equal. Each run with the brief's two pin flags (the gpu2 pin), read against MAIN, exit 0, its first line beginning `pin: manifest sha256 cd1f823e22cf9631cddd587fd21c582b32601af0bcceb128e62d2e8366328b3f founder files 27` (checked by program). Rows by location, length and class only:
- land-msg.txt: 4 PRIOR (:8, :11, :20, :46); its dry copy: the same 4 PRIOR; banner.txt: 3 PRIOR (:1 ×3); log-entry.txt: 1 PRIOR (:4); README-doors.md: 2 PRIOR (:9, :11); README-makers.md: 1 PRIOR (:11); README-records-1-doors.md: 1 PRIOR (:9); banner-wrapped.txt: 1 PRIOR (:15). The same rows as on the package I read first; NEW 0 in every text.
- the manifest copy: `FAILING HITS: 3 | by class: {'PRIOR': 3}` at gate-poll-union.toml:31, :71, :74; no NEW.
- the range, `r241_screen.py <clone> TIP --frm BASE`: `FAILING HITS: 13 | by class: {'PRIOR': 13} | T1 0 T2 13 | messages 3`; NEW 0.
- Counts from `git -c core.quotePath=false diff -U0 BASE TIP`, read by hunk position (asserted against each header): `added lines 175; beginning with a plus sign 0; quoted path headers 0`; the diff is `cmp`-identical to my first reading's.

## Item 5 · Runs

Rows whose inputs moved, re-run on MT2 (3.14.3, `SPINE_TEST_WORKER=8220`, `PYTHONDONTWRITEBYTECODE=1`, cwd MT2):
- the three engine-module tests that read a moved input and the unit's five witnesses (`test_the_reversal_names_only_the_change_classes_the_unit_has`, `test_the_ledger_form_copies_the_tracked_tree_with_an_index_of_its_own_and_writes_nothing_in_the_clone`, `test_the_real_oracle_runs_every_leg_but_statespec_under_delegation_and_every_leg_without`, `test_a_job_the_landing_adds_is_polled_and_refuses_unless_every_run_of_it_succeeded`, `test_a_job_the_landing_drops_is_still_polled_and_refuses_as_absent`, `test_a_job_the_landing_renames_is_polled_under_its_old_name_and_its_new`, `test_a_landing_that_moves_no_workflow_polls_exactly_mains_names`, `test_a_landing_that_moves_what_defines_cis_shard_jobs_runs_the_leg_here_and_the_scan_binds_its_hits`): 12:30:49Z..13:02:24Z, `Ran 8 tests in 1888.460s`, `OK`, exit 0; skips 0.
- `test_suite_integrity` (it globs the tests folder, which now holds J4's module): 12:31:12Z..13:10:02Z, `Ran 6 tests in 2324.446s`, `OK`, exit 0.
- No red and no timeout; no container of mine (`docker ps -a --format '{{.Names}}' | grep -c 8220` → 0).
Rows carried, inputs unmoved (the `git diff --quiet` of item 1, exit 0, covers gate.py, the engine's modules, the engine's test module, evals, scripts, .github and the two test modules):
- `test_landing_engine` whole: run on main c6663adb0 at 2026-11-12T09:21:25Z..11:25:23Z, `Ran 153 tests in 7432.817s`, `OK`; every test but the eight re-run above reads no moved input (item 8).
- The unit's five witnesses on 3.12 (W/6406/venv312): run on main c6663adb0 at 10:27:17Z..10:50:18Z, `Ran 5 tests in 1376.597s`, `OK`, inputs unmoved.
- `test_check_landing`: run on main c6663adb0 at 10:27:19Z..11:17:45Z, `Ran 103 tests`, `OK`; `test_landing_control`: 11:17:46Z..11:23:23Z, `Ran 46 tests`, `OK`. Both build their own fixture repositories and read `evals/check_landing.py` and `scripts/`, unmoved.
- The two sabotages (item 9).

## Item 6 · No bridge paragraph, the saves, KEEP-BRANCH

- `grep -c -i bridge` over every E/out text and the manifest copy → 0 in each.
- REC's five saves the glob `exchange/session-2026-10-11-claude/*-GATE-POLL-UNION-*` matches are exactly the manifest's five rows (final maker, one lane row, three not carried); each is its header line (the writer's kind and number as its name gives), one blank line and W/<n>/FINAL.md byte for byte (all five True, by program); sizes and sha256 prefixes 45,760 `0e349af5…`, 56,534 `54f25866…`, 80,091 `24fd64c5…`, 88,631 `b26d3fad…` (equal to the lane row), 41,284 `e62f6894…` (equal to the dry's FINAL MAKER). The new dry's records lane: "1 reports in 1 part(s)", as before.
- Lane placements, re-screened against MAIN (the screen's corpus counts main's text, which J4 grew): 8179 `{'NEW': 6, 'PRIOR': 15}`, 8185 `{'NEW': 4, 'PRIOR': 10}`, 8191 `{'NEW': 54, 'PRIOR': 25}`, each exit 0 under the pin: the same classes as against OLD, so the three stay kept back on the screen's verdict (each row's `why`). 8192 read `{'PRIOR': 69}` against OLD; the corpus only grew, so it cannot have gained a NEW row, and it stays the lane's one report (carried). I screened raw saves; maker 8201 screened carried forms (NEW 4 and 1 for 8179 and 8185); the placement is the same either way.
- Record checks by program: `[[decisions]]` rows 0, so the DOOR- save check is empty; `[records]` holds `door_tag`, `final_maker`, `globs`, `lane`, `not_carried` and states no opening line, so the opening-line check is empty.
- main's `carry.guard` (main's engine, unmoved; over MT2) on every E/out text, the manifest copy and the carried forms of the lane save (0 substitutions) and the final maker's (7): `guard PASS` for all eleven; `person_terms.py <clone> BASE TIP` → `NEW 0, INHERITED 0, over 24 new object(s)`; `--file` over the eight E/out texts, the manifest copy and the two saves that land → `NEW 0 in 11 file(s)`, exit 0.
- KEEP-BRANCH: dbe2cd8d5, 0d5a7f44c and ee997c888 are ancestors of origin's `claude/gate-poll-union-8179` (`merge-base --is-ancestor` true each), whose tip is ee997c888; a7da1b34d and ba43394a4 are on main. The texts name these heads at the same places as in E1 (land-msg.txt:14, :16, :18, :35; banner.txt:1; banner-wrapped.txt:26, :49, :52, :63; log-entry.txt:4; the manifest's `base`), with land-msg.txt:14 now naming ba43394a4. The branch land.sh derives from land-msg.txt:1 (`land-the-landing-engine-s-gate-verb-polls-the-check-run-name`) is not on origin; no pull request is open (`gh pr list --state open` → 0).

## Item 7 · Anything J4 made false

Where I looked: every hand sentence (byte-equal, item 2) against J4's nine paths; every sentence of the manifest and the register entry that names a path (gate.py, land.sh, the workflows, evals, tools/landing's modules, the register, the catalogue, the engine's test module), none of which J4 touched; the generated numbers; the catalogue's two rows (they cite witnesses of the engine module, unmoved); gate.py's docstring and comment (unmoved). J4's one tools/landing path is a manifest, and "no other module of tools/landing" is about this unit's edits. Nothing that was true on OLD is false on MAIN. One measured fact moved that no text states: the shard deal (item 8 and A5).

## Item 8 · The engine's test module, and what of it moved

By reading the module at MT2 (every `REPO` read, `glob`, `rglob`, `ls-files`, and every read of ARCHITECTURE_MAP.md, fix_plan.md or session/HANDOFF_LOG.md), the tests that read a moved input of the checkout:
- `test_the_reversal_names_only_the_change_classes_the_unit_has` (:868-884: `rglob` over the checkout's tools/landing, which now holds J4's manifest);
- `test_the_ledger_form_copies_the_tracked_tree_with_an_index_of_its_own_and_writes_nothing_in_the_clone` (:3819-3837: `merged.ledger(REPO)`, the checkout's `git ls-files`, which now lists J4's files);
- `test_the_real_oracle_runs_every_leg_but_statespec_under_delegation_and_every_leg_without` (:2346: runs main's oracle in-process in the checkout with every command answered; its file is unmoved, I re-ran it because it executes in the tree).
Every other read of the checkout is of an unmoved file: the Fixture copies `evals/check_landing.py`, `packages/spine/pii.py`, `packages/spine/tests/sqltext.py` and `tools/landing/*.py` (:226-228); :855 and :2673 load `staging-1.toml` and `landing-engine.toml` by name; :889-895 the engine manifest and the register; :915 and :957 the engine's `*.py` and its manifest; :1872 the workflows; :1914 and :2341 `scripts/land.sh`; :2351 `evals/run_evals.py`; :2389 `pii.py`; :2414 `scan.py`; the `r241_runs` helper (:661, :681) the checkout's `exchange/*RULINGS*`, unmoved (`git diff --quiet OLD MAIN -- exchange` → 0). The module's reads of ARCHITECTURE_MAP.md, fix_plan.md and HANDOFF_LOG are of its fixture's own trees (`self.clone`, `w`), not the checkout's. So most of the module reads no moved input, and I did not run it whole again; the three tests above and the unit's five witnesses are re-run (item 5).
- The shard deal moved: `partition(discover(), 6)` at MT2 → 172 modules; `test_landing_engine` is now in shard 4 of 6 (29 modules), J4's module in shard 6. At OLD it was in shard 3.

## Item 9 · The ruling 64(b) drives and sabotages

J4 moves no workflow file and no line of gate.py: `git diff --stat OLD MAIN -- tools/landing/gate.py .github/workflows` → empty, exit 0. So my first reading's drives are carried, inputs unmoved (run on main c6663adb0, 09:27:13Z..10:20:02Z, against the head's gate.py through the verb on stand-ins of my own; the stand-ins are built from the fixture, not from main's tree, and the fixture's inputs are unmoved):
- (a)/(c) in every variant that reached the poll (an added job; main's workflow moved to `.yaml`; main's workflow taken off `pull_request`; case and space renames; main's checker job stripped of its `name:`; a duplicate of a main name), the polled list began with main's three names in main's order, e.g. `D8210 yaml all-success rc 0 polled ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker', 'an added job']`.
- (b) withholding each main name's run refused on it in each of those six variants: 18 rows, each `rc 1 line ['  check run: <name> — absent']`.
- (d) `The Deterministic Checker` and `the  deterministic checker` are polled as distinct names after main's; a duplicate of a main name adds nothing; a new name given twice is polled twice; a nameless job gives no name on either side, and main's names stay polled.
- a landing whose workflows name no pull-request job refuses after land.sh (`REFUSE: no pull-request workflow names a job`); the `delall` variant stopped in land.sh before the poll (A3).
- S1 (the landing's added names dropped from the poll): `FAILED (failures=5)`, `test_a_job_the_landing_adds_…` and `test_a_job_the_landing_renames_…` red at assertions; S2 (the landing's list polled in place of main's): `FAILED (failures=2)`, `test_a_job_the_landing_drops_…` and `test_a_job_the_landing_renames_…` red at `AssertionError: 0 != 1`; each restored (`git checkout`, porcelain empty, `cmp` equal).
Answer: ruling 64(b) NO; bypass NO. The new poll is old `names` (unchanged call) followed by the landing's other names (TIP gate.py:287-288); the pass predicate is unchanged.

## Item 10 · The host

Docker socket reading 5.746654 s at 12:30Z, before the runs (saturated). Test-agent count (`ps … -m unittest | wc -l`) 18 before my runs, other workers making most of it; I ran at most two of my own at once. No gate wait and no load wait.

## Item 11 · The date and the neighbour

Dried 2026-11-12 IST; my reading closes before 23:30 IST. Main did not move while I read (item "Clock"). The stopped-beat alarm is not in this package: `grep -l -i -E "alarm|stopped-beat"` over E/out and the manifest → no file (grep exit 1).

## BLOCKING

**None.**

## LEDGER

- L1 (carried, inputs unmoved; first stated by me as 8210). exchange/CHECKER_CHANGES.md:3485 at TIP, the entry's "What now refuses that passed" bullet. Class: too narrow. It names a failed, skipped or absent run of an added or renamed name; the code also refuses a cancelled, neutral or other non-success conclusion of such a name, and a landing whose own workflows make the line reader refuse (a non-flow matrix, or no pull-request job named at all: my `nowf` drive), the last after land.sh has pushed and opened the pull request. Nothing passes that the sentence says refuses.
- L2 (carried, inputs unmoved). tools/landing/manifests/gate-poll-union.toml:8 and :66 (title, `what_it_is`) and the texts generated from them. Class: reads two ways. "the base's workflows" and "the base commit" mean main at the landing, while the same manifest's `[unit].base` (:11) is a7da1b34d; land-msg.txt:14 ("This landing's base is main at ba43394a4") settles it there, but the banner and the READMEs carry the title without that line.
- The earlier ledger rows stand as root recorded them, byte-equal text: door 8191's L1 and L2, door 8192's L1 to L4 (its L3 is the `what_it_is` clause "a pull-request job the landing adds is polled under its name", true in the line reader's sense that `what_it_does_not_do` states), maker 8201's provisional-number row.

## Advisory

- **A1. The carried final maker's report states two verdicts the landed record does not hold, and names heads not on origin** (carried, inputs unmoved: the save is byte-equal).
  - `M-GATE-POLL-UNION-prep-8201-report.md`, which the code lane carries, gives the last lines of check 8185 and door 8191 as SAFE (its item 1 table); both reports are kept back. It is a maker's report, which the READMEs call a claim; the CI records door reads such lines.
  - The same report names BANNER-WRAP heads 54a2ba21e and f55e66c4c (in that maker's clone, not on origin by my full `ls-remote`) and a stand-in commit 0ed4b06ca; it says so itself. None is this unit's commit.
- **A2. The first brief's count of main's moves** (dropped as moot: the first brief said main had moved by five landings since the base; it was three; this package is on the next main).
- **A3. The `delall` drive did not reach the poll** (carried, inputs unmoved). A landing that deletes main's only workflow file and adds one job stopped in land.sh (capture with no RESULT line); the cause is not established. The gate refused; the `yaml` drive, which also deletes that file, reached the poll and polled main's names.
- **A4. The test-agent ceiling stood above 12 on the host** (re-measured: 18 at 12:30Z; 17 to 19 in the first reading), other workers' runs making most of it.
- **A5. The engine module moved to CI's slowest shard.** With J4's module the deal is 172 modules and `test_landing_engine` sits in shard 4 (item 8). Main's CI on ba43394a4 (run 43214552185, each shard's "Run the oracle" step): 291, 612, 337, 924, 833, 662 s for shards 1 to 6, so shard 4, which already held the module's 149 tests in that run, took 924 s against the 1,800 s cap (876 s of margin). The unit adds four tests and one gated fixture variant to that module; their cost on CI is not measured here, and only this landing's own CI run establishes it.
- **A6. The landing-side refusal comes after land.sh** (carried). `check_run_names(c.clone, head)` runs after land.sh has pushed and opened the pull request, so a landing whose own workflows the reader refuses leaves an open pull request and a refused gate; fail-closed.

## Could not verify

- CI on this landing's head (nothing pushed); the four added tests' cost in shard 4.
- The 3.12 runs are the macOS venv, not CI's Linux image, and were made on OLD (inputs unmoved).
- Why land.sh stopped in the `delall` drive (A3).
- GitHub's own naming of check runs for the case, space and duplicate shapes: driven against the stub `gh`, not GitHub.

## Slips

- First reading (carried as disclosure): one zsh `"$T:exchange/…"` lost its path to the `:e` modifier (nothing written from it; redone with braces and verified by `cmp`); one `echo ====` failed under zsh; my first guard script caught the wrong exception class (the run printed PASS for all; the control showed the guard raises `Refused`).
- This reading: none beyond the cut call, after which I resumed without repeating a step.
- Scratch: my clones, MT1, MT2 and sibling worktrees, the hand copy, my runners and screens are under the session scratch folder `8210/`; nothing written in W outside W/8220 and W/8210, in E, in H or on origin.

SAFE
