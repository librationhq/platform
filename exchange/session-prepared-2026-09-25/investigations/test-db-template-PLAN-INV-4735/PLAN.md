*Saved by the orchestrator from investigator 4735 (the per-worker template database plan)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# PLAN 4735: each class gets a clone of one migrated template database per test worker, instead of a fresh container per class. An instrument change under ruling 64 to a BOUND file under ruling 123.

## Basis

- **Tips I read.**
  - `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`.
  - `claude/r17-integration` = `9133c95ed6c61cc62eb761222c0e4053dec4e817`, resolved in the object store W2.
  - I made two detached worktrees under `<S>/4735/` (`wt` at main, `wt17` at r17). Both are removed (Closure).
  - Records checkout C, read only:
    - `PROGRAM-PHASE-1.md` Part D (`:807-880`) and Part B's formula (`:248`);
    - the captures `oracle-276fde73-20260930/capture.txt` and `oracle-r17-8255e63d-20260930/capture.txt`.
  - Scratchpad model files: `<S>/4681/{model.py, forecast2.py, inv_walls.json, recorded_runs.json}`.
- **Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.
- **What I built to measure.** A scratch prototype of the design in my own detached `wt`. It was a measurement apparatus only: never committed, the worktree removed, its diff kept at `<S>/4735/proto/prototype.diff` (139 lines). The maker builds from this plan, not from that prototype.
- **The harness refused one command.** `sleep 240; cat …` was blocked ("Blocked: sleep … use Monitor with an until-loop"). I did not re-issue it in any form, and waited on the background tasks' completion notices instead.
- **Load.** Every timing below was taken on a shared machine: 10 cores, load averages 4.5–20.4 (recorded per sample). During my "before" sample, another agent's full oracle was running on workers 1, 4 and 6. I never touched those containers.

**What the briefs say that the bytes do not:**
1. The standing brief gives r17's tip as `8255e63d`. It is `9133c95e`; the unit brief is right. `8255e63d` → `9133c95e` changes only `design/console/DESIGN.md` (+1 −1).
2. "each database-backed test class costs about 18–20 s" (standing brief) is a range, not a constant:
   - my measured `start_db()`: mean 23.18 s at main (n=5, 21.03–25.34, load 15.8–20.4) and mean 23.63 s at r17 (n=5, 20.39–27.56, load 14.3–19.8);
   - the lowest recorded single-module run of a one-class, one-test module: 15.17 s (`test_walk_join`, 27 runs, `<S>/4681/recorded_runs.json`);
   - my before/after sample: 17.0 s saved per avoided build.
3. "163 occurrences" (the program) and "165 at main" (the root) are raw text counts. At main, `git grep -c 'start_db('` sums to 165 over 118 files in `packages/spine/tests` (comments and docstrings included). By syntax tree there are **152 call sites in 112 files**. The loader runs **159 classes that execute `start_db`** (161 at r17). §0.4 defines each count.
4. The unit brief suggests "a behaviour reached through an environment variable the existing file already reads". `db_util.py` reads exactly one variable, `SPINE_TEST_WORKER` (`db_util.py:24`). No such lever exists, so that route is **NOT AVAILABLE**.
5. "CI measured about 1.17× local on the first landing" (unit brief): **not established by me**. I have no `gh`.
6. The program says "Exempt the tests that witness … container death or restart". I ran the restart class on clones, and it and every class after it stayed green (§0.5). So I recommend no exemption for it (§6 D2). The migration-application tests need no exemption either: `test_migration_release` runs its own container, and `test_store_hold_upgrade`'s patched corpus is handled by the corpus key.
7. The sealed runner's docstring says "`start_db()` opens with an unconditional `docker rm -f`" (`evals/statespec_shards.py:49-51`, canon-embedded at `3_Engineering.md:1564`). After this unit that is true of template builds only. It is a disclosure, not a fork (§7).

## §0 What exists

### 0.1 The fixture (`packages/spine/tests/db_util.py`, at both tips; sha256 `1fdd84c3…` = its binding at `tools/stranger_sources.json:13`)

- **`WORKER` (`:24`), `CONTAINER` (`:25`), `PORT` (`:26`), `DSN` (`:27`).** `DSN = f"postgresql://postgres:test@127.0.0.1:{PORT}/postgres"`: every test's database is named `postgres`.
- **`MIGRATIONS` (`:29`):** `sorted((REPO / "db" / "migrations").glob("[0-9]*.sql"))`. 127 files at main, 128 at r17. It is read at call time, which is why `test_store_hold_upgrade.py:21` can patch it.
- **`_run` (`:34-36`):** the single subprocess seam. `_RM = ("docker", "rm", "-f", "-v")` (`:49`).
- **`start_db` (`:52-78`):**
  - `_run(*_RM, CONTAINER)`;
  - `docker run -d --name CONTAINER -e POSTGRES_PASSWORD=test -p {PORT}:5432 IMAGE -c max_connections=150` (`:60-63`);
  - a `pg_isready` loop of 60 × 1 s (`:66-72`), then `time.sleep(2)` (`:73`);
  - each migration piped to `docker exec -i CONTAINER psql -U postgres -v ON_ERROR_STOP=1 -q`, which defaults to database `postgres` (`:74-78`).
- **`stop_db` (`:81-82`):** `_run(*_RM, CONTAINER)`.

### 0.2 Who runs it

- **The oracle row.** `evals/run_evals.py:65` `("spine-statespec", "python3 evals/statespec_shards.py")`; cap `timeout=1800` at `:267`. Sealed.
- **The runner** (`evals/statespec_shards.py`, sealed):
  - one `python -m unittest <modules>` process per shard, with `SPINE_TEST_WORKER=k` (`run_shard`, `:347-364`);
  - `partition()` (`:268-282`) deals HEAVY by size first, then the rest alphabetically, round-robin;
  - `sweep()` removes `spine-intake-test-pg-{w}` for the workers this run started (`:396-399`);
  - the lock refuses a second run (`:308-345`).
- **CI** runs one shard per job: `SPINE_SHARDS: 6`, `SPINE_SHARD_INDEX: ${{ matrix.shard }}` (`.github/workflows/ai-code-gates.yml:106-107`).
- **The partition.** Computed with the runner's own `partition()`, it is identical at main, at r17 and at both captured tips (`276fde73`, `8255e63d`): the same 153 module names and the same HEAVY order (`<S>/4735/partitions.json`).

### 0.3 The instruments that read this fixture today (what is witnessed, and by what)

- **`tools/stranger.py::check_source` (`:132-150`)** refuses when a bound file's bytes differ: `raise capture.Refused('source differs from reviewed contract: ' + name)` (`:148-149`). `db_util.py` is bound (`tools/stranger_sources.json:13`).
- **`packages/spine/tests/test_stranger.py:443-456`** parses `db_util.py` and requires a top-level `WORKER = …` assignment whose string constants include `'SPINE_TEST_WORKER'`.
- **`packages/spine/tests/test_gate_shards.py::LegacyIdentityTest` (`:353-394`)** pins worker 0 to `["spine-intake-test-pg", "5501", "postgresql://postgres:test@127.0.0.1:5501/postgres"]` (`:377-380`), and gives each worker its own name and port (`:384-394`).
- **`packages/spine/tests/test_suite_integrity.py::test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE` (`:282-351`)** flags any class that reads `DSN`/`TENANT`/`connect` without a call whose attribute or name is `start_db`. Its docstring's premise (`:296-300`): "`start_db()` opens with `docker rm -f -v` and re-applies all 88 migrations. The database is DESTROYED between classes, so no row of one module's can ever be seen by another's".
- **`packages/spine/tests/test_worker_seams.py::DatabaseFixtureCleanup` (`:782-840`)** patches `db_util.start_db`/`db_util.stop_db` with zero-argument mocks (`:796-819`) and runs two fixtures' real `setUpClass` for ordering.
- **`packages/spine/tests/test_process_export.py`:**
  - `setUp` patches `db_util._run` to rewrite `-p {PORT}:5432` to `127.0.0.1:{PORT}:5432` (`:56-57`, `:72-85`);
  - it asserts the binding's `HostIp` is `127.0.0.1` (`:58-63`);
  - `_stop_db` asserts "owned database still exists" is false after `stop_db()` (`:87-92`).
