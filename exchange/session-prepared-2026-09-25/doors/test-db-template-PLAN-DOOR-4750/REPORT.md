*Saved by the orchestrator from door 4750 (plan door on the test-database template)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4750: the PLAN door on investigator 4735's per-worker template-database plan

## Basis

- **Who I am.** DOOR 4750, a PLAN door (Claude Opus 5.5). My definition pins extra-high effort. The founder asked for high. I ran as defined.
- **Independence.** I made none of this: not the plan, not its prototype, not its measurements. I spawned no agent, committed nothing, pushed nothing, used no `gh` and no network.
- **What I judged.**
  - The plan: C `exchange/session-prepared-2026-09-25/investigations/test-db-template-PLAN-INV-4735/PLAN.md`. It is 558 lines, sha256/16 `2c21ef6363ecf699`.
    - When I read it at about 18:27 IST it was untracked in C.
    - C's HEAD then moved from `6f5db3c3` to `907ca685` (18:29), which commits the file. It shows no change since.
  - The tips: `origin/main` `aec4670ba83f7613a85f83a33628e2034ffa5c3e` and r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`.
    - The planner read r17 at `9133c95e`. The range `9133c95e..d3c31be4` changes only `ARCHITECTURE.md` and `web/src/console/Holds.test.tsx`. Nothing the plan rests on moved.
- **Read whole, in the brief's order:**
  - both of my briefs;
  - `THE_HANDOFF.md` §2, §3, §4.7 and §8 (with §8.8);
  - `TESTING_DOCTRINE.md` whole;
  - `STANDING_AUTHORITY.md` rules 19, 27–38 and the 2026-09-24 entries (64, 89, 95);
  - `CHECKER_CHANGES.md` entries 1–24, with the ruling-123 precedents 14 and 23 in full;
  - `RULINGS_2026-09-30.md` whole (123, 142);
  - the planner's two briefs, then the plan;
  - `prototype.diff`, `measure.py`, `runset.py` and `project.py`;
  - PROGRAM-PHASE-1 Part D;
  - `db_util.py` and `tools/stranger.py` whole;
  - the sealed runner's docstring, `partition`, lock, sweep and summary code, and `run_evals.py`'s row printing;
  - the named parts of `test_gate_shards`, `test_suite_integrity`, `test_worker_seams`, `test_process_export`, `test_migration_release`, `test_store_hold_upgrade` and `test_stranger`.
- **Where I ran.**
  - Worktree: `<S>/4750/wt`, detached at main. I applied `prototype.diff` (sha256 `da34e09d…`) there only, never committed it, and removed the worktree.
  - Database: worker 4750, container `spine-intake-test-pg-4750`, port 10251, one run at a time.
- **What I ran.** My own scratch implementation of W-1…W-7, built exactly as §5 describes, at base and at the prototype; three module slices; the isolation attacks A0–A13; a fresh-versus-clone dump comparison; four sabotages; the incumbent instruments; the ruling-123 refusal on a planted root; and the runner's own `partition()`, imported and never run.
- **Clock.** Start 18:26:55 IST, end 19:12:09 IST, from `date`.
- **Load.** The load-1 average stayed between 1.6 and 4.5 throughout. Other agents' containers were up; I touched none of them.
- **Slip, disclosed.**
  - What happened: my first two witness runs, at 18:39 and at 18:51, used `python3 -m unittest`. That command puts the shell's cwd on `sys.path`, so `packages` was imported from the orchestrator's continuation worktree (at `ac26388c`), not from my scratch worktree.
  - What it did to that tree: it read files and wrote nothing. `git status` there shows 0 lines, and no `__pycache__` exists (`PYTHONDONTWRITEBYTECODE=1`).
  - Why the runs are void: `db_util.py` there is byte-identical to main's (`1fdd84c3…`), but its corpus has 125 migrations, not 127.
  - What I did: I discarded both results and re-ran both rooted in my own worktree with `python3 -P`. The re-runs are the only witness results reported here.
- **The harness refused one command:** `sleep 60; cat …` ("Blocked: sleep … use Monitor with an until-loop"). I did not re-issue it in any form, and waited on background-task notices instead.

## Findings, numbered as the charges

**1. Isolation.** It survives for everything the suite actually does. It does not survive four things a test could leave behind that the design neither detects nor names. Driven on the prototype (`attacks.jsonl`):

| attack | fingerprint moved | rebuild | the next class sees |
|---|---|---|---|
| A0: a second `start_db` on an untouched cluster | — | none | clone cost 0.194 s |
| A1: template re-opened (`ALLOW_CONNECTIONS true`), a row inserted, re-sealed | **false** | **none** | **leaked row: 1** |
| A2: `GRANT SET ON PARAMETER log_statement TO spine_app` (a shared catalog) | **false** | **none** | **privilege true (false before)** |
| A3: `ALTER SYSTEM` before a reload | false | none | (the ceiling D5 names) |
| A3: `ALTER SYSTEM` after `pg_reload_conf()` | — | fires | `work_mem` back to 4MB |
| A4: leaked backend on `postgres` with an advisory lock and a LISTEN | — | none | killed by FORCE; 0 locks |
| A5: leaked backend on `template1` holding an advisory lock | false | none | **cluster-wide advisory count: 1** |
| A6: `ALTER DATABASE postgres SET` | — | fires | default |
| A7: probe role left behind | — | fires | role absent |
| A8: `BYPASSRLS` flipped alone | — | fires | false |
| A9: `DROP ROLE spine_app` (a new-OID re-create) | — | — | refused by the engine: "181 objects in database spine_template / 181 objects in database postgres" |
| A10: leaked child that reconnects in a loop | — | none | 1 lock 2 s after the swap (the same hazard as today, by reading) |
| A11: physical replication slot | — | fires | 0 slots |
| A12: `docker restart` | false | none | 127 migrations; template intact |

- **A1:** the planner's §2 says "no test can (the engine refuses)". That is false. Every test holds a superuser DSN. The engine refuses the connection, not the superuser's `ALTER DATABASE`.
- **A5:** the next class's `SELECT count(*) FROM pg_locks WHERE locktype='advisory'` reads 1. That is the exact read at `test_confession.py:1869`, `test_pipeline.py:2557` and `test_journey_4_maintainer_recovers.py:293`.
- **Not in the fingerprint, by reading:** `pg_tablespace`, the container's filesystem (reachable by a superuser through server-side `COPY … TO PROGRAM`), `pg_shdescription` and `pg_replication_origin`.
- **None of these paths is exercised by any test at either tip:** a grep of tests and migrations finds no `ON PARAMETER`, tablespace, `template1` connection, `ALTER SYSTEM` or `COPY … TO '`.
- **Cheap detectors, measured:**
  - `pg_stat_database.sessions` for `spine_template` moved 127 → 129 under A1;
  - `pg_file_settings` answered in 0.008 s and sees `ALTER SYSTEM` before the reload.
  - Neither is in the design (A1 below).
