*Saved by the orchestrator from maker 4797's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4797: the per-worker template database, built (U2 of plan 4735). The fifteen witnesses of maker 4752 are green and their bytes are unchanged.

**At the top, as the standing brief requires.** This unit changes a **bound file**. `packages/spine/tests/db_util.py` is bound at `tools/stranger_sources.json:13`. So besides ruling 64's ordinary door and bypass door, **a second door charged only with ruling 123's question** ("does this bind unreviewed bytes or weaken the instrument?") has to judge it. My unit brief names only ruling 64. The digest moved in the same commit as the bytes, both times. The refusal was recorded before each move.

**The citation in the trailer is wrong against the bytes.** I used it verbatim because the brief dictates the trailer; the hand decides whether to re-cut it.
- The trailer cites "ruling 148 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3)". At `6192c2f3`, line 180 of that file is ruling 148, "THE CAMPUS-EXIT CEREMONY IS BUILT END TO END ON A LOCAL KEY NAMED A SIMULATOR".
- The shard-capacity road is the program's option (a), "Engineering. First recommendation" (PROGRAM-PHASE-1 Part D). Presumed ruling **PR-148** adopted that program as the queue (`exchange/PRESUMED_RULINGS.md:1589` on `origin/main` `85434a0e`).
- PR-148 is a presumed ruling, so "founder 2026-09-30 · ruling 148" may also misstate the basis.

**Effort.** I ran as Claude Opus 5.5 at the extra-high effort my definition sets. The founder asked for high.

**Resume.** The coordinator's message says the cut came "while you were writing the fixture". My record says otherwise:
- The fixture was committed at 03:25:57 IST.
- My last run's batch printed its closing `date` at 04:39:46 IST.
- My first command after the resume read 07:19:18 IST.
- So the cut fell between 04:39:46 and 07:19:18. Every run has its summary line and an exit status recorded in `runs.jsonl`, so no run was in flight and nothing needed re-running.
- After the resume I measured: worktree clean (`git status --porcelain`: 0 lines), HEAD `fd31329c`, no container of mine, no process of mine. The one `run.py` process alive belongs to maker 4795 (`<S>/4795/run.py`), and I did not touch it.

**Clock.** Last read 07:19:49 IST (`date`, this machine).

## Summary

**Branch:** `claude/test-db-template-build-4797` in `~/Work/.libration-platform-worktrees/test-db-template-build-4797`, built on maker 4752's `91dbcdbfe76759b676ab5ffca2fa967e2a4a7f58`. **Not pushed:** there is no upstream (`fatal: no upstream configured`). Pushed sha: **none**, as the brief requires.

**Commits:**
- `81827d4c9d5f87dd732156132eb7edd403b184ff`: "test: each class gets a clone of its worker's sealed template instead of a fresh container, and the named replay re-binds db_util.py (plan 4735 design B as door 4750 amended it; rulings 64, 123)".
- `c5653a1c0920941870fee70bd0cf9fca63961c7c`: "test: test_suite_integrity's guard docstring says what start_db() now does — it replaces the class's database with a clone, it no longer destroys the container (words only; plan 4735 §4 path 5)".
- `fd31329c4362ca7a462885d4bab06df5870d13f5`: "test: db_util's ceilings carry ponytail: marks with their upgrade paths (comments only; the one bound digest moves with them)".

**Tip:** `fd31329c`, tree `83dd56e57ddc6ab51dd943578dbf7d37ffc39a55`.

**What the unit now does:**
- A process's first `start_db()` builds the worker's container, migrates into `spine_template` and seals it.
- Every class then gets `postgres` as a clone of that template.
- It rebuilds when the container, the migration list or the cluster's state has moved since the seal. Every rebuild after the process's first is announced on stderr.
- `stop_db()` drops the clone.
- At exit, a process removes the worker's container if and only if it built that container.

## Basis

- **Base.** `91dbcdbf` = `aec4670b` + maker 4752's four commits, resolved in W2. The worktree was added exactly as the brief names it.
- **Rooting.** Every test run went through `<S>/4797/run.py`, worker 4797, container `spine-intake-test-pg-4797`.
  - The child ran `python3 -B -P` with the worktree first on `sys.path`, with the worktree as its working directory.
  - Each log's first line reads `db_util module: …/test-db-template-build-4797/packages/spine/tests/db_util.py`.
  - Each run recorded the interpreter's own exit status, HEAD, the dirty count, the wall time and the load averages.
