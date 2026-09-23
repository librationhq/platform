# Independent Q5 unit-v3 run01 outcome

2026-09-23 · `/root/whole_pass_independent_review` · saved-evidence audit only. **FAILED: sixteen methods passed; one method failed.** All seventeen ran, with zero errors, skips, expected failures or unexpected successes. No product/SQL/test/instrument execution, Docker probe, input edit or rerun occurred in this audit.

| Artifact | SHA-256 |
| --- | --- |
| `run01/parent-results.json` | `09961d9302f5e6c2c28ab4391a375a5b4287e50ac90f9bc987da7a9493c02529` |
| `run01/child-results.json` | `95f607c1f7090d37e4f5dfed55808a7c1674c4dacd876bfb0224e7da6ea0bc3e` |
| `run01/tests.txt` | `27f943e667330b26acf959f9402b0c5c663c97ceb8f11346055b4b61a8f6adc4` |
| `run01/child-terminal.txt` | `d4b2ad2eb7723b968f0c2083f933afacb74b88d01c02fcfd6dea09c96bd3949f` |
| `run_db-enabled.py` | `5fac853b069e7b3491904539072d679b63d3db38447bcc1d911eb108aaba1d45` |
| `SELECTION-enabled.json` | `70cedf2dc8f122b5f2f4140801a95a1cd271716f81344139c7fda74de1a38375` |
| Selected `tests/test_evidence_unit_v2.py` | `700c00cec75144a9886cffdd1804df9cbd6cf199a58653e65f83ce997e14cfeb` |

Parent and child both report false; child exit is 1. Tests took 150.273 seconds, child 152.096379917 seconds, parent 186.627486916 seconds, within unchanged 480/600 bounds. Actual test IDs exactly match the selected seventeen; all except `test_bounded_unpublished_scan_and_actual_transport_refusal_union` report `ok`.

The previous nine passing retained-basis, U1, U5, ordinary-writer and historical-human cases pass again. Seven previously unreachable methods now also pass: same-owner publication/delete rollback, pending-source retention, actual sealed receipt with cleanup/exact retry, actual quarantine with later binding loss/no resend, publication/fold/delete rollback, real publication COMMIT-ACK loss/exact recovery/conflict refusal, and tenant/role/generation/typed-shape checks.

All three admitted actual fold entries occurred, through the exact `_fold_owned` caller, same test thread and respective active fictional tenant/connection; their IDs match the three selected conditional witnesses. The sealed case verifies actual event contents and structural U5 after raw cleanup. The quarantine case observes the exact PX981 insertion fault, actual quarantine receipt and later unavailable binding without resend. The same-transaction source-loss case gets the expected PIQ01 and rolls back publication and fold outcome. The real relay case observes actual COMMIT plus idle, drops its acknowledgment, then verifies original-ID recovery, retry equality, changed same-ID refusal and no additional POST. `unit_entries_complete=true`; this entry completeness does not override the failed method.

Eight `Q5_ORDERED_FIXTURE` markers establish real prefix-2/final-3 observations, original `first_progress`, committed late snapshots, one POST and one terminal health sample for those completed fixtures, with approximately six seconds of deliberately held publication. Four `Q5_UNIT` markers cover sealed cleanup, quarantine cleanup, actual ACK loss and historical human access. No final bounded-scan/refusal-union marker was emitted.

The sole failure occurs while constructing the second snapshot of the final method, before its scan and separate ordinary transport-error assertions. At helper line 232 the actual tuple is `('first_progress', None)` but the fixture expects `('provider_error', 'api_error')`. The immediately preceding actual refusal-marker assertion passed. Exact selected client control flow explains this: frame 3's refusal is observed and published after the deliberate barrier; `anthropic_is_progress(message_delta)` is true, so `dog.progressed()` sees the already selected timeout and raises before the read loop can reach frame 4's API error. Sending frame 4 from the peer is not evidence that the client observed it. The later snapshot therefore contains the actual refusal with the unchanged timeout, not an invented provider error.

My preceding static fixture approval missed this post-publication progress check. This measured failure supersedes readiness for the incorrect expected fields; the review and failed run remain preserved. The narrow fixture correction should require final frame 3, `first_progress`/null error, and only actual added frame/byte/refusal fields, while retaining the separate ordinary transport-error/refusal dispatch. It must not weaken the observer or manufacture evidence of unread frame 4. The final method's bounded scan, cause union and publication assertions remain unestablished in this run.

All 163 SQL inputs applied successfully. I rehashed 569 structured reference occurrences across 291 paths; all match. All 83 selected actual module origins and parent import entries agree exactly. The child records 468 total origins and 429 observed runtime files; recorded runtime and 14-before/15-after native hashes match. Source08 and Q5 candidate03 remain unchanged, with qualified runtime manifest `9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946`.

All 30 forbidden identities match the contract. There are 17 setup-only assembly entries and 34 balanced test start/stop entries, zero forbidden calls, audit refusals, scope violations or scope overflow. Guard/profile/trace cleanup succeeds, no unexpected live threads remain, and input/runtime/startup drift and cache creation are empty/false. Host/native/public-CA checks are consistent; no TLS or universal native-network claim is made.

The saved 179-command record has 163 successful SQL invocations and seven readiness probes (six code 2, then code 0). Both owned-container inspections match ID `beea78e821668b92607243ac65211480d224159953f5eefc75f7347e16647e4f`, owner `d74da09abf8b46eb8868cdc24234741a`, fixed image, loopback 9878, 1 GiB, two CPUs and 256 PIDs. The exact child was reaped; exact-ID removal succeeds and final exact-name inventory is empty. No interruption is recorded; all three saved child-output hashes reproduce.

The full unit cohort is not qualified. Whole-worker Q5 integration, the missing attempted-use producer, responsible-human delivery and platform completion remain outside these individual passing unit cases.
