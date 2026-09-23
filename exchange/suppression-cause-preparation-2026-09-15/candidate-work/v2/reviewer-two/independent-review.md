# Suppression v2 — independent recheck by original performance refuser

15 September 2026. T0/off-cliff, report-only. **NOT SAFE TO LAND: a further P2 performance cure is warranted.** V2 removes the original per-delivery rescan and preserves the tested causal outputs, but adds unnecessary history-dependent aggregation when no, or very few, delivery grains need a cause. This verdict concerns exact frozen v2, not a successor. The v1 refusal and all previous evidence remain unchanged.

I authored neither version. V2 implements the set-based preaggregation I recommended in the first refusal. My earlier recommendation did not sufficiently cover the zero/sparse-suppression case; this recheck supplies that missing counterexample and narrows the next cure. This is not a claim that the maker ignored the prior recommendation.

## Exact subject and reconstruction

| Artifact | SHA-256 |
| --- | --- |
| Cumulative seven-target patch | `8f7bb973e7fcccb8d34ca56c6663819f8efd058fbc434e757662a310bcef497a` |
| One-target performance delta | `39b472ec4f47fa4fa6ec0b63b694ce0b39da7e6f2c65c6a4792423830e6659c4` |
| V2 reader | `cd4fba2528e5e45333a8719de70d2ce273738b76f3e370d6066fa765fd7dde73` |
| V2 manifest | `00e91882db78962e1ad21f17b83dbfd5a58dd2282eeb928e5afba3bdeb03bfcf` |
| V2 README | `1cc963dc8d03e869eeff6593adfe92ba68fd2448d8886f414683b1d851f381fb` |
| Preserved v1 patch | `51e51368f8f1fe7b2d3be78e4aba0d8ce5e41f8dec745be949580bb46a18c768` |
| Preserved v1 reader | `b06a4fdd9542db3dca1ddf16383b596c4746d0a93f100e6ab1d3bc8d03dbb6ed` |
| Original aggregate reader | `59284c802db19957308a3c55dcd318fbb5605a23b3b2614b7ce46324f7b01825` |

My `source_check.py` verifies the seven baseline/v1/v2 bindings, 17 named original/dependency bindings, the predecessor patch/manifest and my preserved original PG results. It reconstructs the cumulative seven-target and narrow one-target patches in memory with exact hunk/context/count matching and no fuzz. The other six files are byte-identical to v1. The Python AST is identical outside `_DELIVERIES`; the other added lines are comments. No product file was patched.

## P2 — aggregate all record grains even when none are needed

At `files/packages/spine/console/notice_read.py:351–379`, the new materialized `evidence` CTE groups every typed same-card suppression record before joining to deliveries. The `d.state = 'endpoint_suppressed'` predicate is on that later join. In the measured plans, it does not prevent producing the evidence CTE when every returned delivery is queued.

I extracted the unchanged SQL constants by Python AST and ran original/v1/v2 on the same maintained 124-migration PostgreSQL18 schema. Each profile used three EXPLAIN ANALYZE/BUFFERS/TIMING FALSE samples, rotating original/v1/v2 order. JIT was off, work_mem4MB, statement timeout8s. The container had 1GiB, 2CPU and256PID limits. These are local controlled medians, not production percentiles or a ratified SLO.

| Delivery rows | Suppressed rows | Same-card cause records | Original median ms | V1 median ms | V2 median ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1,024 | 1,024 | 1,024 matching | 0.312 | 132.417 | 6.114 |
| 4,096 | 4,096 | 4,096 matching | 1.400 | 2,010.117 | 27.969 |
| 2,048 | 0 | 0 | 1.127 | 2.168 | 2.084 |
| 2,048 | 0 | 8,192 unrelated grains | 1.377 | 2.448 | 53.250 |
| 2,048 | 0 | 32,768 unrelated grains | 1.653 | 2.748 | 177.808 |
| 64 | 1 | 1 matching +32,767 unrelated grains | 1.206 | 18.298 | 175.241 |

The original defect is specifically cured in the dense plans: at4,096, v1 scans `records`4,096 times and rejects4,095 rows each time; v2 scans records and aggregates evidence once. The time growth agrees with removing that multiplicative work.

The zero-suppressed control exposes a different cost. With32,768 unrelated records, v1's records scan executes **zero times**, whereas v2 reads32,768 records, produces32,768 evidence groups and scans them all. The v2 top plan records1,197 temporary blocks read and2,579 written; v1 records neither. All three v2 samples are176.700–187.000ms versus2.747–2.837ms for v1. With only one suppressed grain, v1 scans history once for that grain; v2 still constructs all32,768 groups and has the same temporary-block counts. The result shape and values remain identical.

