*Saved by the orchestrator from maker 4752 (template-database witnesses)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4752: the witnesses for the per-worker template database (U1 of plan 4735), red first

## Summary

The branch is `claude/test-db-template-witness-4752` in `~/Work/.libration-platform-worktrees/test-db-template-witness-4752`, built on `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. **Nothing was pushed** (the dispatch says do not push), so the pushed branch sha is **none**.

**Commits:**
- `4c2db1fafc2fa27eb4dd8424a8af34573fc7460b`: test: the per-worker template's witnesses, red first — a clone carries nothing from one class to the next (plan 4735 §5 as door 4750 amended it)
- `f4424ff8cfa2f99fbf77a17328bc53be294d9d78`: test: W-2b and W-3 each write a row of their own, so a row one witness leaked cannot turn the next into an ERROR
- `0408001683dc4e1f6f2556d3f77c07f481996595`: chore: ARCHITECTURE_MAP.md regenerated

**Tip:** `04080016`, tree `a519ffb49350d4120e8eb2dc73ce73e4fd7a9c27`.

**What the unit now does:** one new module, `packages/spine/tests/test_zero_leak_template.py` (class `TheTemplateClone`, 14 tests).
- It turns the plan's isolation promise into witnesses. The next class must clone in the same container. Every cluster-wide leftover must force a loud rebuild and be gone. A template that was re-opened, written, or built from another corpus or in a replaced container must never be cloned. A clone must equal a fresh migration except for the values minted while migrating. A process that built the container must leave none behind; a process that did not build it must leave it alone.
- Against today's fixture: `Ran 14 tests in 359.087s` `FAILED (failures=11, errors=1)`, exactly my table of first reds.
- No byte of `db_util.py` or of any incumbent file changed. `db_util.py` is still `1fdd84c38d3f3dd0`.

## Basis

- **Base.** `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, resolved in W2. The worktree was added exactly as the brief names it.
- **Rooting.** Every run went through `<S>/4752/run.py`, as worker 4752 (container `spine-intake-test-pg-4752`, port 10253).
  - The child process ran with `python3 -B -P`, with the worktree inserted into `sys.path` and as its working directory.
  - It printed `db_util module: /Users/deepankerseth/Work/.libration-platform-worktrees/test-db-template-witness-4752/packages/spine/tests/db_util.py`.
  - It recorded the interpreter's own exit status, HEAD, the dirty count, wall time and load averages.
