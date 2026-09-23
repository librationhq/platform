# Acceptance rehearsal v3, run01: one remaining failed subcase

2026-09-20. T0/off-cliff independent saved-outcome audit. I authored none of the current acceptance product changes, tests, relay, fixture or root launcher. Unchanged older retained-pass helper/fixture ancestry remains disclosed in earlier reviews. This audit used only saved-file reads, parsing and hashes; no rerun, target import, SQL, Docker or network action.

**Overall result: FAILED.** Parent and child both record `passed: false`, child exit 1. All 17 selected methods ran in 79.789 seconds; 16 completed successfully. The final identity/metering family has exactly one failing `identity='overflow'` subcase, with no errors, skips, expected failures or unexpected successes. Child elapsed time was 81.1659 seconds and parent 102.4837 seconds. The previous ambiguity/frozen-output failures did not recur in their now-completed paths, but this is not a complete acceptance-suite pass.

| Saved artifact | SHA-256 |
| --- | --- |
| `run01/parent-results.json` | `5a1ccc580a7744cde0167286a545c4a998fa56b388bfe9958335e2b60795dfd3` |
| `run01/child-results.json` | `55eb82bc191271ef6e6d6f7d17e360e887d440a405f50fa0ca0e7f551fb51500` |
| `run01/tests.txt` | `ccb04aeab9ae1f1069113004c75a6ac11b6b6429ffc91a2bae85005c6355cb65` |
| `run01/child-terminal.txt` | `d7d0d7dbbf7c4ff17b548640578538854e9b47e1dce9900ea2922f5f713242a4` |
| `run_db-enabled.py` | `fbdb7f63c621a0e0444276f1b32383ac13d2f1b22fda7a1e716f67d945788168` |
| `SELECTION-enabled.json` | `387e37659f881d0b52c058fc1bb98060d27c74cb308d787d0fbd25561661fbe6` |

All parent output hashes match actual bytes. The execution matches the independently checked enabling-only successor and its exact source-v2/test-v3/readiness reviews. Candidate02 schema is `2e79ea40d8c10c0e9e7693323a576c7d743b9d92330c57fc5d6fb752674b41bc`; actual test v3 is `6144d577f6e97653adf18bb69b2f16b136afd27585eaf4e43e8cd32576ae1cc9`. Both the failed earlier run and this run remain preserved.

## Remaining failure boundary

At test line 494 the overflow subcase expected `(receipt.facts.tokens_in, receipt.facts.tokens_out) == (17, 5)` but observed `(None, None)`. Its preceding actual acceptance refusal, zero run/event/association counts and unchanged health assertions completed. The transcript contains no per-frame consumption trace or printed final wire observation for this subcase, so I do not present an inferred exact stopping frame as a runtime measurement.

The selected source and fixture nevertheless explain a concrete expectation conflict. The OpenAI-compatible base frames place usage after the content frame. This test inserts 34 distinct fingerprint frames at index 1, before that usage frame. The selected client caps distinct identity observations at 32, freezes available facts and raises `ProviderStreamError('identity_limit')` immediately when that bound is exceeded; it does not consume later frames. Consequently the actual missing token counts are consistent with final usage that was never observed, rather than evidence that already-observed usage was lost. The HTTP fixture's intent to send later bytes is not proof that the client consumed them.

The narrow correction should separately test usage observed before the identity boundary and usage positioned after it: preserve prior counts in the former and retain unknown counts in the latter, while keeping the same hard observation bound and acceptance refusal. It must not read through the limit, invent usage or change all cases to accept unknown metering. This was a missed test-ordering assumption in earlier static review. Any successor remains subject to exact independent review and fresh execution; this audit does not itself qualify that correction.

## Further behavior actually reached

