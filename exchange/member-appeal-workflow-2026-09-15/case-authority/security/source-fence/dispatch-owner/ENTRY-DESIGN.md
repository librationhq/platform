# Dispatch preparation ownership: bounded entry design

T0/off-cliff, independent source-only investigation. No implementation, target import, SQL, provider call or runtime execution. The conditional incompatibility is confirmed for the exact selections below; this is not evidence of an assembled runnable worker.

The current worker's `_dispatch` (811–851) is byte-identical to the liveness-compat01 parent selected by worker-draft-owner's manifest; its source-span SHA-256 is `b9a24ffdbd9362157f937d13c6b73df7e4d767fe64e563a92a888f9289470596`. `_connect` (317–344) creates autocommit with a SESSION tenant setting; `beat` passes that connection to `_dispatch`. In selected `send.run_send` (487–740), a unique attempt claimant first obtains an independently committed claim (509–510), then enters `dispatch_preparation`. That context (dispatch 1095–1154) uses only `conn.transaction()` before the selected `locked_notice`. The latter immediately calls `enter_security_admission` (approval_lock 33), whose actual owner check requires the registered same-thread tenant transaction, not just INTRANS and a matching GUC. Thus this combination refuses before lineage/notice preparation. Its existing exception handler rolls back preparation and independently releases only that same still-claimed attempt; `_dispatch` records the item error. No provider call follows this failed preparation.

Wrapping `_dispatch` or `run_send` in one owner is unsuitable. Claim/public dispatch helpers expressly require idle autocommit READ COMMITTED (dispatch 162–228); the legacy session setting is refused by `tenant_transaction` (217–277). An outer transaction would also defeat independent release and encompass the provider loop. Resetting inherited context or adding a second owner registry is unnecessary.

## Smallest coherent successor

1. Propagate the already explicit configured worker DSN from `beat`'s `draft_dsn` to `_dispatch` and `run_send`, with a narrowly named `preparation_dsn` argument at the send boundary. Validate required configuration and the legacy open/idle/autocommit/actual-tenant contract before claiming. Keep the public legacy connection for claim, independent release and existing post-preparation work. Use the same configured database; a matching tenant UUID alone does not prove two arbitrary DSNs name the same database. Direct callers must adapt explicitly; their complete inventory is not established here.
2. Change `dispatch_preparation(legacy_conn, ..., preparation_dsn=...)` to open one fresh autocommit connection for this item, then one actual `tenant_transaction(work, tenant_id=...)`. Enter source X before current mutable lookups or locks. Use the selected `locked_notice(work)` reentrantly. Preserve downstream order: source X → lineage advisory lock → notice UPDATE → claim/outbox UPDATE → card NO KEY UPDATE → shared global then tenant freeze locks. No shared-to-exclusive upgrade.
3. Yield the preparation connection explicitly. Every existing `run_send` preparation cursor, nested transaction, audience/consent/policy read, notice move, staging insertion, exact preparation reference and delivery insertion must use that same connection. Merely opening an owner elsewhere leaves both the original failure and broken atomicity. Preserve all existing content, expiry, consent and provider policy; the current nested `conn.transaction()` becomes a savepoint inside the owner.
4. Retain the final fresh epoch and database-wall-clock lease checks after the yielded preparation work. The owner must commit, then the fresh connection must close, before control reaches `_drive_queued` on the original idle connection (send 702 onward). Keep the failure handler outside the complete preparation ownership/connection scope so rollback precedes `_release(legacy_conn, ...)`; cover checkout, ownership, body and deferred-commit failure. Preserve claim/claimant predicates: committed `executed` must never reset to `pending`, including a close error after commit. Failed release is a propagated cleanup failure, not a claimed successful refusal. Process death still relies on the existing expired-claim reaper; this design introduces no replay policy.

The existing wire separation is concrete: `_drive_queued` calls `_begin_delivery`, whose short transaction returns before `seam.send` (send 934–960); `_move` records outcomes separately. This proposal leaves those boundaries intact and creates no owner/fence across adapters, channel loops or deferred sends. It does not qualify those other paths or the admitted commit-to-adapter revocation gap. Final preparation checks are admission-time checks, not a guarantee through deferred COMMIT or later external work.

## Finite closure and qualification owed

Root resolved the initially ambiguous helper selections to console-server-composition v3. `lock_hold_cards` requires INTRANS/READ COMMITTED and locks sorted cards NO KEY UPDATE; `lock_correction_freeze` takes shared global then tenant advisory keys. Its `set_freeze` counterpart takes one exclusive scope key before its own update and shows no source-X acquisition in this selected function. These spans establish the proposed local order, not every caller's preheld locks or arbitrary SQL safety. Canonical terminal_holds is absent and canonical freeze lacks this helper; neither was substituted. The worker manifest explicitly is not a runtime import allowlist.

Before qualification, bind the selected send/dispatch/approval/terminal/freeze modules and actual schema/role together. Observe source-X waits before lineage/notice/card locks; verify ordinary-role preparation atomicity and commit/refusal cleanup, expired claim after waits, exact claimant isolation/reaper behavior, deferred commit failure, and a provider seam observing no owned transaction after committed preparation. Keep no actual provider activity. Existing per-beat pending enumeration is unbounded and preparation fan-out can hold tenant X for its full SQL work; no throughput/deadline/fairness guarantee or new batch policy follows. No approval/expiry/actor policy change is required for this ownership cure.

## Exact source bindings

Path prefixes: `F` = `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence`; `C` = its sibling `case-access/candidate01/files/packages/spine`; `L` = `exchange/dispatch-recovery-implementation-2026-09-15/liveness-compat01/files/packages/spine`; `V` = `exchange/console-server-composition-2026-09-15/v3/files/packages/spine`. Whole-file hashes bind named inputs; reads were confined to the functions/spans discussed above, not complete import closure.

| Source | SHA-256 |
| --- | --- |
| F/beat-log-privacy/candidate01/worker.py | beda7be141ff45382ef186eded6e167310222f000a0c683604baac1484f7bd88 |
| F/worker-draft-owner/candidate01/SOURCE-BINDINGS.json | 8d494dff53853e1f9688ed1b094ecf4b39b113f4a0c7394c35ca416233a3c251 |
| L/worker.py, selected `_dispatch` comparison only | 41a3cc02f0c111732c3a9ac983ca14a212ce0556cafd0299115f810de34e88fa |
| L/notify/send.py | 50cbaf4b73c191bb7c5fe87fd2b4a786bfc4cfc7d67fce7411d90155d4892430 |
| L/notify/dispatch.py | e5a3f61d7ce0159a352c805cf11941c29ca69174693a2910e86380e07287daea |
| C/approval_lock.py | 569ecba0f04fa5327f4c507187d0571a98a37742be21a6e3cc9aca88f885f781 |
| F/tenant-context-errors/candidate01/tenancy.py | bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc |
| F/candidate01/security_fence.py | b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9 |
| V/terminal_holds.py, complete lock helper | f2f9c8b2afce08f984c1525cf26a880169f85fdbfaa9b0d35f3582601d7945df |
| V/notify/freeze.py, 1–127 | c44ec2e35a16171423d8b9d8ada3ba8a49885027742b4e489663e6e53c987fea |
