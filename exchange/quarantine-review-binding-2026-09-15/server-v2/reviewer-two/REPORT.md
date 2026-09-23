# Independent Quarantine server v2 review two — 2026-09-15

**Bounded technical verdict: APPROVE the two-target v2 redaction cure within this review's scope.** My reproduced v1 P2 is resolved on these exact bytes. Four independent selected methods pass in **31.600 seconds**, with zero failures/errors. No additional material defect was found in the narrow successor. This is not complete-feature, full-R6, whole-base, formal door, landing or enactment approval. I authored neither the v1 nor v2 Quarantine runtime. Served model/effort is not independently established by this review's tool output.

## Exact subject and preserved refusal

| Artifact | Independently verified SHA-256 |
|---|---|
| V2 README | `ef413b6d48ddffb104ca2594b556720fb6f6dacef03cc11a203294a97c0fc922` |
| V2 source manifest, 36 targets | `8323a84b0a47c4fde47ffaa6052e601105b2b6570e2da8bbb3f1fe7634b01e7c` |
| Cumulative patch | `b507b161ab657c91f815250528acba314bd7cd5633b5f8d1b8ff5406daff804c` |
| Two-target successor patch | `f6f33888219517ebb6998833ded47ca4e4d6696a24e502eb5a9ba70455665d00` |
| Review helper | `5003d92443db59619f46c13ea80bd2c809704bc17e9e8c3923bc4aba42509a53` |
| New maintained privacy tests | `7eae77a8adbf8e7eeaddf32ccedfae9e5635ffa1c79c79e950fa1a18a5d3bc48` |
| Prior independent refusal | `752eef6abf7a0f870278a2966ba3fa9033a6ea0a23a5e91bf72c6c6ad558b665` |
| Exact replay source | `90bb954fd0a32c00ecb36ce88ae63d02eb319e4a0b585c5c19a0e0f99ee50c98` |

I read the full v2 README, verification and exact own patch against the adopted protocol already reviewed in v1. `bootstrap.py` verifies all 36 source and actual-original bindings, all recorded narrow originals and all five frozen prior-refusal artifacts. Exactly 34 v1 targets remain byte-identical. The only runtime change is five added lines in `effective_payload`: two comments and a string-type guard for channel/tier before the reflective validator. AST comparison confirms every other function is unchanged. The second changed target is the new five-method test module.

Both patches were applied independently to finite reviewer-owned copies with `patch -p1 --fuzz=0 --batch --forward`. All 36 cumulative and 2 successor outputs match exactly, with no offset/fuzz. All 35 Python target bodies compile. No source was repaired or changed in this review, and no peer conclusion was used as approval evidence.

The original failing file is copied byte-for-byte as `red-replay.py`; this run selects **only its original failing method**, not all six earlier methods. Its two unchanged malicious-shape subtests now pass. The old log and NOT APPROVED report remain unchanged and correctly describe the old bytes. V2's correction of its predecessor's blanket safe-diagnostic claim is appropriate.

## What the cure establishes

The permitted queue read exposes channel/tier only when the stored claim is a string. V1 passed private numeric claims directly to `_validate`, which echoed them in 409 details. V2 rejects every non-string claim before either `repr` diagnostic can run. Missing keys become `None` and take the same safe branch. The refusal neither reveals the hidden value nor adds accepted input vocabulary. Unknown strings still use the existing diagnostic, consistently with the existing string projection. It does not broadly rewrite the underlying direct intake validator or its other callers.

The guard remains inside `locked_quarantine_review` after quarantine-row and operator/tenant locks and same-cookie authentication. It does not move a private error ahead of a post-wait current-actor check. Both prepare and final use that helper. No HTTP fields, reason normalization, HMAC format/key, performer, receipt, transaction or actor spelling changes accompany this cure.

## Actual independent PG/API evidence

Four methods passed:

