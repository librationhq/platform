*Landed copy: 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Public evidence copy: 2 phone-shaped numeric value(s) rejected by the existing person-data guard are redacted below. In the door report these are Docker NanoCpus resource-limit values, not contact data. The original source artifact is retained unchanged in the local scratchpad. Apart from this declared redaction and any separately disclosed copy-report redactions, the artifact is complete and unchanged.*

# DOOR 4649 — migration fixture continuity

## Verdict

**SAFE within the commissioned one-file test-fixture scope. Findings: none.** Independent checker 4649 authored none of the reviewed source. Base `ac26388c7d8173a6d0942dbbfb351a58ace913b3`; witness-only red `891cf74746cf925c23fcc365e54e821fc900d605`; final `37b4be3af84e44202522dbdd9ae0aaf2e85b94a4`. The original branch `codex/migration-fixture-init` is restored at that exact final commit, clean. No landing or whole-oracle approval is implied.

The committed red witness independently failed with **4 != 0** on the new continuity assertion. All 18 module test methods ran: one failure, zero errors, zero skips. On the final commit all 18 methods passed, zero failures/errors/skips, with actual `HostConfig.Init: true`, no PostgreSQL internal-reinitialization marker, and no untracked-child marker in the complete owned pre-cleanup log. All old rollback, applied-prefix, unchanged-repeat and release assertions remain present and passed. The final owned container is absent. Architecture-map, all five deterministic landing checks and diff-check passed.

**Original failure qualification remains:** the cleanup-cut full oracle is RED; its exact failed test method was lost from the captured tail. The unchanged-module investigation passed despite four internal restarts. This review proves the committed invariant detects that mechanism and the init fixture removes it in these local runs. It does not prove the exact original failure attribution or supersede the original full oracle. A later exact-cut full oracle and CI are separately owed to any landing claim.

## Scope and authority

T1, off-cliff internal test-process review under the bounded brief and PR-27/ruling 100. Report-only hand. Card first for source work; pins, assigned START_HERE, Codex adapter, relevant laws/walls, full original investigation and completed maker report read. PR-27 was read only at the supplied continuation-checkout path. Maker observations were treated as claims and independently reproduced. No agents spawned. No source edits, new worktree, install, fetch, gh, push, PR, merge, deploy, full oracle, new fault payload, new kill mechanism, security assessment or cryptographic probe. Only worker 4649 was used. No vault, .env, sheets, forbidden lane, DOSSIER or ANSWERS contents read. No session.py status or recursive exchange/evidence search.

The complete original reports and diagnostic files remain unchanged. The initial START_HERE read used the inherited primary cwd; the assigned checkout's START_HERE was then read directly. Long combined doctrine output was truncated; focused reads covered the Card, adapter and applicable walls/source. A syntax check wrote bytecode only alongside my external temporary diagnostic file; all test/check executions used `PYTHONDONTWRITEBYTECODE=1`, and the source checkout remained clean. No automatic approval rejection occurred. The requested local Docker/Git escalations succeeded.

Pin output from the assigned checkout:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

THE LAWS bind unchanged: report-only canon, fictional data, hold-close wall, evidence before verdict, append-only history, and maker distinct from checker.

## Review of the whole change and resource ownership

Exactly one path changes, `packages/spine/tests/test_migration_release.py`: 13 insertions and one replaced/deleted line. The setup change is the addition of Docker `--init` plus its explanation. The other hunk wraps the existing client-death loop with two successful owned-container log reads and a count comparison. No production migration/runner, db_util, schema, policy, gate, checker, dependency, sealed file, or Dockerfile changes.

I read the complete test module and db_util, including acquisition and cleanup outside the diff. `CONTAINER` comes from the worker-specific environment; my process asserted worker 4649 and exact container `spine-intake-test-pg-4649` before loading the suite. Its pre-run container query was empty. Setup still checks the locally available image, resets only that worker's prior fixture using unchanged stop_db, registers temporary-directory cleanup before further scratch writes, and registers container cleanup before launch. Cleanup still verifies the random `libration.release-test-owner` label and refuses mismatched ownership before `docker rm -f -v`. The fallback handles startup absence without treating an unknown existing container as owned. No process target, worker identity, volume removal scope, class cleanup, per-test cleanup, or attempt PID logic widens.

The existing psql checkpoint, client/waiter kills, transaction observations, recoverable prefix checks, release rerun and timestamp/hash preservation are unchanged. AST comparison independently established that the full original nested four-case loop is identical; the only changed class methods are setup and that strengthened method; all other module AST is identical. Both cuts have the same 18 test methods. There is no skip, ignored SQL/log failure, blanket retry, additional sleep, longer timeout, relaxed expectation or resource increase. Docker log collection keeps the normal command helper's fail-on-nonzero behavior.

Final actual inspect preserves `NetworkMode: none`, empty port bindings, 1 GiB memory, 2 CPU quota, 128 PID limit, read-only root filesystem, and the three existing tmpfs mounts, with the PostgreSQL tmpfs limited to 512 MiB. Inspect `Mounts` is empty. `--pull=never` stays in place. The injected init adds the intended local reaper process inside the same limits and isolation. The process snapshot directly shows docker-init as parent of postgres; it changes process parentage, not cleanup authority.

## Meaning and limits of the continuity witness

The exact marker is `all server processes terminated; reinitializing`. It observes PostgreSQL's internal child-server reset, which Docker RestartCount and an unchanged postmaster start time can miss. That distinction is directly reproduced here: red Docker RestartCount was zero while the log contained four internal-reinitialization markers. Red baseline count was zero, final count four; final-cure baseline and ending count were both zero. Each old subcase completed its old assertions on the red run before the new final assertion failed.