- **Read whole:**
  - both briefs;
  - plan 4735; plan door 4750; maker 4752's brief and both reports; the prototype diff and 4752's `run.py`;
  - `THE_HANDOFF.md` §2, §3, §4.9, §8 and §8.8; `TESTING_DOCTRINE.md`; `STANDING_AUTHORITY.md` entries 64 and 89; `RULINGS_2026-09-30.md`;
  - `db_util.py` and the witness module;
  - the named parts of `test_process_export`, `test_migration_release`, `test_suite_integrity`, `test_worker_seams`, `test_gate_shards`, `tools/stranger.py` and `evals/statespec_shards.py` (its docstring, `partition`, `sweep` and `run_shard`; I never ran it);
  - `CHECKER_CHANGES.md` entry 23.

**Facts of my briefs, the plan or the coordinator found wrong against the bytes:**
1. The ruling 148 citation (at the top).
2. The unit brief omits ruling 123. `db_util.py` is bound, so ruling 123 applies.
3. The standing brief says `main` = `aec4670b`. `origin/main` in W2 is now `85434a0e` (records part 15, one commit over `aec4670b`). I built and checked against the base my brief names.
4. The trailers differ between the briefs. The unit brief gives one `Co-Authored-By` (Opus); the standing brief gives Fable and Opus. I followed the unit brief.
5. Plan §8 U2, done item 6, predicts "`153 modules · 2917 tests`". At my tip the loader counts **154 modules, 2,925 tests**: main's 2,910 plus the witness module's 15, which is a new module. Door 4750's A4 already says a green oracle prints neither.
6. The coordinator's description of the cut (at the top).
7. The brief says the base was "pushed". Maker 4752's report says it was not. W2 now shows `remotes/origin/claude/test-db-template-witness-4752` containing `91dbcdbf`, so it was pushed later and the brief is right.

## What was built

