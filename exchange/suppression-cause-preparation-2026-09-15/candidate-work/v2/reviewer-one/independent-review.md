# Independent suppression query v2 review

15 September 2026. **ACCEPT for the bounded semantic-preserving cure of the demonstrated per-delivery evidence rescan.** No material correctness or isolation defect was established. This acceptance does not claim uniform speed improvement, production latency, landing authority or full-platform qualification. T0/off-cliff, report-only; I authored none of the candidate. My functional v1 review remains unchanged, and the separately established v1 performance refusal is not displaced or rewritten.

## Exact change and semantics

The one-target delta changes only `_DELIVERIES` and explanatory comments in `notice_read.py`. Independent AST comparison is identical outside that SQL literal. All seven submitted hashes, seven v1 hashes and both patch reconstructions match; zero fuzz/no offsets. Reverse/forward cumulative reconstruction matches declared baseline hashes/absence rather than constituting a new product inventory. The other six targets, including UI/parser/copy and test files, are byte-identical to v1.

At lines351–364, the evidence CTE groups once by card, lowercased notice text, exact member text and exact channel text, after requiring JSON-string identities. It counts every matching record before considering why. At365–381, only one matching record can select a cause; missing left-join groups use `IS DISTINCT FROM1`, preserving unavailable for both absence and ambiguity. Malformed why contributes to count and cannot disappear from duplicate detection. Canonical uppercase UUID text matches; brace/hyphenless near-misses do not. No permissive UUID cast, latest-record rule, preference/detail inference or new writer semantics was introduced.

The one grouped evidence row per exact grain prevents delivery multiplication. Final counts remain delivery rows per notice/channel/state, not distinct people or history-record counts. Tenant/card filters, unfolded-staging plus sealed-event union and single-statement snapshot remain unchanged. The surrounding multi-query notice response is not promoted to one snapshot. Output remains aggregate bounded causes/counts; no endpoint or recipient field is newly exposed. No grants, schema, policy, authorization path or role proof changed.

## Independent actual PostgreSQL evidence

Python3.12.14, existing PG18 image,124 public migrations, current public implementation with only this reader and the exact frozen31 lifecycle dependency `d40c8676ae042dd3f0e73e0b51c71e4d3dc6dad56c7784ceb80ea01bf2c5d950`; this is not a full31 composition. Ten distinct selected methods have passing evidence across two executions:

- First run: **9 passed,1 failed**,42.403s. The failure was the existing paused-fold fixture's10s target-arrival assertion after my preceding performance fixture left68,864 history rows in the same tenant. `fold_staging` processes all unfolded rows in created_at/staging_seq order; this invalidated the timing setup, not a projection assertion. The entire failed log and source remain preserved.
- Fresh worker, unchanged paused-fold method alone: **1 passed**,15.585s. No timeout, assertion, query or fixture method was weakened. This reestablishes actual fold interleaving for the successor without the unrelated backlog.

The other passing methods cover same-card multiple notices, sealed/unfolded duplicates, malformed identifiers, row-and-stage transaction visibility/rollback, orphan and wrong-literal records, typed exact tenant/card/channel/member matching, all cause codes/private-field exclusion, and actual resolve/expire/sibling writers. A new high-fanout case verifies1,200 malformed-why duplicates still yield one unavailable delivery, while malformed identity values and noncanonical UUID spellings do not contaminate the unique cause. Mixed-case member identifiers remain distinct.

The performance method uses actual `_DELIVERIES` strings from frozen v1/v2, bare fictional rows on approved notices, ANALYZE,4MB work_mem, JIT off, an8s statement timeout, one EXPLAIN ANALYZE capture per query/profile, and alternating execution order. Earlier fixture history accumulates. All four v1/v2 outputs are equal and independently match expected delivery counts and causes.

| Delivery rows | Evidence records on card | Delivery state | V1 ms | V2 ms |
| ---: | ---: | --- | ---: | ---: |
|384|2,304|endpoint_suppressed|86.340|13.090|
|1,536|9,216|endpoint_suppressed|1,361.277|55.658|
|32|32,768|endpoint_suppressed|117.958|172.338|
|6,144|24,576|queued|7.262|169.397|

