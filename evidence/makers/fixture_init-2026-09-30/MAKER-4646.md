*Landed copy: 14 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4646 — prevent migration fixture client descendants restarting PostgreSQL

**Maker preparation complete; not SAFE, not landed.** The committed continuity witness failed on the original fixture with **4 != 0 PostgreSQL reinitializations**, then passed after the fixture gained Docker `--init`. Final run: **18 existing test methods, 0 failures, 0 errors**, all four existing client-death cases preserved. Actual Docker inspection has `HostConfig.Init: true`; the final server log contains **zero reinitialization events and zero untracked-child events**. Architecture-map check and all five deterministic landing checks pass. Independent checker and full oracle remain pending with the parent.

The original cleanup-cut full oracle remains RED. Its exact failing method was not recovered, and this work does not claim to establish it. This cure addresses the independently demonstrated internal-restart mechanism.

## Scope, source and authority

T1, off-cliff test-process engineering under the parent's bounded maker brief, proposed PR-27 and rulings 89/99/100. No schema, product runner, db_util, gate, checker, dependency, Dockerfile or sealed file changed. No new fault/kill mechanism, no full oracle run, no installs, fetch, push, PR, merge, deployment or new worktree. Worker 4646 only; no agents spawned. No vault, `.env`, sheets, forbidden lanes, DOSSIER or ANSWERS contents read. Original investigation report, runner and logs were preserved.

Checkout: `~/.codex/worktrees/percard-sort-door/Libration AI Platform`.

Branch creation followed a clean source check:

```text
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' status --short
[no output]
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' log -1 --format='%H %D'
3d8eec6debb9a6fa1fbc31ad0e9bdbef548defe1 HEAD -> codex/land-worker-seams-cleanup-2026-09-28
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' show ac26388c7d8173a6d0942dbbfb351a58ace913b3:packages/spine/tests/test_migration_release.py | shasum -a 256
b0fbacec4d7612ef0c14875c8e8be4e458c5c62dc0d532b9ecc7ca0319c10ff3  -
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' switch -c codex/migration-fixture-init ac26388c7d8173a6d0942dbbfb351a58ace913b3
Switched to a new branch 'codex/migration-fixture-init'
```

No reset, rebase or amend. The preserved cleanup branch still names `3d8eec6debb9a6fa1fbc31ad0e9bdbef548defe1`. The new branch begins at exact main base `ac26388c7d8173a6d0942dbbfb351a58ace913b3`.

The Card/Vision pins, entry instructions, adapter and relevant handoff walls were already read and verified in the immediately preceding investigation. Their exact output is preserved in `makers/migration-fixture-INVESTIGATE-4646.md`; the constitution and Vision were not edited.

## Exact commits and change manifest

1. **RED witness:** `891cf74746cf925c23fcc365e54e821fc900d605` — `test: require database continuity during migration client death`. Committed before its failing execution. Adds ten lines around the existing four-case loop: capture the count of the precise PostgreSQL internal-restart log event before, then require the same count after. The failure includes server logs.
2. **Cure:** `37b4be3af84e44202522dbdd9ae0aaf2e85b94a4` — `test: give migration fixture an init process for orphan reaping`. Adds `--init` to the custom Docker fixture and a two-line explanatory comment. Committed before final verification.

One changed path, **13 inserted lines and 1 replaced/deleted line** against base: `packages/spine/tests/test_migration_release.py`. No architecture-map regeneration needed: the generated map is byte-equal. Both commits declare `Landing-Basis: unattended · rulings 89/99/100 and proposed PR-27 · maker 4646 preparation; independent checker and full green oracle pending`, plus contiguous Codex session and co-author trailers. Their exact message files are in the artifact inventory below.

An AST comparison of base versus final measured **18 test methods at each cut**, with **17 unchanged methods** and only the existing client-death method strengthened. Its original outer loop AST is byte-equivalent under `ast.dump`: every existing subtest, assertion, kill operation and SQL/payload remains intact. No test is added, deleted or skipped; the count is still 18. The AST comparison is supplemental evidence, not an independent checker.

## Why this is the cure

The preceding unchanged-module investigation recorded four internal recoveries while PostgreSQL was container PID 1. During existing client-death coverage the postmaster reported untracked children exiting 137, terminated its server processes and reinitialized. Docker RestartCount remained zero. Exact outer-shell PPID attribution was not captured and remains inferred; the internal-restart events themselves were directly observed.

