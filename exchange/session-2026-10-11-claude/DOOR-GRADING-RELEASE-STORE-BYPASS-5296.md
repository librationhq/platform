5296 independent STATIC bypass verdict: **REFUSE the pinned source/test package pending the narrow F2 source cure and F1 witness cure below.** There are two findings: one P1 original-correspondence defect and one P2 causal-witness gap. No runtime result is claimed. All 28 authored test methods are UNRUN; no C1–C18 integration pass, signing qualification or platform pass follows.

T2, off-cliff; delegated report-only reviewer. I built none of this target. Only new artifacts in /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5296 were written. Target source/tests, previous evidence, campaign canon and vault were untouched. Root remains the sole runtime executor; the records gate remains root-owned. THE LAWS remain binding.

**F2 — P1: call-original correspondence accepts Boolean counters as integer counters.**

The consequential check is [release_store.py:420](</Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/grading/release_store.py:420>). For each referenced call-original digest, `_evidence` checks availability, decodes the retained bytes with `internal_value`, then establishes correspondence using `obj in a['evidence'].values()` at line 423. Internal decoding deliberately preserves Boolean/null values (`internal_json`, lines 102–120). The checked audit correctly requires exact integer counters through `uint`, lines 395–396 and 88–90. The separately retained call original receives no equivalent counter-type check. Python dictionary equality treats False as equal to 0 and True as equal to 1.

This violates a boundary the unit explicitly owns. 5291/CONTRACT.md says storage checks availability/reference correspondence; the accepted amendment requires exact original call evidence, exact integer counters, and immutable retained originals before SETTLED can refer to them. The reference is supposed to identify the checked original, rather than a different typed object that Python considers equal. This finding does not require the store to authenticate source provenance, inspect aggregate arithmetic, verify signatures or police an external endpoint.

The falsifiable source trace uses the existing positive [complete_storage_row helper](</Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/tests/test_release_store.py:351>):

1. Preserve its audit exactly, including integer `input_tokens:0`, one completed call and the zero actual/reserved amounts.
2. In the separately retained call original, change only `input_tokens:0` to `input_tokens:false`. Encode this with the internal Boolean-preserving encoder, retain those exact bytes under their new digest, and change the EvidenceCommit row's call_evidence_sha256 reference to that digest. Keep all other original/binding bytes unchanged.
3. `internal_value` accepts and preserves false. Membership at source line 423 compares the resulting dictionary equal to the audit's integer-valued call record. The malformed, byte-distinct original therefore passes `_evidence`.
4. The complete SETTLED path at lines 500–516 can commit it. `_aggregate_ready` calls the same permissive `_evidence` at lines 580–591; PREPARED at lines 520–526 and the at-R aggregate path at lines 549–554 can consequently accept it as sufficient referenced call evidence. Reopen repeats the same comparison and does not correct it.

The positive helper already supplies the other necessary starts, audit flags, completed calls, complete execution row and retained projection originals, so an earlier missing-reference or incomplete-mapping guard does not mask this mutation. The existing aggregate helper remains an arithmetic fixture used only for storage shape; the finding does not promote it into an integration result. This trace is a static deduction, not an executed reproducer.

Narrow cure: compare each retained call-original byte string with the deterministic canonical bytes of a validated matching audit evidence record. Alternatively validate the original's complete call schema and exact types, then also require exact canonical byte correspondence. Plain parsed-dictionary equality must not be the correspondence boundary. Add a valid integer-original control and false-for-zero/true-for-one mutations, asserting rejection before complete SETTLED/PREPARED and preservation of the binding across reopen. These witnesses protect a concrete promised storage boundary; no broader provenance implementation is needed.

**F1 — P2: decision/terminal COMMIT-denial witnesses are masked by the preliminary clock COMMIT.**

[test_release_store.py:185](</Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/tests/test_release_store.py:185>) installs an authorizer denying every COMMIT. Although line 190 first observes R, `decide_release` always calls `_observe` again before entering its decision transaction (`release_store.py:664–665`). `_observe` always opens `_tx` and `_tx` always commits after yielding (`295–302`, `249–251`), even when no clock-row update was necessary. The denial therefore aborts before cutoff/decision insertion. Pre-observing R does not charge the later COMMIT.

The same masking affects [test_terminal_commit_denied_exposes_nothing](</Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/tests/test_release_store.py:217>): `commit_terminal` first performs `_observe` at source line 709, so the authorizer stops execution before the terminal transaction at line 710. Empty-terminal and unchanged-row assertions do not demonstrate rollback/nonpublication when the terminal COMMIT itself fails. Both denial tests would still satisfy their assertions under a mutant that skipped the later decision/terminal COMMIT, because neither reaches that path.

The committed-but-lost decision hook at test lines 195–204 is correctly event-kind-targeted and remains useful; it does not cure the separate denied-COMMIT branches. The authored suite also lacks an equivalently charged terminal COMMIT-succeeds/response-lost witness.

Narrow cure: inject one-shot failure only once the transaction's final inserted kind is release_decided or terminal_committed. Assert the charged transaction was reached, its COMMIT failed, no new state/terminal returned, and same-authority rollback/reopen retains no decision pair or terminal respectively. Preserve successful same-input controls. Separately charge terminal COMMIT success followed by response loss, requiring exact terminal replay and no second signing identity or terminal event. Runtime execution stays with root under its separate interval.

