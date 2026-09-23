# Independent migration-release verification — 2026-09-14

**ACCEPT the bounded probe results and corrected FINDINGS.md as evidence of release-readiness defects. REFUSE any interpretation that the current runner is qualified for repeat release or interrupted-release recovery.** One successful independent reproduction matched all eight root case outcomes. No repair, landing, cloud operation or full-platform qualification is approved.

Reviewer: delegated independent reviewer `approval_code_review_one`, author of neither probe nor findings. T0, report-only, off-cliff. The only new repository artifacts I wrote in this investigation are this review and the explicitly authorized byte-identical independent JSON result.

## Exact source and evidence

| Artifact | SHA-256 |
| --- | --- |
| [infra/migrate.sh](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/infra/migrate.sh>) | `051164aa1c4c539529c027b8c02de398fe4ebbafda01287cb5091e92664f9730` |
| [probe.py](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/migration-release-verification-2026-09-14/probe.py>) | `bf06987f1881b4733ade4f5527f140697b0ad795917e04a0c8271779e3d4b996` |
| [probe-results.json](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/migration-release-verification-2026-09-14/probe-results.json>) | `f3ab7bb9c55a9bd9ca2814a604c78073d5ddfa8a8c602e6e2fb1cd07ff1e0791` |
| [independent-results.json](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/migration-release-verification-2026-09-14/independent-results.json>) | `a40d1e9fea7f9c24d00baff07afa2a5dcccb1a8fbb1520121feb2a738a8e9fe9` |
| [FINDINGS.md, corrected](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/migration-release-verification-2026-09-14/FINDINGS.md>) | `7017423c444c9580744bcf6df97be8cecec7738fc91d7d09b2375bc4ef454af9` |
| [0001_tenants_and_rls.sql](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/db/migrations/0001_tenants_and_rls.sql>) | `f98064ad0abb25928bc2f1005c67626bc7cae642564ba82d15f3b4da4c1471df` |

Finite read/execute scope: those files; the real 0001 source; and, through the inspected probe, fictional temporary copies of the 123 migration files at commit `eb18e296d91b619dfa7359eb26694c789e6d84c7`. No unlanded 0124 was included. Each result records all 123 source digests; independent and root sets compare equal. I did not inspect protected paths, parked packages, credentials, production data or the full oracle.

The fixed image was `postgres@sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2`, used with `--pull=never`. The actual server reported PostgreSQL 18.6 on aarch64 Linux/musl. The runner itself executed under host GNU Bash 3.2.57 on macOS, with the shim transporting each captured file to real container psql over stdin. This does not qualify a future Linux release image, Amazon RDS or its privileges.

## Independently reproduced observations

| Case | Independent result | Evidence boundary |
| --- | --- | --- |
| `main_first` | Exit 0; 123 file submissions; runner reports 123 reconciled rows. | Actual pinned migration corpus, fresh disposable database. |
| `main_repeat` | Exit 3 on existing `schema_migrations` at 0001; direct ledger comparison unchanged. | Actual corpus. It fails before later migrations, rather than silently replaying the whole corpus. |
| `history_initial` / `history_changed` | Both exit 0; changed historical file hash replaces the old hash; effect count becomes 2. | Synthetic fixture with replay-tolerant DDL and a deliberately repeated effect. |
| `main_killed_before_hash` | Exit -9; injected SIGKILL reached; real 0001 leaves its committed placeholder hash. | Actual 0001, controlled interruption before the separate checksum UPDATE. |
| `main_resume_after_kill` | Exit 3 at the existing ledger table. | Actual corpus cannot resume this demonstrated committed-SQL/unreconciled-hash state. |
| `final_read_failure` | Injected final SELECT producer exit 73; outer runner exits 0 and says every hash matches. | Synthetic fixture plus explicit transport failure; not a measured database outage. |
| `changed_after_execution` | Exit 0; stored hash equals the file after a comment was appended, and differs from the captured bytes sent to psql. | Controlled mutation of an owned synthetic file after its SQL succeeds. |

The five conclusions follow from the unchanged source:

- [migrate.sh lines 77–85](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/infra/migrate.sh:77>) always submit every migration and overwrite its checksum. That establishes neither pending-only application nor immutable historical comparison.
- [0001 lines 18–22](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/db/migrations/0001_tenants_and_rls.sql:18>) create the ledger table without a replay guard; lines 67–70 commit a placeholder hash. The later shell UPDATE is a different psql call, creating the reproduced crash boundary.
- [migrate.sh lines 95–110](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/infra/migrate.sh:95>) treat the process-substitution producer as if its output being absent were a successful empty iteration. The injected producer failure does not set `mismatch` or stop the final green message.
- Hashing the file after its psql call at line 81 can bind a later file version. The mutation probe demonstrates that exact timing weakness, not an observed attack against a read-only deployed artifact.

## Probe and report accuracy

The inspected probe confines faults to its own migration process or temporary files. Its unique container uses network `none`, no published ports or host binds, a read-only root filesystem, tmpfs PostgreSQL storage, a 1 GiB memory limit and two CPUs. It removes only its own generated name. It reads the immutable base corpus and checks the runner hash before use and after completion. No result-invalidating probe defect was found.

Two evidentiary cautions matter. First, `sql_files_executed` is logged before psql returns; it records file submission attempts, not committed migrations. The corrected findings state this explicitly. Second, the full before/after main ledger strings were compared by the probe but not retained: the JSON contains the equality boolean. The source, successful psql calls, captured outcomes and independent reproduction support the bounded conclusions; trace length alone does not.

I reported that FINDINGS.md initially called the synthetic migration “idempotent.” Its effect INSERT intentionally runs again. The parent corrected line 11 to replay-tolerant DDL with an intentional effect counter. No remaining material factual overclaim was found in the corrected report. Its proposed repair conditions are clearly future acceptance criteria. Concurrent releases, RDS behavior and the future transaction-boundary implementation were not tested by this experiment. Requirements for locking and atomic recorded effects are engineering conclusions, not newly exercised features.

The probe's cleanup is recorded rather than asserted as part of `probe_completed`, and a failure before `docker run` returns can lack a cleanup record. Therefore I independently checked the exact names below. These limitations do not invalidate either successful result.

## Independent launch history and cleanup

The first independent invocation wrote [/private/tmp/libration-migration-independent-20260914-0915.json](/private/tmp/libration-migration-independent-20260914-0915.json), SHA `5efd52765ce9cd13c283447e285f49a5a6b96cce43e52424bf058b940645982c`. It exited 1 during Docker launch, ran no cases and recorded no cleanup. A direct read-only Docker diagnostic showed permission denied on the Docker socket under the sandbox. This failed launch is not migration evidence. Its attempted name was `libration-migration-probe-53e3643a29e6`.

After normal approval review allowed the exact bounded operation, a second invocation wrote [/private/tmp/libration-migration-independent-20260914-0916.json](/private/tmp/libration-migration-independent-20260914-0916.json). It terminated with exit 0, all eight outcomes matched, `runner_unchanged` was true, and its cleanup removed `libration-migration-probe-c431666a78c0` with exit 0 and empty stderr. The successful JSON was copied byte-for-byte to the durable independent result linked above; the bytes and hash were verified equal.

A final read-only Docker inspection of each of these two exact names returned exit 1 with “No such container.” No other container was inspected or changed. The root probe's process/container were not touched. The shared image was retained. There was exactly one successful independent reproduction and no subsequent rerun.

**Explicit stop:** verification is complete. The runner and migration corpus remain unchanged. This report establishes defects and bounded repair acceptance only; it arms no implementation, reserved safeguard change, deployment or production-history reconciliation.

