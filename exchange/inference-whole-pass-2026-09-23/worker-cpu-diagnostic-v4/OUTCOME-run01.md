# CPU4 saved outcome — failed method, useful diagnostic

Independent auditor: `whole_regression_review`, maker of none of the instrument, selected fixture or product. T0/off-cliff audit of saved files, hashes, JSON and source only; no new execution or cure. Parent reports session 95915 consumed with exit 1.

**FAILED: one selected method, one assertion failure, zero errors/skips/expected failures/unexpected successes.** The test ran in 9.302 seconds; child elapsed 10.845676250057295 seconds; parent elapsed 34.34901295800228 seconds. Parent and child both report `passed=false`, child exit 1. No parent exception or timeout is recorded.

| Saved file | Bytes | SHA-256 |
| --- | ---: | --- |
| `run01/parent-results.json` | 161,447 | `790ffd29e714b126ee4ecc1db260eea111eb78a349a3f892c2547598ab2095ec` |
| `run01/child-results.json` | 616,137 | `50567a0e02ccf5088c49db02606dc57f3f8644e8e0cda941d408b6313a5f2f81` |
| `run01/tests.txt` | 1,073 | `e9f1e39b696ab68ec5a24d8442b4af8672bbc27c3a64629dcf2eea27389f9b55` |
| `run01/child-terminal.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

All parent-recorded output hashes match. Actual runner `e4d844413dfe1806073436e41187294e0ee346ad8143dcb391d9dfca92923276` and selection `27ce373d0c61c29385d8098e23bf7c7cc7e6e0311d2396da8ed46f0d0b388777` are the approved enabled pair. All 81 selected module origins and 160 applied SQL bindings match the selector and current file hashes; all 427 observed runtime-file hashes match. The child records 466 module origins. Runtime/preflight/image identities match the reviewed selection.

The original happy-worker method reached its actual pipeline-return barrier within the unchanged 10-second wait. It then failed at fixture line 682: expected `understanding`, observed `triage_review`. The passive record shows `_land_the_card` returned true, and the selected source's landing operation explicitly changes `understanding` to `triage_review`. The final pipeline result was `route=continue`, `landed=true`, `current=true`, `source_status=current`, with empty degraded steps, causes and recovery attempt IDs. The unconditional fixture state expectation therefore does not accommodate this observed legitimate deadline landing. This does not justify arbitrary state acceptance or changing the product deadline.

The failure prevents the subsequent second-worker, draft/exactly-once, complete mapping, prompt-provenance and repeated-worker assertions from running. Seven dispatch and seven durable-stage collection call/return pairs were observed, with all seven settle operations and three pipeline rounds; those observations do not substitute for the unreached assertions.

All 1,504 diagnostic rows pair into 752 balanced call/return intervals across 17 function identities, using a stack per thread/function. There are no unmatched events, negative wall/CPU deltas, diagnostic errors or overflow. Selected inclusive intervals are:

| Observed operation | Pairs | Wall seconds | Caller-thread CPU seconds |
| --- | ---: | ---: | ---: |
| Whole `run_pipeline` | 1 | 8.608632 | 1.635055 |
| U1 round | 1 | 0.809402 | 0.116312 |
| U2/U3/U4/structural-U5 round | 1 | 2.908575 | 0.463774 |
| U6/U7/U8 round | 1 | 4.362322 | 0.726962 |
| `_land_the_card` | 1 | 0.833564 | 0.018979 |
| Final `_seal_pipeline` | 1 | 0.375232 | 0.246019 |

For repeated functions, inclusive summed intervals were: 392 security-fence entries, 12.326471 wall/0.920797 CPU seconds; 88 qualification reads, 1.963853/1.424218; 95 source inspections, 2.466206/1.584615; 29 acceptance checks, 3.651454/2.256269. Nested/concurrent intervals overlap: these sums are not additive total runtime. Thread identifiers can be reused; each reported CPU difference is within its matched invocation, not across thread lifetimes. CPU excludes time executing in other threads and does not isolate SQL, scheduling, locking, GIL or observer overhead.

The preserved CPU3 run took 16.139547 seconds inside `run_pipeline`, missed the same 10-second barrier, and returned transport-error degradation for U6/U7/U8. CPU4 completed the pipeline in 8.608632 seconds and reached the next assertion with no reported degradation. This single same-source comparison supports the observer-cost hypothesis and exposes a later fixture expectation; it establishes neither an uninstrumented performance bound nor a general product cure.

Guard and cleanup evidence is clean: all 24 expected forbidden identities remain recorded; forbidden calls, audit refusals, startup/runtime/input drift and unexpected live threads are empty. The exact outer guard survived cleanup, test profiles were restored, host/CA identity revalidation passed and no cache was created. All 160 SQL commands returned zero. Of 173 Docker commands, the only three nonzero results were initial `pg_isready` probes reporting no response. The saved ownership/image inspection precedes successful removal of owned container `81a1612d5f990b57a826dcefe41a7bd723365ac3e9ee9310b1a26b923251c9a9`, followed by an empty exact-name listing. Parent confirms child reaped and owned container absent, with no interruption.

The original failed files remain unchanged. No whole-worker, Q5, platform or deployment qualification is granted by this diagnostic.

Timing clarification: the landing call entered 4.503473 seconds after pipeline entry and returned at 5.337037 seconds. “Legitimate deadline landing” above refers to the permitted `triage_review` state transition, not established compliance with the five-second visibility promise. This observer does not record the durable landing commit instant; timely visibility remains unestablished here and must not be inferred from the eventual true return.