- **Also run on clones, green:**
  - the restart class `StandingWorkerReconnects`, with every class after it (my slice);
  - the `BYPASSRLS` flip-and-restore modules;
  - the patched corpus.

**2. A clone equals a fresh migration.** My own comparison at main (`dumpcmp.json`) used `pg_dump --create`, `pg_dumpall --globals-only` and database-level reads.
- **Measured difference:**
  - The COPY data differs in exactly the plan's six columns: `operators.{operator_id, password_hash, created_at}` (3 rows), `schema_migrations.applied_at` (127), `send_policy.updated_at` (14), `tenants.created_at` (1). The other 72 tables are equal.
  - Globals are equal once the superuser password is masked.
  - `datacl`, `datconnlimit` and per-database settings are equal; parameter ACLs are empty on both sides; sequences are equal.
- **Two differences the plan's dump could not see:**
  - The clone lacks initdb's `COMMENT ON DATABASE postgres`.
  - The clone's `pg_stat_user_tables` insert counters are 0, against 502 fresh.
  - Nothing reads either (grep).
- **The hard half, by reading.**
  - Every `to_jsonb`/`row_to_json` read is a within-class snapshot: `test_governed_handoff_races.py:1863`, `test_disposition_preflight.py:172`, `test_living_candidate.py:230` and the `test_governed_handoff` reads.
  - No product module reads the six columns against a clock.
  - Every `ORDER BY created_at` in the product reads rows made at run time.
  - The replay reuses a CLI verdict only on equal body, CA and head (`stranger_capture.py:383-385`), and bodies carry run-time ids.
  - No test holds a module-level `TestClient` or cache.
  - Not named by the plan: the seed operators' ids are now shared by every class in a process. Process-held state keyed on them therefore stays valid across classes where today it would not. The example is a session token signed with `api/session.py`'s per-process `_EPHEMERAL_SECRET` (`:288-295`). No test carries one across classes.

**3. The seal and the rebuild triggers.**
- A connection to the sealed template is refused (A13: "is not currently accepting connections").
- Every trigger fired where the plan says:
  - container removed → W-6;
  - patched corpus in and out → two rebuild lines in my incumbents run;
  - attribute, role, membership, setting or slot moved → A6, A7, A8, A11.