Counting before and after scopes the requirement to these existing four disconnect cases and does not blame earlier activity. It does **not** require a zero baseline globally, guarantee arbitrary backend-session continuity, detect every possible crash/restart form, or test unrelated methods' continuity by itself. No independent sentinel session is added. The literal is coupled to the current PostgreSQL English diagnostic; changed wording/localization or truncated/rotated logs could weaken its coverage and would require review. Logs are acquired synchronously and fail closed on command failure; my pre-cleanup capture additionally observed the entire final run with zero markers. The reproduced four-event red makes the invariant meaningful for this concrete defect, not a general proof that all database failures are impossible.

The original investigation's exact orphan outer-shell PPID graph remains inferred; this review did not capture lineage at the kill checkpoint or introduce a process probe. Existing test operations alone produced red untracked-child exits followed by internal recoveries, and the cure's actual init parentage plus zero such events is strong mechanism evidence. It is not evidence that the original lost oracle method has now been identified.

## Execution method

External runner: `migration-fixture-door-diagnostic-4649.py` in this scratchpad. It invokes the standard `unittest.main` loader/runner for the real module, all 18 tests. It delegates every original class command unchanged, recording only the two existing log-read counts. It wraps class cleanup to verify the owned label, capture Docker inspect/logs/top with read-only commands, then always invoke the original cleanup in `finally`. It changes no test body, assertion, launch argument or fault scenario and adds no sleeps/retries. Observational capture adds timing overhead, so this is not a reproduction of six-shard load.

Exact commands, assigned checkout as workdir, each run once:

```sh
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4649 python3 '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/migration-fixture-door-diagnostic-4649.py' red > '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/migration-fixture-door-red-4649.log' 2>&1
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4649 python3 '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/migration-fixture-door-diagnostic-4649.py' final > '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/migration-fixture-door-final-4649.log' 2>&1
```

Red command exit 1. Final command exit 0. Full actual outputs follow below. Git switch was an explicit detached checkout of the committed red witness and then restoration of the original final branch; no source edit/reset/rebase/amend.

## Platform and could-not-verify

Measured local Docker Desktop 4.91.0 (239619), Engine 29.8.0, Linux arm64 server, kernel 7.0.12-linuxkit and docker-init 0.19.0, with Python 3.14.3 on macOS. The captured fixture reports PostgreSQL 18.6, Debian 18.6-1.pgdg12+2, aarch64. Both runs use the same local image ID. Docker's init and orphan reaping execute in its Linux container environment on this Mac, not as native macOS PostgreSQL behavior.

Could not verify: CI, a native Linux host, another architecture, other Docker runtimes/versions, unavailable or differently configured init binaries, changed PostgreSQL diagnostic wording, six-shard contention, or a full oracle at this final cut. No claim that the current local interpreter is CI's interpreter. No newly measured cgroup peaks/counters or retrospective original-run resource attribution. The original report's resource findings remain its run-specific observations. Docker OOMKilled false in these snapshots is only that inspect field, not a proof excluding every form of resource pressure.

## Deterministic checks and closure