In the first two profiles, multiplying both dimensions by4 increases v1 time about16-fold and v2 time about4-fold. V1 records scans execute384/1,536 times; each v2 records scan, evidence aggregate and evidence scan executes once, followed by a hash join. This directly removes the measured quadratic rescan for these distributions.

**Measured tradeoff:** v2 still aggregates all qualifying history on the card. Sparse history and all-queued cases spill at4MB and are slower here. The all-queued v1 records CTE is never executed, while v2 processes24,576 evidence groups even though no delivery needs a cause. This is avoidable work, not a false result. Restricting aggregation to required suppressed grains could be a later engineering refinement, provided duplicate counting and snapshot semantics are preserved. No production incidence or latency threshold is available here, and README already disclaims bounds over arbitrary history; these measurements therefore limit this acceptance rather than establishing a new production-SLO refusal. Do not describe v2 as universally faster or history-independent. The history rows are synthetic/orphan evidence for query characterization, not a claim about normal writer-produced workloads.

## Binding, cleanup and limits

Worker4299 was absent before each launch. Each owned fixture used image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`,127.0.0.1:9800,1GiB,2CPU,256PID and `--pull=never`. Both created containers and their volumes were removed only after label `suppression-v2-review-one-2026-09-15` matched; each final named-container inspection established absence. No other worker or external service was touched. Initial sandbox socket denial stopped before creation and is preserved; normal automatic approval allowed the inspected bounded run. A mistaken initial delta filename read is also disclosed in `harness-notes.txt`.

Actual imported/schema inputs were recorded and rechecked;204 overlap with the frozen runtime manifest match. No unchanged UI or TypeScript tests were rerun. Exact UI/parser/copy hashes and unchanged classification `d14695c6818170a70bc698f68b786d26eebae3e765837cc3521c2720891f3d03` preserve the earlier narrow seven-label D10 analysis, not an enacted wording grant. Existing `failed → did_not_go` debt remains explicitly unqualified. Reduced-role deployment, general cohort privacy, native-browser composition, served models, provider behavior, production load, durable historical proof and full oracle remain outside this report.

| Subject/evidence | SHA256 |
| --- | --- |
|README.md|1cc963dc8d03e869eeff6593adfe92ba68fd2448d8886f414683b1d851f381fb|
|source-manifest.json|00e91882db78962e1ad21f17b83dbfd5a58dd2282eeb928e5afba3bdeb03bfcf|
|performance-only.patch|39b472ec4f47fa4fa6ec0b63b694ce0b39da7e6f2c65c6a4792423830e6659c4|
|candidate.patch|8f7bb973e7fcccb8d34ca56c6663819f8efd058fbc434e757662a310bcef497a|
|notice_read.py|cd4fba2528e5e45333a8719de70d2ce273738b76f3e370d6066fa765fd7dde73|
|reviewer-one/source-verification.json|82c12663b5496c4f3515329306f957253e6597f4104659802abeeb7564fa6026|
|reviewer-one/pg_probe.py|207d343ed15d8e69e4218a1c6667ab426ab41be982ffe05a9e11701514df9f0d|
|reviewer-one/pg-results.json|13f2963d1a8d5703148a746bd7d8f82a426ae02d20af620a92099cfcaf569f6f|
|reviewer-one/pg-candidate.txt|f0dd235eafc41eb7f8967c70799bd73ed8b6563379996d1bd8eab4e09a6b42d6|
|reviewer-one/pg-fold-results.json|6d4510836f2a164b57ce2c5ba14f7583d52dae02361079dd97f3169c42ebe170|
|reviewer-one/pg-fold-recheck.txt|946a340f741fe374985a1022e8ef6b4744fdc3327e84eb4ea22f29c671cd600f|

`verification.json` binds the report, both actual runs, full eight plans and finite source record. Runners use the existing `/private/tmp/libration-r6-py312-olh27u7l/bin/python` with `pg_probe.py` or `pg_fold_recheck.py`; preserved captures deliberately cannot be overwritten. No source repair was made. Recorded stop: bounded review complete; both owned fixtures absent; no further action armed.