- **`packages/spine/tests/test_migration_release.py::setUpClass` (`:103-151`)** calls `stop_db()` at `:114` ("Reset its prior fixture using the same ownership protocol as every start_db() caller"). It then runs its own container under the same name, with `--network none`, tmpfs and trust auth (`:132-139`), and creates and alters its own databases (`:170-171`, `:474`, `:505-507`, `:525`).
- **`packages/spine/tests/test_store_hold_upgrade.py:17-23`** runs `start_db()` under `patch.object(db_util, 'MIGRATIONS', [… if p.name < MIGRATION.name])`.
- **`packages/spine/tests/test_worker_seams.py::StandingWorkerReconnects` (`:515-775`):**
  - terminates every client backend (`:601-604`);
  - `docker restart CONTAINER` (`:613`), `docker stop` (`:731`), and `docker start` in cleanup (`:700`).
- **`db/apply_harness.py`** is outside this unit. It has its own container `spine-scratch-pg` (`:109`), its own `docker run --rm` (`:316`) and its own `session_replication_role` probes (`:841`, `:1041`, `:1554`, `:1616`, `:1639`). It does not import `db_util` (it names `db_util.start_db()` only in a comment at `:328`).

### 0.4 The census, defined and counted

Counted by AST over `packages/spine/tests/*.py` and by `unittest.TestLoader().loadTestsFromName(module)`. The scripts are in `<S>/4735/`: `census.py`, `classcensus.py`, `needs.py`; the outputs are `census-main.json`, `classes-main.json` and `-r17`.

**Call sites** (a `Call` whose function is named `start_db`):
- main: 152 in 112 files, every one with no arguments; 151 in `setUpClass`, 1 in `setUp` (`test_process_export.py:57`).
- r17: 153.

**`stop_db` call sites:**
- main: 66 = 64 in `tearDownClass` + `test_migration_release.py:114` (in `setUpClass`) + `test_process_export.py:89`.
- r17: 67.