1. **`packages/spine/tests/db_util.py`.** It enacts plan §1.2–§1.5, with door 4750's A1, A6, A8 and A11 as the hand adjudicated them.
   - **Lines 1–49 are byte-identical to the base** (`cmp` rc 0). That is why `import atexit, hashlib, sys` sit below line 49, and a comment there says so (A11).
   - **The old body is split, argv unchanged:**
     - `_new_container()` is the old body verbatim, plus `return r.stdout…` (`docker run -d` prints the full id);
     - `_migrate(target=())` inserts `*target` after `"postgres"`.
   - **New helpers:** `_psql`, `_live`, `_corpus` and `_why_rebuild`.
   - **`_FINGERPRINT`** is the plan's query with the hand's A1 additions:
     - the role `oid`;
     - `pg_parameter_acl`;
     - `pg_tablespace`;
     - `pg_file_settings`;
     - the template's `pg_stat_database.sessions`.

     It prints the aggregate md5 only, never a value.
   - **`start_db(*, fresh_cluster=False)`:** on a rebuild it builds, migrates into the template, seals, clones, and then records the sealed triple.
   - **`stop_db(*, cluster=False)`:** drops the clone, or removes the container as before.
   - **The exit hook** `_remove_what_this_process_built` is registered with `atexit` (the hand's D7).
   - **The module comment** names:
     - the mechanism;
     - the shared seed identities (A8);
     - the triggers;
     - the ceilings (A1), marked `ponytail:` with their upgrade paths;
     - the exit behaviour, with D7's evidence corrected (A6).
2. **`tools/stranger_sources.json`:** line 13's digest only. On the landing it moves `1fdd84c3…` → `b3c16662…`, via `40d08f2a…` at `81827d4c`. `reviewed_base`, `required_ids` and the fourteen names are equal; the other thirteen digests are equal (compared field by field). This is plan path 2.
3. **`test_process_export.py:57`:** `start_db(fresh_cluster=True)` (path 3).
4. **`test_migration_release.py:114`:** `stop_db(cluster=True)` (path 4).
5. **`test_suite_integrity.py`:** the guard's docstring premise is restated, in words only (path 5).

**Final files:**

| file | lines | sha256/16 | change over `91dbcdbf` |
|---|---|---|---|
| `db_util.py` | 249 | `b3c1666210ca67b4` | +170 −3 |
| `stranger_sources.json` | 27 | `7f1127b47cf4c94d` | +1 −1 |
| `test_process_export.py` | 248 | `6501708b152ebdec` | +1 −1 |
| `test_migration_release.py` | 557 | `7815c55b3de53000` | +1 −1 |
| `test_suite_integrity.py` | 529 | `c210abb9ee3ba32c` | +9 −3 |

## The witnesses

- **Red first:** maker 4752's, at `aec4670b`'s fixture: `Ran 15 tests` `FAILED (failures=12, errors=1)`. I changed no witness byte.
- **Green at the final tip `fd31329c`** (clean): `Ran 15 tests in 376.734s` / `OK`, wall 377.3 s.
- **Earlier green runs:**
  - at `c5653a1c`: `Ran 15 tests in 332.112s` `OK`;
  - uncommitted: `Ran 15 tests in 326.423s` `OK`.
- **The sabotages.** Each was one hunk applied in place to the tip's `db_util.py` and run in its own process.
  - The original bytes were restored in a `finally`. Every run reads `restored_cmp_equal: true`, dirty 0 → 0.
  - All nineteen were run at `fd31329c`, and earlier at `81827d4c`, with the same outcomes.
  - The diffs are in `<S>/4797/sigma/`, and those of `81827d4c` in `sigma-81827d4c/`.

| σ | witness red | final-tip result | first red (line: assertion) |
|---|---|---|---|
| s1 `_why_rebuild` always returns a reason | a | `Ran 1 test in 70.441s` `FAILED (failures=1)` | 213: `'3f1c…' != 'dddd…'` (the container id changed) |
| s2 `stop_db` always removes the container | a | `FAILED (failures=1)` | 217: `'' != '25b8…'` |
| s3 seal without `ALLOW_CONNECTIONS false` | b | `FAILED (failures=1)` | 233: `OperationalError not raised` |
| s4 no `pg_database` term | b | `FAILED (failures=1)` | 236: `OperationalError not raised` |
| sc no session-count term | c | `FAILED (failures=1)` | 252: `1 != 0 : a row written into the template after its seal reached the next class` |
| s5 clone only on a rebuild | d | `FAILED (failures=1)` | 268: `1 != 0 : the previous class's row is in the next class's database` |
| s6door no `rolbypassrls` | **e only** (`Ran 4`) | `FAILED (failures=1)` | 281/199: `[(True,)] != [(False,)]` |
| s6m no membership term | f only | `FAILED (failures=1)` | 290/199 |
| s6s no role-setting term | g only | `FAILED (failures=1)` | 299/199: `[(1,)] != [(0,)]` |
| s6r no role term | e and h | `FAILED (failures=2)` | 281, 308 |
| si no `pg_parameter_acl` term | i | `FAILED (failures=1)` | 319/199: `[(True,)] != [(False,)]` |
| s7 no corpus check | j | `FAILED (failures=1)` | 333: `[(1,)] != [(0,)]` |
| s8 no container check | k | `FAILED (errors=1)` | 349: `RuntimeError: psql on template1 failed: … No such container` |
| s9 migrate into `postgres` | l | **FAIL**, as door A5 said | 368: `Tuples differ` (the dumps) |
| sl rebuild line gated on `_SEALED` | l | `FAILED (failures=1)` | 369: `assertRebuilt` |
| sm exit hook removed | m | `FAILED (failures=1)` | 380: `'b9fc…' != ''` |
| sn exit hook unconditional | n | `FAILED (failures=1)` | 394: `'' != '78ec…'` |
| so no `pg_file_settings` term | o | `FAILED (failures=1)` | 409/199: `[(1,)] != [(0,)]` |

- **Against maker 4752's predictions:** every outcome landed at the witness 4752 named, with the kind 4752 predicted (σ8 an ERROR, every other σ a FAIL). σ for c, i, m, n and o were not runnable on the prototype, so these runs are their first.
- **No witness changed.** No advisory conflicts with any witness's assertion.

## Runs

**The fifteen.** In the table above.

**Incumbents at `c5653a1c`** (clean). `db_util.py` there is AST-equal to the tip's.

| module | summary | wall |
|---|---|---|
| `test_suite_integrity` | `Ran 6 tests in 37.540s` `OK` | 37.7 s |
| `test_gate_shards` | `Ran 15 tests in 4.280s` `OK` | 4.4 s |
| `test_fictional_register` | `Ran 13 tests in 11.704s` `OK` | 11.8 s |
| `test_pii` | `Ran 14 tests in 17.725s` `OK` | 18.3 s |
| `test_stranger` | `Ran 34 tests in 4.932s` `OK` | 5.0 s |
| `test_tenancy_guard` (added SQL; cluster catalogs only) | `Ran 11 tests in 18.007s` `OK` | 18.5 s |
| `test_archmap` | `Ran 13 tests in 5.280s` `OK` | 5.4 s |

**At `fd31329c`:** `test_stranger` `Ran 34 tests in 4.689s` `OK`.

**Risk set, uncommitted, one process** (`test_stranger`, `test_access_matrix`, `test_process_export`, `test_migration_release`, `test_store_hold_upgrade`, `test_worker_seams`, `test_rls_probe`): `Ran 84 tests in 220.479s` `OK`. It printed two rebuild lines. The `docker restart` in `test_worker_seams` caused none.

**The whole tree.** Each of the runner's six shards ran as ONE `unittest` process, one after another, worker 4797, at `c5653a1c`, clean, under load 6–18.
- The partition is the runner's own `partition()`, imported and never run.
- The census is mine: 154 modules and 2,925 tests by the loader. **113 modules call `start_db` by syntax tree (166 call sites)**, and journeys 3–5 build through `LivingLoop`'s borrowed `setUpClass`.

| shard | modules | summary | wall | rebuild lines printed |
|---|---|---|---|---|
| 1 | 26 | `Ran 436 tests in 380.790s` `OK` | 382.0 s | 1 ("no template sealed by this process", after `test_migration_release`) |
| 2 | 26 | `Ran 523 tests in 244.500s` `OK` | 245.7 s | 0 (`test_worker_seams`' restart/stop/start kept the template) |
| 3 | 26 | `Ran 658 tests in 237.030s` `OK` | 238.2 s | 1 (after `test_process_export`'s fresh cluster) |
| 4 | 26 | `Ran 383 tests in 429.928s` `OK` | 432.0 s | 2 visible (the witness module; the rest are captured by its `redirect_stderr`) |
| 5 | 25 | `Ran 484 tests in 161.469s` `OK` | 162.7 s | 2 ("corpus differs", in and out of `test_store_hold_upgrade`'s patch) |
| 6 | 25 | `Ran 441 tests in 529.715s` `OK` | 531.3 s | 0 |

- The test counts sum to 2,925, equal to the census.
- **Every `start_db` module, with its loader test count**, all inside the OK shards above:
  - **shard 1:** cascade_wire 11, confession 53, console_approve 11, console_instruction 12, console_quarantine 25, criteria_declared 24, deflection_channel 12, epoch_hold 10, governed_handoff_races 57, journey_1_member_reports 1, ledger_as_recorded 4, notify_dispatch 17, pii 14, proof_merkle 1, reason_visible 22, restore_reach 16, schema_immutability 5, session 18, stale_clock 21, tenant_coherence 6, walking_skeleton 5;
  - **shard 2:** api 23, beat_watch 17, channel_suppressions 13, console_ledger 9, console_reject 14, delivery_receipt_matrix 13, graph_release 22, journey_2_operator_accepts 1, lifecycle 35, notify_token 20, policy_floors 5, proof_verify 19, reassess 4, revoked_during_hold 7, session_oidc 40, terminal_organ 28, understand 42, worker_seams 19, workorder 76;
  - **shard 3:** appeal_permanence 9, campus_window 6, console_dispatch 23, criteria_expand 27, disposition_preflight 6, freeze 13, health_seam 31, living_candidate 23, model_routing 17, pipeline 82, process_export 1, provider 12, rls_probe 5, send_classes 1, stop_during_hold 7, third_party_verifier 26, verification 20, writer_order 12;
  - **shard 4:** console 54, console_escalations 16, console_notices 12, console_text_boundary 8, criteria_people 23, full_loop_rehearsal 1, human_act_actor 10, living_loop 20, notice_page 23, prompts 42, provider_health 5, route 29, send_deferral 6, sms_help 4, store_hold_api 4, walk_front 4, zero_leak_template 15;
  - **shard 5:** assignment 28, console_freeze 15, corpus 53, criteria_seal 34, damper 57, intake 17, notice_templates 47, overlay_release 11, proof_chain 1, q34_q35 2, route_properties 26, send_policy 10, sms_inbound 13, store_hold_upgrade 1, taxonomy 8, triage 19, walk_join 1;
  - **shard 6:** access_matrix 6, assignment_words 5, cascade_cancel 20, consent_carveout 2, console_holds 25, console_posture 11, correction 7, drain_worker 14, governed_handoff 91, intake_interstitial 4, memberships 13, notify_compose 21, paging 12, proof_export 2, replay 11, send_worker 20, spend 11, store_terminal_holds 21, tenancy_guard 11, triage_exits 36, walked_reach 7.
- **No test's outcome changed** except the fifteen witnesses, which went from red at the base to green. The other 2,910 passed. Every E\* module ran green on clones: journeys 1–5, `test_living_loop`, `test_third_party_verifier`, `test_terminal_organ`, `test_lifecycle` and `test_console_text_boundary`.

**Build cost against the 1,800 s cap.**
- The slowest shard is **531.3 s** (shard 6). Shard 4, which holds the witness module, measured **432.0 s**.
- The plan's projection at b = 17.0 on main was 422.0 / 354.8 / 358.1 / 220.4 / 247.5 / 615.5 s, before the witness module.
- The plan's recorded walls at `276fde73` were 904.1 / 737.4 / 673.8 / 553.0 / 596.1 / 1,214.5 s. That was a concurrent oracle run, a different condition: those numbers are the plan's, not my measurement.
- My walls are serial single-shard runs on one machine. They are not an oracle's six concurrent shards, and not CI.

**Other checks:**
- `python3 -B …/tools/archmap.py --check` at `fd31329c`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (rc 0). No map commit was needed.
- **The partition:**
  - `aec4670b` (its `packages/spine/tests` extracted to scratch): 153 modules, sizes `[26, 26, 26, 25, 25, 25]`, `check_complete` `[]`;
  - the tip: 154 modules, `[26, 26, 26, 26, 25, 25]`, `[]`;
  - moved 0 of 153; `test_zero_leak_template` is in shard 4 (A3).
- `python3 -B evals/check_landing.py --base aec4670ba83f… --head fd31329c…` (rc 0): `check_landing: ✓ all five checks clean`. Seven commits, seven paths; sealed set untouched; trailers parsed on all seven; person-data clean over 600 added lines.

## Instruments

**No census anchor or pinned set moved.** One bound file was re-bound, under ruling 123.

**The refusal, recorded first:**
- **First move** (old contract, the new bytes `40d08f2a…`, before the digest moved, 03:16 IST): `check_source: Refused: source differs from reviewed contract: packages/spine/tests/db_util.py`. After the move: `check_source: PASS, 14 files bound`.
- **Second move** (`81827d4c`'s contract over the comment-amended bytes, 04:21 IST): `Refused: source differs from reviewed contract: packages/spine/tests/db_util.py`. After the move: `PASS, 14 files bound`.
- **Planted roots** at both tips with `aec4670b`'s contract written over: `REFUSED — source differs from reviewed contract: packages/spine/tests/db_util.py`. With the tip's own contract: `PASS, 14 files bound`.

**The comments-only commit `fd31329c`** has a syntax tree equal to `81827d4c`'s (`ast.dump` compared: `ast equal: True`), and lines 1–49 still `cmp` equal.

**The drafted register entry (ruling 64, with 89 and 123).** The landing enters it; I do not.

> **## NN · 2026-MM-DD — the test fixture gives each class a clone of one sealed, migrated template per worker instead of a fresh container; fifteen witnesses that a clone carries nothing from one class to the next; the named replay re-binds `db_util.py` (U1 maker 4752, U2 maker 4797; rulings 64, 89 and 123)**
>
> - **What changed:**
>   - **`db_util.py` (bound).** Lines 1–49 are byte-identical; the new imports sit below them for that reason.
>     - A process's first `start_db()` builds the container as before, migrates into `spine_template`, seals it (`IS_TEMPLATE true ALLOW_CONNECTIONS false`) and gives the class `postgres` as `CREATE DATABASE … TEMPLATE`. Every later class drops and re-clones `postgres`.
>     - It rebuilds when the container is not the one it sealed, the migration list differs, or the fingerprint moved. The fingerprint covers role oids and attributes, memberships, role settings, parameter privileges, databases, tablespaces, prepared transactions, replication slots, server settings, the settings file, and the template's own session count.
>     - After the process's first build, every rebuild is announced on stderr as `db_util: building the template in <container>: <reason>`.
>     - `stop_db()` drops the clone. `stop_db(cluster=True)` and `start_db(fresh_cluster=True)` are the old paths.
>     - At exit a process removes the worker's container if and only if it built it.
>   - **`test_process_export.py`** (`fresh_cluster=True`) and **`test_migration_release.py`** (`cluster=True`): one keyword each.
>   - **`test_suite_integrity.py`:** the guard's docstring premise restated, in words only.
>   - **`tools/stranger_sources.json`:** `db_util.py`'s one digest, `1fdd84c3…` → `b3c16662…`. Everything else is equal.
>   - **U1:** `test_zero_leak_template.py` (15 tests) and the map.
> - **Why:** the statespec row's 1,800 s cap. Per-class builds were most of each shard's wall (plan 4735 §0.5). This is the program's option (a) (PR-148).
> - **The control that shows it can fail:**
>   - at `aec4670b`'s fixture: `FAILED (failures=12, errors=1)` (maker 4752);
>   - on the prototype: `FAILED (failures=5)`;
>   - at U2's tip: `OK`;
>   - nineteen one-hunk sabotages of U2's `db_util.py`, each red at its named witness. Door 4750's `rolbypassrls` σ reddens exactly one of the four split legs.
> - **What the named replay now proves (A9):** its six required tests run their unchanged bytes on clones of ONE per-process template, built from nothing in a new container (every migration once per process, not once per journey). The replay process removes that container at exit.
> - **What a green oracle shows (A4, A11):**
>   - `run_evals` prints only `✓ pass` for a green `spine-statespec` row. Per-shard walls come from `python3 evals/statespec_shards.py` run as its own command, or from CI's step durations.
>   - Rebuild lines go to the shard child's stderr, land mid-line in the dot stream, and never print in a green oracle. `test_a` is therefore the regression guard against an unstable fingerprint, on Linux too.
> - **Ruling 123 — its five conditions:**
>   1. the ordinary door signs `db_util.py` at U2's head;
>   2. the ruling-123 door answers NO in writing;
>   3. one changed bound file, one digest;
>   4. the refusal recorded first (maker 4797's two pre-move refusals, quoted above);
>   5. this entry, the revert and the digest.
> - **The doors:** [ordinary; ruling 64's bypass door; ruling 123's door].
> - **Disclosed ceilings:**
>   - **Not in the fingerprint, and no witness covers them:** the container's filesystem beyond the settings file; an advisory lock that a leaked backend holds on another database; a leaked child that reconnects; `pg_shdescription` and replication origins. Each is marked `ponytail:` in `db_util.py` with its upgrade path.
>   - **In the fingerprint, but no witness covers them:** `pg_tablespace` and role oids.
>   - **The exit hook** leaves alone a container that another path put under the name. SIGKILL skips the hook; the runner's sweep and the next build reclaim the name.
>   - **Shared identities:** the seed operators' ids and salted hashes, and the migration stamps, are shared by every class of one process (A8). The clone lacks initdb's `COMMENT ON DATABASE postgres`, and its `pg_stat` counters start at zero.
>   - **The sentence "`start_db()` opens with (an unconditional) `docker rm -f`"** is now true of each process's first build only. It stands at:
>     - `evals/statespec_shards.py:49-51` (canon `3_Engineering.md:1564`);
>     - `evals/statespec_shards.py:335` (canon `3_Engineering.md:1850`);
>     - `packages/spine/tests/test_gate_shards.py:739`.
>
>     And `THE_HANDOFF.md` §2.4, `evidence/NEXT_FREE.md:5` and `session/STATE.toml:284` now describe each process's first `start_db()` (A7). The lock's rationale stays true. The sealed and canon sites are his, and none is edited.
> - **Revert:** U2 and U1 in ONE landing, never U1 alone (A10): `git revert --no-edit fd31329c4362ca7a462885d4bab06df5870d13f5 c5653a1c0920941870fee70bd0cf9fca63961c7c 81827d4c9d5f87dd732156132eb7edd403b184ff 91dbcdbfe76759b676ab5ffca2fa967e2a4a7f58 0408001683dc4e1f6f2556d3f77c07f481996595 f4424ff8cfa2f99fbf77a17328bc53be294d9d78 4c2db1fafc2fa27eb4dd8424a8af34573fc7460b`. Each U2 revert restores `db_util.py` and its digest together. No reversal has been run.
> - **Digest:** the next digest after the landing.

## Words and screens

None. The stderr rebuild line is plan §1.2's maintainer text. No member-, operator- or recipient-facing sentence, no screen and no draft mark.

## Departures

1. **Three commits, not the plan's one.**
   - `81827d4c` carries everything that must move together for any commit to be green: the bound file, its digest and the two keyword accommodations.
   - The docstring words are their own commit, `c5653a1c`.
   - `fd31329c` adds the `ponytail:` marks my definition requires and the first commit lacked. It is comments only, with an equal syntax tree, so the digest moved again with its refusal first.
2. **`_BUILT` is replaced by `_OWNED`.** `_OWNED` is the id of the container this process last built, taken from `docker run -d`'s output. One variable now answers both "has this process built before" (the loud line) and "did this process build the live container" (the exit hook).
3. **The sealed fingerprint is read after the first clone, not before it.** `CREATE … TEMPLATE` waits out every migration session, so the template's session count is final when read. Before this change a late stats flush could trigger a false rebuild.
4. **The session count lives inside `_FINGERPRINT`** (the `'z|'` term), not as a fourth element. So it shares the "… moved since the seal" reason.
5. **The plan's "no atexit" is superseded** by the hand's D7, as briefed.
6. **`ponytail:` marks.**
   - One sits on the A1 ceilings. Upgrade paths: a `_FINGERPRINT` term for a catalog; terminating the other client backends before the clone; `fresh_cluster=True` for a class that writes the filesystem; a leaked child reaped by the class that spawned it.
   - One sits on the SIGKILL exit ceiling. Upgrade path: `run_evals` sending TERM before KILL, a canon-embedded block that is his to change.

## For the ledger

No capability row moves (ruling 125). This is an instrument and its witnesses. The register gains the entry above only at the landing of U1 with U2, after its three doors.

## Could not verify

- **CI on Linux:** timings, clone time, fingerprint stability (the sessions statistic among them), the restart path and the CI factor.
- **Not run by me:** the full oracle, `statespec_shards.py` itself, and the named replay (`tools/stranger.py replay --reserved-worker …`). They are the hand's.
- **The whole-tree runs were at `c5653a1c`, not `fd31329c`.** The tip differs only by comments in `db_util.py` (syntax tree equal) and the one contract digest. At `fd31329c` I re-ran the fifteen, all nineteen σ and `test_stranger`.
- **Builds hidden inside the witness module.** I did not count the builds the module captures with `redirect_stderr`. Maker 4752 counts 15 when its `setUpClass` clones.
- **Engine behaviour not provoked:** `DROP … FORCE` against a backend that will not die; a stats reset after an unclean stop, which by reading would cause a loud rebuild, not a leak.
- **The doors' verdicts.** They are not mine to give.

## Closure

- **Worktree:** clean at `fd31329c`; `git status --porcelain` shows 0 lines.
- **Container:** `spine-intake-test-pg-4797` is gone; `docker ps -a --filter name=spine-intake-test-pg-4797 -q | wc -l` → 0.
  - The exit hook removed it, through `_RM`, which carries `-v`. `test_k` removes with `-v` explicitly. So the volume went with each removal.
  - I never touched `spine-scratch-pg` or any other agent's container or process.
- **Scratch:** only under `<S>/4797/`:
  - scripts: `run.py`, `parts.py`, `census.py`, `shards.py`, `sigma_batch.py`;
  - `logs/`, `sigma/`, `sigma-81827d4c/`, `runs.jsonl`, the partition and census JSON, the message files, `register-draft.md`;
  - the extracted trees `aec-tree/`, `planted/`, `planted2/` (fictional data only).

  Outside it there are only the harness's own task-output files.
- **Slip, disclosed:** I ran one command as `cd "$WT" && python3 -B tools/archmap.py --check`, against the wall on `cd` in a chain. It only read files. The evidence runs used absolute paths without `cd`.
- **Harness:** it refused nothing.
  - One of my waiting loops (`b214sslhf`), whose condition was mis-written, was stopped at its background time limit; it ran no test.
  - The session limit cut the run after 04:39:46 IST, as stated at the top.
- **Push:** none. I opened no pull request and made no landing.
