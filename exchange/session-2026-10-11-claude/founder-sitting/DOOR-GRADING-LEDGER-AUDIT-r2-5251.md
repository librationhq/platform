Saved 2026-10-17T02:53:04.674497+05:30 — independent source/test-design clearance only; original body SHA256 e249353704d3200660b1353e79956706f07d3b422018bdca36d146233122f854.

5251 round 2 independent static verdict: source/test-design clearance for the exact additive Ledger audit is granted within the public fictional TEST scope. No consequential finding blocks this patch against the adopted amendment. This is not runtime clearance: all 17 new test methods remain UNRUN, and no passing-test claim follows.

T2, off-cliff, report-only independent reviewer. I made none of the implementation, its tests or the prior proposals. I treated the earlier 5251 report as an input, not personal continuity, and independently checked the actual source against the exact amendment. Root retains sole execution authority and STOP. W denotes /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16; prototype denotes W/isolated-grading-prototype. Only new W/5251/round2 reports were written.

The inspected implementation satisfies the bounded interface. audit_snapshot has the adopted keyword-only defaults, exact integer sequence domain 0..4096, exact lowercase Hex64 domain, and the zero-sequence/zero-chain requirement. The existing serialized decorator encloses one existing transaction. _load checks the schema, contiguous sequence, predecessor chain, exact event bytes and semantic transitions, encounters the requested sequence/hash, and continues reconstruction through the final event. An endpoint match cannot substitute for ancestry; a matched ancestor cannot excuse later corruption. Missing or mismatched ancestry produces the fixed private LedgerError. Genesis still requires a valid nonempty plan history.

There is no recursive public Ledger call, unchecked external production reader, new mutable public state or write event. Encoding occurs inside that transaction, and bytes return only after its COMMIT succeeds. The existing guard rejects nested operations before BEGIN or cleanup; _tx distinguishes an owned transaction from failed BEGIN. Thus the new method does not acquire authority to roll back an enclosing permit transaction. A denied COMMIT cannot return its prepared audit bytes. These are source conclusions pending execution qualification.

The result has the adopted 14 closed keys and schema grading-public-test-ledger-audit/v1. Exact frozen plan bytes are retained as hex with their recomputed digest and request binding. Sequence/chain, actual admission/revocation flags, liabilities, actual usage, call states, and original reconstructed completion/reconciliation records come from checked state. Existing plan/event/evidence validators supply the nested closure. Sorted compact ASCII stdlib JSON with allow_nan=False preserves Boolean flags and absent-terminal null; the integer-only terminal encoder is not used. The 5 MiB check measures final encoded bytes. No dictionary reference escapes.

Valid legacy terminal and publication state are observed through the checked payload digest and Boolean flag. That follows the authoritative contract: refusing integration with a low-level terminal belongs to the future coordinator. This audit neither invents that policy nor grants release authority. A matching prefix remains necessary but insufficient to explain a coordinator's permitted operation delta or establish evidence provenance.

Independent static comparison found only _load changed among existing Ledger methods, with audit_snapshot added and no method removed. The focused diff matches the maker's patch. All other existing methods, including serialized, _tx, _apply and snapshot, are AST-identical. With expected_prefix=None, the added _load bookkeeping is inert and all original validation remains. snapshot retains its old six-key mutable-dictionary API. All seven existing test files and the inspected contracts.py, basis.py and observe.py match the original SOURCE-PINS byte hashes. The saved original ledger matches the original source pin. These correspondence checks establish the inspected baseline, not regression success.

I reviewed every new test body and its borrowed fixture methods for causal setup. The new class borrows helpers through a module reference without inheriting the old test class; the tests package marker exists. The helpers supply the same fictional request/plan, basis, completion/refusal constructors and terminal receipt/witness setup as the preserved old tests. No unintended setup failure was identified statically. The 17 methods cover these distinct obligations, in source order:

1. Exact closed/canonical immutable bytes, original plan/request, Boolean/null flags, isolation from decoded-object mutation, and unchanged old snapshot shape/state.
2. Original checked completion fields, call state, liabilities/actuals and exact audit replay after restart.
3. Uncertain versus explicit not_sent reconciliation, retained zero-usage evidence and non-refunded reservation.
4. A retained admission ancestor after permit/completion/revocation, including reopening the ledger.
5. Every checked row's prefix, including the interior reserve event, and final-chain correspondence. A prefix inside the paired transaction is permitted by the adopted sequence contract; the complete reconstructed history must still be valid.
6. Wrong same-sequence hash, absent future sequence, missing maximum sequence and wrong plan-row hash, with fixed error and unchanged subsequent audit.
7. Boolean/subclass/float/string/null/out-of-range sequences, malformed/uppercase/subclass chain values and invalid genesis chain.
8. A valid ancestor followed by a correctly chained but semantically impossible completion, which must still refuse.
9. A valid ancestor followed by a hash-invalid event, which must still refuse.
10. Schema damage despite a previously valid prefix.
11. Valid staged refusal, publication, subsequent revoke and identical reopened audit.
12. Completed aggregate staged before revoke, remaining auditable while unpublished legacy poll refuses publication.
13. Fixed 5 MiB constant and exact encoded-length acceptance/refusal using a controlled smaller ceiling. This is a causal bound check, not a maximum-size provenance fixture.
14. One BEGIN/COMMIT with no rollback and no snapshot recursion.
15. Reentrant audit during permit append, preserving the owner's transaction and durable uncertain liability.
16. Nested audit refusal, failed BEGIN preserving an externally opened transaction, and closed-instance refusal. Despite its name, this method does not itself attempt reentrant close; the unchanged old test_r6_reentrant_close_refuses_without_destroying_outer_transaction covers that separate behavior. This naming issue does not block the audit design.
17. COMMIT denial exposing no audit result and leaving checked history unchanged afterward.

