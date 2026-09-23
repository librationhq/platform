# Suppression v3 final — independent query recheck

15 September 2026. T0/off-cliff, report-only. I authored neither the candidate nor its failed first-v3 formulation. **Bounded query verdict: SAFE TO LAND.** The submitted final formulation cures my v1 multiplicative-rescan finding and v2 unnecessary-history-aggregation finding on the independently exercised profiles. No new material query defect was established. This verdict does not accept the carried `failed → did_not_go` behavior or qualify a composed release, formal door or landing.

## Exact subject

| Artifact | SHA-256 |
| --- | --- |
| Cumulative seven-target patch | `02f550516a46e9d01b9ce463e3985854c57d9a7d4c841d23b2c1c3b169155682` |
| One-target delta over v2 | `b6728ca00053bdfb9ede7b0149935854689dadfa6e2a5736d5466a3f5be2a734` |
| Final reader | `df59639329b581c9cb673b53cbe444846b7154115d88602cdcacdff684a7666a` |
| Final manifest | `0e7fa4a81814030506a22e9bea6d878ae505a24c7336d006f024abf94c8e03f0` |
| Final README | `5e1413273642d911b98b8a82d6f5cbcbfe3c6407187f29429c8ab96ddd0bf183` |
| First-v3 attempt note | `0d3b6b59ac5f6c78723423314c356997289098b373a27cd063e0b04ea35bfd60` |

My finite source checker reconstructed both patches in memory with exact context/hunk counts and no fuzz. It verified original/v1/v2/final bindings for all seven files and17 named original/dependency bindings. The other six files are byte-identical; Python AST outside `_DELIVERIES` is unchanged. V1/v2 patch and manifest bindings, my v2 refusal, and the named first-v3 failed-attempt artifacts are preserved and verified. Neither the earlier semantic passes nor another reviewer's verdict was treated as final-v3 qualification.

## Independent measurements and disposition

I adapted my preserved v2 probe into this review directory and reran the same six profile shapes, extracting the exact original/v1/v2/v3 SQL constants. Each profile has four EXPLAIN ANALYZE/BUFFERS/TIMING FALSE samples with rotated version order, producing96 retained plans. Profiles retain earlier fixture cards as my original probes did. Statistics are refreshed; all comparisons within a profile use the same data. Settings are4MB work_mem, JIT off and8s statement timeout.

| Deliveries / suppressed / cause records | Original ms | V1 ms | V2 ms | Final v3 ms |
| --- | ---: | ---: | ---: | ---: |
|1,024 /1,024 /1,024 matching|0.370|138.907|6.284|4.997|
|4,096 /4,096 /4,096 matching|1.428|2,002.094|28.504|20.914|
|2,048 /0 /0|1.144|2.199|1.928|1.898|
|2,048 /0 /8,192 unrelated|1.277|2.571|51.790|2.148|
|2,048 /0 /32,768 unrelated|1.617|2.778|172.711|2.466|
|64 /1 /32,768 total|0.099|19.435|175.396|38.735|

These are medians from a single capped fictional PostgreSQL instance, not production percentiles or an SLO. Unrelated-history profiles are valid bare stress fixtures, not a claim about a normal campus's history or qualified production writers.

All24 final-version plans satisfy my structural checks: when no suppressed grains are needed, neither events nor staging history relation executes; otherwise each history relation scans at most once. No individual needed-set scan repeats per history record. Evidence groups never exceed the number of needed grains. I separately checked all24 plans for zero temporary read/write blocks. At4,096 dense rows the final plan reads records once and aggregates4,096 groups; the sparse profile materializes one matching record and one evidence group, rather than v2's32,768 groups. The failed first-v3 repeated-needed-scan mechanism does not recur in these plans.

**The remaining sparse cost is real:**38.735ms versus v1's19.435ms. Final v3 still examines history to identify the matching grain, with CASE-key/join work. It does not promise history-independent latency or universal speed improvement. The two unnecessary-work mechanisms that caused my refusals are removed. I do not require another special-case branch solely to recover this finite sparse difference without a workload/acceptance need; it would add another query path to maintain. Deployment load and planner qualification remain required.

## Semantic checks

The distinct needed relation prevents joining a record more than once for the same delivery grain. Both history branches retain explicit tenant/card predicates. CASE-valued join keys yield text only for actual JSON strings; non-string values become NULL and cannot match. Only the notice string is lowercased, preserving canonical uppercase UUID support without a permissive UUID cast. Member/channel equality stays exact. The join carries the needed grain into records, while count(*) still counts **every** matching record, including malformed why. Missing evidence remains unavailable through `IS DISTINCT FROM 1`; min(why) cannot override duplicate ambiguity.

The single-statement union still reads sealed events and only unfolded staging at the same snapshot as deliveries. Output remains notice/channel/state/count plus bounded cause counts; internal matching identifiers do not become response fields.

All six performance-profile outputs matched exactly across v1/v2/v3; their first four fields matched the original aggregate, and delivery/cause totals conserved counts. Six additional independent controls passed:

1. Actual fold moved a valid cause from staging to the events branch without changing or doubling the result.
2. Six new array/null/boolean/number identity variants in staging did not match the valid sealed record's grain. This directly challenges the new CASE-key formulation.
3. A canonical uppercase notice ID plus malformed why duplicated only its matching grain, making it unavailable.
4. Brace/hyphenless notice forms and changed member case remained unrelated.
5. An identical recognized duplicate remained unavailable instead of selecting a recognized minimum.
6. A folded contradictory stage without a sealed successor was excluded.

This is direct exact-SQL and actual-fold evidence, not a rerun of the maker's12 methods, its128 plans, a concurrent-fold witness or a full composed reader/API test. The surrounding multi-query notice response is not thereby one snapshot; the query does not verify a seal or chain.

## Copy, retained dependencies and evidence

V3 adds no interface copy, changes no parser/result shape and retains all six non-reader files exactly. The seven causal labels retain my prior bounded D10 classification; the selected delegation is not initial guard/catalog enactment, and no founder authorship is inferred. The new comments describe the distinct-grain and typed-key mechanism; their plan behavior is established only within the measured environment. No unchanged UI/TypeScript suite was rerun.

The carried `failed → did_not_go` grouping remains unqualified and is the parent's separately assigned cure. This query review neither reads nor accepts that successor. Whole-client/API integration, production concurrency/capacity, reduced-role deployment, historical outcome proof and all reserved enactment remain separate. V1/v2 refusal reports and the failed first-v3 attempt remain unchanged.

Runtime: existing Python3.12.14, exact124 public migrations and existing PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Worker4298 was checked absent before use, bound to127.0.0.1:9799, capped at1GiB/2CPU/256PIDs, and started with no pull. Label-checked container/volume cleanup completed; the runner verified the worker absent. No other worker, provider, account, product/canon/Git, protected/parked resource or full oracle was touched.

`pg-results.json` SHA`b91e5384ea32bcfed36bebd569e85f61f70282d5745f74fb1fe6162c04dea4da` and `pg-probes.txt` SHA`419056890003ac4899f07b1d46b67007d33a398a283600382f698f7319e50e7c` hold actual results and cleanup. `probe_pg.py`, `source_check.py`, `source-check.json` and all96 plans remain in this reviewer directory. `verification.json` binds their exact bytes and this report. This approval is limited to the submitted query cure; it is not a formal door, standalone landing authorization or complete-platform claim.