These history fixtures deliberately contain same-card records whose member grains have no matching delivery in the current statement. They are valid **bare database stress fixtures**, not a claim that a production writer generated that history, that a campus has this workload, or that projection/history reconciliation is qualified. The candidate already handles unmatched/legacy evidence without a bound making such inputs impossible. The finding is avoidable data-dependent work and temporary I/O for information that cannot affect the answer. It does not depend on declaring178ms a universally unacceptable latency.

**Required narrow cure:** derive the distinct actually suppressed delivery grains in this same statement and restrict evidence aggregation to them. The zero-grain case should avoid reading/aggregating cause history; the sparse case should avoid materializing unrelated groups. Preserve the set-based dense path, the single statement snapshot, exact typed identifiers, and **all** matching records in each needed grain so duplicate/malformed ambiguity is retained. A semijoin or equivalent cardinality-safe relation should not multiply evidence by delivery rows. Show dense, empty, queued-history and sparse-history plans and output equivalence for the successor. This should require neither new stored fields/indexes nor a policy, provider or API change. I have not implemented a replacement query.

Merely raising work_mem or accepting the dense improvement is second-best at most: it does not remove the irrelevant work, and higher working memory has per-query/concurrency costs. A zero-suppression fast path alone would improve the largest regression here but leave the sparse aggregation cost. I recommend the bounded grain restriction now; choosing a production latency threshold remains a separate qualification task.

## Semantic preservation and unchanged copy

The old lateral aggregate and new grouped relation use the same tenant/card scope and typed notice/member/channel identity. Lowercasing only the notice string preserves canonical uppercase UUID matching without admitting brace/hyphenless spellings through a cast. Member/channel identity remains exact. `count(*)` includes records with malformed why, so a duplicate cannot be rescued by min(why). The new `IS DISTINCT FROM 1` correctly classifies the null count from an absent left-join row as unavailable. Final counting remains by delivery rows.

All six profile outputs were exactly equal between v1 and v2, and their first four fields equal the original aggregate. Suppressed-cause counts conserved the actual number of suppressed deliveries. Four additional independent checks also passed:

1. An uppercase canonical notice identity with malformed why duplicates only its own grain; that grain becomes unavailable.
2. Brace/hyphenless notice forms and a case-changed member remain unrelated.
3. A second identical recognized record remains ambiguous, rather than selecting the recognized minimum.
4. A folded contradictory stage without a sealed successor is excluded, preserving the remaining cause evidence.

These are direct SQL fixtures, not new writer/fold-concurrency or whole-reader snapshot claims. The unchanged statement still unions sealed events with unfolded staging and returns only bounded aggregate fields. The surrounding multi-query reader is not made a single snapshot, and this query does not verify a seal or a chain.

There is **no new interface or refusal copy in v2**. I verified all six non-reader files unchanged, including the lexicon, parser and UI tests; I did not rerun UI/TypeScript merely to repeat the same source. My v1 seven-label D10 classifications remain the bounded copy basis, with no founder authorship inferred and no initial guard/catalog enactment. The code comment's “aggregated once” description is true of the measured v2 plan, but does not establish that all its aggregation is necessary. The existing `failed → did_not_go` semantic debt remains unqualified.

## Evidence and limits

`pg-results.json` (`7bdcc4c1c637359730e631e955987e374ce11714143b8cf8d726b8190b48a9eb`) and54 exact `plan-*.json` captures hold the six profiles ×three queries ×three samples. `pg-probes.txt` (`e4c085749540a6c70235de56a87041fa8b83134fb3c5d90e899fa42b2850bb96`) records completion and cleanup. `probe_pg.py` (`aa8dbb667bf16f6d5ac17246846c269ca7d7c03e2ff2f6e6183319f019750ab2`) is the independently authored runner; it borrows only the maintained fictional notice fixture and established bounded Docker pattern. `verification.json` binds this report and all local evidence.

The runtime was existing Python3.12.14 and existing PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Worker4298 was checked absent, bound only to127.0.0.1:9799, started with no image pull and checked ownership, then removed with its volume. The runner verified it absent afterward. No other worker was touched. No dependency install, product/canon/Git/protected/parked resource, provider, account, full oracle or formal door action occurred.

Measurements are from one local instance with refreshed statistics and accumulating earlier fixture cards, not production load/concurrency acceptance. Source/semantic successes do not override the regression. V2 remains refused until the narrow successor earns its own review; this report grants no standalone landing, deployment or whole-platform qualification.

NOT SAFE TO LAND