- The triggers are defeated by A1 (content changed, flag restored) and A2 (a shared catalog outside the fingerprint). Both are false negatives, which means silently shared state.
- No false positive appeared in 10 + 9 + 6 consecutive clones across my runs.

**4. The bound file and ruling 123.**
- **The five conditions.** §8 states them as the ruling's text has them and as register entries 14 and 23 did: ordinary door; the second door's NO in writing; one digest; the refusal first; the register entry, revert and digest. Ruling 64's bypass door is carried separately.
- **The refusal-first step is runnable as written.** On a planted root with the prototype `db_util.py`:
  - main's contract gives `Refused: source differs from reviewed contract: packages/spine/tests/db_util.py`;
  - a contract with the one moved digest gives PASS with 14 files bound, `reviewed_base` and `required_ids` equal.
- **Contract lines.** r17 moves `stranger_sources.json` line 17 (journey 1) and this unit moves line 13, confirmed at `d3c31be4`.
- **Pins.** Lines 1–51 of the prototype's `db_util.py` are byte-identical to main's (`cmp` rc=0). `LegacyIdentityTest` is green and `test_stranger`'s `WORKER` pin passes over the prototype.
- **What the replay proves.** The first build in a process is not today's path: migrations go into `spine_template`, then every journey, the first included, runs on a clone. A stranger's reproduction is therefore from nothing per process (a new container, every migration once), not per journey. The plan's §3 says "on clones" and does not overclaim; the register entry should say it (A9).

**5. Incumbent instruments.**
- Green over the prototype:
  - `test_gate_shards` `Ran 15 tests … OK`;
  - `test_suite_integrity` `Ran 6 tests … OK`;
  - `test_archmap` `Ran 13 tests … OK`;
  - `archmap --check` "byte-equal to regeneration";
  - `test_stranger` `Ran 34 tests … FAILED (errors=44)`, all 44 errors "Refused: … db_util.py" — the intended refusal until the digest moves.
- **The two keyword accommodations and the patched corpus:** `test_access_matrix, test_process_export, test_rls_probe, test_migration_release, test_memberships, test_store_hold_upgrade, test_criteria_declared` in one process: `Ran 68 tests in 134.831s`, `OK`.
- **`test_suite_integrity`'s guard** still guards the right thing. A class that reads without `start_db` inherits the previous class's clone, or finds `postgres` dropped. Its premise now rests on W-3, W-4 and W-7, so the docstring rewording is right.
- **Missed by §0.3:**
  - `test_gate_shards`' own header, which path 6 falsifies (A3);
  - the refusal string at `statespec_shards.py:335` (canon `3_Engineering.md:1850`) and the docstring at `test_gate_shards.py:739` (A7);
  - `test_beat_watch.py:54` passes `db_util.WORKER` to children that never import `db_util`, so it is unaffected.

**6. The witnesses.**
- **At base, rooted in my worktree:** `Ran 7 tests in 168.366s` `FAILED (failures=5, errors=1)`.
  - W-1, W-2, W-4, W-5 and W-6 each fail at the assertion §5 names; W-7 raises `TypeError … 'fresh_cluster'`; W-3 is green by construction.
  - The U1 prediction holds.
- **At the prototype:** `Ran 7 tests in 132.232s` `OK`.
- **Sabotages:**
  - σ4 → W-2 fails at row absence;
  - σ6 → W-4 fails at the snapshot;
  - σ9 → W-7 is a **FAIL**, not the ERROR §8 U2-2 predicts.
- **The failure that matters is not caught.** My own sabotage drops `rolbypassrls` from the fingerprint. Under it, W-4 stays `OK` (`Ran 1 test in 32.791s`), and test_console's exact flip then reaches the next class silently (rebuild line `''`, `rolbypassrls = True`). W-4 bundles four mutations, so it witnesses their union only. A1 and A2 are not witnessed at all. The witnesses I would add are in A2 below.

**7. The measurement.** Seven modules in one process, the restart class among them: `test_tenancy_guard, test_memberships, test_worker_seams, test_confession, test_journey_4_maintainer_recovers, test_notice_page, test_pipeline`. These hold 10 building classes and 202 tests.

| run | result | wall | load-1 mean (min–max) | rebuild lines |
|---|---|---|---|---|
| before (main) | `Ran 202 tests in 282.385s` `OK` | 283.1 s | 2.59 (2.06–4.47) | — |
| after (prototype) | `Ran 202 tests in 145.753s` `OK` | 146.3 s | 2.69 (1.56–4.38) | 0 |