**Classes that build** (a class the loader collects whose resolved `setUpClass` or `setUp` reaches `start_db`):
- main: **159** of 327 classes, in 115 of 153 modules, holding 1,872 of 2,910 tests.
- r17: **161** of 330 classes, 115 modules, 1,899 of 2,938 tests (2,938 equals the r17 capture's own total).
- Reconciliation at main: 152 sites − 1 site in `test_notice_templates._CardFixture` (a base the loader never collects) + 3 journeys that borrow `setUpClass = loop.LivingLoop.__dict__["setUpClass"]` (`test_journey_3_recipient_guided.py:219`; journeys 4 and 5 likewise) + 5 `test_notice_templates` subclasses that inherit it = 159.

**Other reaches of a database or a container** (grep, then read):
- docker invoked directly: `test_worker_seams.py:613,700,731`; `test_process_export.py:58-60,90`; `test_migration_release.py` (its own container); `test_gate_shards.py:231` (a decoy `docker` for scratch runs).
- subprocesses given the class's DSN: `test_beat_watch.py:54,125`; `test_governed_handoff_races.py:435,649`.
- `test_health_seam.py:252,457,502`: a port-1 DSN, a deliberate refusal.
- a second cluster: only `test_migration_release` (and `db/apply_harness.py`, which is not a test).
- server settings: only `db_util.py:62` (`max_connections=150`). There is no `max_prepared_transactions`, no `ALTER SYSTEM` and no `pg_reload_conf` anywhere in tests.

**Classes by need** (mutually exclusive; class bodies scanned, the comment false positive at `test_graph_release.py:514` removed by reading). Main (159):

| need | count | classes |
|---|---|---|
| a FRESH CLUSTER: the test witnesses the container itself | 1 | `test_process_export::ProcessExport` |
| a fresh database, but acts on the container (restart, stop, start, terminate every client) | 1 | `test_worker_seams::StandingWorkerReconnects` |
| a fresh database; changes cluster-wide roles and restores them in `finally` | 3 | `test_assignment::AssignmentSchema` (`:572-618`), `test_console::ConsoleReadPathTest` (`:174-194`, `:303/:313`, `:362/:373`, `:1757/:1793`), `test_tenancy_guard::TenancyGuard` (`:349-384`) |
| a fresh database; reads cluster-wide role state | 6 | `test_access_matrix::AccessMatrixTest` (enumerates every non-superuser role, `:143-145`), `test_criteria_declared::DeclaredDependencies` (`:315`), `test_memberships::MembershipsMirror` (`:255`), `test_rls_probe::RowLevelSecurityProbe` (`:286`), `test_graph_release::GraphReleaseTest` (`:518`), `test_store_hold_upgrade::StoreHoldUpgrade` (`:147-151`; also the patched corpus) |
| a fresh database; reads cluster-wide views keyed by pid or query (`pg_locks`, `pg_stat_activity`, advisory, `pg_blocking_pids`) | 13 | Confession; GovernedHandoffCutBFence; the three races classes; MaintainerRecovers; Lifecycle; EmailStopLink; Composition; DegradedLandingTest; WalkedReach; WriterOrder; StoredTerminalHolds |
| a fresh database; sets `session_replication_role` at session level only | 6 | AppealPermanence, SendPostureTest, FreezeEpisodes, GovernedHandoffCutBProofShapes, ImmutableAtRest, TenantCoherenceTest |
| a fresh database, nothing cluster-wide | 129 | the rest |

- r17: 161 (cluster views 14, plain 130; the two new classes are in `test_verification`).
- Outside the 159, unchanged: `test_migration_release::MigrationReleaseTests` (its own container) and `test_worker_seams::DatabaseFixtureCleanup` (mocks).
- **So exactly one class needs a fresh cluster.** Every other class needs a fresh, fully migrated database *with the cluster held at a known state*.

### 0.5 The measurement (worker 4735, `spine-intake-test-pg-4735`, port 10236; `<S>/4735/measure.py`; results in `m-main.json`, `m-r17.json`)

**Costs:**

| | main (127 migrations) | r17 (128) |
|---|---|---|
| `db_util.start_db()` whole, n=5 | 21.03 / 23.00 / 22.89 / 23.65 / 25.34 → **mean 23.18 s** | 20.54 / 20.39 / 26.66 / 27.56 / 23.01 → **mean 23.63 s** |
| its phases, n=1: rm / run / ready / fixed sleep / migrate | 0.29 / 0.37 / 1.17 / 2.00 / **17.15** | 0.34 / 0.44 / 1.23 / 2.00 / **16.93** |
| seal (`ALTER DATABASE … IS_TEMPLATE true ALLOW_CONNECTIONS false`) | 0.12 | 0.09 |
| `CREATE DATABASE postgres TEMPLATE spine_template` (default `WAL_LOG`), n=20, via `docker exec psql` | mean **0.142** (max 0.198) | mean **0.139** (max 0.182) |
| same, `FILE_COPY` | mean 0.327 | mean 0.233 |
| `DROP DATABASE IF EXISTS postgres WITH (FORCE)`, n=20 | mean 0.117 | mean 0.132 |
| drop + create in one `docker exec`, n=20 | mean **0.132** | mean **0.213** (median 0.159) |
| drop + create through psycopg from the host, n=20 | mean 0.106 | mean 0.171 |
| cluster fingerprint query (below), n=1 | 0.132 | 0.093 |
| `docker inspect`, n=20 | mean 0.037 (max 0.051) | — |
| migrated database size | 12,818,111 bytes (fresh = clone = template) | 12,908,223 bytes |

- **The seal holds.** A connection to the sealed template is refused: `FATAL:  database "spine_template" is not currently accepting connections` (both tips).
- **A clone equals a fresh migration except for values minted while migrating.** I compared `pg_dump --no-owner` of a freshly migrated `postgres` with a clone's.
  - main: 11,948 lines, 147 differ; r17: 12,162 lines, 148 differ.
  - Of those, 2 are `pg_dump`'s random `\restrict` key. The rest are exactly these columns, read field by field:
    - `spine.schema_migrations.applied_at` (127 / 128 rows);
    - `spine.send_policy.updated_at` (14);
    - `spine.tenants.created_at` (1);
    - `spine.operators.{operator_id, password_hash, created_at}` (the 3 fictional seed operators: a random UUID, a per-run salted hash, a timestamp).
  - The `--roles-only` dumps are equal once the superuser's salted password hash and the restrict key are masked (6 roles).
  - Any two fresh migrations differ in the same columns. No test reads them against a clock, and no product module under `packages/spine` reads them (`git grep` of the six columns: no hit; a `SELECT *`/`to_jsonb(r)` read is beyond grep, §9). `infra/migrate.py:171-177` compares only `(version, file_sha256)`.
- **Before/after on real modules.** 13 modules in one process, a shard's shape (`<S>/4735/runset.py`; logs in `<S>/4735/runs/`), in this order: `test_console`, `test_access_matrix`, `test_migration_release`, `test_rls_probe`, `test_store_hold_upgrade`, `test_assignment`, `test_process_export`, `test_tenancy_guard`, `test_worker_seams`, `test_notice_templates`, `test_journey_1_member_reports`, `test_journey_3_recipient_guided`, `test_governed_handoff`. That is 33 building classes plus `MigrationReleaseTests`.
  - **before** (main): `Ran 283 tests in 1074.711s`, `OK`; wall 1,075.7 s; load 5.04 → 14.68.
  - **after** (prototype): `Ran 283 tests in 614.499s`, `OK`; wall **615.5 s**; load 12.74 → 4.48.
  - Saving: **460.2 s (42.8%)**, 27 builds avoided (33 → 6 by the state machine), so about **17.0 s per avoided build**, net of clones.
  - The prototype's rebuild line fired exactly twice ("the migration corpus differs from the sealed one"): when `StoreHoldUpgrade` started on its patched corpus, and when the next class needed the full one.
  - No "roles … moved" rebuild fired anywhere. That covers `test_console`'s `BYPASSRLS` flips and restores, `test_access_matrix` right after, three probe roles created and dropped, and `StandingWorkerReconnects`' `docker restart`/`stop`/`start`: the template survived and the classes after it cloned from it green.
- **Projection per shard** (`<S>/4735/project.py`). Each shard's classes are walked in the runner's module order and the loader's alphabetical class order (`unittest/loader.py`: `for name in dir(module)`). Saving = (builds avoided × b) − (clones × c), with c = 0.35 s (drop, create, fingerprint and inspect, above). Builds today → after: main 159 → 11, r17 161 → 11. Per shard 31→2, 24→1, 22→3 (24→3 at r17), 21→1, 24→3, 37→1.

| shard | main measured (`276fde73`: same partition, 2,892 tests; main has 2,910) | b=15.17 | **b=17.0** | b=23.18 | r17 measured (`8255e63d`, 2,938 tests) | b=15.17 | **b=17.0** | b=23.63 |
|---|---|---|---|---|---|---|---|---|
| 1 | 904.1 | 475.0 | 422.0 | 242.7 | 929.3 | 500.2 | 447.1 | 254.9 |
| 2 | 737.4 | 396.9 | 354.8 | 212.7 | 685.6 | 345.1 | 303.0 | 150.5 |
| 3 | 673.8 | 392.9 | 358.1 | 240.7 | 807.2 | 496.7 | 458.3 | 319.0 |
| 4 | 553.0 | 257.0 | 220.4 | 96.8 | 507.9 | 211.9 | 175.2 | 42.7 |
| 5 | 596.1 | 285.9 | 247.5 | 117.7 | 555.3 | 245.1 | 206.7 | 67.5 |
| 6 | **1,214.5** | 681.3 | **615.5** | 393.0 | **1,143.1** | 609.9 | **544.0** | 305.4 |

- The witnesses of §5 add about 7 builds (≈106–165 s) to shard 5, and move no module.
- **The error I cannot remove:**
  1. b inside the oracle run is unknown. The b=23.6 column is implausible (it leaves r17's shard 4 at 42.7 s), so read 15.17–17.0 as the credible band.
  2. The same partition's measured walls vary by at least ±36 s between runs (shard 6: 1,188.2 at `1be34465`, 1,214.5, 1,143.1).
  3. The main baseline was measured at `276fde73`, which has 18 fewer tests than main.
  4. CI's factor is not established.
- **Against the program's forecast** (`<S>/4735/forecast3.py`). This is `forecast2.py` re-run with option (a) applied to its calibrated base, and every wave's additions kept at the program's container-inclusive 18 s per class, so it is an **upper bound**. Slowest shard at b=17.0: base 597.4 s; W1–W11 ≤ 894.5 s; **W12 1,900.1 s** (shard 2). At b=15.17: ≤ 961.0 s through W11; 1,936.7 s at W12.

## §1 The design

### 1.1 The first question: can it be done without touching `db_util.py`?

**Design A: a new module beside it, which modules opt into.** `packages/spine/tests/db_template.py` gets its own `start_db`/`stop_db`, reusing `db_util.CONTAINER/PORT/IMAGE/MIGRATIONS/_run/_RM`. Each opting module's calls are edited.
- **Costs:**
  - About 105 modules edited at about 145 call sites and their `addClassCleanup(db_util.stop_db)` references (105 `db_util.stop_db` attribute uses at main).
  - The 7 bound classes can never opt in without a re-binding: `JourneyOne`, `OperatorAccepts`, `LivingLoop`, `TheStandaloneVerifier`, and journeys 3–5 through `LivingLoop`'s `setUpClass`. So E*'s journeys keep paying a build each.
  - Every such class's `db_util.start_db()` removes the worker's container, so the next opted-in class rebuilds: about 2 builds per bound class.
  - `DatabaseFixtureCleanup` patches `db_util.start_db`. If `ProcessEntryAnchors` opted in, the patch would no longer intercept it and that meta-test would build a real container (edit it, or leave `test_worker_seams` out).
  - It leaves **two ways to start a database**. `test_suite_integrity`'s guard accepts both (it keys on the name `start_db`), so the split is invisible to it.
- **Honesty.** Honest about bound bytes, but it leaves the suite with two fixtures forever, and the primary verdict (E*) on the slower one.

**Design B: change `db_util.start_db`/`stop_db` themselves (first recommendation).**
- **Costs:**
  - One bound file changes, so ruling 123's five conditions apply (ruling 123 is standing: "Applies tonight and to every later bound file", `exchange/RULINGS_2026-09-30.md:17`).
  - Two one-line fixture accommodations: `test_process_export.py:57` and `test_migration_release.py:114`.
  - One docstring correction: `test_suite_integrity.py:296-300`.
  - One digest line: `tools/stranger_sources.json:13`.
- **What it keeps.** One way to start a database. The bound journeys get clones with their bytes untouched. Lines `:1-49` stay byte-identical, so every pin in §0.3 stays true.

**Rejected: an import-time monkeypatch** from an unbound module (for example `packages/spine/__init__.py`) replacing `db_util.start_db`. It would change what a bound file does without changing its bytes, which is exactly what the binding exists to prevent.

**First recommendation B, second A** (§6 D1).

### 1.2 Design B, exactly (all in `packages/spine/tests/db_util.py`)

**Kept byte for byte:** `:1-49`, which covers `IMAGE`, `WORKER`, `CONTAINER`, `PORT`, `DSN`, `REPO`, `MIGRATIONS`, `TENANT`, `_run` and `_RM`.

**The old body split, argv unchanged:**
- `_new_container()` is `:53-73` verbatim (rm, the identical `docker run` argv, the ready loop, `sleep(2)`).
- `_migrate(target=())` is `:74-78`, with `*target` inserted after `"postgres"`. With `target=()` the argv is byte-identical to today's.

**New module-level names:**
- `TEMPLATE = "spine_template"`.
- `_SEALED = None`: a triple of (the `docker inspect --format '{{.Id}} {{.State.Running}}'` output, the corpus digest, the cluster fingerprint) for the template **this process** sealed.
- `_BUILT = False`: whether this process has built one yet.

**Helpers:**
- `_psql(db, *sql)`: `docker exec CONTAINER psql -U postgres -d <db> -v ON_ERROR_STOP=1 -qAt -c …` through `_run`; raises `RuntimeError` with psql's stderr on a non-zero exit.
- `_live()`: the inspect string, or `None`.
- `_corpus()`: sha256 over `name + NUL + bytes + NUL` of the current `MIGRATIONS`, read at call time.
- `_why_rebuild()` returns the first reason that applies, else `None`:
  - "no template sealed by this process";
  - "the container is not the one this process sealed";
  - "the migration corpus differs from the sealed one";
  - "roles, role settings, databases or server settings moved since the seal".

**The fingerprint** (measured stable across every clone of the sample, including through a container restart). One read on `template1`:

```sql
SELECT md5(string_agg(x, E'\n' ORDER BY x)) FROM (
 SELECT 'r|'||rolname||'|'||rolsuper||rolinherit||rolcreaterole||rolcreatedb||rolcanlogin||rolreplication||rolbypassrls||'|'||rolconnlimit||'|'||coalesce(md5(rolpassword),'-')||'|'||coalesce(rolvaliduntil::text,'-') AS x FROM pg_authid
 UNION ALL SELECT 'm|'||r.rolname||'|'||m.rolname||'|'||a.admin_option||a.inherit_option||a.set_option FROM pg_auth_members a JOIN pg_authid r ON r.oid=a.roleid JOIN pg_authid m ON m.oid=a.member
 UNION ALL SELECT 's|'||setdatabase||'|'||coalesce((SELECT rolname FROM pg_authid WHERE oid=setrole),'-')||'|'||array_to_string(setconfig,',') FROM pg_db_role_setting
 UNION ALL SELECT 'd|'||datname||'|'||datistemplate||datallowconn||'|'||datconnlimit||'|'||coalesce(datacl::text,'-') FROM pg_database WHERE datname<>'postgres'
 UNION ALL SELECT 'p|'||gid FROM pg_prepared_xacts UNION ALL SELECT 'l|'||slot_name FROM pg_replication_slots
 UNION ALL SELECT 'g|'||name||'='||setting FROM pg_settings WHERE source NOT IN ('default','override','client','session')) f
```

It is compared only within one container: it differs between containers because `initdb` salts the superuser's hash (measured: main `7a22…` vs r17 `c0f8…`). No hash value is ever printed; the output is the aggregate digest only.

**`start_db(*, fresh_cluster=False)`:**
- `fresh_cluster=True`: set `_SEALED = None` and run the legacy path, `_new_container(); _migrate()`. This is today's behaviour, byte for byte in argv.
- Otherwise:
  1. `reason = _why_rebuild()`.
  2. If there is a reason, rebuild:
     - if `_BUILT`, print `db_util: building the template in {CONTAINER}: {reason}` to `sys.stderr` (flush);
     - `_SEALED = None`;
     - `_new_container()`;
     - `_psql("postgres", "CREATE DATABASE spine_template")`;
     - `_migrate(("-d", TEMPLATE))`;
     - `_psql("template1", "ALTER DATABASE spine_template WITH IS_TEMPLATE true ALLOW_CONNECTIONS false")`;
     - `_SEALED = (_live(), _corpus(), fingerprint)`; `_BUILT = True`.
  3. Then clone: `_psql("template1", "DROP DATABASE IF EXISTS postgres WITH (FORCE)", "CREATE DATABASE postgres TEMPLATE spine_template")`.
- Two `-c` run as two autocommit statements; `ON_ERROR_STOP` never attempts the create after a failed drop. The prototype printed only when `_SEALED` was set; the `_BUILT` flag makes the rebuilds after `fresh_cluster` and after a cluster stop loud as well.

**`stop_db(*, cluster=False)`:**
- If `not cluster` and `_SEALED` is set and `_live()` equals `_SEALED[0]`: `_psql("template1", "DROP DATABASE IF EXISTS postgres WITH (FORCE)")`, and return.
- Otherwise: `_SEALED = None; _run(*_RM, CONTAINER)`, which is today's behaviour.

**What is not added:** no `atexit`, no env toggle, no option beyond the two keywords (one user each: `ProcessExport`, `MigrationReleaseTests`).

### 1.3 States and transitions (per process, per worker)

- **S0 (no template sealed by this process):** at process start, after `fresh_cluster`, after `stop_db(cluster=True)`, or after a legacy removal.
- **S1 (sealed):** container C (id, running) holds `spine_template` from corpus K with cluster state F; `postgres` is this class's clone, or absent.
- **Transitions:**
  - `start_db()` from S0: build, then clone, then S1.
  - `start_db()` from S1 with (C, K, F) unchanged: clone, stay in S1.
  - `start_db()` from S1 with anything changed: a loud rebuild, then clone, then S1.
  - `start_db(fresh_cluster=True)`: S0, a legacy container.
  - `stop_db()` in S1 with the container live: drop the clone, stay in S1.
  - `stop_db()` in any other state, or `stop_db(cluster=True)`: remove the container, then S0.
  - Process exit: the container stays, as today for the 35-plus classes that never stop. The runner's `sweep()` removes workers 1..n (`statespec_shards.py:396-399`), and the next process's first build removes it by name.
- **Locks and waits:**
  - `DROP … WITH (FORCE)` terminates the previous class's backends on `postgres` (PostgreSQL waits a bounded few seconds, then errors "being accessed by other users"; engine behaviour I did not provoke, §9).
  - `CREATE … TEMPLATE` needs no session on the template, which the seal guarantees (measured refusal).
  - Every subprocess carries `_run`'s 120 s timeout (the `docker run` 600 s), unchanged. No new waits.
- **Idempotent:** `DROP IF EXISTS`, `docker rm -f -v`, and the read-only fingerprint.

### 1.4 Every failure, and what it does

- **A class dies mid-test and the process goes on.** The next `start_db` re-clones, and `FORCE` kills the dead class's backends. Any cluster state it left moves the fingerprint, which forces a loud rebuild.
- **The worker process dies** (SIGKILL at the cap). The next process starts in S0 and builds. The orphan container is reclaimed by name, as today (`statespec_shards.py:76-85`).
- **A clone cannot be dropped or created.** `RuntimeError` with psql's message, and the class ERRORs in `setUpClass`/cleanup. No fallback. The next class tries again.
- **The template fails to build.** `RuntimeError("{mig.name} failed: …")` as today, `_SEALED` stays `None`, and the next class tries again.
- **The container is removed, replaced or stopped by another path** (`test_migration_release.py:132`, `:164`; a hand `docker rm`; a stop left behind by a failed cleanup). `_live()` differs, so a loud rebuild. A `docker restart` keeps the id and the running flag, and the template survives it (measured).
- **The corpus changed** (a patched `MIGRATIONS`; a file edited mid-run). A loud rebuild.
- **Two shards on one machine.** Separate containers, ports and templates; the runner's lock is unchanged. Two hand-runs choosing the same worker id destroy each other exactly as today (`statespec_shards.py:55-59`).
- **A developer running one module alone.** Worker 0: the first class builds (today's cost plus about 0.35 s); each further class costs about 0.35 s. The container is left behind, as it is today for classes without `stop_db`.
- **CI on Linux.** The same image and the same code. Linux timings are not measured (§9).
- **Nothing falls back to anything weaker.** The only automatic fallback is a full rebuild, which is today's strength. Every rebuild after the process's first is announced on stderr with its reason.

### 1.5 What is cluster-wide, and the design's answer to each

- **Roles, attributes, memberships.**
  - Migrations create 5 roles (`0015:78`, `0017:51`, `0031:159-160`, `0116:38`) and 4 memberships (`0015:83`, `0031:161-162`, `0116:43`), once, in the template's cluster.
  - Tests create, alter and drop them, always restored in `finally` (§0.4 table).
  - Readers enumerate them (`test_access_matrix.py:143`).
  - Answer: the fingerprint. Any leftover forces a loud rebuild, so a class never sees another's role state (witness W-4).
- **Role settings** (`ALTER ROLE … SET`): none in tests or migrations (`git grep`); in the fingerprint.
- **Database-level attributes** that `CREATE DATABASE` does not copy (`ALTER DATABASE … SET`, `GRANT … ON DATABASE`, `COMMENT ON DATABASE`): none in migrations at either tip (`git grep`). A future one is caught by W-7.
- **`pg_locks`, advisory locks, `pg_stat_activity`.** Locks die with their backends. `FORCE` ends the previous class's backends before the next clone. The template refuses sessions. So a cluster-wide reader, including the queued as-of unit's `pg_locks` read, sees only the running class's backends, as today. `test_worker_seams.py:601-604` terminates every client backend of a cluster in which only its own database has clients.
- **Prepared transactions.** `max_prepared_transactions` is the image default (`db_util.py` passes only `max_connections`). Only `test_migration_release.py:460` prepares, in its own container. In the fingerprint.
- **Server settings.** Same container flags; `pg_settings` in the fingerprint. Ceiling: `ALTER SYSTEM` without a reload is invisible until the reload; no test or migration issues `ALTER SYSTEM` (`git grep`). See §6 D5.
- **Extensions.** `pgcrypto` (`0092:38`) is per-database and copied; no `shared_preload_libraries`.
- **Shared counters** (OIDs, xids). Monotonic and never reused. `0127`'s `xid8` comparisons are equality with the current transaction (`0127:1234`, `:1371-1372`), and the template holds no rows in those columns.
- **Connections.** One container per worker as today. At any moment: the running class's connections, plus one transient maintenance psql only during start/stop. AC-10's 100 concurrent connections stay under `max_connections=150`.
- **Values minted while migrating** (§0.5). Shared by a worker's classes, and older by up to the shard's elapsed time. No reader compares them to a clock (grep).

### 1.6 The doctrine's reading, and how the design meets it

- `exchange/TESTING_DOCTRINE.md` requires nothing of a test database directly. The reading the program cites is the runner's: "This runner READS that intent, applied to a suite, as DATABASE ISOLATION PER PROCESS: no test may ever see another test's rows, so each module builds a PRISTINE database in `setUpClass` and owns it alone … If a future change ever puts two processes on one database, THAT breaks the reading; this does not." (`evals/statespec_shards.py:4-19`)
- E8.8 itself: "exactly one process builds and tests at a time" (`3_Engineering.md:328`).
- **How the design meets it:**
  - There is still one process per container and per database.
  - Each class's database is pristine: equal to a fresh migration except for the named minted values (W-7), with no row or sequence step carried over (W-3).
  - It is owned alone: the template refuses every session (W-2).
  - The design goes beyond "rows": the cluster's role and setting state is held at its seal (W-4).
- The instrument's own witnesses are can-it-fail controls in the sense of `TESTING_DOCTRINE.md` §8.6 (PR-17).

## §2 What the machine may not do

- It never clones from a template it did not build and seal **in this process, in this container, from this corpus, with this cluster state**.
- It never connects to the template after the seal, and no test can (the engine refuses).
- Its only automatic fallback is a full rebuild, never a weaker one, and a rebuild is never silent after the first.
- It never skips a test, changes an assertion, or catches a test's failure. The two keyword paths are explicit requests by the two classes that witness the container itself.
- It names no container but `CONTAINER` and no database but `postgres`, `spine_template` and `template1`. It never touches another worker's container, and removes nothing at process exit.
- It never changes the oracle row, the six-shard partition, a sealed file or canon.
- It never prints a password hash or a key; the fingerprint is a digest of digests.

## §3 What a person sees

- **The maintainer or door running the suite:**
  - the same test names, counts and verdict lines, and faster shards;
  - one new stderr line per rebuild: `db_util: building the template in <container>: <reason>`;
  - a clone or drop failure ERRORs the class, with psql's own message.
- **A door's single-module run:** at most about 0.35–0.4 s more than today for a one-class module (seal 0.09–0.12, clone 0.14, fingerprint 0.09–0.13, inspect 0.04). A multi-class module saves a build per class after the first (`test_governed_handoff`: 15).
- **The stranger's named replay:** the six required tests run their unchanged bytes on clones. The contract binds `db_util.py`'s new digest.
- **Members, operators, recipients:** nothing. No word, no screen, no design door, nothing to seat.

## §4 The paths

A maker may change only:

1. `packages/spine/tests/db_util.py`: the mechanism, §1.2. **BOUND:** ruling 123's five conditions (§8).
2. `tools/stranger_sources.json`: line 13's digest only, set to the new file's sha256. `reviewed_base`, `required_ids` and the other thirteen digests stay unchanged (the entry 23 precedent, `exchange/CHECKER_CHANGES.md:400`).
3. `packages/spine/tests/test_process_export.py:57`: `db_util.start_db()` becomes `db_util.start_db(fresh_cluster=True)`. It witnesses the container's publishing and removal (`:58-63`, `:90-92`).
4. `packages/spine/tests/test_migration_release.py:114`: `stop_db()` becomes `stop_db(cluster=True)`. It must free the name for its own container (`:132`).
5. `packages/spine/tests/test_suite_integrity.py:296-300`: docstring words only. The false premise ("opens with `docker rm -f -v` … DESTROYED between classes") is restated as the clone mechanism, naming its witnesses. The guard's code is unchanged; per PR-164, docstring words are not a checker change.
6. `packages/spine/tests/test_gate_shards.py`: one new class, `TheTemplateClone`, with the witnesses of §5. No existing test changes.

**Nothing else.**
- No migration.
- No `ARCHITECTURE_MAP.md` change: the map lists test files by name (`tools/archmap.py:145-160`) and no file is added.
- The register entry is the hand's at landing (§8).

**Incumbent instruments this unit meets, and the lawful move for each:**
- **`tools/stranger.py::check_source`:** re-binding (path 2), under 123.
- **`test_stranger.py:443-456`:** `WORKER` at `:24` untouched, so no move. Its other tests pass with the re-bound contract. With the old contract they fail: entry 23's `test_stranger FAILED (errors=44)`.
- **`LegacyIdentityTest`:** `:24-27` untouched, so no move.
- **`test_suite_integrity`'s guard:** no code move (every class still calls `start_db`); words only (path 5).
- **`DatabaseFixtureCleanup`:** no move. Both fixtures it drives still call `start_db()` with no argument and register `stop_db`.
- **`test_process_export` / `test_migration_release`:** paths 3 and 4.
- **No anchor moves** (no migration, product change, word or file):
  - `test_migrations` (ENABLE ALWAYS / RLS anchors, `ALLOWED_WEAKENINGS`, `KNOWN_WIDENINGS`, `GLOBAL_TABLES`);
  - `test_tenant_coherence`, `test_rls_probe`;
  - `test_access_matrix` and `test_assignment_words`;
  - `test_console_lexicon` and `design/console/DESIGN.md` §11;
  - `test_human_act_actor`, `test_notice_templates`, `test_statespec`;
  - `test_living_loop` (bound; unchanged bytes);
  - `test_archmap`;
  - `test_capability_ledger` (bound; unchanged).
- **`db/apply_harness.py`:** outside (§0.3), no move.
- **`evals/statespec_shards.py` and `evals/run_evals.py`:** sealed, untouched (§7 disclosure).
- **Bound files:** only `db_util.py` changes; the other 13 are unchanged.
- **The sealed fifteen:** none on the list. **Canon:** none.

## §5 The witnesses, red-first

**0. End to end (first; the primary verdict).**
- *Failure mode:* a clone is not what the journeys' product processes see as a fresh campus, so E* passes or fails on a database a fresh migration would not produce.
- *Construction:* E*'s 200 tests (`TESTING_DOCTRINE.md` §8.9), unchanged bytes, on clones:
  - the full oracle at the U2 tip, which is the orchestrator's run;
  - the named replay, `python3 tools/stranger.py replay --reserved-worker <reserved by the orchestrator> --output <new dir>`. The printed JSON must carry `"evidence_complete": true` (`tools/stranger.py:307-309`); each journey's export is verified by the published verifier in its own process.
- *Base:* green (a regression witness). *Its σ:* σ9 below empties every clone, and every journey ERRORs in `setUpClass`.
- *Seconds added:* none (already in the suite).

**The isolated witnesses** are one class, `TheTemplateClone`, in `packages/spine/tests/test_gate_shards.py`.
- **Placement:** module shard 5 at main and at r17. `partition()` gives: no module moves. A new module `test_db_template`/`test_db_util` would land in shard 1 and move 105 modules; `test_template_database` would land in shard 6 and move 16.
- **Class setup:** `setUpClass` does `cls.addClassCleanup(db_util.stop_db); db_util.start_db()`.
- **Fixtures used:** `db_util.start_db/stop_db/DSN/CONTAINER/MIGRATIONS/_run`, and `psycopg.connect` on `DSN` with the database swapped for `template1` or `spine_template`.
- **Base patterns used:** `unittest.mock.patch.object(db_util, "MIGRATIONS", …)` exactly as `test_store_hold_upgrade.py:21`; `contextlib.redirect_stderr` to read the rebuild line (`print` writes to `sys.stderr` at call time).
- **The fixture row:** `spine.tenants (tenant_id, slug, display_name, synthetic)` = `('00000000-0000-4000-8000-000000004735', 'template-witness', 'Template Witness College', true)`, the shape of `test_store_hold_upgrade.py:27-28`. Columns per the migrated table: `synthetic`/`created_at` have defaults, the rest are nullable.
- **Finiteness:** no skip, no clock override, no trigger disablement, no `session_replication_role`. The only waits are `_new_container`'s existing ready loop (≤ 60 s) and PostgreSQL's own `FORCE` wait.
- **Where "at base" is stated:** it is derived from `db_util.py:52-78`'s bytes, and the maker's red run confirms it.
- **Tests run in name order.**

**W-1 `test_a_the_NEXT_class_CLONES_in_the_SAME_container_and_STOP_keeps_it`**
- *Failure mode:* the mechanism silently rebuilds for every class, or `stop_db` removes the container. The suite pays today's cost and nobody is told.
- *Construction:*
  1. `live1 = _run("docker","inspect","--format","{{.Id}}",CONTAINER)`; `start_db()`; `live2`; `assertEqual(live1, live2)`.
  2. `stop_db()`; assert the id is unchanged, and that `psycopg.connect(DSN)` raises `OperationalError` containing `database "postgres" does not exist`.
  3. `start_db()` again.
- *First red at base:* the `assertEqual`, because base's `start_db` removes and re-runs the container (`:53`, `:60`).
- *σ1:* `_why_rebuild` returns a reason unconditionally → red at the first assertion. *σ2:* `stop_db` without its drop branch → red at the stop leg.
- *Seconds:* about 0.7.

**W-2 `test_b_the_TEMPLATE_is_SEALED_and_a_template_CHANGED_after_the_seal_is_NEVER_cloned`**
- *Failure mode:* a session changes the template, and every later class inherits the change.
- *Construction:*
  1. `start_db()`; assert that connecting to `spine_template` raises `OperationalError` whose text contains `is not currently accepting connections`.
  2. On `template1`: `ALTER DATABASE spine_template WITH ALLOW_CONNECTIONS true`; connect to `spine_template`; insert the fixture row; close.
  3. Under `redirect_stderr`, `start_db()`. Assert the row is absent from the clone, and that stderr names `moved since the seal`.
- *First red at base:* the refusal assertion. At base there is no `spine_template`, so the text is `does not exist`.
- *σ3:* the seal without `ALLOW_CONNECTIONS false` → red at the first assertion. *σ4:* the fingerprint without its `pg_database` part → the altered template is cloned → red at row absence.
- *Seconds:* 1 build.

**W-3 `test_c_a_ROW_and_a_SEQUENCE_step_left_by_one_class_are_GONE_for_the_next`**
- *Failure mode:* the clone step does not replace the class's database, so a class sees the previous class's rows and sequence position. That breaks E8.8's reading.
- *Construction:*
  1. `start_db()`; read `SELECT last_value, is_called FROM spine.event_staging_staging_seq_seq` (a fresh migration gives `(1, false)`, measured).
  2. Insert the fixture row; `SELECT nextval('spine.event_staging_staging_seq_seq')`.
  3. `start_db()`; assert the row is absent, and that the sequence reads as in step 1.
- *At base:* **green by construction.** Base destroys the container, which satisfies it; I say so rather than invent a red. Its tooth is *σ5*: the clone statement removed from `start_db` → red at row absence.
- *Seconds:* about 0.4.

**W-4 `test_d_a_ROLE_a_MEMBERSHIP_an_ATTRIBUTE_and_a_ROLE_SETTING_left_by_one_class_are_GONE_for_the_next`**
- *Failure mode:* cluster-wide role state left by one class (a `finally` that did not run in `test_console`, `test_assignment` or `test_tenancy_guard`) reaches the next. `test_access_matrix.py:143` counts every role.
- *Construction:*
  1. `start_db()`. Snapshot on `template1`: `test_access_matrix`'s own role query plus `rolbypassrls`, the membership pairs by name, and `SELECT count(*) FROM pg_db_role_setting`.
  2. `CREATE ROLE template_witness_role NOLOGIN; GRANT spine_app TO template_witness_role; ALTER ROLE spine_console_owner BYPASSRLS; ALTER ROLE spine_app SET statement_timeout = '5s'`.
  3. Under `redirect_stderr`, `start_db()`. Assert the snapshot equals the first, then that stderr names `moved since the seal`.
- *First red at base:* the stderr assertion. The snapshot holds at base because the container is destroyed.
- *σ6:* `_why_rebuild` without the fingerprint comparison → red at the snapshot.
- *Seconds:* 1 build.

**W-5 `test_e_a_template_built_from_ANOTHER_corpus_is_NEVER_cloned`**
- *Failure mode:* a template sealed from a patched corpus (as `test_store_hold_upgrade.py:21-23` builds) is cloned for the next class, which then runs without the newest migration.
- *Construction:*
  1. Under `patch.object(db_util, "MIGRATIONS", db_util.MIGRATIONS[:-1])`: `start_db()`; assert version `MIGRATIONS[-1].name[:4]` is absent from `spine.schema_migrations`.
  2. Unpatched, under `redirect_stderr`: `start_db()`; assert it is present; assert stderr names `the migration corpus differs from the sealed one`.
- *First red at base:* the stderr assertion.
- *σ7:* the corpus comparison removed → red at "present".
- *Seconds:* 2 builds.

**W-6 `test_f_a_container_REMOVED_under_the_process_is_REBUILT_not_cloned_into`**
- *Failure mode:* another path removes or replaces the container (`test_migration_release.py:164`; a hand `docker rm`), and the next class clones into a container that holds no sealed template.
- *Construction:*
  1. `start_db()`; `subprocess.run(["docker","rm","-f","-v", db_util.CONTAINER])`, the foreign path rather than `stop_db`.
  2. Under `redirect_stderr`: `start_db()`; assert `DSN` connects and `spine.schema_migrations` holds `len(MIGRATIONS)` rows; assert stderr names `the container is not the one this process sealed`.
- *First red at base:* the stderr assertion.
- *σ8:* the live-container comparison removed → `start_db` raises `RuntimeError` (ERROR).
- *Seconds:* 1 build.

**W-7 `test_g_a_CLONE_EQUALS_a_FRESH_MIGRATION_but_for_the_values_minted_while_migrating`**
- *Failure mode:* the clone differs from a fresh migration, through a database-level attribute `CREATE DATABASE` does not copy or a template built into the wrong database. Every class then tests a schema the product never runs on.
- *Construction:*
  1. `start_db(fresh_cluster=True)`. Take `docker exec CONTAINER pg_dump -U postgres --no-owner -d postgres` and `pg_dumpall -U postgres --roles-only`. On `template1`, read `datacl, datconnlimit` of `postgres` and its `pg_db_role_setting` row.
  2. `start_db()`; the same reads.
  3. Normalize both. Drop the `\restrict`/`\unrestrict` lines; mask the superuser's `PASSWORD '…'`. In the COPY blocks, mask exactly `spine.operators.{operator_id, password_hash, created_at}`, `spine.schema_migrations.applied_at`, `spine.send_policy.updated_at` and `spine.tenants.created_at`, the list measured at both tips.
  4. `assertEqual` both dumps and the database-level reads.
- *First red at base:* ERROR, `TypeError` on `fresh_cluster` (`:52` takes no argument).
- *σ9:* `_migrate(("-d", TEMPLATE))` becomes `_migrate()`. The migrations land in initdb's `postgres`, which the clone step drops, so the template is empty → red.
- A future migration that mints another value at migration time turns W-7 red. That is loud and correct: the column is added to the mask with its evidence.
- *Seconds:* 2 builds + 2 dumps (dump time not measured separately).

**Totals and the doctrine's S2.**
- About 7 builds plus about 10 clones: ≈ 106–165 s added to shard 5, whose projection is 118–286 s at main.
- `test_gate_shards` goes from 15 tests to 22.
- **S2 (doctrine §1).** σ5 and σ9 are also refused by E* (every database-backed test breaks). σ1–σ4 and σ6–σ8 are refused by nothing else; σ7 only partition-dependently, after `test_store_hold_upgrade` in the same shard. These witnesses are the instrument's own can-it-fail controls, KEEP under §8.6 (PR-17).

## §6 Decisions for the orchestrator

- **D1. A or B** (§1.1). *Evidence:* B changes 1 bound file plus 4 small edits. A edits about 105 modules, leaves 7 bound classes on containers (about 2 builds each) and leaves two fixtures. **First B; second A.**
- **D2. `StandingWorkerReconnects`: clone or fresh cluster.**
  - *Evidence:* on clones, its restart/stop/start ran green; the template survived; no rebuild fired; the classes after it cloned green (§0.5).
  - **First: clone, no edit.** Second: `start_db(fresh_cluster=True)`. That costs a build plus a rebuild, and forces an edit to `DatabaseFixtureCleanup`'s zero-argument `start` mock (`test_worker_seams.py:796-799`).
- **D3. Witness home.** **First `test_gate_shards.py`** (moves 0 modules, and already pins `db_util`'s identity). Second, a new module named after checking `partition()`.
- **D4. Clone operations through `docker exec psql`** (0.13–0.21 s) or psycopg from the host (0.11–0.17 s). **First `docker exec`:** `_run` stays the single seam `test_process_export.py:56` patches, and `db_util` opens no host-side connection. Second psycopg.
- **D5. Fingerprint scope.** **First, exactly the measured query**, with the `ALTER SYSTEM`-without-reload ceiling named. Second, add `pg_file_settings` (unmeasured).
- **D6. `stop_db` in S1.** **First: drop the clone eagerly,** so a class's leftover backends end at its own end and "your database is gone after stop" holds as today. Second: no-op until the next `start_db`.
- **D7. Container at process exit.** **First: leave it** (the status quo; the sweep and the next build reclaim it by name). Second: `atexit` removal.
- **D8. Clone strategy.** **First: the default `WAL_LOG`** (0.139–0.142 s; name no strategy). Second: `FILE_COPY` (0.233–0.327 s).
- **D9. Content guard.** **First: structural** (the seal, the fingerprint and W-7). Second: a per-clone `pg_dump` digest, about 159 dumps a run, unmeasured.
- **D10. Done-evidence for the whole suite.** **First: the orchestrator's full oracle** at main and at the U2 tip; the runner prints per-shard walls and counts. Second: the maker runs each shard's module list as one process under its own worker id (never 1–6) before and after. That is 12 serial runs of about 77 + 30 minutes.

## §7 Forks for the founder

**None required.**
- Ruling 64 makes the instrument change the hand's. Ruling 123 makes the re-binding the hand's, "and to every later bound file".
- No word to seat, no provisional number, no canon cell. Nothing waits on him; everything can be built.

**Disclosures for his digest:**
1. **Option (b)** (`SPINE_SHARDS` 6→8, the matrix, and `HEAVY` in sealed files; his act) is **not asked now**. The measured and projected slowest local shard with (a) is 544–682 s (central 615.5 s at main), under the 1,200 s line.
   - The forecast upper bound with (a) stays ≤ 894.5–961.0 s through W11 and reaches 1,900.1–1,936.7 s at the lumped W12 in one shard.
   - Ask him only if a measured local slowest shard after landing approaches 1,200 s, or if CI's first measured factor reaches 1.25 at a wall that would cross the cap.
   - The free lever first: name each new module against `partition()` (Part D's "Also free").
2. **The sealed runner's docstring.** `statespec_shards.py:49-51` (canon-embedded) says `start_db()` "opens with an unconditional `docker rm -f`". After this unit that is true of every template build, not every class. The lock's rationale stays true: two runs would still destroy each other's templates. No edit is needed for correctness; if he wants the text current, it is his act on a sealed file.

## §8 The cut

**U1 — the witness maker** (not U2's maker).
- *Makes:* `TheTemplateClone` in `test_gate_shards.py` (§5 W-1…W-7), on a branch from main, committed red.
- *Done:*
  - `SPINE_TEST_WORKER=<own id> python3 -m unittest packages.spine.tests.test_gate_shards` gives `Ran 22 tests`, and expected (from `db_util.py:52-78`) `FAILED (failures=5, errors=1)`: W-1, W-2, W-4, W-5 and W-6 FAIL at their named first-red assertions; W-7 ERRORs; W-3 passes, stated as green by construction.
  - The 15 existing tests pass.

**U2 — the builder.**
- *Makes:* paths 1–5, in **one commit**, so `check_source` never sees the bytes without their digest.
- *Done:*
  1. `test_gate_shards`: `Ran 22 tests … OK`.
  2. σ1–σ9, each applied alone in a scratch copy: the named witness red (FAIL, or ERROR for σ8 and σ9), each run line recorded.
  3. This plan's 13-module risk set in one process under the maker's worker id, before and after: `Ran 283 tests`, `OK` both times, walls and load averages recorded. Mine were 1,075.7 → 615.5 s.
  4. `python3 -m unittest packages.spine.tests.test_stranger`: `OK`.
  5. **The refusal, recorded first:** on a planted scratch root at U2's tip with main's `tools/stranger_sources.json` written over, `check_source()` raises `Refused: source differs from reviewed contract: packages/spine/tests/db_util.py`. With U2's own contract it returns.
  6. The orchestrator's full oracle at U2's tip: GREEN, `153 modules · 2917 tests` (main's 2,910 + 7), per-shard walls printed.
  7. The named replay with a reserved worker: `"evidence_complete": true`.

**Doors, then U3 — the hand's records.** One ordinary door on U1+U2. Ruling 64's door, charged only with "enumerate every check before and after; does any weaken or gain a bypass?". Ruling 123's door, charged only with "does this bind unreviewed bytes or weaken the instrument?". Then the register entry and the digest line.

**Order and file ownership.**
- U1 → U2 → doors → U3 → landing, sequential.
- Independent of the r17 queue (no migration). The only shared file is `tools/stranger_sources.json`: r17 moves line 17 (journey 1) and this unit moves line 13, which merge cleanly. Whichever lands second re-derives the contract whole.
- U1 owns `test_gate_shards.py`. U2 owns `db_util.py`, `test_process_export.py`, `test_migration_release.py`, `test_suite_integrity.py` and `tools/stranger_sources.json`.

**Ruling 123's five conditions:**
1. The ordinary door signs `db_util.py` at U2's commit.
2. Ruling 123's door answers NO in writing.
3. One digest per changed bound file: one (`db_util.py`). `reviewed_base`, `required_ids` and the other 13 are equal.
4. The refusal is recorded first (U2 done item 5), before the ruling-123 door's NO.
5. The register entry, the revert path and the digest.

**The register entry, drafted:**

> **## NN · 2026-MM-DD — the test fixture gives each class a clone of one migrated template per worker instead of a fresh container, and the named replay re-binds `db_util.py` (rulings 64, 89 and 123)**
>
> - **What changed:**
>   - `packages/spine/tests/db_util.py`: `start_db()` builds and seals `spine_template` once per process and gives each class `postgres` as its clone; it rebuilds loudly when the container, the corpus or the cluster's role and setting state moved. `start_db(fresh_cluster=True)` is the old path, and `stop_db()` drops the clone (`cluster=True` removes the container).
>   - `test_process_export.py:57` and `test_migration_release.py:114`: one keyword each.
>   - `test_suite_integrity.py`'s docstring premise restated (words only).
>   - `tools/stranger_sources.json`: one digest.
>   - Seven witnesses in `test_gate_shards.py`; `DSN`/`CONTAINER`/`PORT`/`WORKER` unchanged.
> - **Why:** the statespec cap. Per-class builds were [measured] of each shard's wall; the before/after sample saved 460.2 s of 1,075.7 s.
> - **Ruling 123 — its five conditions:** [as above, with the door files].
> - **The doors:** [ordinary; ruling 64's; ruling 123's].
> - **Revert:** `git revert` of U2's commit restores `db_util.py` and its digest together (never one without the other: a lone digest leaves `check_source` refusing); then U1's commit. No reversal has been run.
> - **Digest:** the next digest after the landing.

## §9 What I could not establish

- **CI (Linux):** timings, the CI/local factor (the brief's "1.17×" included), `docker exec` overhead and clone time on Linux.
- **b inside a real oracle run:** I give a band (15.17–17.0 credible, 23.6 loaded), not a value. Every projected wall carries it, plus a run-to-run spread of at least ±36 s.
- **The whole suite on clones:** I ran 13 modules, 33 of the 159 building classes. The rest are covered by argument and census, not by a run.
- **Engine behaviour I did not provoke:** `DROP … FORCE` against a backend that will not die, and autovacuum on the template during `CREATE DATABASE`.
- **Reads beyond grep:** whether any test, product module or replay artifact compares migration-minted values across classes or to a clock (`SELECT *`, `to_jsonb(r)`).
- **Two costs and the σ outcomes:** W-7's dump cost, and the fingerprint with `pg_file_settings` added (D5, second option), are unmeasured. The σ outcomes in §5 are specified, not run: they are the maker's and the doors'.
- **Leaked child processes:** whether a child process leaked by one class reconnects into the next class's clone. It is a hazard today as well, with a gap of about 15–24 s instead of about 0.35 s. Not measured.
- **The W12 forecast:** only an upper bound. Part B's per-wave figures include 18 s per new class, and I did not split them by class.

## Closure

- **Worktrees:** both removed (`git -C W2 worktree remove --force` exit 0 twice; `worktree list` shows none of mine).
- **Container:** `spine-intake-test-pg-4735` removed (the runner's `docker rm -f -v` returned 0; `docker ps -a --filter name=spine-intake-test-pg-4735` is empty). No other container was touched.
- **What I wrote,** only under `<S>/4735/`:
  - scripts: `census.py`, `classcensus.py`, `needs.py`, `parts.py`, `project.py`, `forecast3.py`, `measure.py`, `runset.py`;
  - `proto/`: `tail.py`, `assemble.py`, `prototype.diff`;
  - outputs: `census-*.json`, `classes-*.json`, `partitions.json`, `m-main.json`, `m-r17.json` and their logs, `runs/{before,after}.{json,stdout,stderr}`.
- **The dumps** `m-*.json.{fresh,clone}.{sql,roles}` hold only fictional-campus seed data, including salted hashes of fictional seed passwords and of the test superuser's password. They are in scratch only and quoted nowhere here.
- Nothing was committed, pushed or edited in any repository tree.