- **Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.
- **Read whole.** Both briefs; the plan (`PLAN.md`); door 4750's report; `THE_HANDOFF.md` §2, §3, §8 and §8.8; `TESTING_DOCTRINE.md`; `STANDING_AUTHORITY.md`; `RULINGS_2026-09-30.md`; the prototype diff (sha256 `da34e09d…`, the same one the door hashed); the door's scratch witnesses and attacks (read as a claim); `db_util.py`; `test_suite_integrity.py`; the runner's docstring and `partition()`; the named parts of `test_gate_shards`, `test_tenancy_guard`, `test_console`, `test_store_hold_upgrade` and `test_access_matrix`.
- **Verified.**
  - The trailer's `6192c2f3` is an ancestor of main and is the last commit that touched `RULINGS_2026-09-30.md`.
  - `partition()` puts any name sorting after `test_writer_order` in shard 4 with 0 of 153 modules moved (the door's claim, re-measured).
  - `test_db_template` would land in shard 1 and move 105; `test_template_clone` would land in shard 6 and move 16.

**Facts of the briefs or the plan found wrong against the bytes:**
1. **Plan §5, σ5** says "the clone statement removed from start_db → red at row absence". Measured (`s5plan_no_clone`): W-3 **ERRORs** at its first read, with `psycopg.errors.UndefinedTable: relation "spine.event_staging_staging_seq_seq" does not exist`, because the class's database is then initdb's empty `postgres`. The sabotage that fails at the named assertion is "the clone runs only after a rebuild" (`s5_clone_only_on_rebuild`: `AssertionError: 1 != 0 : the previous class's row is in the next class's database`).
2. **Plan §5, σ7** says "red at 'present'". Measured: W-5 FAILs at its **first** assertion (line 331, `Lists differ: [(1,)] != [(0,)]`). Without the corpus check, the patched class does not rebuild either, and it gets the full corpus.
3. **The unit brief's A6 parenthetical** reads "today's behaviour for every hand-run, door and replay: nothing is left behind". This is true only for a process whose last class calls `stop_db()`. A process whose last class never does leaves its container today.
   - Measured at base: test_m FAILs with `AssertionError: '1f6d7f0f…' != ''`.
   - The plan's own §1.3 says the same: "the container stays, as today for the 35-plus classes that never stop".
4. **The plan's W-2 would stop witnessing the `pg_database` term once the design gains the template's session count (A1).** The plan re-opens and *writes* without re-sealing, so the session count also moves and would catch it even with σ4. My W-2 re-opens *without connecting*, so only the `pg_database` term sees it. Measured: σ4 reddens W-2's second `assertSealed` (line 234).
5. **The door's A2** says the split "costs about 4 more builds". Four legs replacing one bundled leg is +3; the parameter-privilege leg is +1 more. My count is below.

## What was built

1. **`packages/spine/tests/test_zero_leak_template.py`** (new; 398 lines at the tip; sha256/16 `7c5b4da3bfb84b6d`). It enacts plan §5 as the hand adjudicated it: the plan's first recommendation except for D3 and D7, and advisories A1, A2, A3, A6 and A11.
   - **The header** carries the failure modes, the reason for the name (A3), the not-shard-safe warning, and the three ceilings no witness reaches cheaply (A1): the container's own filesystem; an advisory lock held by a leaked backend on another database; a leaked child process that reconnects.
   - **Tests a–n** are in the table below. Each docstring names its failure mode and its first red at base, or says it is green by construction and names the sabotage that reddens it.
   - **Helpers.**
     - `_row(n)` gives each witness that writes a row its own fictional campus row (`…00000000475{n}`, "Template Witness College {n}").
     - `MINTED` holds the six masked columns, with their sources.
     - `_exec` raises on a non-zero `docker exec`, so two empty dumps can never compare equal.
     - `assertRebuilt` matches the plan's §1.2 line `db_util: building the template in <CONTAINER>: …`, plus the reason text wherever the plan fixes it.
2. **`ARCHITECTURE_MAP.md`** (+2 −1; 1,590 lines; sha256/16 `5cc9b6feca72e805`, was `0ec5d2ddd1226cf0`). It is regenerated by the tool's own command: the count line and the new name.

## The witnesses

The first red at base is from the evidence run on the tip bytes (`7c5b4da3…`, hash equal before and after): `Ran 14 tests in 359.087s` / `FAILED (failures=11, errors=1)`. Two earlier runs gave the same table:
- on bytes `a00fd0db…` (commit 1): `Ran 14 tests in 371.423s`, `FAILED (failures=11, errors=1)`;
- on bytes before two of my edits: `Ran 14 tests in 363.363s`, same verdict.

"Proto" is investigator 4735's prototype, applied to a scratch copy of `db_util.py` and loaded in place of it, with no tree file written. Its rebuild line was set to §1.2's text; its gating on `_SEALED` was kept. At `f4424ff8`: `Ran 14 tests in 211.850s` / `FAILED (failures=4)`. A σ is one hunk applied to that overlay, one process each; every σ file and diff is under `<S>/4752/sigma/`.

| test | witness | first red at base (pasted) | on proto | σ, measured on proto |
|---|---|---|---|---|
| a | W-1: the next class clones in the same container; stop keeps it | FAIL, first `assertEqual`: `'2fb154de…' != '2ae384f5…'` | ok | σ1 always rebuild → FAIL at line 211 (`'341a19b5…' != '2542aadf…'`); σ2 stop removes the container → FAIL at line 215 (`'' != '7fbaf036…'`) |
| b | W-2: a template left open is resealed by a rebuild | FAIL, first `assertSealed`: `'is not currently accepting connections' not found in '… FATAL:  database "spine_template" does not exist'` | ok | σ3 seal without `ALLOW_CONNECTIONS false` → FAIL at line 231 (`OperationalError not raised`); σ4 fingerprint without the `pg_database` term → FAIL at line 234 (same text, second assertion) |
| c | W-2b (A1): re-opened, written, re-sealed; never cloned | FAIL, first `assertSealed` (same text) | **FAIL** `1 != 0 : a row written into the template after its seal reached the next class` | the hunk (the template's session count) is absent from proto; that is its σ |
| d | W-3: a row and a sequence step are gone | **green by construction** | ok | σ5 clone only on rebuild → FAIL `1 != 0`; the plan's σ5 → ERROR `UndefinedTable` |
| e | W-4a: a role attribute alone (`ALTER ROLE spine_console_owner BYPASSRLS`, test_console's exact flip) | FAIL `assertRebuilt`: `Regex didn't match: 'db_util:\ building\ the\ template\ in\ spine\-intake\-test\-pg\-4752:\ .*moved\ since\ the\ seal' not found in ''` | ok | **the door's σ (fingerprint without `rolbypassrls`) → `Ran 4 tests` `FAILED (failures=1)`: e only** (`[(True,)] != [(False,)]`); f, g, h ok |
| f | W-4b: a membership alone (`GRANT spine_console_reader TO spine_app`) | FAIL `assertRebuilt` (same) | ok | σ6m, no membership term → e, f, g, h run, only f fails |
| g | W-4c: a role setting alone (`ALTER ROLE spine_app SET statement_timeout`) | FAIL `assertRebuilt` (same) | ok | σ6s, no settings term → only g fails (`[(1,)] != [(0,)]`) |
| h | W-4d: a new role alone | FAIL `assertRebuilt` (same) | ok | σ6r2, the role term removed → `FAILED (failures=2)`: e and h, the two legs that term alone carries |
| i | A2: a parameter privilege granted to `spine_app` | FAIL `assertRebuilt` (same) | **FAIL** `[(True,)] != [(False,)]` | `pg_parameter_acl` is absent from proto's fingerprint; that is its σ |
| j | W-5: a template from another corpus is never cloned | FAIL `assertRebuilt` (`…the migration corpus differs from the sealed one` not found in `''`) | ok | σ7 no corpus check → FAIL at the first assertion, line 331 |
| k | W-6: a container removed under the process is rebuilt | FAIL `assertRebuilt` (`…the container is not the one this process sealed`) | ok | σ8 no container check → ERROR `RuntimeError: … No such container` (the plan's prediction) |
| l | W-7: a clone equals a fresh migration except the minted values; plus the rebuild after `fresh_cluster` is announced (§1.2's `_BUILT` flag) | **ERROR** `TypeError: start_db() got an unexpected keyword argument 'fresh_cluster'` (the plan's honest first red) | **FAIL** at `assertRebuilt` (proto gates the line on `_SEALED`) | σ9 migrate into `postgres` → FAIL at the dump comparison (`Tuples differ`), as door A5 said |
| m | A6: a process that built the container leaves none behind | FAIL `'1f6d7f0f…' != ''` | **FAIL** (proto has no exit hook) | proto is its σ |
| n | A6: a process that did not build leaves the container untouched | **green by construction** | ok | σ = the exit hook without its "this process built it" condition. **Not runnable on proto, which has no hook:** it is the builder's to run |

The A2 requirement ("after the split the same sabotage must redden exactly one leg") is measured: under the door's σ, e FAILs and f, g and h pass.

**Discarded run, disclosed.** My first sabotage of the role term (`s6r_no_role_term`) removed the `AS x` alias together with the role term, so the fingerprint query itself failed in setUpClass (`Ran 0 tests`, `FAILED (errors=1)`). That was a defect of my σ, not of the witness. It was re-cut as `s6r2`, and its log and diff are kept.

## Runs

(Wall time is the harness's own; load is the 1-minute average, before → after.)

- Base, `test_suite_integrity` with the new module uncommitted: `Ran 6 tests in 34.799s` `OK` (35.0 s; 3.38 → 3.54).
- Base red, pre-edit bytes: `Ran 14 tests in 363.363s` `FAILED (failures=11, errors=1)` (363.5 s; 3.45 → 5.90).
- Base red, commit 1's bytes `a00fd0db…`: `Ran 14 tests in 371.423s` `FAILED (failures=11, errors=1)` (371.6 s; 6.02 → 3.70).
- Base red, tip bytes `7c5b4da3…`: `Ran 14 tests in 359.087s` `FAILED (failures=11, errors=1)` (359.3 s; 3.71 → 4.41).
- Proto, commit 1: `Ran 14 tests in 220.388s` `FAILED (failures=4, errors=1)`. The ERROR was d's `UniqueViolation … tenants_pkey`: c's leaked row sat in the template, which is the defect commit 2 cures.
- Proto, `f4424ff8`, tree clean: `Ran 14 tests in 211.850s` `FAILED (failures=4)` (212.1 s; 3.67 → 4.78).
- The σ runs, every one at head `f4424ff8` with dirty 0 (each run's own summary line and wall):

  | σ | summary | wall |
  |---|---|---|
  | s1 | `Ran 1 test in 48.320s` / `FAILED (failures=1)` | 48.5 s |
  | s2 | `Ran 1 test in 16.613s` / `FAILED (failures=1)` | 16.8 s |
  | s3 | `Ran 1 test in 16.123s` / `FAILED (failures=1)` | 16.3 s |
  | s4 | `Ran 1 test in 16.489s` / `FAILED (failures=1)` | 16.7 s |
  | s5 | `Ran 1 test in 16.228s` / `FAILED (failures=1)` | 16.4 s |
  | s5plan | `Ran 1 test in 16.475s` / `FAILED (errors=1)` | 16.6 s |
  | s6door | `Ran 4 tests in 65.131s` / `FAILED (failures=1)` | 65.3 s |
  | s6m | `Ran 4 tests in 64.850s` / `FAILED (failures=1)` | 65.0 s |
  | s6s | `Ran 4 tests in 64.654s` / `FAILED (failures=1)` | 64.8 s |
  | s6r (malformed) | `Ran 0 tests in 15.706s` / `FAILED (errors=1)` | 15.9 s |
  | s6r2 | `Ran 4 tests in 49.239s` / `FAILED (failures=2)` | 49.5 s |
  | s7 | `Ran 1 test in 15.898s` / `FAILED (failures=1)` | 16.1 s |
  | s8 | `Ran 1 test in 16.190s` / `FAILED (errors=1)` | 16.4 s |
  | s9 | `Ran 1 test in 48.033s` / `FAILED (failures=1)` | 48.2 s |

- At the tip `04080016`, dirty 0, each through the run script:

  | module | summary | wall |
  |---|---|---|
  | `test_gate_shards` | `Ran 15 tests in 4.412s` `OK` | 4.5 s |
  | `test_suite_integrity` | `Ran 6 tests in 33.090s` `OK` | 33.2 s |
  | `test_stranger` | `Ran 34 tests in 4.253s` `OK` | 4.3 s |
  | `test_archmap` | `Ran 13 tests in 4.834s` `OK` | 4.9 s |
  | `test_fictional_register` (reads the index, so it scanned the new file) | `Ran 13 tests in 10.619s` `OK` | 10.7 s |
  | `test_tenancy_guard` (the walls require it for added SQL; its sweeps skip `tests/`) | `Ran 11 tests in 16.535s` `OK` | 16.7 s |

- `python3 -B tools/archmap.py --check` at the tip: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (rc 0). At `f4424ff8`: `ARCHITECTURE_MAP.md differs from regeneration at line 964` (rc 1).
- **Partition** (the runner's `partition()`, imported from the worktree, never run):
  - before: 153 modules, sizes `[26, 26, 26, 25, 25, 25]`;
  - after: 154 modules, sizes `[26, 26, 26, 26, 25, 25]`;
  - the new module is in shard 4, `moved 0 of 153`, and `check_complete` gives `[]`.
- **Build cost (A2's ask).**
  - My module alone at the build is 15 builds: setUpClass 1, b 1, c 1, e–i 5, j 2, k 1, l 2, m 1 (the child), n 1 (the rebuild after the child). In a shard, setUpClass may clone instead, giving 14.
  - The plan's seven would cost 7 plus setUpClass. My additions are +7:
    - the W-4 split, +3: 46–70 s at the plan's and door's b = 15.2–23.18 s;
    - W-2b, +1;
    - the parameter-privilege leg, +1;
    - the exit pair, +2.
  - Measured on proto: 211.9 s for the module with 13 builds (c and i do not rebuild on proto). At the build that is about 212 s + 2 builds, roughly 240–260 s.
  - At base, 23 builds took 359–371 s, about 15.6–16.1 s per build including the time around them.
  - **Projection** (the plan's own table at b = 17.0, not a measurement): shard 4 goes from 220.4 s to about 475 s at main, and from 175.2 s to about 430 s at r17. The slowest shard stays shard 6 (615.5 / 544.0).
- **Sessions probe for the builder** (`<S>/4752/sessions_probe.py`, on proto):
  `{"after_seal": 127, "after_3_refused": 127, "after_3_refused_plus_1_5s": 127, "right_after_1_real_session": 128, "after_reseal": 128, "after_reseal_plus_1_5s": 128, "container_gone": true}`
  - Refused connections do not move `pg_stat_database.sessions`, so my seal assertions cause no false rebuild.
  - A real session's increment is visible at once after it closes, on this macOS Docker.

## Instruments

- **No census anchor, pinned set, bound file or sealed file moved.** `tools/stranger_sources.json` is untouched, `db_util.py` is still `1fdd84c3…`, and `test_stranger` is OK at the tip.
- **The map moved.** `ARCHITECTURE_MAP.md`'s test listing went from `**162 files** … 153 match test*.py` to `**163 files** … 154 match` and gained `- test_zero_leak_template.py`.
  - Measured with the tool's own rule at base and at the tip.
  - The control: `--check` refuses at `f4424ff8` (line 964, rc 1) and passes at `04080016`.
- **Drafted register entry, U1's part.** This is for the hand's landing entry with U2; I do not edit the register.
  > **## NN · 2026-MM-DD — the per-worker template's witnesses: fourteen tests that a clone carries nothing from one class to the next, red first against the container-per-class fixture (U1; rulings 64, 89 and 123)**
  > - **What changed:** new `packages/spine/tests/test_zero_leak_template.py` (`TheTemplateClone`, 14 tests; commits 4c2db1fa and f4424ff8), and `ARCHITECTURE_MAP.md` regenerated (04080016). No existing check changes. No bound or sealed file changes. The runner's `partition()` puts it in shard 4 with 0 of 153 modules moved.
  > - **Why:** investigator 4735's plan §5, as plan door 4750's A1, A2, A3, A6 and A11 amended it. The clone design is safe only if isolation between classes survives.
  > - **The control that shows it can fail:**
  >   - at `aec4670b`: `Ran 14 tests` `FAILED (failures=11, errors=1)`;
  >   - on the plan's prototype: `FAILED (failures=4)` — c, i, l, m, the gaps door 4750 drove;
  >   - fourteen one-hunk sabotages on that prototype, each reddening its named witness; the door's `rolbypassrls` σ reddens exactly one of the four split legs. Diffs and logs are in maker 4752's scratch.
  > - **Disclosed ceilings:**
  >   - the container filesystem, an advisory lock on another database, and a reconnecting leaked child (module header);
  >   - a failing mutating witness can leave its leftover for the next class in the process (the class docstring and the `ponytail:` comment);
  >   - design hunks no witness catches (listed in maker 4752's report).
  > - **Revert:** together with U2's commit, never U1 alone before U2 (door 4750's A10: U1 alone leaves `failures=11, errors=1` on the tree). No reversal has been run.
  > - **Digest:** the next digest after the landing.

## Words and screens

None. No member-, operator- or recipient-facing sentence is rendered. The stderr rebuild line is the plan's §1.2 text for maintainers; the witnesses assert it and do not render it. No screen and no draft mark.

## Departures

1. **Three commits, not one.** My own proto run after commit 1 found cross-talk: c's leaked row made d's identical insert raise `UniqueViolation` (an ERROR in a witness whose own failure mode was absent), and the class docstring claimed that could not happen. History is append-only, so the cure is commit 2, not an amend. The orchestrator may squash at integration.
2. **W-2 was rebuilt, and the plan's W-2 case now lives in W-2b.** The reason is fact 4 in Basis. W-2 now re-opens without connecting; W-2b re-opens, writes and re-seals (A1).
3. **W-7 gained a second assertion**, that the rebuild after `fresh_cluster` is announced (§1.2's `_BUILT` flag, §2's "never silent"). It costs no build and is asserted after the dump comparison, so σ9 and this hunk fail at different lines.
4. **The W-4 legs mutate through the class's own DSN**, as test_console does, not through `template1`. `assertRebuilt` checks the plan's line prefix everywhere, and the reason text only where the plan fixes it (W-4 legs and i: "moved since the seal"; j: corpus; k: container). W-2, W-2b and W-7 check the prefix only, because the reason text of the session-count trigger is the builder's.
5. **The exit witness's child runs one class that never calls `stop_db()`**, so the witness is red at base. The suite's idiom with `stop_db` registered would be green at base.
6. **Every test opens with its own class start**, which costs base runs more builds and the build only clones.
7. **`ponytail:` (one, above `assertLeftoverGone`).** Ceiling: a mutating witness that fails leaves its mutation for the next class in the process; the verdict is red either way. Upgrade path: a restore in cleanup, if a red run needs to be easier to read.

## For the ledger

- No capability-ledger row moves: this is an instrument's witnesses, and no capability lands (ruling 125).
- The register gains the entry above only at the landing of U1 with U2, under rulings 64 and 123 with their doors.
- No `evidence/NEXT_FREE` change is mine.

## For the builder's brief (what each witness forces; the σ it must run once green)

- **a — the clone path and `stop_db`.** A clone is taken when nothing moved, and `stop_db` drops only the clone: σ1 and σ2.
- **b — the seal and the `pg_database` term.** `ALLOW_CONNECTIONS false` in the seal, and the `pg_database` term in the fingerprint: σ3 and σ4.
- **c — the template's session count in the sealed triple (A1).** σ: that element removed. The probe says refused attempts do not count and the increment is visible at once, so no sleep is needed.
- **d — the clone replaces the database.** σ5 (clone only on rebuild).
- **e–h — the fingerprint's role, membership and role-setting terms, `rolbypassrls` included.** σ6door, σ6m, σ6s, σ6r2.
- **i — `pg_parameter_acl` in the fingerprint.** σ: that term removed.
- **j — the corpus digest.** σ7.
- **k — the live container id.** σ8 (ERROR).
- **l — three hunks.** `_migrate(("-d", TEMPLATE))`: σ9. The `fresh_cluster` keyword. The `_BUILT` gating: σ = gate on `_SEALED`, which is proto's gating.
- **m — the exit hook.** σ: the hook removed.
- **n — the hook's "built by this process" condition.** σ: unconditional removal.
- **Constraint:** the rebuild line must go to `sys.stderr` as read at call time (the witnesses capture it with `redirect_stderr`).

**Design hunks no witness catches:**
- **`pg_tablespace` in the fingerprint.** No witness. It would need a directory in the container and one build.
- **Role object ids.** No cheap witness: the engine refuses to drop migration roles with dependents (door A9).
- **`pg_file_settings` (`ALTER SYSTEM` before a reload).** No witness. A ready construction: `ALTER SYSTEM SET work_mem='7MB'`; the next class asserts `SELECT count(*) FROM pg_file_settings WHERE name='work_mem'` = `[(0,)]` and the rebuild line; one build, about 15–23 s. **It is not written, because the hand listed exactly two A1 witnesses; the orchestrator decides.**
- **The exit hook when another path replaced the container** (test_migration_release's own container under the same name). No witness.
- **`stop_db(cluster=True)` and `start_db(fresh_cluster=True)` at their two callers** are witnessed by those incumbents (test_migration_release, test_process_export), not by this module.
- **SIGKILL skips any exit hook.** That is the runner sweep's ceiling, as today.

## Could not verify

- **CI (Linux).** Timings, and the sessions probe's result on Linux.
- **The green side of the four witnesses the prototype does not implement** (c, i, m, n) and W-7's `_BUILT` assertion. No implementation exists; they are shown red where the hunk is absent, and satisfiable only by reading. Door 4750 measured `sessions` 127 → 129 under A1, which the probe corroborates.
- **σ for n.** Not runnable without an exit hook.
- **The module's wall at the build.** Extrapolated from proto (211.9 s + 2 builds), not measured.
- **The shard-4 projection.** It is the plan's table plus my count, not a run.

## Closure

- **Worktree.** Clean at the tip `0408001683dc4e1f6f2556d3f77c07f481996595`: `git status --porcelain` shows 0 lines.
- **Branch.** `claude/test-db-template-witness-4752`, no upstream, not pushed.
- **Revert command:**
  `git revert --no-edit 0408001683dc4e1f6f2556d3f77c07f481996595 f4424ff8cfa2f99fbf77a17328bc53be294d9d78 4c2db1fafc2fa27eb4dd8424a8af34573fc7460b`
  (with U2's revert, per door A10).
- **Files changed vs base:**
  - `packages/spine/tests/test_zero_leak_template.py`: +398 −0, 398 lines, sha256/16 `7c5b4da3bfb84b6d`.
  - `ARCHITECTURE_MAP.md`: +2 −1, 1,590 lines, sha256/16 `5cc9b6feca72e805`.
- **Container.** `spine-intake-test-pg-4752` is gone: `docker ps -a --filter name=spine-intake-test-pg-4752 -q | wc -l` → 0. Every removal went through `docker rm -f -v`, via db_util's `_RM` or test_k's explicit `-v`, so its volume went with it. I touched no other container.
- **Scratch.** Only under `<S>/4752/`: the run script, `make_overlay.py`, `proto/` (the overlay), `sigma/` (14 σ sources, diffs and logs), `sessions_probe.py`, `parts.py`, the logs, `runs.jsonl` and the message files. Outside it, only the harness's own task-output files.
- **Harness.** It refused nothing.
- **Clock.** Last `date` read 22:18:18 IST.
