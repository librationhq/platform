*Saved by the orchestrator from door 4816's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4816: the ORDINARY door on the per-worker template database (`claude/test-db-template-build-4797` at `fd31329c`)

## Basis

- **Who I am.** DOOR 4816, the ordinary door, running as Claude Opus 5.5. My definition sets extra-high effort; the founder asked for high. I ran as defined.
- **Independence.** I made none of this unit: not plan 4735, not door 4750's report, not maker 4752's witnesses, not maker 4797's build. I spawned no agent, pushed nothing, and used no `gh` and no network. I did not read door 4817's verdict.
- **The tip I judged.** `fd31329c4362ca7a462885d4bab06df5870d13f5`, tree `83dd56e57ddc6ab51dd943578dbf7d37ffc39a55`, resolved in W2.
  - Its commits are `81827d4c` → `c5653a1c` → `fd31329c`, on the witness tip `91dbcdbf`, which sits on `aec4670b`.
  - From `91dbcdbf` to `fd31329c`: 5 files, 182 insertions, 9 deletions (`git diff --stat`).
  - The contract diff is one changed line.
- **`main` has moved.** `origin/main` in W2 is now `e1273607`: r17 landed, with migration 0128, and journey 1's digest changed at contract line 17. None of this unit's four non-witness files changed on `main` (`git diff --quiet aec4670b origin/main -- <the four>` returned 0).
- **Where I ran.**
  - My own detached worktree, `<S>/4816/wt`. I moved it only with `checkout --detach` (to `91dbcdbf` for the red run, then back to `fd31329c`) and removed it at the end.
  - I never opened the maker's worktree.
  - I read the makers' scratch files under `<S>/4797/` and `<S>/4752/` as claims.
- **Read whole.** The two briefs; `THE_HANDOFF.md` §2, §3 and §8 (with §8.8); `TESTING_DOCTRINE.md`; `STANDING_AUTHORITY.md` rules 19, 27–38 and entries 64, 89 and 95; `CHECKER_CHANGES.md` entries 12–14, 23 and 24; rulings 123 and 142, and the heading of ruling 148; PR-148 and PR-164 on `main`; plan 4735; door 4750's report; maker 4752's brief and both reports; the builder's brief and report. At the tip: `db_util.py` and `test_zero_leak_template.py` whole, the diffs of the other four files, `tools/stranger.py`'s replay path, and the sealed runner's docstring, `partition`, lock and sweep.
- **Database.** Worker 4816, container `spine-intake-test-pg-4816`, port 10317. One container, used sequentially.
  - Every unittest run went through `<S>/4816/run.py`. Its child is `python3 -B -P`, with my worktree as the subprocess working directory (no shell `cd`) and first on `sys.path`.
  - Each log's first line reads `…/4816/wt/packages/spine/tests/db_util.py | container: spine-intake-test-pg-4816 | migrations: 127`.
- **Clock.** This machine's `date`, IST: start 07:29:10, last read 08:33:35.
- **Slip, disclosed.**
  - What happened: my first planted-root `check_source` attempt was a `python3 -` script on stdin, so the shell's directory (the orchestrator's continuation worktree) was on `sys.path`.
  - It failed at once: `ImportError: cannot import name 'stranger_capture' from 'packages.spine.tests' (…/libration-platform-continuation-2d201c/packages/spine/tests/__init__.py)`.
  - It only read files and ran with `-B`. That worktree's `git status --porcelain` shows 0 lines.
  - I re-ran it rooted with `-P`; that re-run is the only result reported here.

## Findings, numbered as the charges

### 1. Red first, then green at the tip

- **The builder touched no witness byte.** `git diff --quiet 91dbcdbf fd31329c -- packages/spine/tests/test_zero_leak_template.py` returned 0.
- **Red at the base.** At `91dbcdbf` (the old fixture, `1fdd84c3…`): `Ran 15 tests in 464.590s` / `FAILED (failures=12, errors=1)`. Wall 464.8 s, load 11.35 → 11.64.
  - FAIL, each at its named assertion: a :213, b :233, c (`assertSealed` from :247), e/f/g/h/i (`assertRebuilt`), j :338, k :352, m :380, o :409.
  - ERROR: l, with `TypeError: start_db() got an unexpected keyword argument 'fresh_cluster'` (:365).
  - Passing: d and n, green by construction as their docstrings say.
  - This is maker 4752's table exactly.
