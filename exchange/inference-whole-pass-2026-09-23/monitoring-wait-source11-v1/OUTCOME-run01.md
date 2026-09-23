# Independent source11 worker outcome — run01

T0 saved-evidence audit only; no target import, SQL, Docker, rerun, Git or product change. I made none of source11's changes or this adapter. I read the complete actual test output, both result records, preparation/enabling reviews and relevant selected method/observer boundaries.

**FAILED. Source11 is not qualified by this worker run.** The single original method produces two failures: its unchanged ten-second wait does not reach the completed-pipeline tail, then its registered fixture cleanup still finds its owned database thread alive. The runner's later bounded cleanup drains the remaining threads and reaps the child; that successful final cleanup does not turn either assertion into a pass. No same-input rerun is warranted by this audit.

| Saved file under `run01/` | SHA-256 |
| --- | --- |
| `parent-results.json` | `0913a5ff250cdc5000dcba1d02845bed836500528de7ad194dcf70521a3ab5a4` |
| `child-results.json` | `08da1c0ad0653364f9a74aef8744ca1ca2e043f65a61dc16d43fa0e333051bd9` |
| `tests.txt` | `839ed3e3e74b7c3aaf21fa315586d5969dd2660d6d645c97276f7e73508cc8f4` |
| `child-terminal.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Recorded runner `e2ee4d9c…` and selector `a4b51477…` equal the independently approved enabled pair. The test is exactly `WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once`; there are no errors/skips/expected failures/unexpected successes. The second `FAIL` line is cleanup failure for the same method, not a second executed test. Later assertions about the complete happy-worker journey are not established.

## Actual observations and causal limits

The 974 diagnostic records form 487 balanced LIFO call/return pairs on their actual threads, with no mismatched or missing pair, overflow or recorded observer error. Inclusive spans are:

| Span | Wall seconds | Calling-thread CPU seconds |
| --- | ---: | ---: |
| Full pipeline, including the late teardown period | 21.676665 | 0.310655 |
| U1 round | 3.530391 | 0.047470 |
| U2–U5 round | 8.750621 | 0.104024 |
| U6–U8 round | 8.017511 | 0.098568 |
| Visibility landing call | 0.532030 | 0.011113 |

The early landing begins at pipeline +4.501861 seconds and returns true at +5.033891 seconds. Its actual COMMIT instant was not observed, so this is not evidence that COMMIT occurred after five seconds. Its first source-fence span takes 0.322788 seconds; four fully contained samples show actual blocking by PIDs 1259/1261. This is measured tenant-admission contention, not an inference from wall time alone.

U1 precedes the failed tail wait and is a useful isolated early-stage measurement. Its actual admission, preconnect, prerequest and settlement owners take respectively 0.731111, 0.498980, 0.611236 and 0.241775 seconds, with 7/8/6/3 source-fence entries. The separate just-in-time owners still exist; removing the two wrapper assertions did not establish sufficient performance. Wall-minus-thread-CPU does not distinguish driver, host/VM, network, database or instrumentation costs.

The eventual pipeline observation is current, landed, routed to triage review, with degraded U2/U3/U4/U6/U7/U8 and causes first_progress/transport_error. The fixture begins cleanup after the original barrier fails, and the sampler stops before the final pipeline return. These later degraded observations and long tail cannot isolate product causality from fixture/peer teardown. They are not a healthy complete-platform result or a valid source10/source11 speed comparison.

The sampler captured 281 windows/3,162 backend rows. There are 218 blocked rows across 117 windows: 117 transactionid and 101 tuple waits. All 218 fit wholly within a recorded same-PID source-fence span. Sampling is finite and completion-spaced: no conclusion is drawn about unsampled instants, exact lock-acquisition/COMMIT times or the post-sampler tail. Its actual read-only/autocommit/READ COMMITTED connection was validated, with no errors, overflow or duration expiry, and was closed/joined. Monitor state reports one closed fixture session, no sticky errors, owned tool freed and local/global masks zero. Callback exclusion and lack of whole-control-equivalence remain declared limits.

## Exact scope, runtime and cleanup

All 82 selected actual module origins match, including eleven empty packages and the exact source11 attempts/registry. All 160 SQL records equal the ordered selection, and all stop-on-error applications succeeded. I rehashed 602 structured selector/preparation references over 325 paths and all 428 observed runtime files without mismatch. The 467 origin records include all selected modules. Fourteen before/fifteen after native-image hashes match; CA and host-image observations remain consistent without a TLS qualification claim.

The exact 24 outer forbidden identities were retained. Forbidden calls, audit refusals, diagnostic errors, source/runtime/startup drift and cache creation are empty/false. The selective monitor remained intact through cleanup, legacy observers remained absent, its tool/masks were removed and the sampler clean verdict is true. All four recorded late cleanup threads are ultimately not alive, and no unexpected live thread remains. Intentional network scope remains the selected numeric loopback fixture ports; native libpq scope is supported by exact DSNs/runtime, not a universal Python socket sandbox.

Tests report 18.170 seconds; child records 27.445880 seconds and parent 57.499350 seconds. The child exits 1 and is reaped. Six initial readiness polls are the only nonzero Docker command exits; SQL setup succeeded. Both saved inspections agree on exact owned container `c63a35c8c033fbc08670bf3d55bc7891df2960056b7d05d213ea0890132db60a`, owner label, pinned ARM image, loopback 9878, no host bind mount and 1-GiB/two-CPU/256-PID bounds. Owner-checked removal succeeded and the final exact-name listing is empty; parent records owned container absent and no input drift or interruption. I performed no live cleanup probe.

The evidence justifies addressing repeated synchronous protocol work within the existing owned phases. It does not justify relaxed deadlines, merged preconnect/prerequest authority, cached permission, blanket lock weakening or another unchanged-input rerun. Registry boundary regressions remain separately prepared; this failure does not erase static source equivalence or substitute for those component results.