All original nine composition regressions pass again under the current acceptance composition/run-writer selection. Seven new acceptance families now pass, including positive/low-confidence-decline atomic recording, both qualification-withdrawal orders, expiry after a real lock wait, protected-source withdrawal, four real SQL fault/rollback controls, exact acceptance commit-ACK recovery, ordinary-role and structural negatives, both same-birth reverse-member checks, early constraint flush/savepoint birth survival, later raw cleanup and retained identity reservation, and historical-versus-current-use distinctions. These claims are bounded by the actual fixture and assertion bodies; coherent SQL controls are not proof of wire authentication or production authority.

The now-passing owned-completion case records 267 ms latency, actual completion before the original deadline and recording afterward following settlement acknowledgment uncertainty. The exact frozen-instance rejection, separate copied-output discriminator, original owned bytes/retained scalar persistence, one physical request and unchanged health assertions complete. This establishes the corrected test behavior without pretending ordinary U1 output was mutable.

The terminal contains five real `PASS_BLOCKED` records: four at `enter_case_security_admission` and one at `lock_fictional_attempt`, each naming distinct actual owner/waiter PIDs. `ACCEPTANCE_ACK_LOSS` identifies attempt `0753854e-ab0d-443b-b6fd-1968dd992595`, acceptance `997d8525-04e1-4b8f-9715-1161d0524e93`, run `a3046f34-e202-43bd-85b5-522ddded01ea` and staging `0faa1e7e-1278-44b5-b6ed-a70d0d8eabea`; the relay recorded actual server `COMMIT`, idle `I` and dropped acknowledgment. The passing test then proves one exact trio and historical reconciliation without another request or health sample.

Within the final incomplete family, all six reported/missing int64 metering pairs and the three invalid-input-token cases proceed through their existing persistence assertions without an error. Other identity refusal subcases and the final bigint-column assertion do not fail. The family as a whole remains failed because the overflow metering expectation is unresolved; none of these finite tests proves complete real-world pricing or all possible identity/usage combinations.

The original dispatch terminal observations remain: prepared ACK wait 6.0105 seconds with no provider accept; post-connect startup deadline 6.0749 seconds with transport entered/no request, first-progress outcome and negative health sample; a real claim race with holder 1212, winner 1223, loser 1224 and one request; four exact dispatch-stage ACK-loss records; and PX981/PX982 terminal faults with historical reconciliation after withdrawal.

## Binding and cleanup audit

All 17 actual test identities match selection. All 37 selected module origins/files/hashes match the reviewed map among 422 observed module origins. The 144 applied SQL records equal the exact selected order; all 144 `psql` invocations returned zero. The only nonzero Docker command records are three initial readiness probes before PostgreSQL became ready.

I independently rehashed 435 structured input-reference occurrences / 227 unique paths, all 383 observed runtime files and all 14 before / 15 after native images, without mismatch. Pydantic core is the additional actual image. Saved startup-module, runtime and input drift lists are empty; public CA identity and host observations remain consistent. The two OS shared-cache images remain explicit host-trust observations, not fabricated standalone hashes. No TLS/CA-directory-content qualification follows.

No forbidden call or Python audit refusal was recorded. Eleven guarded identities remain installed through cleanup; profiles restored; no new live threads or bytecode caches remained. Native libpq follows selected fictional DSNs, not a universal Python-network interception claim. Thread/fixture ownership evidence is not a descriptor census.

The child was reaped with exit 1. Both saved inspections match exact container ID `3fb4c45b9e273cf63ba5cf3a4e7312d1a85f0f9b33f8c5c7647acce75d6e21ca`, name `libration-source-fence-f1f0d5f8c95c4e24b53cb75668e453d3`, ownership label `f1f0d5f8c95c4e24b53cb75668e453d3` and pinned image. Exact-ID `rm -f -v` succeeded and the final exact-name listing is empty. No timeout/interruption was recorded; finalization cutoff is explicit. I did not inspect the live daemon.

This is substantial additional bounded evidence with a preserved failing discriminator. It is not an overall pass, production qualification, full pipeline/worker/DAG integration, priced-spend completeness, late safety, landing or complete-platform acceptance.