- **Saving:** 136.8 s (48.3%), 9 builds avoided, so **15.2 s per avoided build**, net of clones.
- **Is 42.8% a fair basis?** As a percentage, no: it is the density of building classes in one sample (mine gives 48.3%). The per-shard projection does not use it. It uses builds avoided per shard from the census, times b.
- **b has two independent samples:** 15.2 s at load about 2.6 (mine) and 17.0 s at load 5–14 (the planner's). Running the planner's `project.py` at b = 15.2:
  - slowest shard 680.3 s at main and 608.9 s at r17;
  - the planner's central figures are 615.5 s and 544.0 s.
- **Honest band for the slowest shard: about 615–682 s at main and 544–610 s at r17, plus at least ±36 s run to run.**
  - The in-oracle b is not measured. Six concurrent builds are probably slower than my solo runs, which would make the saving larger and the band conservative.
- The census's 159 building classes I did not re-derive (I verified `start_db(` = 165 in 118 files).

**8. CI.**
- Nothing in the design depends on macOS Docker. The inspect format, `docker exec psql`, `docker restart` persisting the anonymous volume and the `WAL_LOG` clone are the same CLI and engine on Linux. `db_util` uses no tmpfs.
- On this machine a `start_db` issued right after `docker restart -t 1` cloned in 0.23–0.25 s, 3 of 3.
- **Watch on the first CI run:**
  - each shard's "Run the oracle" step duration from the jobs API (doctrine §8.1's definition);
  - W-1 green on Linux. It is the only guard against a fingerprint that is unstable on Linux, because a green oracle does not print the child's rebuild lines (`run_evals.py:281-283`);
  - failing tails naming "being accessed by other users" or "not currently accepting connections".

**9. The sealed runner's docstring.** "Disclosure, not fork" is right.
- Nothing parses the sentence. The §22 manifest hashes unchanged bytes.
- The lock's rationale stays true: each process's first `start_db` still runs `docker rm -f -v`, and after it the container-id trigger ping-pongs.
- The same claim also stands at `statespec_shards.py:335` (the refusal the lock prints, canon `:1850`) and at `test_gate_shards.py:739`. The disclosure lists only `:49-51` (A7).

**10. The cut.**
- Buildable, with A1–A5 applied. U1 and U2 are separable, and the bound bytes and their digest go in one commit.
- The doors are right: ordinary, ruling 64's and ruling 123's.
- Three defects in the done-evidence and the order:
  - U2-6 predicts an output that a green oracle never prints (A4);
  - σ9's kind is wrong (A5);
  - the revert must take U2 and U1 together (A10).

## What a person sees

- **Members, operators and recipients:** nothing.
- **A maintainer or door:**
  - the same test names, counts and verdicts, and faster shards;
  - rebuild lines on the shard child's stderr, which a green oracle never prints;
  - a container left behind after every process (A6).
- **Under D3 as planned:** `test_gate_shards` would start needing Docker and a worker id (A3).

## BLOCKING

**None.**

## Advisory

- **A1. Close or name the fingerprint's blind spots before building (apply before build).**
  - Driven: A1 (template re-opened, written, re-sealed) and A2 (`GRANT SET ON PARAMETER`) each reach the next class with no rebuild.
  - Add to the design:
    - `pg_stat_database.sessions` for `spine_template` in the sealed triple (measured 127 → 129);
    - `pg_parameter_acl`, `pg_tablespace` and the role `oid` in the query;
    - D5's second option, `pg_file_settings` (measured 0.008 s; it sees `ALTER SYSTEM` before the reload).
  - Name in `db_util`'s docstring:
    - the container filesystem, reachable by server-side `COPY … TO PROGRAM`;
    - a leaked `template1` backend's advisory lock seen by cluster-wide `pg_locks` counts (A5);
    - a leaked reconnecting child (A10; the same as today).
  - Strike §2's "no test can (the engine refuses)" and §1.5's unqualified "a class never sees another's role state".
- **A2. Make the witnesses catch silent sharing (apply before build).**
  - Split W-4 into one `start_db` per mutation, each asserting the rebuild line: attribute alone, membership alone, role setting alone, new role alone. It costs about 4 more builds.
  - Add a leg per catalog term from A1, and a W-2b: re-open, write, re-seal, then expect a rebuild.
  - Evidence: my sabotage (the fingerprint without `rolbypassrls`) leaves W-4 `OK` and lets `BYPASSRLS` reach the next class. No E\* test refuses it.
