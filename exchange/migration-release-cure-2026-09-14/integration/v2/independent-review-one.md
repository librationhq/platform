# Independent review one — maintained migration candidate v2

14 September 2026. `/root/migration_cure_review_one`, independent of the maker.
T0/off-cliff, fictional local, report-only review. **The exact corrected
three-file candidate passes this scoped correctness and integration review.**
No unresolved blocking finding remains within that scope. This is candidate
approval, not a full oracle, formal door review, enactment or deployment.

| Exact reviewed artifact | SHA-256 |
|---|---|
| `candidate.patch` | `04ce05136bf10db9f8ebf53f0cecfacc62da2afd8797cce180814d733bb968fc` |
| `infra/migrate.py` | `c6d60cbd27f1cf0803e63234be7561b003f0279c1453e0520859fe65331946af` |
| `infra/migrate.sh` | `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c` |
| `packages/spine/tests/test_migration_release.py` | `b0fbacec4d7612ef0c14875c8e8be4e458c5c62dc0d532b9ecc7ca0319c10ff3` |

The previous integrated candidate remains refused in
`../independent-review-one.md`, SHA-256
`a8b6a2e461d03c122a417a2c64b3c49bd5fd6f3312bcd138cfeb8c823304a330`.
That report records my complete product/test review and five independent real
database methods. V3's later demonstrated encoded-control failure and all
earlier findings also remain intact. This new report applies only to the
candidate bound above; it does not rewrite any past verdict.

The lifecycle correction is small and sufficient. The test imports the
existing `db_util.CONTAINER` and `stop_db`, uses that worker identity, resets
the preceding worker fixture through its established helper, and requires the
same exact identity in the psql proxy. The two product files are byte-identical
to v4. I independently compared ASTs: all 18 test method bodies are unchanged.
The explanatory copy and lifecycle setup/assertion are the whole delta; no
shared helper, sharder, existing regression, oracle row or safeguard changes.

This matches the actual suite lifecycle. A shard supplies one
`SPINE_TEST_WORKER`, runs its modules sequentially in one unittest invocation,
and the existing sweep names `spine-intake-test-pg-<worker>`. `db_util.CONTAINER`
derives precisely that identity. The proxy inherits the worker environment, so
its new equality assertion follows the same assignment. A preceding module's
database is deliberately reset, as existing `start_db()` callers already do;
the module does not promise shared database state across test modules.

Normal class cleanup still verifies the candidate's UUID owner label and
removes only its exact container. Network isolation, resource bounds, no host
ports/binds, read-only root and temporary PostgreSQL storage remain unchanged.
Forced worker death can bypass Python cleanup, but now the unchanged suite
sweep owns the container name. Stable-name reset also preserves the existing
next-run recovery behavior. Standalone probes must select a checked-unused
worker, as the v2 preparation README requires; worker 0 remains the existing
unsharded identity, not a new independently isolated allocation mechanism.

My own `review-one-run.py` independently reconstructed the exact patch in a
finite temporary directory from the actual old wrapper and checked all three
resulting hashes. It then admitted only the manifest's three candidate files,
existing `db_util.py` and 124 enumerated current SQL files, checking every input
hash. The unchanged discovery function again returned
`['test_migration_release']`. This proves the maintained module is visible to
the existing discovery mechanism; it is not a whole-suite execution claim.

I ran the unchanged encoded-control regression twice in separate sequential
ordinary unittest invocations on checked-unused worker **4167**, using Python
**3.14.3/macOS** and real **PostgreSQL 18.6/Linux ARM64**. Both passed, in
**1.412 seconds** and **1.382 seconds**. Each used
`spine-intake-test-pg-4167`, performed class cleanup, and was followed by a
Docker absence check before reuse. The worker was absent initially and after
both invocations; the finite overlay was removed. This independently checks
normal stable-name reuse and the proxy's updated identity assertion without
repeating an unchanged full matrix.

Own capture: `review-one-tests.txt`, SHA-256
`aa69146dc5827afdd18529d1bdd57971154c689d2b5aa373838737819d0ac977`.
Exact command/runtime/patch/discovery record: `review-one-verification.json`,
SHA-256 `593a63dd3e5eaa71b4246d76566ba61b922336a2e985717666b00849d81fd334`.
Reproduction script: `review-one-run.py`, SHA-256
`e8374ce8a9754522ec7af982aef03a61c178ec2ccd26424fc752a2e04337274c`.

I read reader two's completed cancellation/lifecycle witness script and JSON,
and checked its normal-run capture hash. Its execution used checked-unused
worker **23479**. A bounded predecessor fixture was replaced and its marker
was absent. The actual unmodified `_die()` and `sweep()` function bodies then
SIGKILLed only the owned child and removed the owned worker container; Docker
verified absence. A subsequent encoded-control/lock pair passed and cleaned,
and a bounded successor fixture was removed using unchanged `stop_db()`.
`review-two-verification.json`, SHA-256
`41d3ca900d8c807ba09cebfd31bcb3b85341bcfa1911f1db6d51c07f92d48b09`,
records the killed child exit -9, exact sweep target and final absence. This
is reader two's execution, not mine. Its interrupted Python scratch directory
was separately identified and manually removed: the witness establishes the
container-lifecycle cure, not automatic cleanup of every temporary file after
SIGKILL.

Root's complete v2 module run also passed: **18 methods in 34.006 seconds** on
Python **3.12.14/macOS**, PostgreSQL **18.6/Linux ARM64**, checked-unused worker
4153. I read the capture and independently verified SHA-256
`954664aa41032c3960f1c00344d2a68967caa624b7a2d7b6e08e64e13dfdb3b0`
against `tests-verification.json` and the exact patch. This is supporting
maker-run evidence. It includes real bootstrap and unchanged repeat over the
124 current local migrations, including unlanded 0124; it does not accept that
migration's feature or any deployed database.

The underlying product conclusion from my prior report carries with its
unchanged bytes. V4's complete refusal of unsupported `U&` escaped SQL tokens
closes the real encoded direct parsing-control failure without implementing a
partial decoder. Valid UTF-8 values/quoted identifiers, reviewed routine bodies
and the existing source corpus remain supported. The runner captures each
source once, binds the ledger to those bytes inside its historical transaction,
checks the exact prefix, serializes cooperating releases with one session lock,
and requires its final query to succeed. The maintained real-psql regressions
exercise these behaviors, refusals, rollback, interruption and retry. The
earlier maintained-test-placement obligation is now satisfied at candidate
level through the existing module discovery, with its cancellation defect
corrected.

The boundary remains intentionally narrow: reviewed migration SQL and the
schema owner are trusted; unsupported dialect forms fail instead of being
silently interpreted. This is not a general SQL parser, a hostile-owner
sandbox or the comprehensive adversarial pass. Docker, Bash, Python and the
existing test image are prerequisites; missing dependencies fail rather than
skip. The image must already be provisioned. No new dependency or framework
is introduced, and this review does not establish cold-image provisioning.

Full oracle/CI, Linux Python-host and exact release-host qualification,
RDS/role/transport controls, server-crash recovery, backup/PITR, privileged
setup, reserved authority and activation remain separate obligations. Passing
this review does not bypass any of them. No ordinary source, migration,
canon or index/ref was changed. No protected/vault input, parked campaign
package, external service or secret was accessed by this recheck. All HOLD
and founder-reserved boundaries remain as recorded.

**SAFE TO LAND**
