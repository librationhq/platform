# Independent review two — integrated migration candidate

14 September 2026. Reviewer: `/root/migration_cure_review_two`. T0, off-cliff,
fictional, report-only preparation. I did not make this runner or its maintained
test module. This review neither enacts release authority nor supplies a full
oracle, CI result, deployment qualification or formal E16.2 review.

**The exact three-file candidate is refused for one concrete test-integration
cleanup defect.** The v4 correction cures the recorded encoded-control failure,
and the maintained regressions provide substantial real database coverage. The
remaining defect is in the test container's integration with ordinary shard
cancellation, not a newly demonstrated migration atomicity failure.

## Exact reviewed object

- `candidate.patch`: SHA-256
  `e339425e7b555bebf832712a09673f3a14f335f30e09ad08555785843eda25cf`.
- New `packages/spine/tests/test_migration_release.py`: SHA-256
  `f4df02c407d20eab9b08bb768e160a943af7c5b9397c17c6d20ae05f54aeba14`.
- Reconstructed `infra/migrate.py`: SHA-256
  `c6d60cbd27f1cf0803e63234be7561b003f0279c1453e0520859fe65331946af`.
- Reconstructed `infra/migrate.sh`: SHA-256
  `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c`.

I applied this patch only in an owned finite temporary overlay, starting with
the actual public wrapper and `db_util.py`. Each of the three resulting files
matched the named candidate bytes. I read the complete helper, wrapper and
544-line test module, the public `infra/README.md` contract, `db_util.py`, the
relevant discovery/partition/cancellation functions in
`evals/statespec_shards.py`, and the relevant Python/toolchain/oracle workflow
steps. No actual product file, migration, gate, index, ref or canon was edited.

## P2 — ordinary shard cancellation strands the new PostgreSQL container

The maintained module creates `spine-release-test-<uuid>` at lines 108–109 and
registers removal as a unittest class cleanup at line 128. Normal completion
and ordinary assertion failure can run that cleanup. The actual shard runner's
`_die()` instead sends **SIGKILL** to each worker group
(`evals/statespec_shards.py:410–415`), then `sweep()` removes only
`spine-intake-test-pg-<worker>` (`:396–399`). Python cleanup cannot run after
SIGKILL, and the new identity is outside the sweep's ownership protocol.

The consequence is concrete: a routine cancellation during this module leaves
a running PostgreSQL container behind; subsequent runs choose fresh UUIDs and
do not reclaim it. Repeated interruptions can accumulate bounded but persistent
containers. This regresses the existing suite's explicit cancellation cleanup
behavior. It is a P2 test-resource/integration defect, not a claim of production
data corruption or a reason to change the sealed sweep.

`review-two-verify.py` establishes the failure without running a full oracle or
touching any existing worker container:

1. Start the exact candidate class in an independently owned process group.
   Its real container was `spine-release-test-806937aeead84417ad084fe0ecc3cb21`,
   with the matching owner label, no network, ports or host binds, and a 1 GiB
   memory limit.
2. Send SIGKILL only to that owned process group, matching the real runner's
   cancellation operation. The child exited `-9`; Docker still reported the
   owned PostgreSQL container `Running: true`.
3. Execute the unchanged `sweep()` AST with a capture-only subprocess binding
   and `_STARTED={1}`. It produced exactly
   `docker rm -f -v spine-intake-test-pg-1`. This captured command was **not
   dispatched** against a real legacy worker. It cannot address the survivor.
4. Recheck the survivor's owner label and remove that exact container with
   `docker rm -f -v`; exit 0 and absence verified. The owned interruption
   scratch directory was separately identified by its proxy's exact finite
   overlay binding and removed. The main temporary overlay was removed too.

The complete observations are in `review-two-verification.json` and
`review-two-scratch-cleanup.json`. The narrow correction should integrate this
module with the existing per-worker container identity/reset lifecycle and
preserve bounded networkless execution and exact ownership. A standalone
review must first reserve/check an unused worker identity. It does not require
a new oracle row or broader cleanup powers. Recheck cancellation and the
adjacent sequential-module lifecycle on the corrected exact test bytes.