- **A3. Move the witness class, or amend `test_gate_shards`' header (apply before build).**
  - The header says it has fifteen methods and that nothing in it builds a database or can reach the real Docker. W-6 runs `docker rm -f -v` on the worker's container, so a door running this module without a worker id would now destroy worker 0.
  - First choice: a separate module whose name sorts after `test_writer_order` (e.g. `test_writer_template`). The runner's `partition()` puts it in shard 4, the lightest at both tips, and it moves 0 modules.
  - Otherwise amend the header in U1's commit (count 22, a mode 12, the shard-safe paragraph carved out).
- **A4. U2 done item 6 predicts output a green oracle never prints (apply before build).**
  - `run_evals` prints only `✓ pass` for a green spine-statespec row. See the green `d3c31be4` capture, lines 10–11, and Part D: "A green row's wall is not printed". So "`153 modules · 2917 tests` … per-shard walls printed" will not appear.
  - Take the walls from `python3 evals/statespec_shards.py` run as its own command (it prints its summary line), and/or from CI's step durations, and say which.
- **A5. σ9's outcome is a FAIL at W-7, not an ERROR (apply before build).**
  - Driven: `FAILED (failures=1)`, the dump `assertEqual`. Correct U2 done item 2.
  - σ4 and σ6 were verified as the plan predicts.
- **A6. D7's evidence is wrong: the container outliving the process is not the status quo.**
  - At the tip every process leaves its container, because `stop_db` drops only the clone. At base, after the same witness class's cleanup, the container was gone.
  - Hand-runs, doors and the named replay will all leave a container (about 80 MiB idle, per the runner's docstring) on a shared 8 GB Docker VM.
  - Re-take D7 knowingly: brief it, or remove the container at exit only when this process built it.
- **A7. Widen §7's disclosure to every site of the sentence.**
  - It should also name `statespec_shards.py:335` (canon `3_Engineering.md:1850`) and `test_gate_shards.py:739`.
  - It should say that `THE_HANDOFF.md` §2.4, `evidence/NEXT_FREE.md:5` and `session/STATE.toml:284` now describe each process's first `start_db`.
- **A8. Name the shared identities in the docstring and W-7's mask rationale.**
  - The seed operators' ids and hashes are shared by every class in a process, so process-held state keyed on them stays valid across classes (session tokens under `_EPHEMERAL_SECRET`).
  - Also name that the clone lacks initdb's `COMMENT ON DATABASE postgres` and starts `pg_stat` counters at zero. No reader today.
- **A9. Say what the replay now proves, in the register entry.**
  - The named replay's journeys all run on clones of one per-process template, built from nothing in a new container.
- **A10. Revert U2 and U1 in one landing.**
  - Reverting U2 alone leaves U1's witnesses red on the tree. Measured at base: `failures=5, errors=1`.
- **A11. Small build notes.**
  - W-1 must compare `_run(…).stdout`, not the `CompletedProcess`.
  - "Lines 1–49 byte-identical" puts `import hashlib`/`import sys` below line 49, as the prototype did. Say so.
  - Rebuild lines land mid-line in unittest's dot stream.
  - §3 should say a rebuild line is invisible in a green oracle, so W-1 is the regression guard.

## Could not verify

- **CI/Linux:** clone and `docker exec` timings, fingerprint stability, the restart path and the CI factor.
- **The in-oracle b** under six concurrent shards.
- **The whole suite on clones.** I ran 7 + 7 modules plus the witnesses; the planner ran 13.
- **The dump comparison at r17.** I compared at main only.
- **The planner's class census.** Its 159/161 building classes and 152 call sites I did not re-derive; I verified the 165 `start_db(` occurrences in 118 files and the three borrowed `setUpClass` lines.
- **Engine behaviour I did not provoke:** `DROP … FORCE` against a backend that will not die, and autovacuum on the template during a clone. There was no failure in any of my clones.
- **Tablespace and `COPY … TO PROGRAM` paths:** established by reading only.

## Closure

- **Container:** `spine-intake-test-pg-4750` removed with its volume (`docker rm -f -v`). `docker ps -a --filter name=spine-intake-test-pg-4750` returns 0 lines. I touched no other container.
- **Processes:** none of mine running (0 matching).
- **Worktree:** `git -C W2 worktree remove --force <S>/4750/wt` rc=0, and `worktree list` shows none of mine. The orchestrator's continuation worktree has 0 status lines.
- **What I wrote:** only under `<S>/4750/` — scripts, `wit/`, `root/` (the planted contract check) and `out/`. The dumps hold fictional seed data only.
- **Refused by the harness:** `sleep 60; cat …`, not re-issued.

SAFE
