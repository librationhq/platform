# Source10 worker/wait run01 — independent saved-outcome audit

**FAILED: one selected method, two failure entries. Source10 whole-worker qualification is not established.**

2026-09-23; delegated T0/off-cliff read/hash/JSON/source audit of root's consumed run. No target import, SQL, Docker or repeat runtime was performed. I authored the predecessor source09 inspector; this is independent saved-instrument/outcome review, not approval of my own product. The passing source10 inspector component remains separate, bounded evidence.

## Exact saved inputs and result

| `run01/` file | Bytes | SHA256 |
| --- | ---: | --- |
| `parent-results.json` | 162681 | `8831508709bd3eebcc577c681187416ebed25c658885247f1da5cec83faa90a0` |
| `child-results.json` | 1936560 | `9c2b431e77e09c93779f8515516fc09d1ac33e2187cc6c7a31f56d3b555731fa` |
| `tests.txt` | 2112 | `5b2f77255e0d1dd672b11be336660ac3840b324f0c1834284637a4dd35ad6b72` |
| `child-terminal.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

All parent-recorded output hashes match. Actual runner `cc872e9ede5b90f8a64ee6c50e7339ebd1339b875ca3da3505048f424b34d29d` and selector `bde595b5ce8ca79d2903577952876b1dc8f1ed88ba7a748e68110aba0b64cfa9` match the approved enabling successor. The inherited descriptive scope still says disabled; the exact operative selector was enabled, and these are runtime observations.

`test_worker_commits_capture_before_provider_and_drafts_exactly_once` is the sole selected/discovered method. Its body failed at `monitoring-worker-v2/test_worker.py:670`: the actual completed pipeline did not reach the tail barrier within `held.wait(10)`. Its registered cleanup then failed at `test_ratification_integration_v3.py:121`, because the owned database job thread was still alive after its bounded release/join/cancel/join sequence. These are two failure entries for one method, not two methods. Counts are one test, two failures, zero errors/skips/expected failures/unexpected successes.

The test reports 16.958 seconds; child elapsed is 26.085672500077635 seconds and parent elapsed 68.5373376669595. Parent and child both report false; child exit is 1. The overall 480/600-second bounds were not exhausted. The later launcher join drained the observed threads, but does not cure the earlier fixture-cleanup failure or missed test deadline.

## Reached path and unreached acceptance

The 1080 diagnostic records pair into 540 complete call/return spans, with no unpaired entry, overflow, diagnostic error or observed unwind. The selective monitor separately records 548 starts and 548 returns; its slightly larger event population is not the same inventory as the passive diagnostic. One fixture session opened and closed.

Actual `run_pipeline` lasted 20.828350 seconds, with 0.330865542 seconds measured on that thread's CPU clock. Its three captured rounds lasted approximately 3.549187, 9.158488 and 7.072947 seconds. These spans overlap nested work and must not be summed as independent costs. The early `_land_the_card` call began 4.511704792 seconds after the recorded pass start and returned true at 5.442182500 seconds, taking 0.930477708 seconds. The trace therefore distinguishes the scheduled landing attempt from the later successful function return; it does not prove five-second durable visibility or arrival-to-visibility performance.

The eventual pipeline return is `route=triage_review`, `landed=true`, `current=true`, `source_status=current`, degraded steps U4/U6/U7/U8, cause `transport_error`, with no recovery-attempt IDs. It occurs after the test's failure/cleanup phase. The fixed fixture cleanup can cancel/close resources, so this late result is not an independently isolated transport-defect diagnosis or a successful happy path.

The primary timeout prevented the tail snapshot/conclusion-count/advisory-lock assertions, competing-worker invocation and all subsequent final assertions. The method did not establish exact worker counters, one draft/tail, active final card, seven terminal rows/attempts, capture/request chronology, prompt-minimization assertions, dependency ordering, repeated-worker no-op, absence of duplicate requests or final recovery-state checks. `child-terminal.txt` contains no `WHOLE_JOURNEY` completion marker. A late returned dictionary cannot substitute for those unexecuted assertions.

## What the actual wait evidence supports

The sampler made 267 read-only queries, returning 3023 rows over 52 distinct PIDs, all database OID 5. Every sampled PID has one observed backend-birth identity; there is no sampled PID reuse. Samples carry actual before/after monotonic timestamps. All 197 blocked-row observations across 102 sample windows are fully contained in the matching backend PID's actual fence-entry span. Their wait events are 101 `Lock/transactionid` and 96 `Lock/tuple` observations.

I associated stage ownership using the enclosing same-thread `_Flight._owned` call and its nested backend-PID fence calls, not merely the `enter_security_admission` wrapper name. For example:

- U4 admission on backend 1242 took 1.577331 seconds. Twenty-five fully contained blocked samples identify blockers 1240/1241, including U2 admission ownership; both tuple and transaction-ID waits occur.
- U3's phase owner on backend 1243 took 1.576392 seconds at its fence. Twenty-two contained blocked samples identify backend 1242, inside the actual U4 admission owner.
- Other sampled relationships include U2 phase waiting behind U3 phase, U4 phase behind U2 phase, and U3 settlement behind U4 phase. Some blockers/waiters fall in coordinator ownership outside `_Flight._owned`; I do not assign them a stage from a wrapper name.

There are 207 blocker references across those 197 blocked rows because some rows list multiple blockers. The corresponding blocker snapshots comprise 105 active lock waits (94 transaction-ID, eleven tuple), 82 idle-in-transaction/ClientRead, seventeen active with no reported wait event, two idle-in-transaction with no reported wait event and one active/WalSync. Thus the data distinguish server lock wait from a blocking backend waiting on its client. They do not equate all wall time to database waiting, or identify the client's exact work.

The longest recorded fence spans are 1.825204 seconds in U7 settlement and 1.657484 seconds in a U6 phase. Both are outside the sampler's covered test window and have no contained wait sample; their wall time must not be attributed to a measured PostgreSQL wait. Sampling stopped at monotonic 875794.257919375, while the eventual pipeline return was 875801.291942791. The sampler explicitly excludes later product-thread cleanup.

The strongest measured conclusion is serialization at the shared tenant admission fence during concurrent stage work. The observer records no query text or lock tags, and point samples do not prove exact cumulative wait time, the cause of unsampled intervals, host/client overhead, or comparative speed. Wall-minus-thread-CPU is not a database latency measurement. Source10's batch calls were not newly added as observed spans, so singleton observer counts cannot be interpreted as total inventory-query counts or a batch speedup.

## Integrity and cleanup

All 82 actual selected module origins/files/hashes, including eleven empty packages, match the approved selection and parent's import map. The actual source10 inspector, composition and acceptance hashes are respectively `b4162230d62c03faf04c0dd2940a57b5f6e112155e01e31d9a52e4e785f78a69`, `360d0d2dcfc97d862f361c51dcf8b9dd33f59e661bfd5f3b726733c85ee7198c`, and `17d5f17a4d87fc0cc656adb8c942ab369e571bc61cc683426de218d01c047688`. All 160 applied SQL entries match in order; all 160 `psql` commands succeeded without SQL stderr. All 428 recorded runtime-file hashes match. There are no startup/runtime/input drifts or caches.

The 24 outer forbidden identities remain present; forbidden calls and audit refusals are empty. Monitoring reports no errors, intact ownership through cleanup, all global/local masks cleared, owned tool freed and fixture inactive. Legacy trace/profile observers are absent. Its explicit nested-callback exclusion and lack of full control-equivalence qualification remain limitations.

The wait observer validated actual read-only autocommit READ COMMITTED operation, 1000 ms statement/500 ms lock timeouts and activity tracking. It closed and joined cleanly, with zero errors, overflow or duration expiry. Sample indices/row totals and finite caps check out; maximum rows per query were fifteen and maximum query wall time about 0.057107 seconds. No observer SQL modifies product data.

Four product/job threads remained for the launcher's final cleanup observation; all four are then recorded not alive, with no unexpected live threads. Host/runtime/native and public-CA identity checks completed; the latter are not TLS qualification. The parent records no interruption or cleanup error and reaps the failed child. Saved pre-use/pre-removal inspections match exact owned container ID `1d906f842b3908d90b7598a38e2cf085fe75b0f226ae1adda92ba9529a9616eb`, name/label, pinned image and sole loopback mapping 9878. The exact-ID removal succeeds and the final exact-name listing is empty. Containment succeeded; the test did not.

Preserve this failed result. It establishes neither a source10 performance improvement nor happy-worker, whole28, Q5/human-delivery, landing or complete-platform acceptance. No same-input rerun or deadline relaxation is authorized by this audit.
