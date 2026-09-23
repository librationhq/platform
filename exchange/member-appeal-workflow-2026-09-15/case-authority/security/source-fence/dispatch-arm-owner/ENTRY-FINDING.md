# Dispatch arming: no ownership adapter indicated

T0/off-cliff, delegated report-only source investigation. No implementation, target imports, SQL or runtime execution. This is a finite compatibility conclusion, not dispatch or whole-worker qualification.

**Recommendation: retain `_arm_approved` unchanged.** In the selected worker, `_connect` (317–345) establishes an autocommit connection with session tenant context; `run_forever` passes it to `beat`. `_dispatch` calls `_arm_approved` (709–790), whose only direct helper is `assert_session_tenant`. That guard checks the actual session tenant and accepts this legacy connection; it does not require the owned-transaction registry. The selected `approval_lock.locked_notice` does require source admission, but the worker neither imports it nor calls it from arming. Its contract must not be attributed to this separate path.

Arming performs one `INSERT … SELECT`: it reads approved notices, excludes every `harm_correction`, and inserts only a pending `notice.dispatch` outbox item with the notice identifier. It changes no notice, approval, card, graph, event staging or source witness. The finite source-fence trigger set excludes outbox. The case schema adds notice and AI-run **writes**, not notice reads. The outbox tenant FK targets `spine.tenants`; the source fence locks a separate `case_security_fences` row, so that FK does not imply source admission.

`0002` supplies pending defaults, nullable unclaimed epoch and tenant RLS; the payload notice identifier is not a notice FK. `0097` enforces one dispatch rail item per tenant/notice across all states. The `NOT EXISTS` predicate is an ordinary-path filter; a concurrent unique conflict may reject the entire INSERT batch. On the intended autocommit path this is one atomic statement, and the error propagates rather than becoming a fabricated zero. No fresh transaction wrapper or source lock cures an evidenced violation here. Direct callers using an ambient transaction would have different durability; this conclusion does not qualify them.

The approved snapshot establishes rail candidacy only. It does not establish current permission to send after concurrent withdrawal or expiry. DECIDE and DRIVE remain separate, and the `NOT harm_correction` predicate must remain even when a correction has no correction-event key or rail item. Dispatch/provider implementations, including the preceding recovery helper's transaction behavior, were deliberately not expanded or qualified. Do not wrap `_dispatch` or provider work in an owner on this report's basis.

Still owed when an intact owned runtime is available: real ordinary-role checks that an ordinary approved notice arms once; an existing rail item and any harm correction remain excluded; tenant/context refusal works; and a concurrent unique conflict leaves no partial batch. These are evidence obligations, not findings that require changing this function. No send, receipt, current-authority or race-proof-delivery claim follows from the present source review.

## Exact finite basis

All seven SHA-256 bindings below were mechanically matched. Only the named relevant source spans were inspected; no broad schema inventory is claimed.

| File | SHA-256 |
|---|---|
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/beat-log-privacy/candidate01/worker.py` | `beda7be141ff45382ef186eded6e167310222f000a0c683604baac1484f7bd88` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/candidate01/files/packages/spine/approval_lock.py` | `569ecba0f04fa5327f4c507187d0571a98a37742be21a6e3cc9aca88f885f781` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/tenant-context-errors/candidate01/tenancy.py` | `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/schema/source_fence.prospective.sql` | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/schema/case_access.prospective.sql` | `743cf5acadb72ec47eb96933bd4ac4c267adf5b8d757bfc247bdeccb72ecd3de` |
| `db/migrations/0002_sealed_store.sql` | `784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476` |
| `db/migrations/0097_one_rail_item_per_notice.sql` | `d9fe925c53c1ec5bdf77e452992cd00dd510d9497108010ef8bc15be42e00600` |