Commands, each exit 0 at final:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check
PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head 37b4be3af84e44202522dbdd9ae0aaf2e85b94a4
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' diff --check ac26388c7d8173a6d0942dbbfb351a58ace913b3..37b4be3af84e44202522dbdd9ae0aaf2e85b94a4
```

Worker-specific `docker ps -a --filter name=spine-intake-test-pg-4649 --format '{{.ID}} {{.Names}} {{.Status}}'` returned no output, exit 0, before the red run, between runs, and after final cleanup. The final zero-byte output is saved as `migration-fixture-door-closure-4649.log`. Both normal cleanup messages are in the actual outputs. No independent cleanup override or unrelated-container action was needed.

Final `git status --porcelain=v1` returned no output; `git log -1 --format='%H %D'` returned:

```text
37b4be3af84e44202522dbdd9ae0aaf2e85b94a4 HEAD -> codex/migration-fixture-init
```

**Explicit stop:** checker 4649 hands this report and restored clean branch back to the parent. No source action, ledger promotion, test admission, full oracle or landing is armed by this worker. No cost/token estimates are invented.

## Independent AST preservation

```text
{
  "base_test_methods": 18,
  "final_test_methods": 18,
  "changed_class_methods": [
    "setUpClass",
    "test_client_death_before_and_after_commit_preserves_recoverable_prefix"
  ],
  "all_existing_client_death_loop_ast_equal": true,
  "method_names_unchanged": true,
  "all_other_module_ast_equal": true
}
```

## Red actual output — exit 1

```text
SOURCE 891cf74746cf925c23fcc365e54e821fc900d605
RUNTIME 3.14.3 (main, Feb  3 2026, 15:32:20) [Clang 17.0.0 (clang-1700.6.3.2)] START 2026-09-27T23:53:59.419330+00:00
migration-release: spine-intake-test-pg-4649 sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a PostgreSQL 18.6 (Debian 18.6-1.pgdg12+2) on aarch64-unknown-linux-gnu, compiled by gcc (Debian 12.2.0-14+deb12u1) 12.2.0, 64-bit
test_ambiguous_existing_schema_and_empty_ledger_refuse (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_ambiguous_existing_schema_and_empty_ledger_refuse) ... ok
test_changed_applied_source_refuses_without_rewriting_history (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_changed_applied_source_refuses_without_rewriting_history) ... ok
test_client_death_before_and_after_commit_preserves_recoverable_prefix (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_client_death_before_and_after_commit_preserves_recoverable_prefix) ... FAIL
test_cr_reset_and_unicode_escape_boundary_failures_refuse_before_connection (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_cr_reset_and_unicode_escape_boundary_failures_refuse_before_connection) ... ok
test_current_corpus_bootstrap_and_unchanged_repeat (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_current_corpus_bootstrap_and_unchanged_repeat) ... migration-release: current corpus 125 hashes and repeat verified
ok
test_encoded_direct_parsing_control_cannot_escape_transaction (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_encoded_direct_parsing_control_cannot_escape_transaction) ... ok
test_failed_pending_transaction_rolls_back_and_retries (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_failed_pending_transaction_rolls_back_and_retries) ... ok
test_gate_owner_dsn_and_connection_failure (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_gate_owner_dsn_and_connection_failure) ... ok
test_hash_binds_executed_capture_when_source_changes_after_capture (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_hash_binds_executed_capture_when_source_changes_after_capture) ... ok
test_invalid_filenames_and_transaction_envelopes_refuse_before_connection (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_invalid_filenames_and_transaction_envelopes_refuse_before_connection) ... ok
test_ledger_corruption_refuses_before_pending_effect (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_ledger_corruption_refuses_before_pending_effect) ... ok
test_parser_defaults_are_bound_with_utf8_and_real_escape_strings (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_parser_defaults_are_bound_with_utf8_and_real_escape_strings) ... ok
test_parsing_controls_refuse_and_non_utf8_server_is_not_accepted (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_parsing_controls_refuse_and_non_utf8_server_is_not_accepted) ... ok
test_pending_suffix_runs_once (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_pending_suffix_runs_once) ... ok
test_quoted_unicode_comments_crlf_and_escape_strings_preserve_values_and_hash (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_quoted_unicode_comments_crlf_and_escape_strings_preserve_values_and_hash) ... ok
test_required_final_query_failure_is_failure_then_honest_repeat (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_required_final_query_failure_is_failure_then_honest_repeat) ... ok
test_session_lock_excludes_contenders_before_and_between_commits (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_session_lock_excludes_contenders_before_and_between_commits) ... ok
test_wrong_self_record_rolls_back_effect_and_stops_suffix (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_wrong_self_record_rolls_back_effect_and_stops_suffix) ... ok
OWNED_SNAPSHOT {"Init": null, "restart_count": 4, "untracked_child_count": 8, "test_log_observations": [{"time": "2026-09-27T23:54:02.876767+00:00", "returncode": 0, "restart_count": 0}, {"time": "2026-09-27T23:54:16.478038+00:00", "returncode": 0, "restart_count": 4}], "id": "427bb164b57dfc35762b6b3a3a1b3e959c56f56c0287638e3b7f7062097c1bd1"}
migration-release: cleaned spine-intake-test-pg-4649

======================================================================
FAIL: test_client_death_before_and_after_commit_preserves_recoverable_prefix (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_client_death_before_and_after_commit_preserves_recoverable_prefix)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_migration_release.py", line 415, in test_client_death_before_and_after_commit_preserves_recoverable_prefix
    self.assertEqual((logs.stdout + logs.stderr).count(restart_marker), restarts_before,
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                     'Client death restarted PostgreSQL backends:\n' +
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                     logs.stdout + logs.stderr)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 4 != 0 : Client death restarted PostgreSQL backends:
The files belonging to this database system will be owned by user "postgres".
This user must also own the server process.

The database cluster will be initialized with locale "en_US.utf8".
The default database encoding has accordingly been set to "UTF8".
The default text search configuration will be set to "english".

Data page checksums are enabled.

fixing permissions on existing directory /var/lib/postgresql/18/docker ... ok
creating subdirectories ... ok
selecting dynamic shared memory implementation ... posix
selecting default "max_connections" ... 100
selecting default "shared_buffers" ... 128MB
selecting default time zone ... Etc/UTC
creating configuration files ... ok
running bootstrap script ... ok
performing post-bootstrap initialization ... ok
syncing data to disk ... ok


Success. You can now start the database server using:

    pg_ctl -D /var/lib/postgresql/18/docker -l logfile start

waiting for server to start....2026-09-27 23:54:00.249 UTC [73] LOG:  starting PostgreSQL 18.6 (Debian 18.6-1.pgdg12+2) on aarch64-unknown-linux-gnu, compiled by gcc (Debian 12.2.0-14+deb12u1) 12.2.0, 64-bit
2026-09-27 23:54:00.249 UTC [73] LOG:  listening on Unix socket "/var/run/postgresql/.s.PGSQL.5432"
2026-09-27 23:54:00.254 UTC [79] LOG:  database system was shut down at 2026-09-27 23:54:00 UTC
2026-09-27 23:54:00.257 UTC [73] LOG:  database system is ready to accept connections
 done
server started