- **Green at the tip.** `Ran 15 tests in 333.384s` / `OK`. Wall 333.9 s, load 11.93 → 20.63.
  - Two rebuild lines were visible: `…the migration corpus differs from the sealed one` and `…the container is not the one this process sealed`. The rest are captured by the module's `redirect_stderr`.
  - After the process exited, 0 containers named `spine-intake-test-pg-4816` remained.

### 2. The design against the plan and door 4750's eleven advisories, and my own drives

**Read in the bytes of `db_util.py` at the tip:**
- **Lines 1–49** are byte-identical to `aec4670b` (`cmp` returned 0). The new imports sit at :53–55, with a comment saying why.
- **The old path is kept.** `_new_container()` (:129–151) plus `_migrate(())` (:154–159) reproduce the old `start_db` argv exactly; I compared them against `aec4670b:db_util.py:50-78`.
  - `start_db(fresh_cluster=True)` (:208–212) runs that old path.
  - `stop_db(cluster=True)` (:240–241) is the old `_run(*_RM, CONTAINER)`.
- **One template per worker.** It is named `spine_template` (:105).
  - The seal runs on `template1`: `IS_TEMPLATE true ALLOW_CONNECTIONS false` (:222–223).
  - The clone is two `-c` statements: `DROP DATABASE IF EXISTS postgres WITH (FORCE)`, then `CREATE DATABASE postgres TEMPLATE spine_template` (:224–225).
- **The rebuild triggers** (`_why_rebuild`, :188–199):
  - no template sealed by this process;
  - `_live()` (`docker inspect` id and running flag) differs from the sealed one;
  - `_corpus()` (sha256 over each migration's name and bytes, read at call time) differs;
  - `_FINGERPRINT` differs.
- **The fingerprint's terms** (:110–120):
  - role oid, attributes, connection limit, password digest and expiry;
  - memberships with their admin, inherit and set options;
  - `pg_db_role_setting`;
  - `pg_parameter_acl`;
  - `pg_database` (except `postgres`);
  - `pg_tablespace`;
  - prepared transactions;
  - replication slots;
  - `pg_settings` (non-default sources only);
  - `pg_file_settings`;
  - the template's own `pg_stat_database.sessions`.

  The query returns only the md5 of the aggregate. It is held in `_SEALED` and never printed.
- **The loud line** is printed on every rebuild after the process's first (`if _OWNED:`, :215–217).
- **`stop_db()`** drops the clone only while a template this process sealed is live (:237–239).
- **The exit hook** (:244–249) removes the container only if `_OWNED` is set and the live id starts with it.
- **Door 4750's eleven advisories are present.**
  - Its first: all five fingerprint additions are in, and the comment at :83–95 names the blind spots (but see B1).
  - Its second: W-4 is split into tests e–h, and c and i are added.
  - Its third: the witnesses live in a new module, placed in shard 4.
  - Its fifth: σ9 is a FAIL (measured below).
  - Its sixth: the exit hook, with D7's evidence corrected at :97–104.
  - Its eighth: the shared identities are named at :63–70 and in the witness's `MINTED` comment.
  - Its fourth, seventh, ninth, tenth and eleventh: carried in the builder's draft register entry (see A2 and A3).
- **The maker's departures** (`_OWNED` replacing `_BUILT`; the sealed fingerprint read after the first clone; the session count inside the fingerprint; the exit hook per the hand's D7) are named and lawful. The "read after the clone" reasoning holds by reading: PostgreSQL flushes a backend's statistics before the backend leaves the process array, and `CREATE … TEMPLATE` waits until no backend is in the template. I did not provoke this.