## Migration correction and substantive test coverage

The root's preserved v3 one-case evidence records an actual PostgreSQL direct
call through `U&"set\005fconfig"`: changing string parsing exposed a premature
COMMIT and left one effect with an empty ledger after the final error. Its
unchanged v4 witness refuses that unsupported token dialect before dispatch.
V3 therefore remains refused; my earlier scoped v3 approval does not override
the later demonstrated failure.

V4 checks `U&` followed immediately by a single or double quote before ordinary
token scanning, case-insensitively. It explicitly refuses the dialect instead
of incompletely decoding control names. UTF-8 values, ordinary quoted
identifiers, comments and trusted routine bodies still take their established
paths. The runner continues to capture each source once, hash those bytes,
verify the exact recorded prefix, hold one session advisory lock across commits,
and insert reconciliation inside each historical transaction. No source rewrite,
ledger repair, second SQL engine or new dependency was introduced.

The 18 maintained methods address actual history/prefix corruption, repeats,
pending suffixes, rollback and retries, checksum binding after source mutation,
lock continuity, disconnects on both sides of commit, required final-query
failure, explicit owner/gate inputs, lexical/encoding refusals and supported
quoting. The psql proxy executes actual SQL through the container's psql; its
fault modes are named transport alterations, not fabricated SQL results. Tests
assert stored effects and ledger hashes/timestamps, not just exit status. The
real encoded-control failure now has a durable regression in that module.

The normal `test*.py` discovery can see the new file. I executed the unchanged
discovery, partition and completeness functions against the finite overlay:
the module is discovered and assigned exactly once. No test hook, oracle row,
acceptance threshold, existing test or migration is removed. The module needs
Docker, Bash, Python and the already-declared `db_util.IMAGE`; missing runtime
or image fails instead of skipping. Ordinary image provisioning remains an
environment precondition, not something this read-only review establishes.

## Evidence actually run and its limits

I independently ran five maintained methods on Python **3.12.14/macOS** and
real **PostgreSQL 18.6/Linux ARM64**: encoded control, Unicode/quoted positive
values and hashes, configured parsing defaults, session-lock contention, and
client death before/after bootstrap and pending commits. **All five passed in
18.243 seconds.** The test-owned container cleaned successfully. Raw capture:
`review-two-tests.txt`, SHA-256
`4c9a0ffaf1e8bf59c8362a3067e942c8e18e00dfe595fcb8e499973a7133922d`.

I also read root's completed 18-method capture and checked its hash:
`v4-tests.txt`, SHA-256
`8ed562a1c884fbfd7811ee35317c75c308a7ded2326d648e0ca4a95647d16aa1`;
all 18 passed in 33.906 seconds. That is root-run supporting evidence, not my
own full rerun. It includes bootstrap/repeat over 124 current local migrations,
including unlanded 0124. It does not approve that migration's feature. The
preserved corrected-harness v3 capture reports exactly the new regression
failure; the separate original one-case v3/v4 evidence holds Python constant.

The supported envelope remains deliberately narrow: trusted reviewed owner
SQL, UTF-8 client/server, restricted top-level settings, no unquoted non-ASCII
tokens, U& token dialect, psql commands or additional transaction boundaries.
Advisory locking covers cooperating release runners; it does not constrain an
arbitrary schema owner. I did not extend this review into hostile-owner dialect
research or the separate comprehensive adversarial pass.

After the cancellation correction, full oracle/CI and exact release-host
qualification remain separate work. This review does not establish Linux
Python-host behavior, actual schema-owner/RLS roles, RDS/transport settings,
backup/PITR, server-crash recovery, privileged setup, founder activation or a
landing. The public infrastructure remains reviewed preparation under its
recorded activation boundaries. No protected, vault, parked-package, secret or
external-service access was used.

**NOT SAFE TO LAND**