Docker `--init` gives orphan reaping to the runtime's init process. `docker run --help` on this installed runtime prints `--init Run an init inside the container`. The final actual inspect and process list prove this option took effect. The cure neither catches connection failures nor waits longer; it removes the observed unwanted reinitializations while keeping the original disconnect coverage. The new invariant intentionally avoids postmaster start time and Docker RestartCount because both can remain unchanged across the defect.

The log assertion is tied to the actual PostgreSQL diagnostic `all server processes terminated; reinitializing` on the current pg18 image. A future PostgreSQL change to that wording would warrant revisiting the witness. It does not claim to prove arbitrary crash-free behavior beyond this fixture and these four cases.

## RED execution — committed witness, original launch

Full external diagnostic runner: `migration-fixture-maker-red-diagnostic-4646.py`. It differs from the preserved investigation runner only in output filenames. It invokes the unchanged module test loader, captures all class commands/results, and captures the owned Docker logs, inspect, stats, process list and cgroup/filesystem counters before calling the original cleanup in `finally`. This adds observational file-I/O overhead, no new fault mechanism or altered assertions.

Exact command, assigned checkout as workdir:

```sh
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4646 python3 '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/migration-fixture-maker-red-diagnostic-4646.py' > '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/migration-fixture-maker-red-4646.log' 2>&1
```

Exit **1**. Exact selected output (complete output retained in named file):

```text
SOURCE 891cf74746cf925c23fcc365e54e821fc900d605
FAIL: test_client_death_before_and_after_commit_preserves_recoverable_prefix (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_client_death_before_and_after_commit_preserves_recoverable_prefix)
AssertionError: 4 != 0 : Client death restarted PostgreSQL backends:
Ran 18 tests in 37.949s
FAILED (failures=1)
END 2026-09-27T23:46:30.965696+00:00 tests 18 failures 1 errors 0
```

The four log events occurred at UTC 23:46:00.610879, 23:46:03.766875, 23:46:07.311613 and 23:46:10.831678 on 2026-09-27. Full Docker logs contain 4 reinitialization markers, and 8 `untracked child process` markers (four nonzero exits and four zero exits). The fixture had no Init field, image as below, RestartCount 0 and OOMKilled false. Cgroup memory event max/oom/oom_kill counters and pids.events max were zero; memory peak 318750720 bytes; pids peak 22/128. The pre-cleanup fixture ID was `e0c3be00b178ecdaa2b007e059656661d2b642d4f6a0c9e2a8eae589ee1b1793`.

After normal cleanup, `docker ps -a --filter name=spine-intake-test-pg-4646 --format '{{.ID}} {{.Names}} {{.Status}}'` returned no output, exit 0, before the cure was applied.

## GREEN execution — committed cure

Exact command:

```sh
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4646 python3 '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/migration-fixture-maker-green-diagnostic-4646.py' > '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/migration-fixture-maker-green-4646.log' 2>&1
```

Exit **0**. Actual output:

```text
SOURCE 37b4be3af84e44202522dbdd9ae0aaf2e85b94a4
Ran 18 tests in 36.161s
OK
END 2026-09-27T23:48:00.939572+00:00 tests 18 failures 0 errors 0
```

The existing current-corpus case verified **125 migration hashes and unchanged repeat**; this is a migration-file count, distinct from 18 test methods and 4 client-death subcases.

Final owned pre-cleanup inspect:

```text
Id: c3385073e964c835e2ad227fcb992fec336677a39be0619abeb25c5670d9b671
Image: sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a
HostConfig.Init: true
State.Status: running
State.OOMKilled: false
RestartCount: 0
libration.release-test-owner: 97d9dfdcd75b42b7bd1bb2f44752ad8f
NetworkMode: none
PortBindings: {}
Memory: 1073741824
PidsLimit: 128
```

Process list (host PID namespace, captured by `docker top ... -eo pid,ppid,user,comm,args`):

```text
PID   PPID  COMMAND      ARGS
5497  5473  docker-init  /sbin/docker-init -- docker-entrypoint.sh postgres
5509  5497  postgres     postgres
```

