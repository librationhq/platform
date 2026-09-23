# Migration release verification — 2026-09-14

**The current release runner is unsuitable for repeat releases or interrupted-release recovery.** The unchanged `infra/migrate.sh` successfully applied the 123 migration files from primary `main` at `eb18e296d91b619dfa7359eb26694c789e6d84c7` to a fresh disposable PostgreSQL database. Its next invocation failed at migration 0001. Three additional controlled cases exposed weaknesses in checksum verification. These are P1 release-readiness defects, not evidence that a deployed database was damaged.

This is **T0, report-only verification using fictional local data**. The experiment touches no person-risk or production boundary. The eventual migration repair affects release integrity and must receive the applicable independent review and reserved safeguard-change disposition. No runner, migration, product, canon or safeguard was changed in this investigation.

## What was exercised

`probe.py` runs the real, unchanged Bash release runner against real PostgreSQL 18.6, using container `psql` through a transport shim because host `psql` is unavailable. Each SQL file is read once and those captured bytes are sent over stdin. Named faults operate only on the probe's own process or temporary files. The database has no network, published ports, host mounts or persistent data volume; it runs in a uniquely named, resource-bounded container with a read-only root filesystem and temporary PostgreSQL storage.

The real corpus is extracted from the named `main` commit, including migrations 0001–0123. The unlanded 0124 is excluded. The other cases use one explicitly synthetic migration with replay-tolerant DDL, an intentional effect counter and the existing ledger shape. They isolate runner behavior; they do not claim that the real corpus can silently replay past 0001.

Eight runner invocations establish the following five defects:

| Defect and case | Observed result | Practical consequence |
| --- | --- | --- |
| Repeat release: `main_first`, `main_repeat` | Fresh run exits 0 and reports 123 reconciled rows. Repeat exits 3: `relation "schema_migrations" already exists`. Direct before/after ledger reads compare equal. | The runner replays applied migrations instead of selecting the pending suffix. A successful first installation does not qualify the update path. |
| Historical checksum replacement: `history_initial`, `history_changed` | After an already-applied synthetic file is edited, the second run exits 0, increments its effect counter to 2 and replaces the stored historical hash with the edited file's hash. | Checking hashes after overwriting them cannot establish that previously applied bytes remain unchanged. This is an isolated algorithm defect; the real corpus currently fails earlier on replay. |
| Interrupted release: `main_killed_before_hash`, `main_resume_after_kill` | Actual SIGKILL after real migration 0001 commits, before the separate checksum update, leaves ledger row `0001|(computed by the apply harness at apply time)`. Restart exits 3 at the existing table. | Migration effects and their true checksum are not atomic; the current runner cannot resume this demonstrated interrupted state. |
| Verification read failure: `final_read_failure` | The shim deliberately makes the final ledger SELECT exit 73. The outer runner exits 0 and prints `every sha matches its file`. | Failure in the process-substitution producer is not propagated. This is a deliberately injected transport failure, not an observed database outage. |
| File changes after execution: `changed_after_execution` | A comment is appended to the owned synthetic file after its captured SQL commits. The runner exits 0 and stores the later file's digest, which differs from the bytes submitted to PostgreSQL. | The recorded checksum can describe bytes other than those executed. Release inputs must be captured and bound before application. |

The JSON field `sql_files_executed` is a legacy label in this probe: its entries are **submission attempts recorded before psql returns**, not proof of committed migrations. In particular, each failed repeat has one attempted file, not one applied migration. The successful full-corpus run is supported by the actual psql calls, their successful completion and the runner's reconciliation; the trace count alone is insufficient. The before/after full ledger strings were compared in memory but are not retained in the result, which retains the equality result.

## Smallest adequate repair and acceptance

Keep the explicit release gate, separate schema-owner connection, ordered migration corpus, portable checksums, migration ledger and stop-on-SQL-error behavior. The scratch harness intentionally recreates its database; its replay-all approach must not be copied into a persistent release runner. A new general migration framework is not justified by these findings.

The repair should satisfy these observable conditions:

1. Before any schema write, validate unique ordered versions and compare the applied ledger with the captured migration manifest. Refuse changed historical hashes, holes or unexplained ledger rows. Do not overwrite the evidence to make it agree.
2. Apply only the pending suffix. An identical repeat performs no migration effects and leaves the ledger unchanged; adding a pending migration applies it exactly once.
3. Hold one database release lock from preflight through application and final verification. A competing release must wait within an explicit bound or refuse, then reread state before acting. This investigation inspected the missing serialization mechanism; it did not run a concurrent-release experiment.
4. Commit each migration's effects, self-record and true captured checksum atomically. The existing SQL files contain their own `BEGIN`/`COMMIT`; merely adding an outer transaction does not establish this property. Preserve historical bytes and explicitly validate how their transaction boundaries are handled.
5. Execute and hash the same captured bytes. Fail if a required verification query fails; a missing result is not agreement.
6. Prove clean bootstrap, identical repeat, append-only update, historical tampering, simultaneous release attempts, SQL failure and process interruption against real PostgreSQL. A failed pending migration must leave its effects and ledger record absent, preserve the successful prefix, stop later migrations and permit a verified retry.

These are engineering acceptance conditions. They do not select hosting, authorize cloud access, change the reserved gate, or authorize handling an existing ambiguous production ledger automatically. A discovered ambiguous deployed history would require a concrete recovery assessment rather than blind reconciliation.

## Evidence and limits

- Runner SHA-256: `051164aa1c4c539529c027b8c02de398fe4ebbafda01287cb5091e92664f9730`.
- Probe SHA-256: `bf06987f1881b4733ade4f5527f140697b0ad795917e04a0c8271779e3d4b996`.
- Root result: `probe-results.json`, SHA-256 `f3ab7bb9c55a9bd9ca2814a604c78073d5ddfa8a8c602e6e2fb1cd07ff1e0791`; includes all 123 source-file digests, stdout/stderr, exit statuses, fault checkpoints and container settings.
- Immutable image: `postgres@sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2`; actual server reports PostgreSQL 18.6 on aarch64 Linux.
- Root container `libration-migration-probe-28be635bdd47` was removed by exact name, exit 0. Temporary corpus and fixture copies were deleted by the probe. The shared downloaded image was retained.
- The independent reproduction and its limits belong in `independent-review.md` and `independent-results.json`; those records determine whether independent verification is complete.

No RDS, IAM, release concurrency, deployment rollback, complete oracle or production qualification is established by this local probe. The existing full-oracle RED remains unresolved. The previously reviewed 21-file product submission was rehashed after the root probe and remains unchanged; primary `main` remains at the named commit with zero porcelain entries. The four parked campaign packages were not reopened.

**Recorded stop:** this investigation establishes defects and repair acceptance only. No implementation or landing is armed by this report. The next dependent act is a bounded migration-runner repair after the decision-session and applicable authority conditions are satisfied; existing unanswered founder questions remain pending, with no answer inferred.
