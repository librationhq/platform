# Independent Quarantine server-v2 privacy recheck

15 September 2026. **Bounded technical verdict: APPROVED for this exact two-target successor cure.** No new material finding. I authored none of its implementation. This is T0/off-cliff, report-only review, not a formal door, enactment, landing, client/composition acceptance or full R6 qualification.

The other independent review's v1 refusal was correct. My earlier bounded server approval did not establish this malformed-type privacy boundary and cannot override it. Its report at `../../server-candidate/reviewer-two/REPORT.md`, SHA `752eef6abf7a0f870278a2966ba3fa9033a6ea0a23a5e91bf72c6c6ad558b665`, and all its bound evidence remain unchanged. I independently reproduced both original numeric disclosures against the preserved v1 helper, then reran the identical method against v2 successfully. This successor approval does not rewrite the original refusal or my earlier incomplete assessment.

## Exact subject and cause

| Artifact | Independently verified SHA-256 |
|---|---|
| V2 manifest, 36 targets | `8323a84b0a47c4fde47ffaa6052e601105b2b6570e2da8bbb3f1fe7634b01e7c` |
| Two-target `own-delta.patch` | `f6f33888219517ebb6998833ded47ca4e4d6696a24e502eb5a9ba70455665d00` |
| Cumulative patch | `b507b161ab657c91f815250528acba314bd7cd5633b5f8d1b8ff5406daff804c` |
| Runtime helper | `5003d92443db59619f46c13ea80bd2c809704bc17e9e8c3923bc4aba42509a53` |
| New maintained privacy tests | `7eae77a8adbf8e7eeaddf32ccedfae9e5635ffa1c79c79e950fa1a18a5d3bc48` |
| Maker README | `ef413b6d48ddffb104ca2594b556720fb6f6dacef03cc11a203294a97c0fc922` |

The runtime adds five lines only. `effective_payload` checks that both claimed channel and tier are strings before invoking the reflective validator. The existing GET projection exposes precisely strings for those fields and hides all other JSON types as null. This fixes the cause rather than merely removing the two observed numbers: null, boolean, number, array, object and missing fields cannot reach either `repr` diagnostic. JSON decoding supplies ordinary Python values; a custom string subclass is not a wire input in this boundary.

Every permitted channel/tier was already a string, so this guard rejects no formerly valid vocabulary. Invalid hashable scalars now receive the generic 409 instead of a reflected scalar; lists/dictionaries receive that same deliberate refusal instead of the inherited unhashable-value server error. Unknown strings still receive the existing diagnostic because the GET already exposes the exact string. This is not permission to reflect arbitrary private values elsewhere.

I inspected `_row`, the selected `_validate`, the helper and its caller. The other selected validation arms contain fixed type or missing-key diagnostics, not supplied content/provenance/occurrence values. The existing non-string source-marker guard also precedes reflection. Reporter/reference normalization and arbitrary future exceptions are not newly certified by this limited audit. The new guard executes after target/operator/campus locking and exact current-cookie authentication, and before intake. API, performer, receipt checks, session behavior, HMAC, wire shape and all 34 other manifest sources are byte-identical to v1.

Both patches were applied independently to separate finite copies: **2/2 narrow and 36/36 cumulative outputs match**, zero fuzz/offset. All 35 Python bodies compile. Actual originals and candidate hashes were checked; the refusal evidence and all candidate hashes were rechecked after testing. These mechanical checks do not requalify the unchanged ancestry.

## Independent actual checks

**V1 control: one exact replayed method, two failing subtests, 15.868 seconds. V2: six methods pass, no failures/errors, 18.175 seconds.** The replay file is byte-identical to the prior independent probe; five other methods are newly authored here. Only fixture lifecycle/helpers were reused; no complete maker test class was inherited or blindly repeated.