The server log's final postmaster is PID **7 inside the container**, not PID 1. There are exactly two normal readiness events: temporary init server PID 74, then the final postmaster PID 7. Full final log counts: **0** `all server processes terminated; reinitializing`, **0** `untracked child process`. Cgroup memory events max/oom/oom_kill and pids.events max remain zero; memory peak 224702464 bytes; pids peak 22/128. Final PGDATA tmpfs use was 55MiB of 512MiB. These resource figures are measured for these runs, not retrospective measurements of the original failed shard.

Python 3.14.3; PostgreSQL 18.6 (Debian 18.6-1.pgdg12+2), aarch64. Same local Docker/image as preceding investigation: Engine 29.8.0, Docker Desktop 4.91.0 (239619), docker-init 0.19.0; image digest shown above. No dependency or image change.

## Architecture and deterministic checks

Exact commands, each exit 0:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check
PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head 37b4be3af84e44202522dbdd9ae0aaf2e85b94a4
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' diff --check ac26388c7d8173a6d0942dbbfb351a58ace913b3..37b4be3af84e44202522dbdd9ae0aaf2e85b94a4
```

Full architecture and landing outputs, followed by the full source diff, are appended below mechanically from their evidence files. No full oracle was run, as instructed. No independent SAFE verdict is claimed.

## Artifacts and handback

All relative artifact names here are under `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/`.

- `makers/migration-fixture-INVESTIGATE-4646.md`, `migration-fixture-diagnostic-4646.py`, `migration-fixture-reproduction-4646.log`: original investigation artifacts preserved unchanged.
- `migration-fixture-red-4646.commit-message`, `migration-fixture-cure-4646.commit-message`: exact committed message bodies.
- `migration-fixture-maker-red-diagnostic-4646.py`, `migration-fixture-maker-green-diagnostic-4646.py`: full actual external runner bytes, separate filenames.
- `migration-fixture-maker-red-4646.log`, `migration-fixture-maker-green-4646.log`: complete verbose test output and complete diagnostic output, untruncated files.
- `migration-fixture-maker-red-commands-4646.jsonl`, `migration-fixture-maker-green-commands-4646.jsonl`: every class command's arguments/input/output, test boundaries, full inspect, original cleanup removal command.
- `migration-fixture-maker-red-snapshot-4646-{0,1,2,3}.json` and `migration-fixture-maker-green-snapshot-4646-{0,1,2,3}.json`: respectively full owned logs, stats, process list, cgroup/filesystem data, each with exact command, return code and timestamp.
- `migration-fixture-maker-archmap-4646.log`, `migration-fixture-maker-landing-4646.log`: complete check output.
- `migration-fixture-maker-4646.diff`: complete base-to-final source diff.
- `migration-fixture-maker-summary-4646.json`: exact source/commit IDs, AST preservation results and artifact SHA-256 values.

Final verification, exit 0:

```text
docker ps -a --filter name=spine-intake-test-pg-4646 --format '{{.ID}} {{.Names}} {{.Status}}'
[no output]
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' status --porcelain=v1
[no output]
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' log -1 --format='%H %D'
37b4be3af84e44202522dbdd9ae0aaf2e85b94a4 HEAD -> codex/migration-fixture-init
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' rev-parse codex/land-worker-seams-cleanup-2026-09-28
3d8eec6debb9a6fa1fbc31ad0e9bdbef548defe1
```

All source remains unpushed. No automatic approval rejection occurred; authorized escalated operations succeeded. The earlier investigation's Docker sandbox refusal remains distinguished from a review rejection. Bounded tool/path discovery encountered a missing guessed architecture-map filename and an unmatched test filename glob; actual generator `tools/archmap.py` was then read and run. No claim rests on those failed discovery queries.

**Explicit stop:** hand back this clean two-commit branch and evidence to parent for a separate independent checker, then a separately authorized full oracle/landing flow. No further run, source change or external action is armed by worker 4646. No costs or token usage were invented.

## Architecture map output

```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

## All five landing checks

```text
check_landing: base ac26388c7d81  head 37b4be3af84e  2 commit(s)  1 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · 37b4be3 declares: unattended · rulings 89/99/100 and proposed PR-27 · maker 4646 prepara
  · 891cf74 declares: unattended · rulings 89/99/100 and proposed PR-27 · maker 4646 prepara
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 13 added line(s) in 1 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

## Full source diff

```text
diff --git a/packages/spine/tests/test_migration_release.py b/packages/spine/tests/test_migration_release.py
index 7b852043..7b496dbf 100644
--- a/packages/spine/tests/test_migration_release.py
+++ b/packages/spine/tests/test_migration_release.py
@@ -127,7 +127,9 @@ class MigrationReleaseTests(unittest.TestCase):
                          ', run_name="__main__")\n')
         proxy.chmod(0o755)
         cls.addClassCleanup(cls.stop_container)
