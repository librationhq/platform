# Independent saved outcome — worker cost diagnostic, run01

2026-09-23 · `/root/whole_pass_independent_review` · report-only, T0 inspection of the completed T2 fictional run. Maker of none of the source, fixture or instrument. No target imports, execution, SQL, Docker, Git or parked-package access in this audit.

**FAIL preserved.** The single exact selected method ran once: `inference_whole_pass_contracts.WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once`. It fails at the unchanged whole-v2 fixture line 681: actual card `triage_review`, expected `understanding`. One failure, zero errors/skips/expected failures/unexpected successes; 10.398 seconds. Child exit 1; parent reports failure. This is diagnostic evidence, not whole-worker qualification.

## Exact saved artifacts and instrument

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `run01/parent-results.json` | 161428 | `f429fb306612171508f5de5ad11b14141b0c66b540e8eb0c80e3813f33533edb` |
| `run01/child-results.json` | 368425 | `4dd0ff06671f7fc7f39f9883e4ede97519b2754eeb2163a84b36588dd0ede8c0` |
| `run01/tests.txt` | 1063 | `c934dad18c0d4805815e4a264dead350b2c164a7d65a6b459418c34b427705f7` |
| `run01/child-terminal.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Enabled runner `79fa0d61b8da5d6e87420f51cf656e2bfac73dad00657239317627c4c8661e0a`; enabled selector `422e6acc9f6f12653e3ea9dfa575aeed7acb7e56345e11e07b0301d15d603b39`. These match the independently reviewed enabling successor and the parent's saved bindings. Selection still uses source-v6 and the original whole-v2 method. It does not select candidate07/08 or later fixture changes. Parent's three output hashes match saved bytes exactly.

## What the observations establish

All 530 profile observations form 265 properly nested call/return pairs within each actual thread, with no unmatched entries or overflow. The actual `run_pipeline` return says `route=continue`, `landed=True`, `current=True`, `source_status=current`, empty degradation/causes/recovery IDs. Its duration is **9.638376500 seconds**. All seven called-stage dispatch functions and collections returned; rounds are U1, U2/U3/U4 plus structural U5, then U6/U7/U8. The true `_land_the_card` return occurs 5.407419 seconds after the recorded pass start, after entering at 4.526261 seconds. This supports the existing deadline transition followed by continuing inference, not a missing invocation or unqualified output acceptance.

The fixture's deadline-state assertion is the first failure. Later assertions about the second worker, exactly one draft, final card/tail counts, dependency ordering, private-output exclusions and terminal counts are **not qualified by this run**. A profile return alone is not proof of successful durable effects; the explicit pipeline dictionary and observed assertion are the narrower evidence available here.

| Observed function or sequential group | Calls | Inclusive wall seconds |
| --- | ---: | ---: |
| `run_pipeline` | 1 | 9.638377 |
| U1 round | 1 | 0.906763 |
| U2/U3/U4/U5 round | 1 | 3.066763 |
| U6/U7/U8 round | 1 | 5.051392 |
| `_collect_durable_stage`, on the coordinator | 7 | 2.420763 total |
| `_DeadlineConnection.open` | 35 | 0.295132 total; 0.014435 maximum |
| `read_fictional_current_locked` | 88 | 2.349590 total |
| `require_current_fictional_results` | 29 | 4.294457 total |
| `_Flight._current` | 21 | 12.441460 total |
| `attempts._current` | 21 | 0.733457 total |
| `_Flight._source` | 21 | 0.615018 total |

The rows overlap by nesting and concurrent threads. **Their totals must not be added or treated as CPU costs.** In particular, `_Flight._current` has 9.052773 summed seconds outside the nested selected helpers, including its admission-lock wait; this is neither a measurement of parsing time nor an isolated query-latency measurement. Registry cost is itself nested in acceptance and attempt checks. The seven coordinator collections do not overlap one another, but can overlap other threads. The passive observer adds overhead; this is one run on the bounded local instrument, not a production performance percentile or proof of an improvement.

## Integrity, scope and cleanup

The saved applied-SQL list equals all **160** selected entries in order after normalizing relative paths; all 160 SQL commands returned success. Database readiness was 2, 2, 1, then 0 before application. All **81** selected import paths/hashes equal the selector and actual module origins. The child records 466 total module origins, 430 file origins, 427 observed runtime files, and 14 native images before/15 after. I rehashed the actual file origins plus 957 reference occurrences across selector, applied SQL, selected imports, native images and observed runtime files (872 distinct paths): no mismatch. Host/CA identity was revalidated; CA-directory contents and real TLS remain explicitly unqualified.

All 24 exact forbidden code identities remain present, with zero forbidden calls/audit refusals. The exact outer profile guard remained intact through cleanup, local profiles were restored, and no unexpected or remaining child threads, cache creation, startup/runtime/input drift are reported. Selected numeric loopback network scope and the native-libpq DSN boundary are unchanged; these observations do not assert a universal native sandbox.

Parent elapsed 33.492527375 seconds; child 11.879616125 seconds, within unchanged 600/480-second limits. No interruption occurred. The owned child was reaped. Both saved container inspections agree on ID `813428cbed30b141c6b0397ce9cb1a3d75d368da81b8a9eee717ec61d264beb5`, owner `f9027500341f406ca36b1af1416e4642`, pinned image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, loopback port 9878, 1 GiB/2 CPU/256 PID limits. Exact-ID removal returned 0 and final exact-name listing was empty. Parent `child_reaped` and `owned_container_absent` are true.

## Smallest defensible efficiency direction

Static source inspection agrees with the measured concentration in currentness/acceptance work. First batch bounded immutable metadata and SQL-side claim-equality reads in `candidate06/acceptance.py:224`, and exact requested-stage registry/effective-route reads in `exchange/inference-qualification-store-2026-09-19/helper.py:233`. Preserve exact run/card/pass/source mappings, complete sorted head locks before card/pass locks, per-stage canonical manifest/envelope checks, epochs/generation, protected-source checks and fresh time after waits. Do not return stored private prose to reconstruct claims. The registry's canonical parsing must remain per stage; these measurements do not establish parsing as the dominant cost.

Connection setup is small in this run; pooling or changing transaction ownership is not the first justified intervention. A larger later candidate could consolidate repeated `_Flight._current` → attempt revalidation → health-admission checks **inside one private owned transaction only**, retaining the independent SQL guard and its post-health-lock time test. Caller-supplied currentness, cross-transaction permission caches, weaker admission locks, deleted final source checks, or stretched product clocks are not justified by this evidence. Batch reductions need multistage valid and negative evidence plus the real whole journey; the timing observation alone grants no source approval or performance success.

No rerun or cure performed. The earlier whole28 failure remains open; the separate cleanup14 success is not expanded by this diagnostic.
