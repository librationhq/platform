# Quarantine server v2 — private validation claims

15 September 2026. **T0, off-cliff, exchange-only maker candidate; awaiting two independent successor reviews.** V1 and its refusal remain frozen. This is not a landing, guard/wording enactment, native composition result or full R6 approval.

Reviewer two established that v1 preparation reflected numeric channel/tier values in 409 details even though the permitted GET projection hid them as null. Its report is `../server-candidate/reviewer-two/REPORT.md`, SHA **752eef6abf7a0f870278a2966ba3fa9033a6ea0a23a5e91bf72c6c6ad558b665**. The actual six-method predecessor run had five passing methods and one method failing in two subtests. **V1 README's blanket claim that the preparation diagnostics were safe was wrong for these non-string values.** This correction does not rewrite that README or its evidence.

## Frozen bytes

| Artifact | SHA-256 |
|---|---|
| V1 dependency manifest, 35 targets | `b9f91e501fe8857ebaff52de5eaf50f85c402805181e6b28edfbb6e349f39dfd` |
| V2 `source-manifest.json`, 36 targets | `8323a84b0a47c4fde47ffaa6052e601105b2b6570e2da8bbb3f1fe7634b01e7c` |
| `own-delta.patch`, two targets against v1 | `f6f33888219517ebb6998833ded47ca4e4d6696a24e502eb5a9ba70455665d00` |
| `candidate.patch`, cumulative 36 targets | `b507b161ab657c91f815250528acba314bd7cd5633b5f8d1b8ff5406daff804c` |
| Review helper runtime | `5003d92443db59619f46c13ea80bd2c809704bc17e9e8c3923bc4aba42509a53` |
| New privacy test module | `7eae77a8adbf8e7eeaddf32ccedfae9e5635ffa1c79c79e950fa1a18a5d3bc48` |
| `verification.json` | `f8025ef0650623b02219d16d28554319079425ebf70d59e74eee8240faeb9e66` |
| `reconstruction.json` | `a23e1599fe9be6964bfeea9002f69219489617dd5bfd61961457519e90acf2e4` |

The complete runtime delta is **five added lines** in `effective_payload`: two comment lines and a type guard for `source_channel`/`verification_tier` before `damper._validate`. Both must be strings; malformed values return the existing generic review refusal. This adds no accepted input vocabulary. Unknown strings retain the existing diagnostic because the GET already exposes those exact string claims. API, performer, receipt, HMAC, transaction, session and shared dependency bytes are unchanged. The second target is a new five-method test module; the prior 23 own and 25 maintained tests remain exact.

Both cumulative and successor patches were actually applied to finite owned copies with zero fuzz and zero offset. Every reconstructed target matches the manifest. All 35 Python targets compile without execution. `verify.py` verifies source, unchanged v1 bytes, the refusal evidence, all 173 run inputs and both reconstructions; `freeze.py` records the same explicit 14 public inputs and supporting sources as the adopted protocol. No product, canon, Git, migration, grant, shared or client source was changed.

## Actual run

**59 methods passed in one invocation, 77.238 seconds; zero failures/errors:** unchanged 23 own cases, unchanged 25 maintained cases, five new privacy cases, and an exact replay of all six independent reviewer-two methods. The replay source is byte-identical at **90bb954fd0a32c00ecb36ce88ae63d02eb319e4a0b585c5c19a0e0f99ee50c98**, preserved under `replay/`. Its previously failing numeric-disclosure method now passes both subtests. This maker replay is evidence, not a new independent review. The earlier red log/report remain at their original paths and are bound by this manifest.

New actual PG/API cases cover:

- Null, both booleans, integer, negative fractional number, list and object for each hidden claim: GET remains null, preparation returns one exact generic 409, and the whole business snapshot remains unchanged.
- Each type mutation after a valid review, followed by final: the same safe refusal, no reflected payload and no writes.
- Unknown/empty **string** claims: the read exposes the string and the original string diagnostic remains; ordinary valid input still admits.
- Malformed private text/provenance/occurrence and non-string source marker: fixed safe diagnostics or the existing generic refusal, with no private marker or effect.
- An actual quarantine-row lock wait followed by real signed-cookie expiry: 401 precedes the new private type refusal, with no disclosure or writes.

The repeated compatibility and exact reviewer probes also exercise actual result/receipt waits, post-wait authentication, opportunistic-drain rollback, branch outcomes, raw reason/actor relation and strict commitments. The tests use the actual selected PostgreSQL schema and HTTP route; the new expectations do not import the implementation's refusal constant or copy the independent test body as a new authored test.

Evidence: `qualified.txt` **42afa9e73566ea6b868a3b4e5d6f519cd2d763cd5ec957df1190192756de5d3d**; `qualified-result.json` **96eeb0d3de0d239a9de42230cc5d6e638a70221477d47294ecc1c16fca136553**; `qualified-inputs.json` **101d43fc77aa815ba788f190f8bf2728f7f45306d0cec55c136140fcf301e8ca**.

Existing Python 3.12.14 and PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a` were used without installation/pull. The runner checked worker4310 absent and localhost9811 free, then ran four sequential class fixtures using only `spine-intake-test-pg-4310`, label `libration.candidate=quarantine-review-server-v2-2026-09-15-4310`, 1 GiB/2 CPU/256 PID limits, `--pull=never`, and `127.0.0.1:9811:5432`. All four creations have matching label-checked removals including volumes. Final actual absence passed. No fixture remains; other workers were untouched.

## Bounded diagnostic audit and wording

The reflective private diagnostic arms in the selected `damper._validate` are the two channel/tier `repr` errors. These now receive only values admitted to the string projection. Its content, provenance and occurrence errors state fixed field/type or missing-key names, not the hidden supplied values; the new cases witness those boundaries. Existing non-string source-marker handling already uses the generic refusal. This is a bounded audit of this helper and its selected validator, not a blanket privacy certification of arbitrary future exceptions or all direct intake callers. The underlying direct performer/validator remains unchanged.

There is **no new sentence**. The newly covered malformed-type branches reuse:

> This review cannot be used for this re-admission. This attempt did not re-admit the report. Review it again before confirming.

Proposed D10 classification for this additional use: routine factual refusal/recovery, because type refusal occurs before intake and final cannot proceed. It reveals neither the offending field/value nor another actor's outcome. Two independent classifications still must assess these new predicates; neither v1 classification nor this maker proposal enacts the selected D10 authority. Existing visible-string diagnostics retain their original scope, with no blanket exception for private dynamic details.

The original reserved safeguard/wording enactments and unanswered/deferred Q11/Q12/Q13 matters remain untouched. No full oracle, protected scanner, provider, native browser or actual API service composition was run here. Durable outcome reconciliation, full historical outer-review proof, overflow reversal, folded/sealed proof, person-facing restoration and the other release dependencies remain unsatisfied by this narrow cure. Stop at frozen candidate and hand back for independent re-evaluation.
