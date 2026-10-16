Saved verbatim by Codex at 2026-10-17T02:30:23+0530; source /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5248/FINAL-TEXT.md; body SHA256 `92296e93887a8ce42d1ffee6dc70ac040babf25c6e3533b84834cdb36b9b2937`.

5248 static maker round complete: the F1/F2 cure is proposed in W/5248/RELEASE-INTEGRATION-AMENDMENT.md. It is ready for independent recheck, not self-approved or adopted. T2, off-cliff; STATIC ONLY. No implementation or execution occurred.

W=/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16. MAIN=/Users/deepankerseth/Work/libration-campaign/codex-2026-10-16-main. Prototype=W/isolated-grading-prototype. All authored files are under W/5248; the 5234 design, 5244 review, prototype and MAIN remain untouched.

F1 — P1: make the release decision and authoritative revocation/evidence ordering explicit.

The amendment appoints one local coordinator over the existing ReleaseStore and Ledger. It defines sole component ownership, an exclusive owner/operation gate, fixed lock/transaction order, durable operation intents, authoritative revocation COMMIT, evidence-admission COMMIT, checked ledger ancestry/audit, and the unique release-decision COMMIT. Existing exact Broker/Ledger/Runner types are retained as owned internals rather than incompatible wrappers. Every integration mutation goes through the ordering gate; unexplained raw ledger mutations forbid aggregate release. Python types/advisory locks are not represented as a malicious-code sandbox or production custody evidence.

Ledger.audit_snapshot gains an exact optional expected-prefix sequence/chain interface and returns bounded immutable bytes containing exact plan bytes/digest, admitted/revoked, sequence/chain, calls/evidence, totals and low-level terminal state. Coordinator retains exact originals and rejects missing evidence, conflicting checkpoints or unexplained deltas. The appended interface closure fixes journal framing, event-specific data, bounds and reserved terminal capacity; it governs the earlier checkpoint/capacity alternatives within the same new file.

A decision at registered logical TEST tick R freezes the pre-R evidence prefix and selected unsigned terminal in one ReleaseStore transaction under the gate. No evidence admission at or after R is possible. A revocation/evidence/start cannot linearize between its audit and decision COMMIT. First decision after R is release_withheld, never a late aggregate. Lost outcomes reconcile the existing operation/registration; no consumed trial/provider resend, refund, second decision or changed payload is allowed. Logical injected TEST time is explicitly distinguished from unqualified physical UTC/scheduling.

F2 — P2: give refusal an explicit path that does not require PREPARED.

The amendment adds REGISTERED_PENDING -> RELEASE_DECIDED(refusal) alongside PREPARED -> RELEASE_DECIDED(aggregate/refusal). Both use the same signing and TERMINAL_COMMITTED path. Missing/corrupt/unopened backend, incomplete evidence or a missed tick never manufactures PREPARED or guessed zero statistics. Pre-release polls retain identical registered pending bytes; terminal replay remains durable and identical across response loss/restart/rollback. Corrupt sole release authority loses availability rather than minting fallback bytes.

Tightly coupled clarifications distinguish batch revocation from unusable signing keys, prohibit a claim of guaranteed currently verified denial under revoked/expired/unknown/unavailable key policy, retain the chosen decision after post-decision policy failure, and distinguish historical authenticity from current authorization. Score summary fail plus unknown checks/provenance refuses; a fully observed known comparison failure can remain an honest failed fixture aggregate with acceptance not_assessed. Only the same known, pinned, still-permitted deterministic local signing intent may recover automatically; unknown provider/trial work cannot retry.

The focused matrix contains 18 causal witness scenarios C1–C18, each with a charged boundary and literal required result: revoke/evidence/start ordering, cutoff, interrupted stores, unknown commits, concurrent releases, raw bypass, direct pending refusal, score unknown, key failure, signing replay, corrupt authority and rollback. This is an authored scenario count, not executed tests or passing methods. All are UNRUN.

