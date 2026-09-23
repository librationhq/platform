# Independent review two — worker lifecycle correction

14 September 2026. Reviewer `/root/migration_cure_review_two`. T0/off-cliff,
fictional, report-only preparation. I did not make this correction. This is a
bounded independent candidate review, not a full oracle, formal E16.2 review,
deployment qualification or grant of landing authority.

**The recorded P2 cancellation defect is cured. I accept this exact integrated
candidate within the reviewed scope.** The previous integrated candidate remains
refused in the preserved report `../independent-review-two.md`, SHA-256
`7497693e521497fccec751b4db29a6cdce9916450ada415ae6eb388dfc3642fe`.
The earlier SQL v3 refusal also remains intact. This is new evidence for new
bytes, not a revision of either historical verdict.

## Exact candidate and review scope

- Complete three-file patch: `candidate.patch`, SHA-256
  `04ce05136bf10db9f8ebf53f0cecfacc62da2afd8797cce180814d733bb968fc`.
- Maintained test module, SHA-256
  `b0fbacec4d7612ef0c14875c8e8be4e458c5c62dc0d532b9ecc7ca0319c10ff3`.
- Unchanged v4 `infra/migrate.py`, SHA-256
  `c6d60cbd27f1cf0803e63234be7561b003f0279c1453e0520859fe65331946af`.
- Unchanged `infra/migrate.sh`, SHA-256
  `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c`.

I read the lifecycle diff and current README, and reconstructed the complete
patch in an owned finite overlay from the actual public wrapper and
`db_util.py`. All three reconstructed files match the exact candidates. I
independently compared source segments for all 18 test methods: every method
name and body is unchanged from the previously reviewed integration candidate.
The prior full code/discovery review remains applicable to those unchanged
parts; no broad new dialect examination was needed.

The change imports `CONTAINER` and `stop_db` from the existing test helper,
uses that worker identity, resets its predecessor through `stop_db`, and binds
the psql proxy to the same identity. The bounded networkless container shape,
owner label and normal class cleanup remain. No shared helper, sealed sharder,
discovery rule, oracle selection, safeguard or historical migration is changed.

## Independent reproduction of the failure and its correction

My previous finding was that `_die()` SIGKILLs workers, preventing Python class
cleanup, while the unchanged `sweep()` only removes established worker names.
The former UUID identity therefore survived ordinary shard cancellation.

`review-two-verify.py` now tests the same cancellation operation with the actual
unchanged sweep, confined to **worker 23479**, whose exact container name was
checked absent before any fixture was created. It never dispatched against
worker 0, workers 1–N or another occupied identity.

1. An owned, networkless predecessor PostgreSQL fixture was created as
   `spine-intake-test-pg-23479`, with a marker table. The exact candidate's
   `setUpClass()` replaced it through `stop_db()`. The container ID changed and
   the predecessor marker was absent. Thus the correction can follow an
   earlier module's fixture rather than failing on the occupied worker name.
2. The candidate ran its unchanged `test_pending_suffix_runs_once` successfully
   (**1 test, 1.561 seconds**) before the cancellation checkpoint. This also
   exercises the psql proxy with the new worker identity and preserved repeat
   semantics.
3. After verifying the candidate container's owner label, the witness executed
   the unchanged `_die()` and `sweep()` function ASTs from
   `evals/statespec_shards.py`. `_CHILD_PIDS` contained only the witness child;
   `_STARTED` contained only worker 23479. The supplied signal was SIGTERM;
   `_die()` sent its normal SIGKILL and the child exited **-9**. The actual
   sweep removed `spine-intake-test-pg-23479`; Docker confirmed it absent.
   No oracle main, other shard, or substitute cleanup implementation ran.
4. The same worker then ran the unchanged encoded-control and session-lock
   methods under ordinary unittest invocation: **2 tests passed in 3.327
   seconds**. Normal class cleanup removed the fixture.
5. A later owned, bounded PostgreSQL fixture could start on the same worker
   identity and store its own marker. The unchanged public `stop_db()` removed
   it. This is direct evidence for reuse and teardown after the candidate.

The predecessor and successor fixtures were deliberately networkless stand-ins
for adjacent module containers. I did not run `db_util.start_db()`, which
publishes a host port, or claim that an entire neighboring test module ran.
The reset and teardown functions themselves were actual unchanged public code.

All four containers in this sequential witness used the existing test image,
PostgreSQL 18.6/Linux ARM64, with no network, ports or host binds and bounded
memory/CPU/PIDs. Python was 3.12.14 on macOS. The interrupted scratch directory
was recorded by the owned child, checked through its exact proxy binding, and
removed by this reviewer. The finite overlay and worker container were absent
at the end. SIGKILL cannot run Python temporary-directory cleanup; the acceptance
here concerns the corrected container lifecycle, not a new claim that local
scratch cleanup survives an uncatchable process death.

## Evidence and maintained coverage

- `review-two-verification.json`, SHA-256
  `41d3ca900d8c807ba09cebfd31bcb3b85341bcfa1911f1db6d51c07f92d48b09`,
  binds patch reconstruction, unchanged bodies, predecessor replacement,
  actual cancellation/sweep, normal reuse, successor teardown and cleanup.
- `review-two-tests.txt`, SHA-256
  `11581bd80d687a406a073acdc36806c565b71d1ca8412edeb411db70f8bc7ae2`,
  carries the independent two-method normal-lifecycle capture. The additional
  one-method result is retained in the verification JSON's child capture.
- `review-two-verify.py`, SHA-256
  `01aaa637801d7e2cec70721876b39a99d25f92975957a6363e6742dcc65f13ea`,
  records the bounded reconstruction and reproduction procedure.

I read root's completed full-module capture and independently verified its
capture/patch bindings: **18 tests passed in 34.006 seconds** on checked-unused
worker 4153, Python 3.12.14/macOS and PostgreSQL 18.6/Linux ARM64;
`tests.txt` SHA-256
`954664aa41032c3960f1c00344d2a68967caa624b7a2d7b6e08e64e13dfdb3b0`.
That is supporting root-run evidence, not my own full rerun. Its 124-file local
bootstrap/repeat includes unlanded 0124 and does not approve that feature.

The corrected module still preserves the reviewed real PostgreSQL regressions
for captured hashes, recorded prefixes, repeats, pending suffixes, lock
continuity, rollback/retry, before/after-commit disconnects, required final
verification, explicit gate/owner inputs and lexical/encoding boundaries. The
exact direct encoded-control failure is still rejected; the reviewed positive
Unicode and ordinary quoting coverage remains unchanged. The existing
`test*.py` discovery location is unchanged. There is no new skip, dependency,
mocked SQL result or acceptance-rule change.

## Conditions and limits

The established test ownership assumption still applies: modules are sequential
within each sharded worker, the sharder owns its worker identities, and direct
standalone probes must explicitly select a checked-unused worker. This is the
existing `db_util` lifecycle, not a new general right to delete another task's
fixture. The correction appropriately joins that protocol rather than expanding
the sealed sweep's reach.

No additional concrete defect emerged from this finite recheck. My previous
review's production limitations remain: the narrow trusted transactional SQL
envelope is not an arbitrary-owner sandbox, and advisory locking serializes
cooperating runners. Full oracle/CI, Linux Python-host and actual release-host
qualification, role/RLS checks, RDS/network settings, backup/PITR, server-crash
evidence and founder activation remain separate. The public infrastructure
preparation contract is not enacted by this report. No product/canon/index/ref,
protected, vault, parked-package, secret, external-service or deployed-database
work occurred.

**SAFE TO LAND**
