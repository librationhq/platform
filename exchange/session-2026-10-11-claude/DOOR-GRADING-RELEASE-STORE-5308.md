# Independent actual-evidence review 5308

**ACCEPT the exact local 35-method execution scope recorded in 5302.** The full saved execution evidence reconciles with the accepted staged source, all expected method identities, actual tool completion, timing limits, and owned scratch cleanup. I found no consequential gap requiring a repeat run. This verdict does not extend the tests' stated assurance boundaries.

This was a T2, off-cliff, static, report-only review. I built neither the 5298 cure nor the 5302 capture. Root remained the sole runtime executor. During this review I imported, compiled, or executed no target, test, native module, or helper; performed no resource probe, SQL, network, provider, spend, host change, installation, publication, or subdelegation; and changed only new 5308 review artifacts. All runtime observations below are inspections of root's saved actual evidence, not fresh execution by this reviewer.

## Actual result and exact method population

The raw unittest stderr names all 35 expected fully qualified methods exactly once, each with `ok`, followed by `Ran 35 tests in 0.325s` and `OK`. Stdout is empty. The structured result independently records 35 tests run, zero failures, errors, skips, expected failures, or unexpected successes, and `successful: true`. The exact sorted identity vector agrees among TEST-NAMES.json, TEST-START.json, staged textual test definitions, and the raw output. EVIDENCE-CHECKS.json retains that full vector.

The population is 28 retained original methods plus these seven additions:

- `test_boolean_zero_one_call_originals_refuse_settlement_and_reopen`
- `test_exact_integer_call_original_controls_survive_prepared_reopen`
- `test_prepared_aggregate_cannot_survive_unavailable_live_audit`
- `test_real_audit_then_decision_failure_rolls_back_store_and_retries_same_identity`
- `test_real_ledger_order_inside_store_transaction_and_reentry_refuses`
- `test_terminal_committed_lost_response_reopens_exact_bytes_without_new_intent`
- `test_unavailable_real_audit_refuses_without_prepared_in_same_transaction`

Subtest variants are not additional methods. The 5305 source/plan acceptance is a distinct input; it was not substituted for this actual result. The observed passing run now supplies execution evidence for the accepted local witnesses, including exact retained originals, targeted decision/terminal COMMIT faults, the terminal response-loss case, and the narrow real-Ledger audit seam. It does not reverse the earlier refusals of the unchanged original source.

## Actual tools, timing, and cleanup

All three saved actual execution tools—quiet, load, and run—completed directly with tool exit 0, actual decision 0, and child exit 0. None yielded a session, required a poll, or records a retry. Each terminal reports no primary exception, later errors, debt, restoration error, timeout, or sent/pending signal; direct child reaping and an empty owned process group are recorded. The provisional START fields with decision 125 and `accepted: false` are initial state, not terminal failures; the final records show decision 0 and acceptance.

The saved requests match the fixed command plan, including the selected directory, isolated Python invocation, environment, and bounded tool settings. Selection precedes quiet. Raw launch/end clocks establish that, at work launch `2026-10-17T00:06:48.279575+00:00`, quiet was 23.090269 seconds old against the 180-second limit and load was 10.981455 seconds old against the 20-second limit. Quiet ended before load began. The saved load line is `3.87 4.10 5.65`, with load1 below the limit of 8. The quiet result reports no oracle processes or recent captures within its named finite scope; I do not generalize that to global host absence.

Saved wrapper durations are approximately 0.314232, 0.027509, and 0.478967 seconds for quiet/load/run, within the 35.2-second soft bound. Conservative actual tool clock intervals are 4, 5, and 4 seconds, each within the 45-second tool bound. The run launch and TEST-START agree on child PID 52472 and its native/environment identity.

The local resource intent, TEST-START, structured result, root terminal, and full reader output agree on root-owned fictional scratch at `5302/captures/run/sqlite-tmp`. The final captured directory entry list is empty. This supports cleanup of that owned scratch and the captured child group; it does not prove global filesystem cleanup, power-loss cleanup, or absence of unrelated host activity. I performed no fresh scratch listing or process probe.

## Binding and native identity

All 25 indexed evidence files match their indexed sizes and SHA256 values: 18 raw capture files, three actual execution-tool envelopes, three reader envelopes, and one root selection. All 13 local and 40 external entries in the binding manifest also match their current exact bytes and sizes. The staged release store and staged test file remain the accepted 5298 bytes. The fixture's ten bound files and the original-source bindings remain unchanged. No proposal was installed into the original source by this review.

The whole capture wrapper and driver show the source/native checks that bracket each stage. Their successful actual outcomes and the saved identities reconcile with the qualification binding. Current file hashing is an additional static check; it is not continuous custody or a complete dynamic-dependency proof.

All stages report the same qualified Python 3.14.3 native identity and fixed environment. Root run evidence, child TEST-START, and TEST-RESULT agree on SQLite 3.53.4, its wrapper and extension, and the fcntl extension. I independently checked the named files as bytes only, without loading them:

