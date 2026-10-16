Saved verbatim from independent reviewer5215 round3; 2026-10-16 21:47:54 IST.

# Reviewer 5215 round3 — static review of test correction

**T2, off-cliff. The narrow correction is cleared for separately qualified execution. No new material source finding. Revised-method runtime remains UNRUN; this is not AC5 acceptance or a landing signature.**

The complete round2 report was recovered from context and retransmitted unchanged in a separate message. Its RED result and incomplete assertions remain on record.

## Identity and scope

Registered brief SHA256 matched:

```text
5b0839b76410c6a93ac23373e57fbfcc02b86b949aef9a549e8285c31cbf8275
```

Round3-root identities matched:

```text
REPORT.md
fb2a4a357b8ffb89167827c51bd70d108a5fbd673f8dc14b869a07a478494e04

MANIFEST.json
36c67702b65196fd94108c05c8cf40caf4988f4d9ff62165ab25af7555f47866

candidate.patch
fc6cd9f68695fcf81e4fee1a9b12e52c3944f94e6f90fd03ac48e9fab3d23fce

round2-to-round3.patch
d5692fc94c97db2eb2f152fe6ec01edea2f50d6bf1e68aa652ec9acbf77a77c6
```

Base remains exact MAIN:

```text
f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4
```

The new `test_provider.py` digest matched:

```text
e8c8556b51d9bb3b49630b60dab545fecd4443ea5f1bbb7701a22c79ea458c62
```

Provider, pipeline and contracts copies remain byte-identical to reviewed round2. All four base/candidate hashes matched the manifest. The focused patch equals an independently generated round2-to-round3 diff. The full patch equals an independently generated four-file unified diff against pinned MAIN; its format omits optional `diff --git` wrapper lines.

AST comparison confirmed that **only** `ProviderTokenFlowTest.test_native_refusal_and_forged_sibling_stay_distinct_through_pipeline` changes. Removing that method makes the complete test-module AST identical between rounds.

No product imports, tests, project helpers, Docker, process checks, network, installation or source edits occurred. Root retains runtime ownership.

Scope disclosure: while resolving the fixture identifier, a suffix-012 lookup incidentally displayed four other public fixture rows. They were excluded from the judgment; the final comparison selected exact `AC5-F012` only. No protected material was accessed.

## Correction assessment

The original seven-call assertion contradicted current behavior:

- `pipeline.py:129,134` sets a 50% threshold and four-sample minimum.
- `pipeline.py:676` records native refusal and forbidden model-authored refusal as failed health outcomes.
- `ProviderHealth.record`, at `pipeline.py:428`, opens when the rate meets that threshold.
- Admission at `pipeline.py:1720` then rejects round3 calls.

Healthy U1/U4 plus failed U2/U3 therefore supplies two failures among four samples and opens the circuit before U6–U8. The revised exact-four-call assertion at candidate `test_provider.py:713` reflects this contract.

Frozen `AC5-F012` explicitly says, “Own healthy U1; accept real U2/U3/U4 only.” Its required trust distinction is native refusal on U2 versus `invalid_output` on U3, with actual usage and structural U5 retained. It does not require seven actual calls.

The correction preserves the existing assertions for:

- U2 native refusal and actual usage17/3.
- U3 forged refusal becoming `invalid_output` with actual usage19/5.
- `triage_review`.
- U5 `not_dispatched/no_recall_producer`, NULL tokens/latency and exclusion from degradation.

It adds checks at candidate `test_provider.py:714` for each U6–U8 result: `breaker_open`, degraded membership, and persisted `breaker_open` with NULL tokens and latency. This strengthens the observed consequences of the real breaker without changing its threshold, overriding health or changing fixtures.

The round2 failure occurred before U5’s assertions. Those assertions remain **unexecuted in this sibling scenario** until the revised method runs.

## Evidence carried forward and remaining work

Round2’s 14 passing adapter methods and six passing pipeline methods retain evidence only for their unchanged source/test scope. They do not establish a revised-method green result. The original failing run remains RED.

After root’s helper/window/gate interval ends and runtime is separately assigned, the minimal qualification is:

1. Run the revised sibling method alone on exact MAIN product files with round3 tests only. Expected causal failure remains the native U2 cause assertion at line700: `invalid_output` versus `refusal`. This expectation is not a newly observed result.
2. Run that same method against the exact four-file round3 candidate. Its meaningful green must reach all new U6–U8 checks and the preserved U5 checks.
3. Run `test_client`, `test_pipeline` and `test_provider_health` as separate, freshly qualified operations. They remain UNRUN. No additional provider classes remain beyond the two already identified.

Focused method target:

```text
packages.spine.tests.test_provider.ProviderTokenFlowTest.test_native_refusal_and_forged_sibling_stay_distinct_through_pipeline
```

Use the established isolated-source identity checks, explicit assigned worker, installed image, fresh quiet check plus separate uptime, complete raw logs and owned-resource cleanup. No execution was performed here.

The first-terminal completion boundary and contradictory/reordered metadata limitations from the original static review remain unchanged. This test does not establish F012’s full timing, wire-order, emergency delivery, operator visibility or priority obligations.

**Recorded stop: correction statically cleared for qualified execution; original RED preserved; no runtime acquired or armed.**
