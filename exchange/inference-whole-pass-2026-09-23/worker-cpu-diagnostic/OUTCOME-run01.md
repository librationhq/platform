# Independent saved outcome — CPU diagnostic run01

2026-09-23 · `/root/whole_pass_independent_review` · T0 audit of saved files and exact bound source only; maker of none of the inputs. No target execution, database/container probe, rerun, Git or parked-package action.

**FAILED. The diagnostic instrument has a concrete observer defect; this run does not establish normal-path CPU attribution or a product performance result.** The unchanged selected worker test reaches its first card-state assertion and finds `triage_review`, not `understanding`. One test ran in 1.102 seconds: one failure, zero errors/skips/expected failures/unexpected successes. The normal seven-stage path and the later exactly-once assertions are not established.

## Exact saved evidence

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| parent-results.json | 161435 | `a93754c9810326d0e5cbaaf989a6ab1edcfd0d3cfddc9a839fedca30a8a353f0` |
| child-results.json | 290783 | `7cc24f3482d05008d2d151910779df3c4d5c5846cdd95c0b40c0a9d2c88df8d7` |
| tests.txt | 1062 | `ab0d2bb82708ee2f348f56ba75d337a5d753a6e7239687a2aa553ccc8b344049` |
| child-terminal.txt | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Executed runner `33a878c9c0cb3a87ba5a2dbea3bf82d9de5c14c6ee748e77c784a977a24bd07f`, selector `558253d136b877ba59f15cbb7f8641dcb0b71d8c3a979271f3247fbaec0b162c`; parent records the same identities. The only test ID is `inference_whole_pass_contracts.WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once`, failing at the preserved whole-v2 line 681. All three parent output hashes match saved bytes.

I rehashed 1,404 structured source/runtime/output reference occurrences across 633 distinct paths with no mismatch. The 81 selected module paths/digests exactly match parent selection and actual child origins. All 160 ordered SQL identities match, and 160 actual psql applications returned zero. There are 464 observed module-origin entries, 425 runtime-file entries and 14/15 before/after native-image entries. Recorded startup/runtime/input drift are empty; no cache creation is reported. The host-bound system-image identity remains a host trust observation, not independently hashed TLS qualification.

## Observer defect and attribution limit

The enabled collector at lines 320–322 takes any local named `state` and reads `.started_at`. The newly included `inspect_dispatch_sources` has `for identity,state in card_rows` at its line 219, where `state` is a SQL-derived string (`absent`, `present` or `unknown`). Its return event therefore reaches an invalid attribute access. This is a static, specific instrumentation defect; neither the product nor the fixture changed in this diagnostic.

The saved 120 events have no overflow. Fifty-eight return events pair correctly by actual thread and nesting, but the U1 thread retains four unmatched calls: dispatcher, `_Flight._owned`, `_Flight._source`, and `inspect_dispatch_sources`. There is no inspector return or subsequent outer return from that thread. The coordinator ultimately reports `triage_review`, `current=True`, `source_status='unavailable'`, `landed=False`, and one unresolved attempt, with no degraded/cause entries. This is consistent with a profile callback exception interrupting inspection and being caught by product error handling. The actual observer exception was not separately recorded, so this audit does not promote `AttributeError` from static explanation to a saved exception observation.

A callback exception can also disable profiling in that child thread. Consequently the recorded empty forbidden-call list and final guard-identity checks do not establish uninterrupted guard observation after the missing return. They remain actual end-of-run observations, not continuous coverage proof. This is why an explicit bounded observer-error record and failure condition are necessary in the preserved successor.

My preceding readiness report missed the local-name collision. That approval remains historical evidence and is superseded for reuse by this finding; no successful CPU/performance conclusion survives it. The roughly 0.390-second early pipeline return is not comparable to the prior complete-but-late nine-second runs. No product optimization or clock/lock relaxation follows from these timings.

## Owned completion

Parent exit is 1, with child spawned/reaped, finalization cutoff and owned-container absence true; parent elapsed 24.06806858291384 seconds, child 2.4970481250202283 seconds. Recorded cleanup has no remaining/unexpected live threads. Test-profile restoration and final guard identity are true with the continuity limitation above. Audit-refusal and forbidden-call arrays are empty.

Both saved container inspections bind ID `0a89b7f0984b8a7158547d3621af267e00f41b001ebc78b5aa07a79f5a624bfb` to the unique owner/name, fixed image `2ba9ca5f…`, localhost port 9878, 1 GiB memory, two CPUs and 256 PIDs. Three pg_isready exit-2 probes precede the successful readiness/application commands. The exact owned ID is removed with exit zero; the final exact-name listing is empty. No live probe was required to verify this recorded lifecycle.

A separately reviewed observer-only successor is the appropriate next diagnostic. Source08, the original test, product deadlines and this failed record must remain unchanged.
