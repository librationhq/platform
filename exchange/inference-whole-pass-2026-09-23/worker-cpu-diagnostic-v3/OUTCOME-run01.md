# Independent saved outcome — corrected CPU diagnostic run01

2026-09-23 · `/root/whole_pass_independent_review` · T0 audit of saved evidence and bound source; maker of none of the inputs. No target imports, SQL, runtime, Docker probe, Git, rerun or product edit.

**FAILED original worker test; observer recording completed without its prior defect.** This run gives bounded CPU/wall observations, not a healthy-path latency result. It failed earlier than the prior batch diagnostic: the fixture's ten-second wait for the actual pipeline tail expired before the card-state assertion. Its job cleanup then also failed to stop the owned integration thread within its shorter cleanup interval. The instrument's later cleanup drained that thread and all remaining stage threads; eventual owned cleanup does not erase either test failure.

## Exact record

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| parent-results.json | 161774 | `4ef69fcf7636ada4488eb146370d0a1eb68ec5dcfe460a0a291a5724592f8b4d` |
| child-results.json | 548323 | `4ee60eae5d796e8b33092c9c3a43f90ca56ae8797ec94e1721f8cb3b53b8f909` |
| tests.txt | 2104 | `5c70c49edc39617aa76071b61c97d224724e5cc859fea2dc2c07904b6963abc9` |
| child-terminal.txt | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

The parent binds enabled runner `c554c81c49a19740800962c77ba4c77a422c3e6742f84e0d3c94e6dc77e9fe49` and selector `b2455f3c783c347ffd5b86640efbb3bc7254cb8f14218170b1f0b393ce594430`; both match actual files. All parent output hashes match. One exact selected method ran, `inference_whole_pass_contracts.WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once`, in 15.561 seconds. There are two failure events for that one method, zero errors/skips/expected failures/unexpected successes. The first failure is preserved whole-v2 line 680 (`held.wait(10)`), and the second is inherited `cleanup_jobs` line 121. No later exactly-once or happy card-state assertion was reached.

## What the actual observations establish

All 1,210 recorded events form 605 properly nested call/return pairs on five observed thread identifiers, with no unmatched entries/returns or negative paired CPU/wall intervals. `diagnostic_errors=[]` and `diagnostic_overflow=False`, including the corrected final post-cleanup checks. The prior observer `state` collision did not recur. These are complete pairs for the selected identities, not a complete profiler of every operation. A reused native thread identifier is not a persistent thread lifetime; the CPU deltas below are calculated within each matched call pair, never from a pooled identifier's minimum/maximum clocks.

| Selected function | Pairs | Sum inclusive wall seconds | Sum paired thread CPU seconds |
| --- | ---: | ---: | ---: |
| security fence `_enter` | 320 | 26.141809 | 1.637597 |
| registry current read | 72 | 3.364165 | 1.749469 |
| required prior results | 22 | 5.691944 | 2.415800 |
| `_Flight._current` | 18 | 22.451742 | 2.652428 |
| source inspection | 58 | 4.591754 | 2.050690 |
| attempt `_current` | 18 | 1.174943 | 0.588782 |
| `_Flight._owned` | 25 | 32.628936 | 5.249490 |
| dispatch | 7 | 33.045920 | 5.454539 |
| coordinator collection | 7 | 3.082752 | 1.399424 |
| connection open | 32 | 0.516910 | 0.175882 |
| pipeline | 1 | 16.139547 | 1.870527 |

These rows overlap through nesting and concurrency; adding them would double count. Pipeline CPU belongs only to its coordinator thread, not all stage threads. Thread CPU includes Python, native client work and observer overhead; wall minus CPU includes lock/network waits, scheduling, GIL contention and other non-running time. It is not a measured PostgreSQL wait duration.

The three actual rounds take 1.872217, 6.490801 and 7.245018 wall seconds, with coordinator CPU 0.247822, 0.964630 and 0.420789. Early card landing begins 4.5106465 seconds after recorded pass start and completes at 5.713042375 seconds; its own wall span is 1.202396 seconds against 0.036874 CPU. That is a measured delayed review landing, not proof of the stricter visibility bound.

Of the fence spans, 309 are admission entries (26.034241 wall / 1.593010 CPU); eleven are source-write entries (0.107568 / 0.044586). The longest admission entry is 2.623434 seconds with only 0.009274 seconds of thread CPU. The landing thread's longest admission entry is 1.081767 seconds with 0.007512 CPU. The instrumented boundary therefore spends most of its longest intervals waiting or unscheduled. Its actual bound helper obtains tenant security admission under database ownership; contention is a plausible explanation, but the saved primitive timing rows do not identify a blocker, lock type or database query duration. They do not justify weakening the security lock, reusing permission across transactions, or lengthening product deadlines.

The final actual pipeline result is `triage_review`, `landed=True`, `current=True`, `source_status='current'`, degraded U6/U7/U8, cause `transport_error`, and no unresolved recovery IDs. This is not the prior batch run's healthy `continue` population. The fixture has already failed its ten-second wait, left its observation scope and entered peer/job cleanup before this final result. That teardown overlaps the last round, so the U6–U8 transport errors cannot be isolated here as product failures under an intact happy-path fixture. No outcome row records an independent provider-health or served-model qualification result.

The source08 batch diagnostic previously observed a complete healthy continuing pipeline at 9.5244 seconds. This more heavily observed run is 16.1395 seconds and eventually degraded, with different call populations (18 versus 21 flight-current checks, for example). One cannot combine their aggregate spans into a speedup/regression estimate or infer that the new observer is cost-free. The legitimate next engineering question is the owner/lock wait source and observer perturbation, not removal of safety predicates on the strength of inclusive timing alone.

## Binding, guards and owned completion

I rehashed 1,412 structured input/runtime/output reference occurrences over 639 distinct paths without mismatch. All 81 selected module paths/digests agree with parent selection and actual child origins. All 160 ordered SQL identities match and all 160 psql applications returned zero. The child records 466 module origins, 427 runtime files and 14/15 native images before/after. Startup/runtime/input drift lists are empty; cache creation is false. The 24 forbidden identities remain exact; forbidden-call and audit-refusal lists are empty. Final guard identity, profile restoration and host identity revalidation are true. With no recorded collector failure and balanced selected events, there is no recurrence of CPU1's specific observer-continuity defect; this is still observation evidence within the declared finite scope.

Parent exits 1 after 47.98858645907603 seconds; child elapsed is 20.655259417020716. Parent records child spawned/reaped, finalization cutoff and owned-container absence. The final child cleanup lists the three stage threads and integration thread all dead, with no unexpected live threads. The earlier test cleanup failure remains part of the verdict.

Both saved container inspections verify exact owned ID `9430e73e495fbad22810f1cef643743bbdc40ddd2f60596f51b69ec03591bc1b`, owner `cc99399c70ee40558c4e585394a20687`, fixed image `2ba9ca5f…`, localhost port 9878, 1 GiB memory, two CPUs and 256 PIDs. Four initial pg_isready exit-2 probes precede successful readiness; no schema application fails. Exact-ID removal returns zero, followed by an empty exact-name listing. No live Docker query was used in this audit.

The instrument completed its owned cleanup and supplied honest failed evidence. The worker happy path, its timing and the broader whole28 qualification remain unestablished. No source/test/clock change or rerun is authorized by this report itself.
