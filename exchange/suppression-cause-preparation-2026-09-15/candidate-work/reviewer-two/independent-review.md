# Independent review two — suppression cause candidate

2026-09-15. T0/off-cliff, exchange-only independent review. I authored none of this candidate and did not inherit the other reviewer's acceptance. **NOT SAFE TO LAND: one material P2 query-scaling defect is independently reproduced.** The bounded causal rules, selected parser/rendering checks and exact factual-copy classifications below pass within their limits; those results do not override the query refusal.

## Exact subject

| Artifact | SHA-256 |
| --- | --- |
| seven-target candidate.patch | `51e51368f8f1fe7b2d3be78e4aba0d8ce5e41f8dec745be949580bb46a18c768` |
| source-manifest.json | `bf48a0c324f941c625232e9f951e20b1d6e56d77d6e103e31cfc3cee59f8871a` |
| README | `21c82fe325a3bbb1596a299f1f052899d9a8a1e928f9759d85694154e062aab7` |
| notice_read.py | `b06a4fdd9542db3dca1ddf16383b596c4746d0a93f100e6ab1d3bc8d03dbb6ed` |
| CaseRoom.tsx | `35a9f654f84ecfabd5ecd8204af95110373fe2c205a2605e4b1f795b15fe800d` |
| noticeReview.ts | `c4bb93be0196888545d8e0a69b8fd748a6e2bbc6329ae77729d446af671bb593` |
| lexicon.ts | `9fc1078b37150253fe1dae6dbb66a400ce97d5e3d107c1fbef38cfc5d647e7a3` |
| COPY-CLASSIFICATION | `d14695c6818170a70bc698f68b786d26eebae3e765837cc3521c2720891f3d03` |
| design report | `79def86f9bcc80b3901f9e94c4ec8ce83b6d33d64835e6d05978025c1a8bf4ec` |

I examined the actual delta, producer/fold/grain source and exact labels. The patch reconstructs all seven outputs at zero fuzz in an owned finite baseline copy. Candidate/baseline hashes, 17 named original/dependency bindings, the qualified web copy and 129 inputs to the PG probe were rechecked after execution. This is not a claim that the composed client baseline equals current product bytes or that a full server composition was tested.

## P2 — per-delivery scan of all materialized suppression records

At `files/packages/spine/console/notice_read.py:334–390`, `records AS MATERIALIZED` stores all matching card suppression records, then a correlated lateral aggregate scans that CTE for each delivery. Distinct recipient grains prevent reuse across the ordinary fanout. The query therefore performs O(D × R) record comparisons for D suppressed delivery rows and R matching card records; it is quadratic when each delivery has one record. Indexes on the original tables do not index the materialized CTE.

I extracted the exact `_DELIVERIES` constants from the frozen candidate and baseline using Python AST, then executed both unchanged SQL strings on actual PostgreSQL18 with the maintained 124-migration schema. Each measured fixture has one approved fictional notice, N suppressed delivery rows and N unfolded suppression records at distinct immutable recipient grains. Table statistics were refreshed before each comparison. PostgreSQL EXPLAIN used ANALYZE/BUFFERS, TIMING FALSE, `jit=off`, 16MB work_mem and an 8-second statement timeout; the owned container was limited to 2 CPUs and 1GiB memory.

| N delivery rows and records | Baseline execution ms | Candidate execution ms | Candidate record-scan loops | Rows rejected per loop |
| ---: | ---: | ---: | ---: | ---: |
| 250 | 0.106 | 8.775 | 250 | 249 |
| 500 | 0.232 | 30.836 | 500 | 499 |
| 1,000 | 0.521 | 120.594 | 1,000 | 999 |
| 2,000 | 0.838 | 505.422 | 2,000 | 1,999 |
| 4,000 | 2.205 | 2,222.683 | 4,000 | 3,999 |

At 4,000 rows the CTE Scan performs about 16 million row comparisons to return four thousand matching evidence records. The approximately fourfold cost on doubling N agrees with the actual plan shape. These are single-run controlled measurements, not latency percentiles, a production workload forecast, or proof of breach of an invented SLO. The unnecessary multiplicative work is nevertheless concrete: the public notice read now spends seconds on this bounded fanout where the earlier aggregate took milliseconds. Larger per-card history can make R exceed the currently suppressed D. Repeated reads amplify that cost without changing the answer.

**Required cure:** preaggregate typed evidence by exact card/normalized-notice/member/channel grain once, including total matching-record count and the recognized string why, then use a set-based join to delivery rows. Keep missing, duplicate, malformed and unrecognized evidence unavailable; keep count conservation and the single-statement fold snapshot. This should not need a new stored cause, provider call, policy, or weaker evidence rule. A successor must show plans/growth on comparable fixtures and retain the functional invariants. I have not implemented or approved such a query. If causal qualification must remain parked meanwhile, the already identified truthful raw/unavailable presentation is a bounded interim path, not completion of the desired causal presentation.

Plans are retained as `plan-baseline-*.json` and `plan-candidate-*.json`; `pg-results.json` contains measurements and exact input hashes. Parent raised the query-growth concern; this independent experiment established its consequence.

## Causal, consistency and privacy assessment

The current query's semantic boundary is narrow and defensible. Delivery state and evidence are read in one SQL statement. Tenant and card predicates apply to each event source; immutable notice/recipient/channel identity supplies the internal correlation. Payload identifiers and why must be string-valued. Lowercasing notice text accepts canonical uppercase UUIDs without casting arbitrary payloads. Exact member/channel comparison does not silently case-fold those identities. Unsupported legacy representations remain unavailable.