-        cls.command(cls.docker, 'run', '-d', '--pull=never', '--name', cls.container,
+        # Reap orphaned psql command descendants outside the postmaster: as
+        # PID 1, PostgreSQL treats their nonzero exits as server crashes.
+        cls.command(cls.docker, 'run', '-d', '--init', '--pull=never', '--name', cls.container,
                     '--label', 'libration.release-test-owner=' + cls.owner,
                     '--network', 'none', '--memory', '1g', '--cpus', '2',
                     '--pids-limit', '128', '--read-only',
@@ -370,6 +372,12 @@ class MigrationReleaseTests(unittest.TestCase):
                     self.sql(self.db, 'DROP SCHEMA spine CASCADE')
 
     def test_client_death_before_and_after_commit_preserves_recoverable_prefix(self):
+        # Client disconnect must not restart unrelated PostgreSQL backends.
+        # The postmaster survives an internal restart, so its start time and
+        # Docker's restart count cannot witness this continuity requirement.
+        restart_marker = 'all server processes terminated; reinitializing'
+        logs = self.command(self.docker, 'logs', self.container)
+        restarts_before = (logs.stdout + logs.stderr).count(restart_marker)
         for bootstrap in (True, False):
             for fault in ('before', 'after'):
                 with self.subTest(bootstrap=bootstrap, checkpoint=fault):
@@ -405,6 +413,10 @@ class MigrationReleaseTests(unittest.TestCase):
                     self.assertEqual(self.effects(), '1' if bootstrap else '1\n2')
                     if prefix:
                         self.assertEqual(before.splitlines()[0], prefix)
+        logs = self.command(self.docker, 'logs', self.container)
+        self.assertEqual((logs.stdout + logs.stderr).count(restart_marker), restarts_before,
+                         'Client death restarted PostgreSQL backends:\n' +
+                         logs.stdout + logs.stderr)
 
     def test_hash_binds_executed_capture_when_source_changes_after_capture(self):
         digest = hashlib.sha256(self.first.read_bytes()).hexdigest()
```

## Identity and artifact digest evidence

```text
{
  "base": "ac26388c7d8173a6d0942dbbfb351a58ace913b3",
  "red": "891cf74746cf925c23fcc365e54e821fc900d605",
  "green": "37b4be3af84e44202522dbdd9ae0aaf2e85b94a4",
  "test_methods": 18,
  "unchanged_other_test_methods": 17,
  "changed_methods": [
    "test_client_death_before_and_after_commit_preserves_recoverable_prefix"
  ],
  "existing_four_case_loop_ast_unchanged": true,
  "source_sha256": "c546969f3cc36db11172f56d158f7df63ec83b468bdec3b7ae65a163058bca9e",
  "migration-fixture-diagnostic-4646.py": "e80541b23ad8427f62dcbca6d119a13a15a904d6b126f611846a8c7c6f75438e",
  "migration-fixture-reproduction-4646.log": "412a078b3ee1e3ec1ffcf04ff9349d57dc09ce5a1024b018ab605baa87df1118",
  "makers/migration-fixture-INVESTIGATE-4646.md": "04c1080281bebb09c7b54f20cc3d0803351fdfe39dfd6a3bd372335762d97a45",
  "migration-fixture-maker-red-diagnostic-4646.py": "71fa6520841860933d1fc8258fd38c3fc675b53620bc3600256dc81208670495",
  "migration-fixture-maker-green-diagnostic-4646.py": "ea15d178f23e6b9704a5fbde58b25b5e266fb0526cfc601f97c07e8d7dbde0e3",
  "migration-fixture-maker-red-4646.log": "58a6fcc86f971a3d7e51ff7b478785f55514489067fe029a49e816d39acf33f8",
  "migration-fixture-maker-green-4646.log": "bbf5db974a5912274aa8d53497d979e95cfbbb6a76af5e6e5227a21ef00ea175",
  "migration-fixture-maker-4646.diff": "8f54a81d6682cad78b76fa64ba1608aa4b5b10be6a4d921d02b3ede4be1c80f4"
}
```
