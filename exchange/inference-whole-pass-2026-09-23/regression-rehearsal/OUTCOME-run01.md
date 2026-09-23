# Independent retained37 outcome audit — run01

2026-09-23. Reviewer `/root/whole_regression_review`, maker of none of the product, tests or execution instrument. This is a T0/off-cliff read-only audit of saved evidence from the prospective T2 fictional run. I performed isolated standard-library JSON/hash/text inspection and source reads. I did not import or execute target code, rerun SQL/tests, operate Docker, change source or tests, touch Git/canon or inspect parked packages. This report is the only new artifact from this audit.

**RESULT: FAILED. The component selection is not qualified by this run.** The parent completed and reported a failed child; this was not a timeout, killed run or infrastructure setup failure. The retained source/preparation/enabling approvals did not predict a pass and cannot override these results.

## Exact saved evidence

| Saved output | Bytes | SHA-256 |
| --- | ---: | --- |
| `run01/parent-results.json` | 148798 | `19b653cbde63d946ac163c92f49a12c7fcb205f3c8ccf227fd73ae13226d367a` |
| `run01/child-results.json` | 243430 | `fb3ba1e1f8214efb1e1f0def8355357e86dde6ed59f60a3996d94c5d7fea0111` |
| `run01/tests.txt` | 133572 | `e1afe6f128a35cb3c59a91d8a78474d3b2fe2184bb98703c8d07809770108423` |
| `run01/child-terminal.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

The three child-output hashes equal the parent's recorded output hashes. The parent binds the reviewed enabled runner `885e4da814f4257ea1a0784c27bc9b671285b36a18a57482d0dd6dc74e4c1ca1`, selector `6f1bc6104523e979ccad4731c1146cd298b2a2f8b7c7830a51af78d01e3d11c8`, qualified runtime manifest `9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946` and runtime prerequisite `e308fe85acd58feb3c922abec4a09bde4a1ddf23a10ad5254664397479217132`. Independent rehashing of the enabled selector and preparation's 478 structured reference occurrences across 244 unique paths found no mismatch.

The transcript and child JSON agree on 37 tests run, 13 failure entries, 61 error entries, zero skips, zero expected failures and zero unexpected successes. Failures/errors include subtests and multiple entries per method; subtracting them from 37 would not yield a meaningful method-pass count. The test runner reports 39.208 seconds; the child records 40.65024283295497 seconds and the parent 63.392211791011505 seconds. These early-failure durations do not forecast a successful complete suite's duration.

## Setup, binding, guard and cleanup evidence

All 154 SQL applications exactly match the selected recipe and order. Each corresponding `psql -X ... -v ON_ERROR_STOP=1` command returned zero; none of its saved stderr contains an ERROR or FATAL marker. Database readiness had three initial no-response results and then an accepting-connections result, before SQL setup. Schema application succeeded; this does not establish that every later function invocation succeeds under the ordinary fixture role.

All 48 selected aliases match the parent's actual import map and the child's actual module-origin paths. The child discovered exactly the selected 37 IDs. All 388 observed runtime-file hashes independently match their files. The child records 430 module origins, 14 native images before subject loading and 15 after cleanup. Host identity was revalidated, the same public default CA file/directory identities appear before and after subject loading and at final observation, and the explicitly qualified native/runtime basis remains in effect. No TLS or universal native-socket isolation claim follows.

The saved record contains no forbidden calls, audit refusals, startup-module drift, runtime drift, input drift or generated cache. The eleven selected forbidden identities match the preparation. The call guard remained intact through cleanup; test profiles were restored. Both added-thread cleanup lists are empty. Parent interruption history is empty.

The owned container was `libration-source-fence-1d6718ea3e1e4b68a01c9b3a3cec3054`, full ID `5f5b8611c03dc7a8c9491adecf889d1f1bdb58605302a3f7bc180b0e8d1a1356`. Both saved inspections establish its exact owner label, cached image and single `127.0.0.1:9878` publication; there are no host bind mounts. The final owned `rm -f -v` returned zero, followed by an exact-name listing returning zero with empty output. The parent records child exit 1, child reaped and owned container absent. These are independently checked saved cleanup observations; I did not perform another live Docker query or claim a new cleanup operation.

## What failed first and what the transcript establishes

The first Anthropic capture-request subtest raises `DispatchUncertain` from `candidate02/composition.py::dispatch_fictional_attempt`, at its admission exception branch. Every one of the 28 propagated `DispatchUncertain` error entries resolves to this same branch. It wraps a `database_uncertain` or `database_deadline` admission failure as `claim_unconfirmed`, before the provider request preparation/call in that function. A later explicit assertion also shows `claim_unconfirmed` where the test expected a later terminal-persistence `unconfirmed` state.

The underlying admission exception is deliberately suppressed by `_Flight._owned`, which converts ordinary failures to a safe cause and does not copy driver/provider text. This capture supplies neither the original exception class nor SQLSTATE. It therefore does **not** establish a particular missing grant, SQL defect, deadline defect or provider problem. The root cause needs a narrow, reviewed discriminator at the actual admission boundary; guessing a schema cure from this wrapper would overstate the evidence.

The 61 error entries split by their final exception into:

- 28 admission-branch `DispatchUncertain` entries.
- 27 `OSError: [Errno 48] Address already in use` entries at the fictional HTTP listener's bind.
- 5 `TypeError: replace() should be called on dataclass instances` entries where the compatibility helper attempts to replace a missing terminal snapshot.
- 1 `ObservationUnavailable` entry when a missing late-observation value reaches the typed recorder.

These are error-entry populations, not independent root causes or method populations. The bind errors occur after a prior subtest has created a peer and then failed before its normal close. `CompositionContracts.cleanup_calls` owns all registered peers at test-method cleanup, rather than between every continued subtest. This provides a concrete in-process cascading route and is consistent with the eventual clean thread/child cleanup. The report does not attribute those errors to another worker or an external owner.

The 13 failure entries split into four false relay-hit assertions, one missing actual database blocking edge, one `claim_unconfirmed`/`unconfirmed` mismatch, six unexpectedly missing terminal snapshots and one missing profile-hold observation. This identifies the unachieved boundaries; it does not turn an expected SQL-fault scenario into evidence that its intended fault fired.

In particular, the real 6/30-second observer races, final-publication/parse ordering, delayed settlement, all four intended final-publication process controls, exact late COMMIT-ack-loss reconciliation, cursor guard battery and v2 numeric controls were not qualified. The terminal/acceptance/spend journeys repeatedly stopped while constructing the dispatch or terminal fixture needed for their later assertions. No whole-worker lifecycle code was permitted by this component instrument in any event.

## Narrow evidence that did precede failure

The historical numeric method reached its v2 wire setup at `test_ordered_regression.py:504`. Source order and the absence of an earlier exception in that method establish completion of its preceding v1 block: genuine pre-upgrade JSONB/text preimage comparisons, SQL NULL diagnostic checks, qualification withdrawal followed by exact terminal/history retry, int64 preservation, typed NULL, exact historical observation retry and changed-observation rejection, then unchanged preimages again. This is narrow historical-compatibility evidence inside a failed method; it is neither a passing method nor a waiver of the later v2 cases, which failed before their controls began.

## Required continuation

Preserve these inputs and outputs. First expose a safe bounded diagnosis of the actual admission failure; independently review any resulting source or fixture correction, bind a successor selection and instrument as necessary, and rerun only when the specific correction justifies it. Preserve the original deadlines, hard assertions, exact identity checks and test population. Improve failure-path test cleanup only if needed to stop secondary subtest bind noise; doing so cannot substitute for fixing admission.

The earlier ordered37 pass remains valid only for its own predecessor selection. This failed successor run leaves the changed component selection unqualified. Whole-pass journeys, receipt/thread recovery, Q5 responsibility, real providers, operational/user-facing qualification, reserved enactments, complete-platform acceptance and landing remain unfinished and are not advanced by this audit.

**FAILED — NO QUALIFICATION OR LANDING APPROVAL**