**What I drove** (my own scripts, my own container):
- **Two classes in one process share nothing** (`drive.py`, at the tip): `{"class1_rows": 1, "same_container_across_classes": true, "class2_rows": 0, "class2_seq_equals_fresh": true, "class2_advisory_locks": 0, "leaked_conn_after_reclone": "AdminShutdown", "template_connect": "refused: is not currently accepting connections", "child_rc": 0, "child_said": "True None", "container_after_child_exit_unchanged": true, "owned_is_live": true}`. After the driver exited, 0 containers remained.
- **A second process never removes a container it did not build** (`drive2.py`). P builds X; C, on the same worker, builds Y; P exits; then C exits: `{"P_built_X_live": true, "C_built_Y_live": true, "P_rc": 0, "after_P_exit_Y_still_live": true, "C_rc": 0, "after_C_exit_container": "none"}`.
- **Two of the named ceilings, on the old fixture and the new** (`drive3.py`). Class 1 leaves a backend on `template1` holding an advisory lock and a file written by a superuser's server-side `COPY … TO`; class 1 runs its own `stop_db()`; class 2 runs `start_db()` and reads both.
  - Old fixture (`1fdd84c3…`): `{"class2_cluster_advisory_locks": 0, "class2_sees_marker_file": false, "leaked_template1_backend": "dead: AdminShutdown"}`.
  - New fixture (`b3c16662…`): `{"class2_cluster_advisory_locks": 1, "class2_sees_marker_file": true, "leaked_template1_backend": "alive"}`.
  - This is B1.

### 3. The sabotages

**The builder's set is eighteen, not nineteen.**
- `ls <S>/4797/sigma/*.diff | wc -l` gives 18, and `sigma-81827d4c/` also holds 18. Its report's table has 18 rows, and its batch script plans 18.
- I applied each of its 18 `.diff` files with `patch` to the tip's blob and `cmp`-ed the result against its `.py`: all 18 equal, each one hunk.
- The 19th in my table is the plan's own σ5 (`s5plan`, the clone statement removed), which I cut myself.
- Each σ ran in its own process, installed over my worktree's `db_util.py` and restored from git's blob in a `finally`. Every run reads restored-equal, dirty 0 → 0. After the batch: sha256 `b3c16662…`, status 0 lines.

| σ | red | summary | wall (s) |
|---|---|---|---|
| s1 always rebuild | FAIL a :213 | `Ran 1 test in 64.790s` `FAILED (failures=1)` | 65.4 |
| s2 stop removes | FAIL a :217 | `Ran 1 test in 22.809s` `FAILED (failures=1)` | 23.1 |
| s3 seal open | FAIL b :233 | `Ran 1 test in 21.128s` `FAILED (failures=1)` | 21.7 |
| s4 no `d` term | FAIL b :236 | `Ran 1 test in 25.713s` `FAILED (failures=1)` | 26.4 |
| sc no `z` term | FAIL c :252 | `Ran 1 test in 24.474s` `FAILED (failures=1)` | 25.1 |
| s5 clone only on rebuild | FAIL d :268 | `Ran 1 test in 21.357s` `FAILED (failures=1)` | 22.1 |
| s5plan no clone | ERROR d :264, `UndefinedTable` | `Ran 1 test in 22.391s` `FAILED (errors=1)` | 23.1 |
| s6door no `rolbypassrls` | FAIL e only | `Ran 4 tests in 103.879s` `FAILED (failures=1)` | 104.7 |
| s6m no `m` term | FAIL f only | `Ran 4 tests in 104.383s` `FAILED (failures=1)` | 105.1 |
| s6s no `s` term | FAIL g only | `Ran 4 tests in 108.709s` `FAILED (failures=1)` | 109.3 |
| s6r no `r` term | FAIL e and h | `Ran 4 tests in 78.432s` `FAILED (failures=2)` | 79.0 |
| si no `a` term | FAIL i | `Ran 1 test in 22.851s` `FAILED (failures=1)` | 23.4 |
| s7 no corpus check | FAIL j :333 | `Ran 1 test in 24.000s` `FAILED (failures=1)` | 24.7 |
| s8 no container check | ERROR k :349, `RuntimeError … No such container` | `Ran 1 test in 24.309s` `FAILED (errors=1)` | 24.6 |
| s9 migrate into `postgres` | FAIL l :368, `Tuples differ` | `Ran 1 test in 66.120s` `FAILED (failures=1)` | 66.8 |
| sl loud only when sealed | FAIL l :369 | `Ran 1 test in 79.306s` `FAILED (failures=1)` | 80.2 |
| sm no exit hook | FAIL m :380 | `Ran 1 test in 50.194s` `FAILED (failures=1)` | 50.4 |
| sn exit hook unconditional | FAIL n :394 | `Ran 1 test in 24.433s` `FAILED (failures=1)` | 24.7 |
| so no `f` term | FAIL o :409 | `Ran 1 test in 23.922s` `FAILED (failures=1)` | 24.7 |

