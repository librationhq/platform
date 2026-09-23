# Suppression-cause query v2 — prepared performance successor

T0, off-cliff, fictional exchange preparation only. V1 remains refused for the independently demonstrated quadratic query growth; its source, patches and evidence are unchanged. This v2 is maker evidence awaiting independent rechecks. It is not a landing, authority enactment, full oracle or platform acceptance.

The one-file successor replaces a correlated per-delivery scan with one exact-grain evidence aggregate and a set-based join. Its cumulative patch retains all seven v1 targets. The other six targets, including every frontend/parser/copy byte and both new test files, are unchanged.

| Artifact | SHA-256 |
|---|---|
| Cumulative seven-target `candidate.patch` | `8f7bb973e7fcccb8d34ca56c6663819f8efd058fbc434e757662a310bcef497a` |
| One-target `performance-only.patch` over v1 | `39b472ec4f47fa4fa6ec0b63b694ce0b39da7e6f2c65c6a4792423830e6659c4` |
| V2 `files/packages/spine/console/notice_read.py` | `cd4fba2528e5e45333a8719de70d2ce273738b76f3e370d6066fa765fd7dde73` |
| Preserved v1 cumulative patch | `51e51368f8f1fe7b2d3be78e4aba0d8ce5e41f8dec745be949580bb46a18c768` |
| Preserved v1 manifest | `bf48a0c324f941c625232e9f951e20b1d6e56d77d6e103e31cfc3cee59f8871a` |

`source-manifest.json` carries all seven original/v1/v2 bindings, the exact public runtime inputs and proof hashes. `verification.json` records both finite disposable reconstructions: cumulative patch from the measured original five files plus two absent new files; narrow patch from all seven v1 files. Both must reproduce the seven v2 files exactly. The reader’s Python AST is identical to v1 except for the `_DELIVERIES` string literal. No actual product source is patched.

## Same semantics, one evidence scan

The sealed-events plus unfolded-staging union remains inside the same `_DELIVERIES` statement as the delivery rows. A materialized evidence aggregate groups by card, lowercased notice string, exact member string and exact channel string. JSON identity values must actually be strings. The join compares the notice string to the database notice UUID’s canonical text; uppercase canonical UUID strings work, but braces and hyphenless spellings do not become equivalent through a permissive UUID cast. Member/channel case sensitivity is unchanged.

Every identity-matching record contributes to `count(*)`, including malformed or unknown `why`. Only exactly one matching record can select a recognized cause. Missing evidence now yields a null count after the left join, so `IS DISTINCT FROM 1` makes it unavailable as well as duplicate evidence. Identical duplicate records are still ambiguous; no latest-record rule is introduced. Grouping final results still counts delivery rows, not evidence records, so every suppressed rung’s cause totals conserve its count.

All six existing cause codes, the coarse declaration-withdrawal mapping and the unavailable result are unchanged. No preference, detail, endpoint, latest unrelated event or personal STOP inference is added. Internal recipient/identity keys stay inside the query; the returned aggregate shape is unchanged from v1. Folded staging without a sealed successor remains unavailable. This is one snapshot for the delivery/cause statement, not a claim that the surrounding multi-query notice reader has one snapshot.

## Actual evidence

The unchanged 28 database methods passed in **63.741 seconds**: 12 cause methods plus 16 maintained notice-read methods. This exercises actual selected writers and fold, duplicate/malformed/legacy/mixed causes, tenant/card/channel/member isolation, snapshot behavior during fold, count conservation and private-field exclusion. The overlay remains only this reader and the exact frozen31 lifecycle dependency; it is not a full31 server composition. `pg-candidate-01.txt` and its binding capture record Python3.12.14, the existing PG18 image and 124 actual public migrations.

The separate performance probe reproduces reviewer-two’s finite fixture and settings: one approved fictional notice per N, N suppressed delivery rows, N distinct unfolded cause records, table ANALYZE, 16MB work memory, JIT off and an eight-second statement timeout. It measures one `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING FALSE)` per query/size in baseline/v1/v2 order. Earlier fixture cards accumulate, as in the reviewer’s probe. No query planner mode, schema or index was changed.

| Suppressed deliveries and distinct records | Baseline ms | Refused v1 ms, this run | V2 ms |
|---:|---:|---:|---:|
| 250 | 0.123 | 8.999 | 1.556 |
| 500 | 0.238 | 30.146 | 2.936 |
| 1,000 | 0.406 | 115.767 | 6.255 |
| 2,000 | 0.808 | 457.414 | 12.615 |
| 4,000 | 1.490 | 1,783.698 | 25.974 |

These are maker measurements; reviewer-two’s preserved v1 measurement at4,000 was2,222.683ms. Different elapsed values do not erase that refusal. In this run v1’s records scan still executes4,000 times, removing3,999 rows per loop. V2’s records scan, evidence aggregate and evidence scan each execute once; the actual final evidence join is a hash join. The full before/after plans are `plan-{baseline,v1,v2}-{N}.json`. V2 and v1 return identical rows at every size, and their first four aggregate fields equal the original baseline counts.

Four additional bare-record equivalence checks pass: uppercase canonical identity plus a malformed-why duplicate affects only its own grain; non-string member/channel values and differently cased member IDs do not cross the grain; brace/hyphenless UUID near-misses do not count; and folded-without-sealed evidence remains unavailable. These include maker reruns of the reviewer’s three cases, not an independent review. See `performance-results.json` and `performance-probe.txt`.

The **209 UI tests and strict TypeScript result are carried forward from v1**, not rerun here. Their candidate source/tests and named dependencies are hash-verified unchanged. The v1 `COPY-CLASSIFICATION.md` also remains unchanged; v2 introduces no copy. Initial D10 enactment and other reserved authority are unaffected.

Both database runs used only separately preflighted worker4296 on127.0.0.1:9797 with1GiB memory,2CPU and256PID limits, the existing exact PG18 image, and no pulls. Each label-checked cleanup removed its owned container and volume and verified the worker absent. No provider, external service, production data, full oracle, Git or gate operation ran.

## Limits and reuse

The finite curve removes the demonstrated per-delivery records rescan in these plans. It is not a production latency SLO, a bound on all possible card histories, or evidence about concurrent production load. Evidence preaggregation still reads the relevant card’s records and uses working memory; future deployment qualification must use its real scale and workload.

The existing `failed`/`did_not_go` semantic debt remains explicitly open. This candidate preserves the generic failed fallback and fixes no broader delivery-fate ontology. It changes no policy, event literal, store field, schema, index or privilege. It does not revisit the frozen Holds, Shell, focus or other candidate packages.

`prepare.py` documents the finite copy/change construction and refuses to overwrite an existing candidate. `run_pg.py --compatibility --capture <fresh-name>` can rerun the same28 methods with a fresh evidence name when the assigned runtime remains authorized. `performance_probe.py` refuses to overwrite its capture or plans; reruns require a separately owned successor capture directory, not deletion of this proof. `verify_and_freeze.py` similarly refuses to replace an existing manifest or reconstruction. All paths are beneath this v2 directory or explicit read-only dependencies.

Remaining action: two independent rechecks of these frozen successor bytes. No maker approval is substituted for them.
