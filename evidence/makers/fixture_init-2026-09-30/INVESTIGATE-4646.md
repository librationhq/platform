*Transformed at landing (door 4708's A4; PR-154 (2)): after copy-report.py made this copy, maker 4715's script copy_all.py prefixed 6 line(s) of the form `<64 hex digits>  <path>` (the digest-claim shape that evals/check_landing.py's check 4 reads as a claim about the landing's own tree) with `[sha256 line, transformed at landing]` followed by one space, and wrote this paragraph; nothing else differs from copy-report.py's output. The original is `exchange/session-prepared-2026-09-25/makers/migration-fixture-INVESTIGATE-4646.md` on the branch `claude/checkpoint-continuation-20260923` at commit `c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9`, sha256 8995165e4750a8bfc3ef346cab7680ece3671bbb8df0092aa6405895f94da1f5.*

*Landed copy: 8 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Public evidence copy: one Docker NanoCpus resource-limit value rejected by the existing person-data guard as phone-shaped is redacted below. The original complete report remains unchanged in the local scratchpad. Apart from this declared redaction and separately disclosed copy-report redactions, nothing differs from the report.*

# INVESTIGATE 4646 — migration release fixture

Status: **bounded investigation complete, with unresolved original failure attribution; no cure implemented.**

The ordinary, unchanged module passed 18 tests in 36.243 seconds. It nevertheless caused **four PostgreSQL internal crash recoveries** inside its existing client-death test. This is a confirmed fixture defect/mechanism exposed by its logs, and a strong explanation for the original recovery-state connection error. The original error itself did not reproduce; its lost test identity cannot be recovered from the provided oracle tail. The original full oracle remains **RED**, not superseded by this module pass.

## Scope and authority

T0, off-cliff, report-only investigation. Only the existing assigned checkout and local worker 4646 were used. No source/canon edits, no new probes that kill/fault processes, no source/config/package changes, no installation, no external services, no full oracle rerun, no new worktree, no agents spawned. The existing module's own disconnect cases ran unchanged. All authored files are in the assigned scratchpad, outside source. No vault, `.env`, sheets, forbidden lanes, DOSSIER, or ANSWERS contents read. `tools/session.py status` was not run. No recursive exchange/evidence search. The investigate skill supplied the evidence-first method; its broader mutation, telemetry and external-search workflow did not override the bounded brief. Skill and doctrine reads initially exceeded output budgets; focused reads covered the actual Card, adapter, walls and source used for this report. The first START_HERE read was from the inherited primary cwd; subsequent source work used the assigned checkout explicitly.

## Source identity and pins

Commands (assigned checkout as workdir; all git uses absolute `-C`):

```text
rg 'CARD_SHA256' 3_Engineering.md
shasum -a 256 1_Vision.md
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' status --short
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' log -1 --format='%H %D'
```

Relevant actual output:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
[sha256 line, transformed at landing] 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
[status --short: no output]
3d8eec6debb9a6fa1fbc31ad0e9bdbef548defe1 HEAD -> codex/land-worker-seams-cleanup-2026-09-28
```

`git -C ... diff ac26388c7d8173a6d0942dbbfb351a58ace913b3..3d8eec6debb9a6fa1fbc31ad0e9bdbef548defe1 -- packages/spine/tests/test_migration_release.py packages/spine/tests/db_util.py` produced no output. The fixture and db_util are unchanged by this branch's cleanup changes.

`git -C ... log -5 --oneline -- packages/spine/tests/test_migration_release.py` returned:

```text
5189453d infra: the migration release runner (U2) — migration-release-cure integration/v2, as reviewed
```

`shasum -a 256`:

```text
[sha256 line, transformed at landing] b0fbacec4d7612ef0c14875c8e8be4e458c5c62dc0d532b9ecc7ca0319c10ff3  packages/spine/tests/test_migration_release.py
[sha256 line, transformed at landing] 1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673  packages/spine/tests/db_util.py
[sha256 line, transformed at landing] 01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c  infra/migrate.sh
```

## Original evidence

`tail -100 scratchpad/worker-cleanup-local-oracle.log` contains only the tail of the failed shard, not the failed method/header. It records the exact SQL-helper argv, PostgreSQL database `postgres`, worker 4, exit 2, and:

```text
psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.5432" failed: FATAL:  the database system is not yet accepting connections
DETAIL:  Consistent recovery state has not been yet reached.
Ran 371 tests in 515.438s
FAILED (failures=1)
statespec-shards: RED ❌ · 131 modules · 2530 tests · 6 shards
== RESULT: RED ❌ ==
```

Other top-level checks are recorded as passing (with the oracle's explicit waivers remaining waivers). This report makes no stronger claim about them.

## Source-bound hypotheses before reproduction

The fixture's own setUpClass at lines 103–147 creates a fresh constrained container and waits with `pg_isready -h 127.0.0.1`. It does not call db_util.start_db, and its TCP probe differs from db_util's socket probe. An initialization-server socket readiness race was not supported.

`sql` at lines 96–100 raises immediately on psql failure. Calls targeting `postgres` occur in class setup/version query, each test's CREATE/DROP DATABASE, ALTER DATABASE cases, ASCII database setup/cleanup, and the client-disconnect poll at lines 390–392. The failing argv alone therefore cannot identify the original method.

The client-death test at lines 372–409 runs four existing combinations: bootstrap before/after commit, then pending-suffix before/after commit. `kill_client` at lines 251–262 kills the PID in each attempt's `.client` file, then the PID in `.waiter`. The client PID is written by a shell that then `exec psql`; the checkpoint is implemented by psql `\! sh -c ...`, creating command descendants. The Docker invocation has no `--init`. This made process adoption/reaping a source-bound hypothesis; numeric PID reuse/wrong-target identity and resource failure were alternatives, not assumed facts.

## One reproduction and instrumentation

Full diagnostic runner bytes: `scratchpad/migration-fixture-diagnostic-4646.py`.

Exact execution:

```sh
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4646 python3 '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/migration-fixture-diagnostic-4646.py' > '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/migration-fixture-reproduction-4646.log' 2>&1
```

Exit 0. The runner imports the unchanged module, loads all its tests, delegates every original command and assertion, and records command arguments/results and test start/stop timestamps. It wraps class cleanup to inspect the owned label, capture Docker logs, stats, process list and cgroup/filesystem counters, then calls the original cleanup in `finally`. It adds no sleeps or fault mechanisms and changes no test bodies, assertions, fixture launch options, or cleanup semantics. File I/O instrumentation adds timing overhead; this is not claimed to reproduce the original six-shard load.

The initial local Docker version query under the sandbox returned `permission denied while trying to connect to the docker API at unix://~/.docker/run/docker.sock`. This was a sandbox socket restriction, **not automatic approval rejection**. The same local access under requested escalation succeeded, as did the authorized one-module run.

Actual run output:

```text
SOURCE 3d8eec6debb9a6fa1fbc31ad0e9bdbef548defe1
RUNTIME 3.14.3 (main, Feb  3 2026, 15:32:20) [Clang 17.0.0 (clang-1700.6.3.2)] START 2026-09-27T23:35:48.376783+00:00
migration-release: spine-intake-test-pg-4646 sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a PostgreSQL 18.6 (Debian 18.6-1.pgdg12+2) on aarch64-unknown-linux-gnu, compiled by gcc (Debian 12.2.0-14+deb12u1) 12.2.0, 64-bit
Ran 18 tests in 36.243s
OK
END 2026-09-27T23:36:24.621057+00:00 tests 18 failures 0 errors 0
```

Versions from `docker version --format '{{json .}}'`: client and server 29.8.0; Docker Desktop 4.91.0 (239619); server arm64 Linux 7.0.12-linuxkit; containerd 2.3.4; runc 1.4.3; docker-init 0.19.0. Python 3.14.3. `docker image inspect pgvector/pgvector:pg18 --format '{{.Id}} {{json .RepoDigests}} {{.Created}}'`:

```text
sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a ["pgvector/pgvector@sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a"] 2026-08-13T21:28:04.803847094Z
```

## Confirmed recovery mechanism, with limits

The ordinary init server [74] listened only on its Unix socket and shut down cleanly. The final server [1] listened on TCP and was ready at 23:35:49.478824Z. All four later crash recoveries were inside `test_client_death_before_and_after_commit_preserves_recoverable_prefix`, whose recorded span was 23:35:51.673001Z–23:36:05.323685Z.

The first event's exact log sequence:

```text
23:35:52.124 UTC [262] LOG: unexpected EOF on client connection with an open transaction
23:35:54.210 UTC [1] LOG: untracked child process (PID 263) exited with exit code 137
23:35:54.210 UTC [1] LOG: terminating any other active server processes
23:35:54.212 UTC [1] LOG: all server processes terminated; reinitializing
23:35:54.228 UTC [337] LOG: database system was not properly shut down; automatic recovery in progress
23:35:54.247 UTC [1] LOG: database system is ready to accept connections
```

Journal/log correlation (all UTC on 2026-09-27):

| Existing subtest order | Recorded killed client PID | Recorded killed waiter PID | Untracked child exiting 137 | Recovery starts (terminate log) | Next postgres query dispatched | Ready again |
|---|---:|---:|---:|---|---|---|
| bootstrap, before | 256 | 264 | 263 | 23:35:54.210533 | 23:35:54.220577 | 23:35:54.247944 |
| bootstrap, after | 412 | 420 | 419 | 23:35:57.412580 | 23:35:57.421909 | 23:35:57.433889 |
| suffix, before | 588 | 596 | 595 | 23:36:00.879466 | 23:36:00.888979 | 23:36:00.900840 |
| suffix, after | 773 | 781 | 780 | 23:36:04.473373 | 23:36:04.483477 | 23:36:04.494899 |

All four SQL commands returned `0` after readiness. Their **host dispatch timestamps**, not their server arrival timestamps, fall inside recovery; Docker exec overhead let the actual connection succeed on this run. A longer recovery or faster connection plausibly produces the original FATAL. The polling helper would not retry that exception: `sql` raises before its predicate returns false.

The log PID is one less than each recorded inner waiter PID. It is not the PID passed to `kill`, and not the psql client's server backend (first backend 262 versus psql client 256). The source's outer psql `\!` command shell, left orphaned after client death, is the strong process-identity explanation: its inner waiter dies, it exits 137, and postmaster as PID 1 reaps it as an untracked child and restarts its server children. We did **not capture /proc lineage while paused**, so the exact outer-shell PPID graph is an inference, explicitly not a proven PID map. No evidence showed PID reuse or an accidental direct backend kill. The observed postmaster reaction and four internal recoveries are direct log facts.

The fixture's inspect reports entrypoint `docker-entrypoint.sh`, command `postgres`, network `none`, no port bindings, and no `HostConfig.Init` field. PostgreSQL logs identify postmaster PID 1. Docker's `RestartCount` is zero because these are internal PostgreSQL child-process restarts, not container restarts. Thus checking only Docker's restart counter would miss the defect.

## Resources and alternative causes

Full pre-cleanup inspect is in the command journal. Container ID `dcc7c545f52f2e36dd83a75550a0078c0e9e810f11065d35793b9c50a6f3756a`, owner label `b2b1e7621096434290740824baec5d4f`. State running; OOMKilled false; RestartCount 0. Limits: memory 1073741824, NanoCpus [phone-shaped numeric value redacted], PidsLimit 128. Stats reported 197.8MiB / 1GiB and 9 PIDs at capture.

Cgroup and filesystem output:

```text
memory.events: low 0; high 0; max 0; oom 0; oom_kill 0; oom_group_kill 0; sock_throttled 0
memory.current 220381184
memory.peak 319062016
memory.max 1073741824
pids.events max 0
pids.current 11
pids.peak 20
pids.max 128
/var/lib/postgresql: tmpfs 512M, used 55M, available 458M, 11%
/dev/shm: 64M, used 1.1M, available 63M, 2%
/tmp: tmpfs 3.9G, used 216K, available 3.9G, 1%
```

These counters reject container resource exhaustion as the explanation for **this run's four recoveries**. They do not retrospectively measure worker 4's original six-shard run, nor exclude host-wide pressure there. End-of-run disk use is not a peak. There was no captured backend OOM/fork failure/disk-full event; the observed repeated trigger is the untracked exit 137 after the test's kills.

## Proposed smallest cure and meaningful failure-first witness — NOT IMPLEMENTED

Candidate: add Docker `--init` to this custom fixture's existing `docker run` call (around line 131), so an init process rather than PostgreSQL becomes PID 1 and reaps orphan command descendants. This directly addresses the observed lifecycle problem while preserving client-death assertions, isolation, limits and ownership cleanup. It is a proposed cure, not a verified cure; no launch-option change was made.

A meaningful authorized future regression witness should fail on the current source **even when the existing 18 tests pass**: retain an independent sentinel PostgreSQL session through the existing client-death checkpoints and require its continuity, or assert from the owned server's logs that these ordinary disconnect cases do not terminate/reinitialize the server. The already captured four `all server processes terminated; reinitializing` events provide failure-first evidence for that invariant. Commit/run the specific witness on the old source to prove it fails, then apply the candidate and verify no reinitialization and all existing rollback/prefix assertions still pass. Avoid `pg_postmaster_start_time()` or Docker RestartCount alone: the same postmaster survives these internal child restarts. Do not cure with a blanket retry, added sleep, removed kill coverage, relaxed assertions, or larger limits; those would hide or miss the observed mechanism.

The stronger claim “this was the exact original failing method” remains unproven because original shard test identity/logs were not retained and the ordinary reproduction passed. Original attribution is narrowed sharply to the documented recovery windows, not solved. No additional blind runs or new fault mechanisms were used. No source cure is authorized in this assignment.

## Full evidence files and final state

All paths below are under `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/`:

- `migration-fixture-diagnostic-4646.py`: full external diagnostic runner bytes.
- `migration-fixture-reproduction-4646.log`: full verbose module output plus full diagnostic output.
- `migration-fixture-commands-4646.jsonl`: every class command's actual arguments, input and result, test boundaries and full pre-cleanup inspect; unchanged cleanup's successful removal is included.
- `migration-fixture-snapshot-4646-0.json`: full timestamped Docker/PostgreSQL stdout/stderr before cleanup.
- `migration-fixture-snapshot-4646-1.json`: Docker stats.
- `migration-fixture-snapshot-4646-2.json`: process list before cleanup.
- `migration-fixture-snapshot-4646-3.json`: cgroup counters and filesystem use.
- `worker-cleanup-local-oracle.log`: supplied original oracle output; not rewritten.

An ad hoc inspect-summary extraction initially raised KeyError on `HostConfig.Init`; a corrected read reported the field absent. This was a post-run analysis script error, not a fixture failure. It altered nothing.

Final verification, exit 0:

```text
docker ps -a --filter name=spine-intake-test-pg-4646 --format '{{.ID}} {{.Names}} {{.Status}}'
[no output]
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' status --short
[no output]
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' log -1 --format='%H %D'
3d8eec6debb9a6fa1fbc31ad0e9bdbef548defe1 HEAD -> codex/land-worker-seams-cleanup-2026-09-28
```

Durable learning: a passing client-death module can still restart PostgreSQL internally when the server is PID 1 and adopts command descendants; collect server logs before cleanup, not just test return code or Docker RestartCount. No cost/token estimates were invented. **Explicit stop: report returned to parent; no further run or cure armed by this worker.**

Final evidence addendum: `cmp` between the primary and assigned checkout's `START_HERE.md` exited 0 with no output, confirming the initially read door's bytes match the assigned cut. Final `git status --porcelain=v1` again printed nothing. Artifact SHA-256 values:

```text
[sha256 line, transformed at landing] e80541b23ad8427f62dcbca6d119a13a15a904d6b126f611846a8c7c6f75438e  migration-fixture-diagnostic-4646.py
[sha256 line, transformed at landing] 412a078b3ee1e3ec1ffcf04ff9349d57dc09ce5a1024b018ab605baa87df1118  migration-fixture-reproduction-4646.log
```
