# Source11 focused existing boundary cohort

T0, report-only static investigation. No target import, SQL, runtime, new test or instrument. This recommends an exact next cohort; it does not mark source11 runtime-qualified.

**Use these four existing methods, with their assertions and fixture helpers unchanged.** They are the smallest direct-wrapper set I found covering both changed modules, missing ownership, ordinary authority refusal, actual lock order and complete-owner unwind. Do not add mirror tests of unchanged fence/tenancy behavior for this deletion.

## Exact methods and qualified recipes

From `exchange/inference-whole-pass-2026-09-23/tests/test_qualification_store_multistage_v2.py` (`5fa4ef3f4d1ca6bd05de5434c05dc2f3946a9f75343cce9e7d83760c651066b8`):

1. `qualification_store_contracts.QualificationStoreContracts.test_real_roles_scope_and_actual_owner_boundary` (line 290): actual non-owner roles, foreign scope/tenant refusal, no registered owner, and a raw transaction carrying a matching tenant GUC without registered ownership. It invokes the actual current reader through `_enter`; useful issuer and reader operations are positive controls.
2. `qualification_store_contracts.QualificationStoreContracts.test_nowait_unwinds_complete_owner_and_releases_tenant_fence` (line 385): a held actual qualification head causes NOWAIT; an independent ordinary connection obtains source admission while the head remains held; a subsequent current read succeeds.

Preserve the qualified registry recipe: `qualification-multistage-rehearsal/SELECTION-enabled.json` (`89b26a223672d5e925a155497cd7d1badb52e6314ba63748a09bd8904c1a5c09`), selecting `tests/PREPARATION-QUALIFICATION-MULTISTAGE-v2.json` (`db3a790f0208d96aac9af7e35c7f9de615cbf4b3c05667dbe1ce1953cb1125d6`). Its 13-module/134-SQL fixture uses port 9874. Both exact IDs appear `ok` in its saved fourteen-method run; independent outcome `cb3bc40a90bfeb2753965ca2527970d6a14b47e72b02580e5258083283da88de` identifies source08 registry. Rebind only the registry product alias to source11, plus the explicit finite test selection mechanism; leave method bodies untouched.

From `exchange/inference-attempt-store-2026-09-19/tests/test_attempt_store_v3.py` (`48d454baf692d946736b7c41e90d5617dcf3e3c32d15b178d3e94d6eeca5dbb6`):

3. `attempt_store_contracts.AttemptStoreContracts.test_both_withdrawal_orders_and_global_nowait_owner_unwind` (line 379): both real withdrawal/admission orders, actual source blocking, global NOWAIT with independent fresh writer proving complete owner release, then genuine provider-row wait and post-wait expiry refusal without probe/history effects.
4. `attempt_store_contracts.AttemptStoreContracts.test_ordinary_roles_foreign_references_and_production_refuse` (line 754): actual ordinary-role rejection through admit/read/release wrappers, foreign tenant invisibility, protected mutation refusal, strict fact refusal and retained positive read. This is role/tenant coverage, not a missing-owner or wrong-thread test.

Their qualified recipe is `exchange/inference-attempt-store-2026-09-19/rehearsal-v3/SELECTION-enabled.json` (`24aeaa68ca6f3c928d12214a2c628add59fd2b6398e400955c593407c6a2c6a2`), selecting `tests/PREPARATION-v4.json` (`f6e8c6c1b49064b4e64ee106959ea24bfa85626146e2ce25ab51d8bea2331e79`), historically 26 modules/139 SQL and port 9876. Both IDs are `ok` in the saved eight-method run; independent outcome is `6fea1b2669d665fba3d05272c11fef8ee9b671731194c06c80a3c1887ec6000d`.

The attempt recipe cannot be represented as a blind one-file substitution: the old helper used pipeline constants; source11 imports the separately selected `inference_attempt_protocol`. The prior helper also differs in `_current` and `admit_fictional_attempt`, before this source11 deletion. Bind the current coherent source11 dependency selection and applicable existing schema extensions explicitly. Existing method signatures remain compatible on inspection. Any new combined recipe must independently establish closure, exact SQL order/roles and each fixture's DSN contract; this note does not prescribe relaxing ports or asserting that the historical 26/139 inventory remains sufficient. Keeping the two existing fixture families separate avoids an unnecessary fixture rewrite.

## Retained evidence and precise gaps

The actual fence (`b5da4162…`) and typed tenancy (`bbd3d8f5…`) are byte-identical between the two qualified recipes and source11. The eighteen-method fence driver outcome (`aee520bf1a94d26dfe7b3a47f05c2c21d33f1c68942ecbb529dfac90e37405d8`) retains direct evidence for containing-savepoint rollback and fresh readmission, missing/stale context refusal without poisoning the owner, outer rollback/no implicit commit, and unrelated database failure retaining its original SQLSTATE with local recovery. These need not be rerun merely because an upstream duplicate assertion was removed.

Do not label the proposed four methods as testing wrong-thread, nonce corruption or isolation mismatch through either changed wrapper. They do not. Historical tenant foundation/gate coverage contains `test_other_thread_cannot_borrow_registered_ownership`, `test_other_connection_cannot_borrow_registered_ownership`, `test_manual_transaction_replacement_does_not_keep_ownership`, `test_snapshot_modes_refuse_without_changing_the_session_default`, `test_wrong_local_context_refuses_and_exit_rolls_back` and `test_same_tenant_domain_savepoint_rollback_remains_usable`. That 29-method run used helper `bca1aee2…`, not the later byte-identical selected typed helper; normalizing only the typed exception class/raises reproduces its AST, but this remains historical predicate evidence rather than an exact current-source run. No new runtime claim is inferred from that comparison.

Source11's independently reviewed narrow equivalence plus these four direct regressions is the appropriate change-specific bar. Whole-worker timing and the previously failed source10 run remain separate; no deadline or lock weakening follows from this recommendation.