The initial F1 and F2 records are preserved in INITIAL-FINDINGS.md. I did not read 5295's report. After my independent initial record, root informed me that ordinary review independently agrees on the COMMIT-denial masking and that a separate cure maker is working in a new directory. That message is coordination, not acceptance of this source finding or review of a cure. I reviewed no replacement source and withdraw neither finding here.

Other inspected storage boundaries do not produce an additional established finding in this bounded review. Constructor/reopen compare exact registration bytes and require the three original registration blobs. Replay checks the declared schema/triggers, contiguous rows, hash chain, retained-body digests, event transitions and original references. Consumed starts return no new launch credit on duplicate; authoritative revoke precedes projection; direct refusal does not require PREPARED. Cutoff/decision share one transaction, the aggregate path checks the prepared digest/prefix, and terminal commits require the exact unsigned decision plus signature syntax. Final nested event sizes and nonterminal row/body/original reserves are checked; clock reads persist maxima through a separate fixed-size register. Those are source observations, not runtime qualification or a claim to detect coherent administrator rollback, host loss or malicious code already inside the trusted owner.

External audit ancestry/allowed deltas, current audit and policy freshness under G, actual observation/scoring provenance, aggregate arithmetic, signature verification and submitter authentication remain the future coordinator/collector/exporter/signer/front-door obligations disclosed by this unit. I have not converted those exclusions into findings. Trusted ownership, advisory-lock custody, physical time/fsync behavior and production isolation remain unqualified. Platform acceptance remains not_assessed.

Read extents: whole 5296 BRIEF; 5291 BRIEF, FINAL-TEXT and CONTRACT; both target files (release_store.py lines 1–741 and tests lines 1–405); 5234 release design; 5248 amendment including final closure; 5251 independent acceptance; prototype AUTHORIZATION; 5203 PLAN/staged authorization; MAIN START_HERE, Vision, AGENTS and Codex adapter. MAIN constitution lines 1–180 included the whole Card, with its pin text separately inspected; the rest of that constitution and complete THE_HANDOFF are not claimed read. contracts.py lines 1–150 supplied the strict decoder, exact-type and canonical-encoding definitions used here. The initial current-worktree START_HERE was also read before the brief's MAIN location was resolved. READ-PINS.json records these 19 finite inputs and exact extents. No vault, protected/hidden material, environment file or 5295 report was read.

Static checks: both target files passed ast.parse only; the test-class AST contains 28 test methods. No target import, compile, test/helper/control, SQL, cryptography, native/resource/process probe, Docker, provider/network/dependency/spend/host action, commit/publication or subdelegation occurred. Shell commands performed bounded text/hash operations and a standard-library text/AST/JSON/hash script only. Root's existing records gate was neither run nor altered.

Observed pin output:

- CARD_SHA256: e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
- VISION_SHA256: 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21
- BRIEF_SHA256: 2a772b9010cf427f43297ac56fcfec9a37bced1c6fb50b9a4f0c28ba1fa1b218
- MAKER_FINAL_SHA256: 689dbc3f290deda42147546d11a4e401ad9eb8c02c268f8279f00766fc754f1f
- MAKER_CONTRACT_SHA256: df763fee08a30d4011ade8ec2ed949fc633c6d0c188f5e73b5a95f2914570def
- RELEASE_STORE_SHA256: 5e3f3a12be9a0c8878ff2545e4083a8905a99088b89a2a6c75234e69b0fa4d0d
- TEST_RELEASE_STORE_SHA256: 0dfa2041f2906ef907967178f4e6a0fbaef53f5f492f0e983c67fe0beaef1d2d
- RELEASE_DESIGN_SHA256: cd0749e8ee09b44ed687cbff83ad55ac9e27f8e0ba0901624950dac2309e1e94
- RELEASE_AMENDMENT_SHA256: 3e5c254e34e61c6e312a70b63675151277e43bd7bc40bd974e4e0112369865d1

Owned review artifacts: INITIAL-FINDINGS.md, READ-PINS.json, STATIC-CHECKS.json, this complete FINAL-TEXT.md and ARTIFACT-HASHES.json, all under 5296. The manifest hashes the other artifacts and intentionally omits its own digest. This saved complete FINAL-TEXT.md equals the complete returned answer.

- INITIAL_FINDINGS_SHA256: 673a6cdc30793a938b21f9756020e51db415744e0400e899ae5845841af53867
- READ_PINS_SHA256: 7eb49e3fbdc63919f0368a9af117a9307be61f7ab75286b5dbcbce328a3050eb
- STATIC_CHECKS_SHA256: 5b39328366bc5afb103e994d7ed22a99b21b0dfffb2742637be51f1335ccbcdc

Next action: root adjudicates F2, commissions the narrow source/witness cures in a new preserved version, and obtains independent recheck before any separately authorized qualification. Existing refusals and original bytes remain evidence. Recorded stop: bounded independent static review complete; no automatic execution, publication or next firing is armed by this report.