Read scope: whole 5234 RELEASE-INTEGRATION.md and SOURCE-PINS.json; whole 5244 FINAL-TEXT.md and READ-PINS.json; whole 5203 PLAN.md and PROPOSED-STAGED-AUTHORIZATION.md; whole untracked authoritative prototype AUTHORIZATION.md; whole MAIN START_HERE, Vision and Codex adapter; constitution Card first and lines 1–220 plus Card declaration; applicable THE LAWS excerpt; rulings 306/311 only plus headings inventory. Prototype ledger.py, COMPONENT-STATUS.md, LEDGER-CONTRACT.md and SOURCE-PARITY.md were read whole. score.py evaluate and bounded broker.py/runner.py interface/type/dispatch/completion matches were read; no claim of full semantic reading of those three modules or other manifest source/tests/fixtures. All finite input byte hashes and semantic read extents are in READ-PINS.json.

Exact observed Git metadata: MAIN HEAD 9bcf98d6cc5c2dea2cd2e467c443f2c76d66e85b; prototype HEAD bf73e788baeb9a8a785c696115b9cd5a3421c05e. No fetch or fresh remote-state claim. Pin output: CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a". Computed Vision SHA256: 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21. THE LAWS remain binding.

Exact labeled hashes:

- BRIEF_SHA256: 66a9455f24d5cb228ddb3c8f1dcf63193b8bcf999d2cfe68d457a6220fa7ffbd
- ORIGINAL_DESIGN_SHA256: cd0749e8ee09b44ed687cbff83ad55ac9e27f8e0ba0901624950dac2309e1e94
- REVIEW_5244_SHA256: 5acd8a1f3b569597a3b91e2e771cb76a5a1658ae5847c344aecc2bd519cb051e
- STAGED_AUTHORIZATION_SHA256: 27e8d0355537003d67c70a4b2240cabca723ff70910b27bf766330477b15f7cb
- PLAN_SHA256: 601749132e2c8209aa35cc226cd269a7e7eecdc469f9afbfea0bf96abc692dd3
- LOCAL_AUTHORIZATION_SHA256: 854935cc263cd8cdc5ba470d54f8e264e3a24dd551a755d43ed3bbe4f3d946df
- AMENDMENT_SHA256: 3e5c254e34e61c6e312a70b63675151277e43bd7bc40bd974e4e0112369865d1
- READ_PINS_SHA256: 86101c104035c5aca2c992f2eb48f145dabb6a43533f37df76947b91f782bbdb

Changed artifacts: new W/5248/RELEASE-INTEGRATION-AMENDMENT.md, READ-PINS.json, FINAL-TEXT.md and ARTIFACT-HASHES.json only. ARTIFACT-HASHES.json records exact amendment/read-pins/final byte lengths and hashes; it omits its own hash to avoid a self-reference. This returned report is identical to saved FINAL-TEXT.md.

No session instrument, project import/helper, tests, SQL execution, signing/crypto operation, process fixture/probe, provider/network/account/spend/host action, dependency install, commit, publication, protected/vault/sheet/hidden material or subdelegation occurred. Standard-library text/hash operations and exact Git metadata reads only were used. Existing 154 qualified methods are prior root evidence, not requalified here; runner25 remains UNRUN in this round.

Remaining obligations: independent recheck of this exact supplement before root adoption; freeze/review the remaining public profile/key/revocation/verifier-result contracts and independent vectors; independently approve the fixture scoring mapping; qualify runner25 with its outer instrument before integration execution; implement tests before source under later scope and root's sole separately assigned serial interval. Verifier implementation stays separate from exporter helpers/algorithms. Real host isolation, custody, provider trust, production observation/scorer parity and physical clock/storage assurances remain UNQUALIFIED. Concealed assurance/disclosure metadata and one-versus-two reuse policy remain UNSELECTED; platform acceptance remains not_assessed. No new founder policy fork was identified in this bounded engineering cure.

Recorded stop: static proposal complete for independent recheck. No implementation, adoption, runtime interval, concealed access, mechanism replacement, paid fire, publication or next execution is armed.