It counts delivery rows once, not events. Exactly one matching record with recognized why supplies a cause; even repeated identical causes are unavailable when multiple records match. Malformed nonmatching identifiers cannot be assigned to a grain; malformed why at an otherwise matching grain participates in ambiguity. No latest-event ordering, freeform detail or current preference is used. Suppression's unique immutable grain and lack of supported outbound transition are grounded in migrations 0070/0089, rather than inferred from a display label.

The fold source inserts the sealed event and updates the stage's folded flag within its transaction/savepoint. A PostgreSQL statement sees the pre-commit unfolded stage or the post-commit event; excluding folded stages avoids ordinary double counting. Quarantined folded records alone cannot claim sealing. The query does not verify a chain/seal, and an unfolded stage can later be quarantined. It does not make the rest of the multi-query notice response one snapshot.

My three additional actual-schema cases pass: (1) an uppercase-UUID matching record with malformed why makes only its duplicated recipient grain unavailable, preserving the other recipient and total; (2) case-changed recipient and malformed member/channel types do not cross into the second grain; (3) a folded stage without a sealed successor remains unavailable. These are explicitly bare fictional malformed/legacy fixtures, not new production-writer or concurrent-fold witnesses. I inspected the actual producer/fold source; I did not adopt the maker's 28 PG methods as my own or repeat its fold concurrency run.

Only bounded cause/count groups leave this statement. Recipient, endpoint, raw event, freeform reason and declaration basis remain internal. `declaration_revoked` is coarsened to `audience_withdrawal`. This preserves the existing notice-fate purpose/access path, not a new named-person permission. Small cohorts can still permit inference with outside information; aggregation is not proof of anonymity or least privilege. The application connection remains superuser with explicit tenant checks; reduced-role/RLS qualification is not established here.

## Client and independent execution

The additive parser preserves the existing five-field rung and missing/null legacy evidence. Missing evidence does not become zero. Present suppressed breakdowns require exact keys, distinct visible string codes, positive safe integers and a safe conserving sum. Non-suppressed rows reject nonempty causes. Future codes coalesce to unavailable and their raw values are not rendered. No approval/refusal authority, raw reason, actor, final request, shared component or session helper is changed.

**60 selected Node/jsdom cases passed**, comprising the 27 maker causal tests, 26 CaseRoom tests and seven new independent cases; strict TypeScript exits 0. The new cases test unknown prototype/markup/bidi strings without raw exposure, duplicate known/future codes whose totals otherwise conserve, exact MAX_SAFE_INTEGER aggregation, separate SMS/email totals, non-suppressed compatibility and refusal of private extra keys in a later breakdown item. The changed maintained CaseRoom expectation removes unsupported state-only STOP/non-receipt claims; I found no weakening of the unrelated 25 cases. I did not replay or claim the maker's entire 209-case run. Existing axe incomplete checks in the maintained output remain incomplete, not accessibility passes.

PG used Python3.12.14 and the pre-existing pgvector PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Assigned worker4295 was checked absent, bound only to localhost9796, capped at 1GiB/2CPU/256 PIDs, and started with no pull. Label-checked container/volume cleanup completed; the worker was absent afterward. The first default-sandbox attempt stopped at Docker socket permission denial before creating a container; `pg-probes.txt` preserves that and the authorized successful run is separately captured. No other worker, provider, product source, Git state, protected scanner, parked package or oracle was touched.

## Seven exact D10 classifications

All seven are **routine factual operator copy under the selected D10 boundary**, with the behavioral qualifications below. The source boundary was hash-checked against `BUILDOUT-WORDING-DECISION-2026-09-14.md` (`2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9`). Classification is not enactment of the reserved initial mechanism/catalog guard. None is attributed to founder authorship.

| Exact text | Independently checked meaning/limit |
| --- | --- |
| withheld: no endpoint was available | `_consent_why` found no endpoint for that delivery; not a claim that no endpoint ever existed. |
| withheld under a recorded channel suppression | Covers both member opt-out and endpoint suppression, including complaint origin; does not infer a texted STOP or who acted. |
| withheld after withdrawal from this notice’s audience | Describes the existing declaration-revocation withholding branch without exposing the private declaration basis or asserting campus-wide opt-out. |
| cancelled while queued because this notice was resolved | Frozen lifecycle changes queued rows and records this reason in the same transaction; does not recall sending/accepted deliveries. |
| cancelled while queued because this notice expired | The same bounded writer handles expiry; not a future deadline or delivery guarantee. |
| fallback cancelled while queued after the primary channel reported delivery | Current cascade orders SMS before email; the carrier-delivered SMS path cancels only queued siblings. It reports channel evidence, not a read or comprehension. |
| suppressed: the cause is not available in this view | The projection cannot qualify a unique recognized cause; does not claim no underlying evidence exists. |

The neutral raw `failed` text removes the specific unsupported carrier-fault/non-receipt sentence. **`failed -> did_not_go` remains explicit unqualified semantic debt:** an email complaint after gateway acceptance does not prove non-receipt. Neither this review nor the new labels accepts that broader ontology, changes delivery state or restore-reach policy, or invents a new fate taxonomy.

## Final boundary

The causal wording and passing correctness checks do not cancel the measured query defect. A set-based successor needs independent recheck. Native browser/assistive-technology, actual composed API/client qualification, production load acceptance, least privilege, durable outcome/history proof, broader fate ontology, full platform and reserved enactment remain separate. This report makes no formal door, oracle, landing, deployment or comprehensive-adversarial-pass claim.

NOT SAFE TO LAND
