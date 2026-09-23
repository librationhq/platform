# Independent saved outcome — source08 batch diagnostic

2026-09-23 · `/root/whole_pass_independent_review` · T0 read-only audit of the completed owned run. No target invocation, SQL, Docker, Git, source/test change or rerun.

**FAIL preserved: batching is insufficient for the original happy-worker assertion.** The exact single method `inference_whole_pass_contracts.WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once` fails at unchanged whole-v2 line 681: `triage_review != understanding`. One failure, zero errors/skips/expected failures/unexpected successes; 10.349 seconds. Parent/child both report failure, child exit 1. Later draft, second-worker, final-state, ancestry and receipt assertions are not established by this run.

## Exact saved evidence

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `run01/parent-results.json` | 161107 | `6095009e0d1d8f66a9818eb0b171cf8d59dcec4c621b95ddd35e9d75c6e573ae` |
| `run01/child-results.json` | 368552 | `e0f440fff5208018c90126fbf2e9bea537a5575322e07a3383a74f0c3a6fa472` |
| `run01/tests.txt` | 1063 | `7ac5877cdfccd5b0267854ff3a46790453bc62df053219c55610ffac2988cd11` |
| `run01/child-terminal.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Enabled runner `ebbdb37ffdfaff2d7b91491c1461716a85cbc01e3a368389a4e9a9a6c30bd529` and selector `51a52655cf4ff30c81bb0dbe0101ec63fb3008b2e3d73a17c20953d2c01a58b0` match the saved parent and enabling review. The exact source08 registry/acceptance plus source07 recovery selection, original fixture, clocks, guards and operational instrument are the reviewed inputs. The predecessor remains `worker-cost-diagnostic/OUTCOME-run01.md`, SHA `27ac4067e3c93b45607cb1cf2fcaa36fcad50b145f7e946048bce67ea56d1ca8`.

## Measured comparison

Both runs have 530 observations, exactly 265 balanced nested call/return pairs by actual thread, no overflow or unmatched entries. All seven dispatch and collection functions return. Source08's actual pipeline returns `continue`, `landed=True`, `current=True`, `source_status=current`, with no degradation, causes or recovery IDs. Landing enters at pass age 4.512503250 seconds and returns at 5.372593167; the pipeline returns after 9.524400 seconds. The card's already-applied review state is consistent with the unchanged 4.5-second boundary.

| Function/group | Calls in each run | Source06 seconds | Source08 seconds |
| --- | ---: | ---: | ---: |
| Pipeline | 1 | 9.638377 | 9.524400 |
| U1 round | 1 | 0.906763 | 0.916599 |
| U2/U3/U4/U5 round | 1 | 3.066763 | 3.095659 |
| U6/U7/U8 round | 1 | 5.051392 | 4.904375 |
| Coordinator collections | 7 | 2.420763 | 2.518456 |
| Connection opens | 35 | 0.295132 | 0.300115 |
| Registry current reads | 88 | 2.349590 | 2.115548 |
| Prior-result checks | 29 | 4.294457 | 4.092127 |
| Flight current checks | 21 | 12.441460 | 11.803114 |
| Attempt current checks | 21 | 0.733457 | 0.712381 |
| Flight source inspections | 21 | 0.615018 | 0.626862 |

These are **inclusive wall durations, with nested and concurrent overlap**. Totals cannot be added as pipeline time or labeled CPU cost. The 0.113977-second pipeline difference is an observation from one run per version, not a demonstrated stable speedup or percentile. The unchanged observer/fixture can perturb both runs. Reducing query count preserved behavior here but did not make this path meet the test's state expectation.

A more precise bound on the largest unclassified span: source08's Flight current checks spend 8.627506 summed seconds outside their selected nested helpers; 8.624354 of those seconds are specifically entry to the first prior-result-check callback. Source inspection places `enter_security_admission` there. That helper performs tenant assertions, a real savepoint and real exclusive admission entry, so this gap combines possible database lock/round-trip time, Python/driver/observer work and thread scheduling. It is not evidence that 8.62 seconds of CPU or a single database wait occurred. Simultaneous stages queue behind the same tenant admission and their wait totals overlap.

The next smallest justified intervention is more precise passive measurement before a larger source rewrite: per-thread CPU samples beside the existing bounded wall timestamps, plus the exact admission/source-inspection identities. CPU versus wall separates CPU-heavy work from blocked/scheduled time, though low thread CPU alone cannot distinguish database wait from GIL scheduling. If necessary, narrowly bounded real driver query-duration aggregates using closed categories can refine that distinction without parameters, raw SQL output, replacing execute, or altering guards. Keep the fault trace and profiles intact for a like-for-like diagnostic. A separate comparison without fault instrumentation would need explicit reviewed selection and cannot quietly replace current evidence.

Composing repeated currentness checks within one private owner may eventually be sound, but all 21 measured attempt-current calls total only 0.712381 inclusive seconds. Removing some cannot explain away the remaining approximately five-second gap. Connection setup is similarly small. Preserve fresh qualification/head/epoch/source and post-wait time checks, independent SQL authority and existing locks/clocks; no cache permission, weaker fence or stretched deadline is warranted.

## Integrity and owned cleanup

All 160 selected SQL entries were applied in exact order with successful SQL command exits. Database readiness was 2, 2, then 0. All 81 selected module origins match exact selected paths/hashes; child records 466 total origins, 430 file origins, 427 runtime files and 14/15 native images. I rehashed 1388 selected/runtime/native/origin reference occurrences across 874 paths: no mismatch. Saved output hashes match the parent's output index.

All 24 forbidden code identities remain; forbidden calls/audit refusals, unexpected/remaining threads and startup/runtime/input drift are empty. Guard identity survived cleanup, test profiles were restored, host/CA identity was revalidated, and no cache was created. Native-libpq scope remains the declared selected-DSN boundary, not a universal native sandbox. CA-directory/TLS limitations remain unchanged.

Parent elapsed 33.256863375 seconds, child 11.953912291, within 600/480-second bounds; no interruption. Both saved container inspections match ID `1364a6167eb827853645672feeb3b79e2965b6adb40ca74cd6407d31ef70ac4b`, owner `9ff16af1a94a48f78a75a4783c170bf4`, the pinned image, loopback 9878 and 1 GiB/2 CPU/256 PID limits. The exact child was reaped; exact-ID removal returned 0 and final exact-name listing was empty. Parent confirms container absent and input drift empty.

This diagnostic establishes neither broad source08 regression qualification nor a complete whole journey, Q5 consumer or platform. No cure or rerun was performed by this reviewer.