/usr/local/bin/docker-entrypoint.sh: ignoring /docker-entrypoint-initdb.d/*

waiting for server to shut down....2026-09-27 23:54:00.370 UTC [73] LOG:  received fast shutdown request
2026-09-27 23:54:00.370 UTC [73] LOG:  aborting any active transactions
2026-09-27 23:54:00.372 UTC [73] LOG:  background worker "logical replication launcher" (PID 82) exited with exit code 1
2026-09-27 23:54:00.372 UTC [77] LOG:  shutting down
2026-09-27 23:54:00.372 UTC [77] LOG:  checkpoint starting: shutdown immediate
2026-09-27 23:54:00.372 UTC [77] LOG:  checkpoint complete: wrote 0 buffers (0.0%), wrote 3 SLRU buffers; 0 WAL file(s) added, 0 removed, 0 recycled; write=0.001 s, sync=0.001 s, total=0.001 s; sync files=2, longest=0.001 s, average=0.001 s; distance=0 kB, estimate=0 kB; lsn=0/1759388, redo lsn=0/1759388
2026-09-27 23:54:00.376 UTC [73] LOG:  database system is shut down
 done
server stopped

PostgreSQL init process complete; ready for start up.

********************************************************************************
WARNING: POSTGRES_HOST_AUTH_METHOD has been set to "trust". This will allow
         anyone with access to the Postgres port to access your database without
         a password, even if POSTGRES_PASSWORD is set. See PostgreSQL
         documentation about "trust":
         https://www.postgresql.org/docs/current/auth-trust.html
         In Docker's default configuration, this is effectively any other
         container on the same system.

         It is not recommended to use POSTGRES_HOST_AUTH_METHOD=trust. Replace
         it with "-e POSTGRES_PASSWORD=password" instead to set a password in
         "docker run".
********************************************************************************
initdb: warning: enabling "trust" authentication for local connections
initdb: hint: You can change this by editing pg_hba.conf or using the option -A, or --auth-local and --auth-host, the next time you run initdb.
2026-09-27 23:54:00.490 UTC [1] LOG:  starting PostgreSQL 18.6 (Debian 18.6-1.pgdg12+2) on aarch64-unknown-linux-gnu, compiled by gcc (Debian 12.2.0-14+deb12u1) 12.2.0, 64-bit
2026-09-27 23:54:00.492 UTC [1] LOG:  listening on IPv4 address "0.0.0.0", port 5432
2026-09-27 23:54:00.492 UTC [1] LOG:  listening on IPv6 address "::", port 5432
2026-09-27 23:54:00.492 UTC [1] LOG:  listening on Unix socket "/var/run/postgresql/.s.PGSQL.5432"
2026-09-27 23:54:00.493 UTC [99] LOG:  database system was shut down at 2026-09-27 23:54:00 UTC
2026-09-27 23:54:00.495 UTC [1] LOG:  database system is ready to accept connections
2026-09-27 23:54:01.587 UTC [137] ERROR:  migrate: spine exists without its ledger; ambiguous history
2026-09-27 23:54:01.587 UTC [137] CONTEXT:  PL/pgSQL function inline_code_block line 4 at RAISE
2026-09-27 23:54:01.587 UTC [137] STATEMENT:  DO $release$ DECLARE n int; BEGIN
	 IF to_regclass('spine.schema_migrations') IS NULL THEN
	  IF EXISTS (SELECT FROM pg_namespace WHERE nspname='spine') THEN
	   RAISE EXCEPTION 'migrate: spine exists without its ledger; ambiguous history';
	  END IF;
	  n := 0;
	 ELSE
	  SELECT count(*) INTO n FROM spine.schema_migrations;
	  IF n=0 THEN RAISE EXCEPTION 'migrate: existing empty ledger; ambiguous history'; END IF;
	  
	IF (SELECT count(*) FROM spine.schema_migrations) <> n
	OR EXISTS (
	 (SELECT version, file_sha256 FROM spine.schema_migrations
	  EXCEPT SELECT version, sha FROM pg_temp.release_manifest WHERE ordinal <= n)
	 UNION ALL
	 (SELECT version, sha FROM pg_temp.release_manifest WHERE ordinal <= n
	  EXCEPT SELECT version, file_sha256 FROM spine.schema_migrations)
	) THEN
	 RAISE EXCEPTION 'migrate: ledger is not the captured prefix (changed history, hole, unknown version or placeholder)';
	END IF;
	
	 END IF;
	 INSERT INTO pg_temp.release_state VALUES (n);
	END $release$;
2026-09-27 23:54:01.959 UTC [165] ERROR:  migrate: existing empty ledger; ambiguous history
2026-09-27 23:54:01.959 UTC [165] CONTEXT:  PL/pgSQL function inline_code_block line 9 at RAISE
2026-09-27 23:54:01.959 UTC [165] STATEMENT:  DO $release$ DECLARE n int; BEGIN
	 IF to_regclass('spine.schema_migrations') IS NULL THEN
	  IF EXISTS (SELECT FROM pg_namespace WHERE nspname='spine') THEN
	   RAISE EXCEPTION 'migrate: spine exists without its ledger; ambiguous history';
	  END IF;
	  n := 0;
	 ELSE
	  SELECT count(*) INTO n FROM spine.schema_migrations;
	  IF n=0 THEN RAISE EXCEPTION 'migrate: existing empty ledger; ambiguous history'; END IF;
	  
	IF (SELECT count(*) FROM spine.schema_migrations) <> n
	OR EXISTS (
	 (SELECT version, file_sha256 FROM spine.schema_migrations
	  EXCEPT SELECT version, sha FROM pg_temp.release_manifest WHERE ordinal <= n)
	 UNION ALL
	 (SELECT version, sha FROM pg_temp.release_manifest WHERE ordinal <= n
	  EXCEPT SELECT version, file_sha256 FROM spine.schema_migrations)
	) THEN
	 RAISE EXCEPTION 'migrate: ledger is not the captured prefix (changed history, hole, unknown version or placeholder)';
	END IF;
	
	 END IF;
	 INSERT INTO pg_temp.release_state VALUES (n);
	END $release$;
2026-09-27 23:54:02.087 UTC [97] LOG:  checkpoint starting: immediate force wait
2026-09-27 23:54:02.087 UTC [97] LOG:  checkpoint complete: wrote 3 buffers (0.0%), wrote 3 SLRU buffers; 0 WAL file(s) added, 0 removed, 0 recycled; write=0.001 s, sync=0.001 s, total=0.001 s; sync files=5, longest=0.001 s, average=0.000 s; distance=4411 kB, estimate=4411 kB; lsn=0/1BA8298, redo lsn=0/1BA8240
2026-09-27 23:54:02.581 UTC [207] ERROR:  migrate: ledger is not the captured prefix (changed history, hole, unknown version or placeholder)
2026-09-27 23:54:02.581 UTC [207] CONTEXT:  PL/pgSQL function inline_code_block line 19 at RAISE
2026-09-27 23:54:02.581 UTC [207] STATEMENT:  DO $release$ DECLARE n int; BEGIN
	 IF to_regclass('spine.schema_migrations') IS NULL THEN
	  IF EXISTS (SELECT FROM pg_namespace WHERE nspname='spine') THEN
	   RAISE EXCEPTION 'migrate: spine exists without its ledger; ambiguous history';
	  END IF;
	  n := 0;
	 ELSE
	  SELECT count(*) INTO n FROM spine.schema_migrations;
	  IF n=0 THEN RAISE EXCEPTION 'migrate: existing empty ledger; ambiguous history'; END IF;
	  
	IF (SELECT count(*) FROM spine.schema_migrations) <> n
	OR EXISTS (
	 (SELECT version, file_sha256 FROM spine.schema_migrations
	  EXCEPT SELECT version, sha FROM pg_temp.release_manifest WHERE ordinal <= n)
	 UNION ALL
	 (SELECT version, sha FROM pg_temp.release_manifest WHERE ordinal <= n
	  EXCEPT SELECT version, file_sha256 FROM spine.schema_migrations)
	) THEN
	 RAISE EXCEPTION 'migrate: ledger is not the captured prefix (changed history, hole, unknown version or placeholder)';
	END IF;
	
	 END IF;
	 INSERT INTO pg_temp.release_state VALUES (n);
	END $release$;
2026-09-27 23:54:02.767 UTC [97] LOG:  checkpoint starting: immediate force wait
2026-09-27 23:54:02.771 UTC [97] LOG:  checkpoint complete: wrote 3 buffers (0.0%), wrote 1 SLRU buffers; 1 WAL file(s) added, 0 removed, 0 recycled; write=0.001 s, sync=0.001 s, total=0.005 s; sync files=4, longest=0.001 s, average=0.000 s; distance=4418 kB, estimate=4418 kB; lsn=0/1FF8E80, redo lsn=0/1FF8E28
2026-09-27 23:54:03.271 UTC [262] LOG:  unexpected EOF on client connection with an open transaction
2026-09-27 23:54:05.403 UTC [1] LOG:  untracked child process (PID 263) exited with exit code 137
2026-09-27 23:54:05.403 UTC [1] LOG:  terminating any other active server processes
2026-09-27 23:54:05.404 UTC [1] LOG:  all server processes terminated; reinitializing
2026-09-27 23:54:05.415 UTC [338] LOG:  database system was interrupted; last known up at 2026-09-27 23:54:02 UTC
2026-09-27 23:54:05.419 UTC [338] LOG:  database system was not properly shut down; automatic recovery in progress
2026-09-27 23:54:05.419 UTC [338] LOG:  redo starts at 0/1FF8E28
2026-09-27 23:54:05.419 UTC [338] WARNING:  could not open directory "base/16432": No such file or directory
2026-09-27 23:54:05.419 UTC [338] CONTEXT:  WAL redo at 0/1FF8EF8 for Database/DROP: dir 1663/16432
2026-09-27 23:54:05.419 UTC [338] WARNING:  some useless files may be left behind in old database directory "base/16432"
2026-09-27 23:54:05.419 UTC [338] CONTEXT:  WAL redo at 0/1FF8EF8 for Database/DROP: dir 1663/16432
2026-09-27 23:54:05.428 UTC [338] LOG:  invalid record length at 0/2441A60: expected at least 24, got 0
2026-09-27 23:54:05.428 UTC [338] LOG:  redo done at 0/24412C0 system usage: CPU: user: 0.00 s, system: 0.00 s, elapsed: 0.00 s
2026-09-27 23:54:05.429 UTC [339] LOG:  checkpoint starting: end-of-recovery immediate wait
2026-09-27 23:54:05.433 UTC [1] LOG:  untracked child process (PID 328) exited with exit code 0
2026-09-27 23:54:05.435 UTC [339] LOG:  checkpoint complete: wrote 945 buffers (5.8%), wrote 3 SLRU buffers; 0 WAL file(s) added, 0 removed, 1 recycled; write=0.006 s, sync=0.001 s, total=0.007 s; sync files=303, longest=0.001 s, average=0.000 s; distance=4387 kB, estimate=4387 kB; lsn=0/2441A60, redo lsn=0/2441A60
2026-09-27 23:54:05.437 UTC [1] LOG:  database system is ready to accept connections
2026-09-27 23:54:08.605 UTC [1] LOG:  untracked child process (PID 419) exited with exit code 137
2026-09-27 23:54:08.605 UTC [1] LOG:  terminating any other active server processes
2026-09-27 23:54:08.606 UTC [1] LOG:  all server processes terminated; reinitializing
2026-09-27 23:54:08.618 UTC [494] LOG:  database system was interrupted; last known up at 2026-09-27 23:54:05 UTC
2026-09-27 23:54:08.618 UTC [1] LOG:  untracked child process (PID 484) exited with exit code 0
2026-09-27 23:54:08.623 UTC [494] LOG:  database system was not properly shut down; automatic recovery in progress
2026-09-27 23:54:08.623 UTC [494] LOG:  redo starts at 0/2441AD8
2026-09-27 23:54:08.625 UTC [494] LOG:  invalid record length at 0/24970A8: expected at least 24, got 0
2026-09-27 23:54:08.625 UTC [494] LOG:  redo done at 0/2496908 system usage: CPU: user: 0.00 s, system: 0.00 s, elapsed: 0.00 s
2026-09-27 23:54:08.625 UTC [495] LOG:  checkpoint starting: end-of-recovery immediate wait
2026-09-27 23:54:08.626 UTC [495] LOG:  checkpoint complete: wrote 58 buffers (0.4%), wrote 3 SLRU buffers; 0 WAL file(s) added, 0 removed, 0 recycled; write=0.001 s, sync=0.001 s, total=0.001 s; sync files=42, longest=0.001 s, average=0.000 s; distance=341 kB, estimate=341 kB; lsn=0/24970A8, redo lsn=0/24970A8
2026-09-27 23:54:08.627 UTC [1] LOG:  database system is ready to accept connections
2026-09-27 23:54:09.976 UTC [596] LOG:  unexpected EOF on client connection with an open transaction
2026-09-27 23:54:12.059 UTC [1] LOG:  untracked child process (PID 597) exited with exit code 137
2026-09-27 23:54:12.059 UTC [1] LOG:  terminating any other active server processes
2026-09-27 23:54:12.061 UTC [1] LOG:  all server processes terminated; reinitializing
2026-09-27 23:54:12.072 UTC [671] LOG:  database system was interrupted; last known up at 2026-09-27 23:54:08 UTC
2026-09-27 23:54:12.076 UTC [671] LOG:  database system was not properly shut down; automatic recovery in progress
2026-09-27 23:54:12.077 UTC [671] LOG:  redo starts at 0/2497120
2026-09-27 23:54:12.079 UTC [671] LOG:  invalid record length at 0/24F1B18: expected at least 24, got 0
2026-09-27 23:54:12.079 UTC [671] LOG:  redo done at 0/24F1378 system usage: CPU: user: 0.00 s, system: 0.00 s, elapsed: 0.00 s
2026-09-27 23:54:12.079 UTC [672] LOG:  checkpoint starting: end-of-recovery immediate wait
2026-09-27 23:54:12.080 UTC [672] LOG:  checkpoint complete: wrote 61 buffers (0.4%), wrote 3 SLRU buffers; 0 WAL file(s) added, 0 removed, 0 recycled; write=0.001 s, sync=0.001 s, total=0.001 s; sync files=42, longest=0.001 s, average=0.000 s; distance=362 kB, estimate=362 kB; lsn=0/24F1B18, redo lsn=0/24F1B18
2026-09-27 23:54:12.081 UTC [1] LOG:  database system is ready to accept connections
2026-09-27 23:54:12.086 UTC [1] LOG:  untracked child process (PID 661) exited with exit code 0
2026-09-27 23:54:15.588 UTC [1] LOG:  untracked child process (PID 778) exited with exit code 137
2026-09-27 23:54:15.588 UTC [1] LOG:  terminating any other active server processes
2026-09-27 23:54:15.590 UTC [1] LOG:  all server processes terminated; reinitializing
2026-09-27 23:54:15.600 UTC [852] LOG:  database system was interrupted; last known up at 2026-09-27 23:54:12 UTC
2026-09-27 23:54:15.604 UTC [852] LOG:  database system was not properly shut down; automatic recovery in progress
2026-09-27 23:54:15.604 UTC [852] LOG:  redo starts at 0/24F1B90
2026-09-27 23:54:15.606 UTC [852] LOG:  invalid record length at 0/2545308: expected at least 24, got 0
2026-09-27 23:54:15.606 UTC [852] LOG:  redo done at 0/2544B68 system usage: CPU: user: 0.00 s, system: 0.00 s, elapsed: 0.00 s
2026-09-27 23:54:15.607 UTC [853] LOG:  checkpoint starting: end-of-recovery immediate wait
2026-09-27 23:54:15.607 UTC [853] LOG:  checkpoint complete: wrote 52 buffers (0.3%), wrote 3 SLRU buffers; 0 WAL file(s) added, 0 removed, 0 recycled; write=0.001 s, sync=0.001 s, total=0.001 s; sync files=42, longest=0.001 s, average=0.000 s; distance=333 kB, estimate=333 kB; lsn=0/2545308, redo lsn=0/2545308
2026-09-27 23:54:15.609 UTC [1] LOG:  database system is ready to accept connections
2026-09-27 23:54:15.614 UTC [1] LOG:  untracked child process (PID 842) exited with exit code 0


----------------------------------------------------------------------
Ran 18 tests in 35.050s

FAILED (failures=1)
RESULT {"tests": 18, "failures": 1, "errors": 0, "skipped": 0}
END 2026-09-27T23:54:34.471154+00:00
```

## Final actual output — exit 0

```text
SOURCE 37b4be3af84e44202522dbdd9ae0aaf2e85b94a4
RUNTIME 3.14.3 (main, Feb  3 2026, 15:32:20) [Clang 17.0.0 (clang-1700.6.3.2)] START 2026-09-27T23:55:20.674057+00:00
migration-release: spine-intake-test-pg-4649 sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a PostgreSQL 18.6 (Debian 18.6-1.pgdg12+2) on aarch64-unknown-linux-gnu, compiled by gcc (Debian 12.2.0-14+deb12u1) 12.2.0, 64-bit
test_ambiguous_existing_schema_and_empty_ledger_refuse (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_ambiguous_existing_schema_and_empty_ledger_refuse) ... ok
test_changed_applied_source_refuses_without_rewriting_history (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_changed_applied_source_refuses_without_rewriting_history) ... ok
test_client_death_before_and_after_commit_preserves_recoverable_prefix (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_client_death_before_and_after_commit_preserves_recoverable_prefix) ... ok
test_cr_reset_and_unicode_escape_boundary_failures_refuse_before_connection (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_cr_reset_and_unicode_escape_boundary_failures_refuse_before_connection) ... ok
test_current_corpus_bootstrap_and_unchanged_repeat (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_current_corpus_bootstrap_and_unchanged_repeat) ... migration-release: current corpus 125 hashes and repeat verified
ok
test_encoded_direct_parsing_control_cannot_escape_transaction (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_encoded_direct_parsing_control_cannot_escape_transaction) ... ok
test_failed_pending_transaction_rolls_back_and_retries (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_failed_pending_transaction_rolls_back_and_retries) ... ok
test_gate_owner_dsn_and_connection_failure (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_gate_owner_dsn_and_connection_failure) ... ok
test_hash_binds_executed_capture_when_source_changes_after_capture (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_hash_binds_executed_capture_when_source_changes_after_capture) ... ok
test_invalid_filenames_and_transaction_envelopes_refuse_before_connection (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_invalid_filenames_and_transaction_envelopes_refuse_before_connection) ... ok
test_ledger_corruption_refuses_before_pending_effect (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_ledger_corruption_refuses_before_pending_effect) ... ok
test_parser_defaults_are_bound_with_utf8_and_real_escape_strings (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_parser_defaults_are_bound_with_utf8_and_real_escape_strings) ... ok
test_parsing_controls_refuse_and_non_utf8_server_is_not_accepted (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_parsing_controls_refuse_and_non_utf8_server_is_not_accepted) ... ok
test_pending_suffix_runs_once (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_pending_suffix_runs_once) ... ok
test_quoted_unicode_comments_crlf_and_escape_strings_preserve_values_and_hash (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_quoted_unicode_comments_crlf_and_escape_strings_preserve_values_and_hash) ... ok
test_required_final_query_failure_is_failure_then_honest_repeat (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_required_final_query_failure_is_failure_then_honest_repeat) ... ok
test_session_lock_excludes_contenders_before_and_between_commits (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_session_lock_excludes_contenders_before_and_between_commits) ... ok
test_wrong_self_record_rolls_back_effect_and_stops_suffix (packages.spine.tests.test_migration_release.MigrationReleaseTests.test_wrong_self_record_rolls_back_effect_and_stops_suffix) ... ok
OWNED_SNAPSHOT {"Init": true, "restart_count": 0, "untracked_child_count": 0, "test_log_observations": [{"time": "2026-09-27T23:55:23.690703+00:00", "returncode": 0, "restart_count": 0}, {"time": "2026-09-27T23:55:37.164808+00:00", "returncode": 0, "restart_count": 0}], "id": "26b005440b80bd87a022b072d007d989a45f6b17ecae331bfe39b677ffc5a55f"}
migration-release: cleaned spine-intake-test-pg-4649

----------------------------------------------------------------------
Ran 18 tests in 34.783s

OK
RESULT {"tests": 18, "failures": 0, "errors": 0, "skipped": 0}
END 2026-09-27T23:55:55.470272+00:00
```

## Architecture-map actual output — exit 0

```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

## All five landing checks actual output — exit 0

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

## Exact reviewed diff

```diff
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

## Owned snapshot summaries

### red

```json
{
  "Id": "427bb164b57dfc35762b6b3a3a1b3e959c56f56c0287638e3b7f7062097c1bd1",
  "Image": "sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a",
  "Init": null,
  "RestartCount": 0,
  "State": {
    "Status": "running",
    "Running": true,
    "Paused": false,
    "Restarting": false,
    "OOMKilled": false,
    "Dead": false,
    "Pid": 594,
    "ExitCode": 0,
    "Error": "",
    "StartedAt": "2026-09-27T23:53:59.656898632Z",
    "FinishedAt": "0001-01-01T00:00:00Z"
  },
  "NetworkMode": "none",
  "PortBindings": {},
  "Memory": 1073741824,
  "NanoCpus": [phone-shaped numeric value redacted],
  "PidsLimit": 128,
  "ReadonlyRootfs": true,
  "Tmpfs": {
    "/tmp": "rw,nosuid,nodev",
    "/var/lib/postgresql": "rw,nosuid,nodev,size=512m",
    "/var/run/postgresql": "rw,nosuid,nodev"
  },
  "Mounts": [],
  "restart_marker_count": 4,
  "untracked_child_marker_count": 8,
  "test_log_observations": [
    {
      "time": "2026-09-27T23:54:02.876767+00:00",
      "returncode": 0,
      "restart_count": 0
    },
    {
      "time": "2026-09-27T23:54:16.478038+00:00",
      "returncode": 0,
      "restart_count": 4
    }
  ]
}
```

```text
PID                 PPID                USER                COMMAND             COMMAND
594                 570                 999                 postgres            postgres
2510                594                 999                 postgres            postgres: io worker 0
2511                594                 999                 postgres            postgres: io worker 1
2512                594                 999                 postgres            postgres: io worker 2
2514                594                 999                 postgres            postgres: checkpointer
2515                594                 999                 postgres            postgres: background writer
2516                594                 999                 postgres            postgres: walwriter
2517                594                 999                 postgres            postgres: autovacuum launcher
2518                594                 999                 postgres            postgres: logical replication launcher
```

### final

```json
{
  "Id": "26b005440b80bd87a022b072d007d989a45f6b17ecae331bfe39b677ffc5a55f",
  "Image": "sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a",
  "Init": true,
  "RestartCount": 0,
  "State": {
    "Status": "running",
    "Running": true,
    "Paused": false,
    "Restarting": false,
    "OOMKilled": false,
    "Dead": false,
    "Pid": 5502,
    "ExitCode": 0,
    "Error": "",
    "StartedAt": "2026-09-27T23:55:20.89248792Z",
    "FinishedAt": "0001-01-01T00:00:00Z"
  },
  "NetworkMode": "none",
  "PortBindings": {},
  "Memory": 1073741824,
  "NanoCpus": [phone-shaped numeric value redacted],
  "PidsLimit": 128,
  "ReadonlyRootfs": true,
  "Tmpfs": {
    "/tmp": "rw,nosuid,nodev",
    "/var/lib/postgresql": "rw,nosuid,nodev,size=512m",
    "/var/run/postgresql": "rw,nosuid,nodev"
  },
  "Mounts": [],
  "restart_marker_count": 0,
  "untracked_child_marker_count": 0,
  "test_log_observations": [
    {
      "time": "2026-09-27T23:55:23.690703+00:00",
      "returncode": 0,
      "restart_count": 0
    },
    {
      "time": "2026-09-27T23:55:37.164808+00:00",
      "returncode": 0,
      "restart_count": 0
    }
  ]
}
```

```text
PID                 PPID                USER                COMMAND             COMMAND
5502                5478                root                docker-init         /sbin/docker-init -- docker-entrypoint.sh postgres
5514                5502                999                 postgres            postgres
5652                5514                999                 postgres            postgres: io worker 0
5653                5514                999                 postgres            postgres: io worker 1
5654                5514                999                 postgres            postgres: io worker 2
5655                5514                999                 postgres            postgres: checkpointer
5656                5514                999                 postgres            postgres: background writer
5658                5514                999                 postgres            postgres: walwriter
5659                5514                999                 postgres            postgres: autovacuum launcher
5660                5514                999                 postgres            postgres: logical replication launcher
```

## Preserved original evidence and artifact inventory

All paths below are relative to this scratchpad; full snapshot JSON contains untruncated logs, inspect and process output. SHA-256 values are calculated over actual files:

```text
04c1080281bebb09c7b54f20cc3d0803351fdfe39dfd6a3bd372335762d97a45  makers/migration-fixture-INVESTIGATE-4646.md
cc10c2b1c8e8330910ae7b4b05795742a089eef408846d430283141f6a76311b  makers/migration-fixture-MAKER-4646.md
e80541b23ad8427f62dcbca6d119a13a15a904d6b126f611846a8c7c6f75438e  migration-fixture-diagnostic-4646.py
412a078b3ee1e3ec1ffcf04ff9349d57dc09ce5a1024b018ab605baa87df1118  migration-fixture-reproduction-4646.log
ce3d3d62bc9e684435f804f6ee358662c1ccbf1d362be8f32d1f843e6fb2b773  worker-cleanup-local-oracle.log
0820e3fb42a3e6f05b57e7e4a105128d1a01d915c9c5dc5b1625414056aad6b2  migration-fixture-door-diagnostic-4649.py
0ac903f298133b9e47e6553e590c89aa9207b1a510ea7cb78d92b0a1c1927ca4  migration-fixture-door-red-4649.log
bbc30db42d484d1c4549437ac3c7f23e2ff5d50708cfc5a88765a7a901645062  migration-fixture-door-final-4649.log
d808f2efbd9c03357e9475f533bb0ab41ab3671211d356850715187f9688641a  migration-fixture-door-red-snapshot-4649.json
0e5e2be19c711dc5e289c9e8e7fc0044dd2bfa7abc873ada56fb0cbec150307e  migration-fixture-door-final-snapshot-4649.json
658e5e1f55cb688e154b1ec9137b8351c6916d776479ccd221e86a12215a6d5c  migration-fixture-door-ast-4649.json
8403e2bca76fd7e5f0e13213902a528b7d9d64cd5707b577232c9971bd30190a  migration-fixture-door-archmap-4649.log
c6656b698c5f01a12b660c1b984c8c0be8abc0249662e880f731d43052b4617c  migration-fixture-door-landing-4649.log
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  migration-fixture-door-closure-4649.log
```

The original investigation and its runner/log digests match the preserved maker handback. The complete investigation remains in its original file, including all qualifications; it was not rewritten. The observed original oracle tail records `FATAL: the database system is not yet accepting connections` and `DETAIL: Consistent recovery state has not been yet reached`, without a failed test-method header. Its RED status is not replaced by the module results above.