1. **Exact original red replay:** numeric `source_channel=5550101` and `verification_tier=5550199` remain absent from GET and preparation errors; both actual requests refuse without database changes. This is the unchanged two-subtest witness that failed v1.
2. **Missing key after review:** after preparing a valid row, removing either actual payload key makes final return the exact generic 409. No hidden value or business mutation appears. This distinguishes an absent key from the maker's explicit-null cases.
3. **String/number boundary and valid control:** the same numeric-looking value as a string remains visible in its claimed field and keeps the existing unknown-string diagnostic; as a number it becomes null in GET and receives only generic refusal. An ordinary valid re-admission then succeeds, preserves exact BOM-bearing raw reason and Python-stripped recorded reason, preserves full reviewed actor, and matches the actual staged quarantine/report relationship.
4. **Operator-row waits:** prepare and final each encounter a real PostgreSQL operator-row lock while the stored channel is malformed. Real signed-token expiry after the observed wait yields 401 before any malformed-claim detail; no private numeric marker or database change escapes. This checks a later directory wait than the maker's quarantine-row wait.

The independent runner uses explicit finite fixture lifecycle/helper reuse without inheriting whole TestCase suites. The exact source and 125 migration inputs are bound in `pg-inputs.json`. The maker's 59-test run is separate evidence; I did not repeat or relabel it as independent coverage. Previous unchanged report/receipt-wait, rollback and raw-actor controls remain in my v1 record; this successor run does not pretend to requalify every inherited target.

Execution used existing Python **3.12.14**, pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, assigned worker4313/container `spine-intake-test-pg-4313`, port `127.0.0.1:9814`, label `quarantine-v2-independent-server-two-20260915-4313`, `--pull=never`, 1GiB/2CPU/256PID caps. Initial absence/free-port/image checks passed. Both sequential fixture creations received label-checked container/volume removal; final actual absence passed. No provider, installation, native browser, production service or full oracle was used.

## Additional-use D10 classification

I independently approve the **classification and truthfulness of this additional predicate's use** of the unchanged sentence, within selected D10 and with its initial enactment still reserved:

> This review cannot be used for this re-admission. This attempt did not re-admit the report. Review it again before confirming.

This is routine factual refusal/recovery: malformed type is detected before intake, so this attempt made no re-admission. It does not name the offending private value, claim another actor did nothing, promise that retry alone repairs the payload, or assert contact/delivery/seal. The measured no-effect refusals and post-wait 401 controls support that interpretation. The sentence creates no new authority or consequence; a new approval of the safeguard mechanism is not obtained merely by reusing it. My prior classifications of the unchanged internal diagnostics remain scoped to their old predicates; this report grants no generic exception for arbitrary dynamic errors or sibling client copy.

## Limits and evidence

This closes the specific v1 scalar-redaction refusal for the frozen v2 bytes. It is not a broad privacy audit of every direct validator/caller, arbitrary malformed legacy data, all concurrency schedules or future exceptions. The inherited no-durable-result-lookup, lost-response uncertainty, full outer-review historical proof, overflow reversal event, folded/sealed proof, person-facing restoration and other platform/release duties remain. The required guard and D10 enactment, Q11/Q12/Q13 dispositions, full oracle and landing are not performed or approved here. Native client/API composition belongs to root's separate qualification.

- Reviewer reconstruction/compile `verification.json`: `606579a44543b1be7850b7b2c0946707f175505b73aebc10bdc940facfd6c848`.
- Function-scope `delta-check.json`: `ed00351473316bd97195b9c60d952f82dedee833010cb96d1a52c1d5092a5e84`.
- New independent `probes.py`: `a9fcf071446f9cae728cfe2a87a42ed0e1467e8ea2ec559f471c0a2dc6036159`.
- `pg.txt`: `13a996bb28eaa33add586e53d98e1a36838ba5dd07db0400ba430e3f866958b5`.
- `pg-inputs.json`: `32fd8b9e314bd473b22b8435fc83da26643ae1e063000e65822e89bacd080051`.
- `pg-result.json`: `15cff88e54ed450d575e7e03c2bdebba1c916b82d0c2043c0e10ff8410a50f36`.

Stop at this bounded independent successor report. All writes are under `server-v2/reviewer-two/`; original candidates and reports are preserved.
