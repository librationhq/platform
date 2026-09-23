# Suppression query v3 — final prepared formulation

15 September 2026. **T0/off-cliff exchange-only maker candidate; independent reviews pending.** This changes only the delivery-cause SQL literal and its comments. The other six targets, all public shapes, parser behavior and copy remain byte-identical to v2. No source, schema, index, privilege, policy, gate or reserved act is enacted.

| Artifact | SHA-256 |
|---|---|
| Seven-target cumulative `candidate.patch` | `02f550516a46e9d01b9ce463e3985854c57d9a7d4c841d23b2c1c3b169155682` |
| One-target delta over v2, `needed-grains-only.patch` | `b6728ca00053bdfb9ede7b0149935854689dadfa6e2a5736d5466a3f5be2a734` |
| Final `notice_read.py` | `df59639329b581c9cb673b53cbe444846b7154115d88602cdcacdff684a7666a` |
| V2 predecessor manifest | `00e91882db78962e1ad21f17b83dbfd5a58dd2282eeb928e5afba3bdeb03bfcf` |

The v2 reviews remain unchanged: reviewer-one accepted its bounded dense rescan cure while measuring sparse/zero tradeoffs; reviewer-two refused the unnecessary history aggregation. Neither verdict becomes a v3 approval. The first v3 formulation is preserved one directory above with `ATTEMPT-NOTE.md`; its dense nested-loop regression is rejected, despite passing semantic and narrower plan assertions. Only this `final/` formulation is submitted for the next reviews.

## The bounded query change

The statement first selects distinct actual suppressed delivery grains. Each sealed-event/unfolded-staging branch joins to those grains before materializing matching records. An uncorrelated EXISTS guard lets an empty needed set skip both history branches. Only matching records are aggregated, so unrelated history no longer creates evidence groups or a materialized payload backlog.

JSON identity types remain strict. CASE-valued join keys return text only for JSON strings, with lowercasing only for the notice UUID's canonical string comparison. A non-string identity returns NULL and cannot match. This differs from the failed first attempt's separate type filters, which caused severe cardinality underestimation and repeated needed-set scans in the actual plan. No planner setting or type check was removed to obtain the final plans.

The needed set is distinct, so it cannot multiply history records. Every matching record counts, including malformed why and identical duplicates. Exactly one recognized record can select a cause; absence, duplicates and malformed/unknown causes remain unavailable. Final totals count delivery rows. Canonical uppercase notice strings still match; brace/hyphenless strings and member/channel case changes do not acquire new equivalence.

The sealed-events plus only-unfolded-staging union and the delivery rows still share one SQL statement snapshot. That is not a claim about the surrounding multi-query notice response, seal verification or historical reconciliation. No detail, preference, endpoint or latest-unrelated-event inference is added; only the existing bounded cause/count aggregate is returned.

## Actual final evidence

**12 focused methods passed in45.448s** on this final source: typed matching, missing/malformed/duplicate evidence, tenant/card/channel/member isolation, private-field exclusion, count conservation, actual fold movement and a paused fold interleaving, actual selected send/revocation/consent/lifecycle/sibling writers, and the unchanged failed fallback. This was a fresh worker, separate from the performance run. The exact overlay remains only the reader plus frozen31 lifecycle; it does not constitute the full31 server composition. No unchanged client or TypeScript suite was rerun.

The performance harness measures eight rollback-isolated profiles, four EXPLAIN ANALYZE/BUFFERS/TIMING FALSE samples each, rotating baseline/v1/v2/v3 so every version occupies each position once. Every profile's rows are rolled back and base counts checked before the next profile. Settings are4MB work_mem, JIT off and an8s statement timeout; table statistics are refreshed. These local medians are not production percentiles or an SLO.

| Deliveries / suppressed / history | Baseline ms | V1 ms | V2 ms | V3 ms |
|---|---:|---:|---:|---:|
|1,024 /1,024 /1,024 matching|0.302|122.788|5.865|4.672|
|4,096 /4,096 /4,096 matching|1.084|1,882.926|26.119|18.894|
|2,048 /0 /0|0.570|1.561|1.330|1.356|
|2,048 /0 /8,192 unrelated|0.648|1.742|49.348|1.519|
|2,048 /0 /32,768 unrelated|0.692|1.694|155.341|1.551|
|64 /1 /32,768 total|0.367|18.068|155.130|33.392|
|384 /384 /2,304 total|0.346|99.711|12.982|6.236|
|0 /0 /32,768 unrelated|0.090|0.096|0.096|0.134|

All128 plans are retained. Each of the32 final-version plans passes structural regression checks: zero-needed cases execute neither history relation; nonempty cases scan each history relation at most once; multi-grain cases do not repeatedly scan or materialize the needed set; aggregated groups never exceed needed grains. The sparse profile forms exactly one group; the384/2,304 profile forms384. All final profiles show zero temporary read/write blocks. These observations apply to these exact profiles and planner environment.

V1/v2/v3 outputs are identical for every profile, their first four fields equal the original aggregate, and all delivery/cause totals conserve the row count. Five additional three-version controls verify uppercase malformed-why duplicates; strict identity types/case/noncanonical UUID near-misses; all1,200 matching malformed-why records retained as ambiguity; folded-without-sealed contradictory staging excluded; and identical recognized duplicates remaining unavailable. These bare database stress fixtures are not claims about normal production history or real writer-generated fanout.

**The sparse tradeoff remains explicit:** v3's33.392ms is slower than v1's18.068ms in this sample. V3 avoids v2's32,768 irrelevant groups and temporary I/O, but still scans history to identify matches; there is no new index or history-independent latency claim. Dense and zero-needed improvements do not establish universal speed improvement.

## Binding, preservation and limits

`source-manifest.json` records original/v1/v2/final target hashes, actual imported/schema inputs, both v2 reviews, the failed first attempt and all plans. `verification.json` records exact seven-target reconstruction from the original baseline and from v2 via the one-target delta, plus AST identity outside the SQL literal. No patch was applied to product source.

Both final runs used existing Python3.12.14 and exact PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`,124 public migrations, worker4296 on127.0.0.1:9797,1GiB/2CPU/256PID limits and `--pull=never`. Each launch checked absence and each cleanup checked the ownership label, removed its container/volume, and verified absence. No other worker or external service was used.

Runners are `run_pg.py --capture <fresh-name>` for the focused12 methods and `performance_probe.py` for the isolated plan regression. The performance capture refuses overwrites. Its assertions are exchange evidence, not a new product gate. The v1/v2 and first-v3 sources, successes, failures and limitations remain intact.

Existing failed-to-did_not_go semantics are untouched and remain the separate debt already assigned by root. The root-owned client composition is unchanged. No UI, browser, provider, real data, production concurrency, reduced-role deployment, full oracle, Git, protected/parked resource or reserved-action qualification is claimed. Two independent rechecks of these final bytes are still required.