- Original numbers `5550101` and `5550199`: the permitted GET excludes them, v1 preparation reflects them, v2 preparation does not. Both versions are actually executed and retained.
- Additional preparation shapes: null, both booleans, zero, integer, negative fraction, empty array/object, nested private object/array, and omitted fields. Both claims are checked. A failing spy proves the reflective validator is never called for these malformed values; complete business snapshots remain unchanged.
- After a valid review, mutate both private claims to different non-string shapes while an unrelated overflow exists. Final returns the exact generic 409; a performer spy proves no intake/drain invocation; all seven business tables remain unchanged.
- Non-string source markers remain hidden and generically refused. Empty strings, numeric-looking strings and a string with quotes/Unicode whitespace retain their exact GET and existing string-diagnostic behavior, without writes.
- Final submission waits on an actual quarantine row lock, with a now-malformed private tier and an unrelated backlog. Expire the real signed session clock after the observed wait, then release the row: **401 takes precedence**, no private marker/refusal detail escapes, and the complete snapshot is unchanged.
- Valid submission preserves exact actor, target, raw NBSP/ideographic-space reason, Python-stripped recorded reason and result keys. A separate deliberate fault after actual result verification observes two admitted reports—the act and unrelated drain—inside the transaction, then returns generic 500 and restores the entire pre-request snapshot. This is a rollback fault probe, not a claim of an ordinary supported producer failure.

The runner used existing Python 3.12.14 and PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Both sequential fixtures checked worker4312 absent and loopback9813 free; used `--pull=never`, 1GiB, 2CPU, 256PIDs and label `quarantine-server-v2-independent-one-20260915-4312`; then label-checked container/volume removal and final absence. No other worker was touched. The 162 recorded run inputs bind 36 candidate sources, 125 explicit migrations with their one shared entry counted once, and the two probe inputs. No package was installed; the inherited Starlette deprecation warning did not fail the run.

## Exact wording classification and limits

Under selected D10, I independently classify the **new predicate uses** of this existing sentence as routine factual refusal/recovery:

> This review cannot be used for this re-admission. This attempt did not re-admit the report. Review it again before confirming.

The guard acts before the performer, with actual zero-effect controls. “This attempt” does not claim another actor has done nothing; “review it again” does not promise the malformed underlying record is corrected. It grants no broader access, authority, privacy guarantee, outward instruction or new approval consequence. The wording remains maker-proposed/reviewed; no founder authorship or initial D10/safeguard enactment is inferred. No other text changed.

This approval is limited to the submitted server privacy cure. It does not approve the moving Quarantine client successor, whose temporal/read-generation/actor-copy issues require their own review, or any native whole-flow result. Durable lost-outcome reconciliation, historical outer-review proof, folded/sealed reversal, overflow reversal, person-facing restoration and other release dependencies remain unestablished. No full oracle, protected scanner, provider, browser, product/canon/Git operation, parked package or founder-reserved act occurred. Q11/Q12 remain deferred and Q13 unanswered.

## Frozen evidence

- Reviewer `verification.json`: `0bd593abbf81a289dc7e7e9ea2690a157d4e23b9fa3847d1cee9c2e6815333d6`.
- New `probes.py`: `5661baab7f2654051898ee8e710945e7942d4e3cf6a748557b215f58d482888d`.
- Exact `replay.py`: `90bb954fd0a32c00ecb36ce88ae63d02eb319e4a0b585c5c19a0e0f99ee50c98`.
- V1 `baseline.txt`: `9d94f294e0c997b38ef257a5f64b4b9893cf2895284bf58edb4e00e5b34ba1b8`.
- V2 `candidate.txt`: `5c1792db39862c8e794a4d72c7843aeb7858d713ccca8b16b9e685c4583e90e4`.
- V2 `candidate-inputs.json`: `674c6abfa51afaf9a0be9301ce5fb69b07ff31bd9e1e43e043e0d484ae07222a`.

Work stops at this bounded successor review; the original failure evidence remains preserved.