- `PYTHON_NATIVE_SHA256: cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43`
- `SQLITE_WRAPPER_SHA256: 24b0d5e0b2c2ddee085bc316a71164a8f40b84d3f173cfecbdcc7787fb0e1d83`
- `SQLITE_EXTENSION_SHA256: 8b751990131722185775f5d532c89d4588285c88b23112d2758a4594721aa3ac`
- `FCNTL_EXTENSION_SHA256: 16c60f941d51da1dd4df7eb94e185a241f58584559b35e63d25904b7473ea56b`

## Reader chronology: explicit evidence limit

Each saved reader request/result contains the complete expected raw payload, with exact file hashes, successful reader completion, and no truncation. Its payload equals the named files' full bytes; the run reader also records the empty scratch directory. The reader envelopes contain no clocks.

Consequently, **reader-before-next-selection is root's attestation supported by the chronological chat sequence, not independently timestamped stored evidence**. Root explicitly confirmed that no separate timestamped reader receipt exists. ROOT-READER-ATTESTATION.md preserves that statement. I reconstructed no reader timestamps. Actual execution-tool clocks and raw launch/end timing remain directly recorded. This procedural evidence limit does not change the observed exact local 35-method result; it prevents claiming independent timestamp proof of the intervening reader order.

## Assurance boundary and remaining UNRUN work

Acceptance covers this finite local fictional test suite against the exact staged source and recorded SQLite/fcntl environment, with the authored fault controls. It does not establish physical power-loss/fsync/crash durability, anti-rollback, process-shared G or custody, trusted clocks, host isolation, provider trust, signing or key policy, real provider behavior or spend, full coordinator/collector/exporter/signer/front-door integration, independent verifier vectors, runner25, concealed grading, disclosure/reuse selection, or platform acceptance. A local lock and same-process second-owner witness do not establish cross-process G or custody. Those broader claims remain UNRUN or unestablished by this package.

No new mechanism, installation, repeat suite, integration execution, or automatic next firing is armed by this verdict.

## Finite inputs and saved review artifacts

The full semantic inputs read were 5302/RUNTIME-RESULT.md, COMMAND-PLAN.md, ROOT-SELECTION.json, RUNTIME-EVIDENCE-INDEX.json, BINDING-MANIFEST.json, TEST-NAMES.json, root_capture.py, run_release_store.py, the complete 25 indexed actual artifacts, and 5305/FINAL-TEXT.md. The capture population includes every indexed START, LAUNCH, TERMINAL, stdout/stderr, TEST-START, TEST-RESULT, resource intent, actual execution tool, and reader. The staged and original textual method definitions were inspected to reconcile identities. All 53 bound paths were read for exact byte/size/hash checks; this does not claim full semantic review of every bound source. READ-PINS.json records the finite identities and read extents; its populations overlap and are not an additive distinct-file count. Same-session doctrine and pins were retained unchanged.

Saved new review artifacts are EVIDENCE-CHECKS.json, BINDING-RECHECK.json, ROOT-READER-ATTESTATION.md, READ-PINS.json, this complete FINAL-TEXT.md, and ARTIFACT-HASHES.json, all under `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5308`. The provided ROOT-BRIEF.md is preserved unchanged. ARTIFACT-HASHES.json binds the final report without a self-referential digest.

- `ROOT_BRIEF_SHA256: f280f764567934bdc7adb9d003afdb5e390306dfed129f9c5ecacc2123b2370b`
- `RUNTIME_RESULT_SHA256: 507be06102c60f768135433c1d4e1372843f5bb656a22299113af953bd7e761d`
- `SOURCE_REVIEW_5305_SHA256: 510046f46382c2ee3a4dc5ee16c1e80034b366aa3ed42cc86be5ca9ce16d92dc`
- `BINDING_SHA256: f6e4e055b819b47375c8dc9d6107c3fbbb66f62ca1faa2e853a51a4c384152b0`
- `STAGED_RELEASE_STORE_SHA256: 1dc5166447a4088e336f5820b084d63399f229cdb683c0e7f82553bec1571e18`
- `STAGED_TEST_SHA256: f8600d5c6dbbf19a353ba40ca1ed488f0997e76f2848bb2f0526943a91dfcdbc`
- `EVIDENCE_INDEX_SHA256: 139cfd8a7227eddc6e194cddf6ba675ad42c4f20a8cd5dbb7c47aa1790747e5d`
- `RUN_TERMINAL_SHA256: 27566ca49751c28b5d12c4fc734171bcc2cb03ff23b316b065b91ea16df606e4`
- `RAW_STDERR_SHA256: daac8068f74d6425e7ea5ef8f527cb6e025db2e0ab6580723908701b5c303dac`
- `TEST_RESULT_SHA256: b9fc51b36a596f5a8df26c62b1ce745b48667ff6e014266cfb037535bc65f6ae`
- `EVIDENCE_CHECKS_SHA256: 2ed7b666470d8e0b2ef282ea4c5f3837facaae3b3177bcace6dde63aab21c504`
- `READ_PINS_SHA256: b587983998533a1621346f76e58090a5bbdf72d04b508d91d8babab4b211369b`

Review complete; explicit stop after handback. Final report bytes are frozen. Any correction must be a separate appended artifact.