- σ6door reddens exactly one of the four split legs. σ8 and s5plan are ERRORs; all the others are FAILs.

**My own sabotages, which the makers did not try:**
- own1, the corpus digest over names only: the whole module stays green, `Ran 15 tests in 373.884s OK`.
- own2, the prepared-transaction and replication-slot line removed: `Ran 15 tests in 318.150s OK`.
- own3, the server-settings term removed: `Ran 15 tests in 300.765s OK`.
- own4, the exit hook changed to `if _OWNED and _live():`:
  - tests m and n stay green (`Ran 2 tests in 55.747s OK`);
  - `drive2` under own4 gives `"after_P_exit_Y_still_live": false`, so P's exit destroys C's live database. At the tip the same drive gives `true`.

**Is any uncaught hunk a landing risk?** None is broken at this tip, so none is a landing risk now. Each is a future-regression hole that no witness would catch. Today's exposure for each:
- own1 needs a migration file edited under the same name in mid-process. Only subset patches exist (`test_store_hold_upgrade.py:21`, the witness module's :331).
- own2: `PREPARE TRANSACTION` appears only at `test_migration_release.py:460`, inside its own container, and no test creates a slot (grep).
- own3: the `f` term already sees `ALTER SYSTEM`.
- own4 needs two live processes on one worker id, and those already destroy each other at their first `start_db()`.

See A4.

### 4. The database modules on the new fixture

All at the tip, worker 4816, one process each, load 8.4 → 6.6.

| run | summary | wall (s) | rebuild lines |
|---|---|---|---|
| `test_suite_integrity` | `Ran 6 tests in 37.485s` `OK` | 37.7 | 0 |
| `test_gate_shards` | `Ran 15 tests in 4.569s` `OK` | 4.7 | 0 |
| `test_stranger` | `Ran 34 tests in 4.974s` `OK` | 5.1 | 0 |
| `test_tenancy_guard` | `Ran 11 tests in 18.570s` `OK` | 19.0 | 0 |
| the risk set (stranger, access_matrix, process_export, migration_release, store_hold_upgrade, worker_seams, rls_probe), one process | `Ran 84 tests in 197.818s` `OK` | 198.7 | 2 |
| `test_journey_1_member_reports` + `test_living_loop`, one process | `Ran 21 tests in 43.853s` `OK` | 44.8 | 0 |

**The risk set's two rebuild lines, and why:**
- **Line 9 of the log:** `no template sealed by this process`. It comes right after `migration-release: cleaned spine-intake-test-pg-4816`. `test_process_export`'s fresh cluster and `test_migration_release`'s `stop_db(cluster=True)` had cleared the seal, and `test_store_hold_upgrade` then built from its patched corpus.
- **Line 24:** `the migration corpus differs from the sealed one`. This is the class after that patch.
- `test_worker_seams`' restart, stop and start printed none.

After every process, 0 containers remained.

**The builder's whole-tree runs**, which I read and did not repeat:
- `<S>/4797/logs/tip-shard{1..6}.log` each names its own worktree's `db_util`.
- They read `Ran 436/523/658/383/484/441 … OK`, which sums to 2,925, with 1/0/1/2/2/0 rebuild lines.
- They ran at `c5653a1c`, whose `db_util.py` has a syntax tree equal to the tip's.

### 5. The bound file (ruling 123, condition 1)

- **The digests.** sha256 of `db_util.py`:
  - at `fd31329c`: `b3c1666210ca67b47d66f25f2d9da827b49ca26c498d05bfad0e59bbdd4a8b8b` (the maker's prefix holds);
  - at `81827d4c`: `40d08f2a9852…`;
  - at the base: `1fdd84c38d3f…`.

  The syntax trees of `81827d4c` and `fd31329c` are equal, so the second commit is comments only, as claimed.
- **The contract, field by field**, at `aec4670b`, `91dbcdbf`, `81827d4c` and `fd31329c`:
  - the top-level keys are equal;
  - `reviewed_base` is `ac26388c…` at every commit;
  - `required_ids` are equal;
  - the 14 names are equal, in order;
  - only `db_util.py`'s digest moves;
  - every digest at the tip equals the tip bytes' sha256.
- **`check_source`.** At my tip worktree: `PASS, 14 files bound; reviewed_base ac26388c`. On planted roots:
  - `fd31329c` files with `aec4670b`'s contract: `REFUSED — source differs from reviewed contract: packages/spine/tests/db_util.py`;
  - `fd31329c` files with `81827d4c`'s contract: REFUSED, same text;
  - `81827d4c` files with `aec4670b`'s contract: REFUSED, same text;
  - each tree with its own contract: `PASS, 14 files bound`.
- **The refusal was recorded first.** By file times on the IST clock:
  - `refusal-first.log` 03:16:09 (`check_source: Refused: … db_util.py`), then the pass at 03:21:40, then commit `81827d4c` at 03:25:57;
  - `refusal-first-2.log` 04:21:25, then the pass at 04:21:34, then commit `fd31329c` at 04:21:44;
  - the planted-root controls at 03:44:42 and 04:22:13.
- **I do not sign these bytes.** B1 sits in them, at :83–84. The cure moves this digest again, and the cured bytes then need the refusal recorded first, an ordinary door's signature, and the ruling-123 door again.

### 6. What the named replay now proves (the register's sentence for door 4750's ninth advisory)

**The bytes.** `tools/stranger.py`'s `_child` (:158–192) loads the six required ids into ONE process (`loadTestsFromNames(capture.REQUIRED)`) and runs them.
- Each journey class's `setUpClass` calls `start_db()`.
- The first call builds: `docker rm -f -v`, then `docker run`, then every migration into the template, then the seal. The later calls clone.
- At a normal exit, the hook removes the container.
- My run of the six ids under plain unittest, in one process: `Ran 6 tests in 52.884s` `OK`, 0 rebuild lines (so exactly one template), and 0 containers after exit.

**So the sentence is true of the bytes, with three qualifications:**
1. "The replay process" is the `_child` process. The supervisor builds nothing.
2. At a timeout, `supervise` SIGKILLs the child's group (:258, :270). The hook does not run, the container stays until the next build on that reserved worker, and no sweep covers a reserved worker.
3. "ONE template" holds while nothing in the six moves the fingerprint; I measured 0 rebuilds.

The instrument still requires `resource_cleanup == 'unmeasured'` (:202), and its docstring still says "No … Docker cleanup". The register should state the hook as the fixture's behaviour, not as a measured property of the replay.

### 7. Rule 36 and the trailer

- **The mis-citation.** All three builder commits carry `Landing-Basis: founder 2026-09-30 · ruling 148 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), rulings 64 89 · the hand's plan and its door`.
  - Ruling 148 (`RULINGS_2026-09-30.md:180` at `6192c2f3`) is "THE CAMPUS-EXIT CEREMONY …".
  - The real basis is PR-148 at `85434a0e:exchange/PRESUMED_RULINGS.md:1589` (confirmed). Its item (4) reads: "The engineering option is taken first: one migrated template database per worker container and a clone per test class, in place of a container per class — planned as an instrument change (it changes a bound file, `db_util…`".
- **Rulings 64 and 89** are on `main`: `RULINGS_2026-09-24.md:78` and `:989` at `e1273607`. Ruling 123 is at `RULINGS_2026-09-30.md:15`; `6192c2f3` is an ancestor of `aec4670b`.
- **No ruling above 160 is cited.** `c5653a1c` cites PR-164 (a presumed ruling). It is on `main` at `85434a0e` and `e1273607`, but not at the unit's base `aec4670b` (see A5).
- **Attribution.** Each builder commit has exactly one `Claude-Session` line and one `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, Opus only, per the unit brief. The witness commits carry Fable and Opus, per their own brief.

### 8. Instruments, seconds, the partition, and closure

- **Nothing moved that should not have.** The changed paths are exactly 7: `ARCHITECTURE_MAP.md`, `db_util.py`, `test_migration_release.py`, `test_process_export.py`, `test_suite_integrity.py`, `test_zero_leak_template.py` and `tools/stranger_sources.json`.
  - Diff over the sealed fifteen: exit 0.
  - Over the other 13 bound files: exit 0.
  - Over canon, `exchange/`, `evidence/` and `session/`: exit 0.
  - `test_suite_integrity.py` has a syntax tree equal to the base's once docstrings are blanked: words only.
  - No anchor or pinned set moved.
- **The partition,** by the runner's own `partition()`, imported and never run:
  - `aec4670b`: 153 modules, sizes `[26, 26, 26, 25, 25, 25]`, `check_complete` `[]`;
  - tip: 154 modules, `[26, 26, 26, 26, 25, 25]`, `[]`; `test_zero_leak_template` in shard 4; 0 of 153 moved;
  - `e1273607` (current `main`): 153 modules, the same placement, 0 moved.
- **`archmap --check`:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- **`check_landing --base aec4670b --head HEAD`:** `check_landing: ✓ all five checks clean` (7 commits, 7 paths, person-data clean over 600 added lines).
- **Seconds.** The witness module lands in shard 4 and costs 333.9 s at the tip on this loaded machine (464.8 s on the old fixture). I did not run the oracle. The builder's serial shard walls (162.7–531.3 s, against the 1,800 s cap) are its claim; its logs exist.
- **The sentence "`start_db()` opens with (an unconditional) `docker rm -f`".** It is now true of every template build: each process's first call, every loud rebuild, and `fresh_cluster=True`. It is not "of the first build only", as the draft register entry says. The lock's rationale holds: two runs on one worker id still destroy each other. Its sites:
  - **The founder's:** `evals/statespec_shards.py:49-51` and `:335` (sealed), which are canon `3_Engineering.md:1564` and `:1850`.
  - **The hand's, as dated words at landing:** `test_gate_shards.py:739`; `THE_HANDOFF.md` §2.4 (:560–562); `evidence/NEXT_FREE.md:5`; `session/STATE.toml:284`.
  - **Two sites nobody named:**
    - `test_tenancy_guard.py:493-494`: "`db_util.start_db()` tears the container down per class". The mechanism is now false, though its conclusion still holds.
    - `test_zero_leak_template.py:3`: "Today `db_util.start_db()` removes the worker's container…". It was true at the witness commit and is stale at landing.
  - Dated records under `evidence/` and `fix_plan.md:3678` are history and stay as they are.
- **The `ponytail:` marks.** `db_util.py` has two:
  - :85, the A1 ceilings, with four upgrade paths;
  - :102, SIGKILL; its upgrade path, "TERM before KILL", is his.

  The witness module has one, at :192. Ceilings and paths are named. The first mark's preamble is B1.
- **The `cd` slip.** The builder disclosed one `cd "$WT" && … archmap.py --check`. `--check` only reads (`archmap.py:631-648`), so it was harmless.
- **Lean.** No unrequested abstraction and no dead code. The two keywords have one user each, as the plan asked.

## What a person sees

- **Members, operators and recipients:** nothing. No word, no screen.
- **A maintainer or door:**
  - the same test names and counts, and faster classes (the risk set took 198.7 s here; the builder's pre-commit run of the same set took 220.5 s);
  - one stderr line per rebuild after the first, which lands mid-line in the dot stream and is never printed by a green oracle;
  - no container left behind by a process that built it.
- **A stranger reading `db_util.py`** is told that its blind spots were hazards of the old fixture too. Four of the five were not (B1).

## BLOCKING

**B1. The disclosure of what the clone cannot see is false in landed bytes, one of them the bound file I am asked to sign, and the falsehood understates the change's new risk.** This is not a behaviour or security finding. It blocks as a false statement in something that lands.

- **The sentences.**
  - `packages/spine/tests/db_util.py:83-84` (at `fd31329c`, sha256 `b3c16662…`): "**What it does not see** (door 4750's A1; each a hazard of the old fixture too, with a 15-25 s gap in place of a fraction of a second)". It is followed by the filesystem, an advisory lock a leaked backend holds on another database, a leaked reconnecting child, `pg_shdescription` and replication origins.
  - `packages/spine/tests/test_zero_leak_template.py:27-28`: "CEILINGS NO WITNESS HERE REACHES CHEAPLY (door 4750's A1), each a hazard today as well, with a longer gap".
- **Why they are false.** The old `start_db()` ran `docker rm -f -v` and a new `docker run` for every class (`aec4670b:db_util.py:50-78`). Filesystem writes, a backend's locks, shared comments and replication origins could not reach the next class. I drove two of them on both fixtures:
  - old fixture: `class2_cluster_advisory_locks 0`, `class2_sees_marker_file false`, leaked backend `dead: AdminShutdown`;
  - new fixture: `1`, `true`, `alive`.
- **The sources said the opposite.** Plan 4735 §9 says "It is a hazard today as well, with a gap of about 15–24 s" only of the leaked child. Door 4750's first advisory says "(A10; the same as today)" only of the leaked child. The makers relayed one item's hedge onto all five.
- **The same family, a third site.** `test_suite_integrity.py`'s guard docstring now rests its premise on the witness module and says that module "witnesses that a row, a sequence step and each cluster-wide leftover are gone for the next class". The module's own header names a cluster-wide leftover it does not reach, and I drove that leftover surviving.
- **The cure is words only.**
  1. In `db_util.py`: say that only the leaked reconnecting child was a hazard of the old fixture (with a 15–25 s gap), and that the other four are new with the clone, because the old fixture destroyed the container between classes. The bound digest then moves once more, under ruling 123: the refusal recorded first, a fresh ordinary-door signature, and the ruling-123 door.
  2. In the witness header :27–28, the same correction, made by an agent that is not the builder (the builder may not touch witness bytes). The same edit can refresh :3's "Today …".
  3. In `test_suite_integrity.py`: name the leftovers the module actually witnesses (roles, memberships, role settings, parameter privileges, the settings file, a template re-opened). Optionally, "once per process" becomes "at least once per process", since rebuilds re-apply the migrations.

  Nothing else needs to move: the fixture's behaviour, the witnesses' assertions and the fifteen greens stand.

## Advisory

- **A1. The trailer's "ruling 148" is a mis-citation and must not land.**
  - The basis is PR-148 item (4) (`85434a0e:exchange/PRESUMED_RULINGS.md:1589`), with rulings 64, 89 and 123. Ruling 148 is the campus-exit ceremony (`RULINGS_2026-09-30.md:180`).
  - "founder 2026-09-30" also reads as his word for the road, which is the hand's presumed ruling.
  - If the three builder commits are carried with their messages verbatim, the false basis lands in history, and a landing door should refuse that.
- **A2. Correct the draft register entry against the bytes and the register's precedent** (entries 14, 23 and 24).
  - "nineteen one-hunk sabotages" should read eighteen (the builder's own set). Nineteen is right only if it includes the plan's σ5, as in my run.
  - "In the fingerprint, but no witness covers them: `pg_tablespace` and role oids" is incomplete. Add prepared transactions, replication slots and server settings (own2 and own3, green), the corpus's bytes (own1) and the exit hook's ownership clause (own4).
  - "true of each process's first build only" should read "of every template build".
  - The replay sentence needs the qualifications in finding 6: the child process, SIGKILL at timeout, and `resource_cleanup` staying `unmeasured`.
  - Add a Commits bullet (shas and makers), the doors with quoted verdicts, and cost.
  - Ruling-123 condition 4 says "quoted above". It must quote the two refusals from a retrievable artifact (rule 38); the makers' scratch logs are not retrievable.
- **A3. The stale `docker rm` sentences.** The landing should carry dated words at the hand's four sites (`test_gate_shards.py:739`, `THE_HANDOFF.md` §2.4, `NEXT_FREE.md:5`, `STATE.toml:284`) and the two unnamed ones (`test_tenancy_guard.py:493-494`, the witness header :3), or name all six in the register entry. The sealed runner's :49–51 and :335 (canon :1564 and :1850) are his, for his digest.
  - Re-stating the wall-clock point from door 4750's eleventh advisory: rebuild lines are invisible in a green oracle, so test a is the only guard against an unstable fingerprint on Linux.
- **A4. Cheap witnesses would close two uncaught hunks.**
  - The exit hook's "this process built it" clause: my `drive2` takes two builds and reds under own4.
  - Optionally, a same-name edited migration (own1).

  Neither is a landing risk at this tip.
- **A5. PR-164, cited in `c5653a1c`, is on `main` only from `85434a0e`.** Rule 36 holds only because the landing's base will carry it; it is not at the unit's base `aec4670b`.
- **A6. `main` is at `e1273607`, and contract line 17 moved there.** The landing re-derives the contract whole (plan §8 foresaw this) and re-runs `check_source`. The partition at `e1273607` is unchanged: the witness module still lands in shard 4, with 0 modules moved.

## Could not verify

- **CI on Linux:** fingerprint stability (the session statistic included), clone timings, the restart path and the CI factor.
- **The full oracle and the concurrent shard walls.** I did not run the oracle or `statespec_shards.py`; they are the hand's. I re-ran five module sets, not the whole tree. The builder's six shard runs are read from its logs, not re-run.
- **The named replay instrument itself** (`tools/stranger.py replay`). Not run; I ran its six ids under plain unittest.
- **Which bytes the 03:16 refusal ran over.** The builder's log prints no digest, so that it was `40d08f2a…` is the builder's claim. The order of refusal before commit rests on file and commit times.
- **The maker's worktree state.** Not observed, by the wall.
- **Engine behaviour I did not provoke:** `DROP … FORCE` against a backend that will not die; a statistics reset after an unclean stop; autovacuum on the template during a clone; departure 3's late-flush race.
- **The ruling-123 question itself.** It is door 4817's.

## Closure

- **Container.** `spine-intake-test-pg-4816` is gone. `docker ps -a --filter name=spine-intake-test-pg-4816 -q | wc -l` gives 0.
  - Every removal went through `docker rm -f -v` (`_RM`, the exit hook, or test_k's explicit `-v`).
  - Volume counts on this shared Docker cannot be attributed to me.
  - I touched no other container and never touched `spine-scratch-pg`.
- **Processes:** none of mine (0 matching).
- **Worktree.** `git -C W2 worktree remove --force <S>/4816/wt` returned 0, and `worktree list` shows none of mine.
- **What I wrote:** only under `<S>/4816/` — `run.py`, `sigma_batch.py`, `modules_batch.py`, `drive.py`, `drive2.py`, `drive3.py`, `own4_drive2.py`, `check_source_planted.py`, `sigma/`, `logs/`, `planted/`, `trees/`, `partitions.json`, `runs.jsonl` and `h49.*`. Fictional data only.
- **Refused by the harness:** nothing. No push, no `gh`, no network.

REFUSED