The negative corruption controls occur after valid admission/audit setup and use explicit event mutations rather than setup/import failure. The COMMIT and reentrancy controls act at the relevant transaction boundaries. These are suitable authored causal witnesses for separate qualification; none was run here. TESTS-FIRST records the original ledger hash beside the already authored test hash. The original source lacks audit_snapshot, explaining the expected baseline failure by inspection. A checkpoint report is not an executed RED or committed red/green history, and I make neither claim.

Read scope: whole review brief, prior 5251 report, exact 5248 amendment, 5248 round 2 brief/report/patch/tests-first/static-checks/artifact manifest/original ledger, and 5234 SOURCE-PINS; whole actual ledger.py, test_ledger_audit.py, old test_ledger.py, contracts.py and basis.py; observe.py lines 1–100 and 196–214. Only the three public fixtures named by the old ledger helpers were inspected, as JSON shapes/identities/run and control summaries, without claiming a complete semantic fixture review. The other old test files and maker READ-PINS were byte-hashed only. READ-PINS.json records the actual extents. Initial aggregate tool output truncation was recovered for the amendment's middle and the whole Vision; no complete doctrine/history, constitution-body or vault reading is claimed.

MAIN START_HERE, Vision and Codex adapter were read; constitution Card/declaration and lines 1–240 plus applicable AGENTS laws/standing orientation were read. The session instrument was not run. Observed pin output: CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a". Observed VISION_SHA256: 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21. THE LAWS remain binding.

Finite local Git metadata reports MAIN HEAD 9bcf98d6cc5c2dea2cd2e467c443f2c76d66e85b and prototype HEAD bf73e788baeb9a8a785c696115b9cd5a3421c05e. Prototype status showed modified grading/ledger.py, new tests/test_ledger_audit.py and the existing untracked AUTHORIZATION.md. I did not edit any of them. No fetch or current remote-state claim.

Labeled SHA256 entries:

- BRIEF_SHA256: d51c5edd4d87ce18cd1aba58c02d157367c23cc48a9f49d8dbdd46b6b1c2a0f8
- PRIOR_REVIEW_SHA256: 0d33039d1f5f4b965323a6a3de4810a3a6b77b76b7d215eb5d3783e74ecc4c2b
- AMENDMENT_SHA256: 3e5c254e34e61c6e312a70b63675151277e43bd7bc40bd974e4e0112369865d1
- ORIGINAL_LEDGER_SHA256: 52e01341050497f413c40061332c9ee66829af9621aad6df51322de9512cc401
- PREPARED_LEDGER_SHA256: 236750e261895d04e45e77dfab30349427512b6d7e7a6c31f475a541c5f9af27
- ORIGINAL_TEST_LEDGER_SHA256: 42db70bb68ecb17de1c397509361cce85b17658af68c6743d9ce9d6b26470fdf
- AUDIT_TEST_SHA256: 50f27281c6fdc87e8d830a81713d2c7903f4fcb41e324cda5f826324ef2415be
- MAKER_REPORT_SHA256: 145eb754acc521c5cd13e7721972098954a0c593d564c2a898683112ce8d1a9e
- FOCUSED_PATCH_SHA256: 5636ebc5a09fe9bc24279a484dc57b013daba2f59b164e26cba6b471202b3103
- TESTS_FIRST_SHA256: d05942dfe956aaf281235e0973e7533e67bab393cfef27b6715132bcaba988e8
- READ_PINS_SHA256: 1d32ef6788753acc5e496c8c12f878760386a05efb4562eb661afc730b9fefbd
- STATIC_CHECKS_SHA256: f6454fcc5a79af7d88081c614c42796c7c1e609f2ec470736375c5ade68338bf

Changed artifacts: new W/5251/round2/READ-PINS.json, STATIC-CHECKS.json, FINAL-TEXT.md and ARTIFACT-HASHES.json only. The artifact manifest hashes the other three, omitting its own digest. This complete returned text is identical to saved FINAL-TEXT.md.

No project imports/helpers/tests/controls, SQL execution, cryptography/signing, process/resource probes, dependency installation, network/provider/account/spend/host action, commit/publication, vault/protected/hidden material or subdelegation occurred. Only standard-library text/JSON/AST/hash operations and finite local Git metadata were used. Prior component results remain prior root evidence; runner25 and all new audit methods remain UNRUN here. Real custody/isolation/provider trust and platform acceptance remain unqualified/not_assessed.

Next action belongs to root: record this source/test-design clearance for these exact bytes, then qualify runner and its outer instrument and perform the separately authorized affected audit/regression execution. The coordinator must still retain original audit/evidence bytes, validate its own unexplained deltas and reject integration with observed low-level terminal/publication. No coordinator, signer, verifier, concealed policy, paid firing or real-use acceptance is cleared here.

Recorded stop: independent static review complete. No runtime or further action is armed by this reviewer; root retains STOP.
