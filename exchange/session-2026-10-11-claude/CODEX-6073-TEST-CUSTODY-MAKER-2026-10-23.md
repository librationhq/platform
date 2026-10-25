Saved verbatim by accountable Codex hand at 2026-10-23T18:18:36.522134+00:00; source 6073/FINAL.md SHA256 3f7aa8d142ab510f6e0f56fee4bc7ce087fe4d44e47edf2a76e00e3fbbc73e6b; private source evidence, not runtime acceptance.

#6073 — backup-support test worker custody successor

The bounded test-custody correction is frozen in **SOURCE-FREEZE-1.json**,1426 bytes SHA256 `a73dffac410113cd68710d1af20e16073b2b3f84b89697539d17061bee305ce7`. It contains the complete corrected6069 test leaf and one new three-control model test leaf. All eight original behavior controls survive. **ALL behavior remains UNRUN; independent review and qualification are owed.** This maker does not self-accept P2 closure. Root's accepted exact production F1 closure remains separate and is not reopened here.

T2 OFF-CLIFF PRIVATE STATIC, delegated report-only on canon; own6073 only. No production Python/SQL/API, prior29/prior34 assertions, fixture production semantics, timing/support contract, role/runtime permission, worker recovery, settings/cohort/restore authority or source policy was changed. No6070 source was read or composed. Full platform remains ACTIVE UNFINISHED.

## Exact correction

The6069 frozen test used raw ThreadPoolExecutor and outer connection/mock contexts in boundary_case and the namespace test. A failed native join could unwind those contexts without sticky unknown-reap custody, allowing restoration/close while participant ownership remained unresolved.6071 identifies this as P2, separately from the accepted production support correction.

Both sites now enter the already inherited `_RuntimeFixtureCustody.threaded_fixture`. The guard owns an ExitStack **before** either self.connection() context is entered. This preserves the entire actual context lifetime, including any delegated context exit/restoration, rather than owning only a yielded connection's close. The stack is a guard-owned resource and has no outer `with` or independent finally that could unwind beneath an unresolved worker.

A single guard-owned `_TransactionRelease` is registered before BEGIN/held resources. Its set method records the release attempt before checking/rolling back the holder transaction, so cleanup does not retry a failing explicit rollback. Successful explicit release is an idempotent no-op on guard exit. In boundary_case the actual holder is released before collecting the worker result; on earlier assertion/operation failure, the guard release phase releases it before bounded reap. The namespace holder is likewise registered before either transaction. Its reader context stays owned until after successful reap; no main-thread reader rollback runs beneath a live reader participant.

The allocation fault is a Mock registered through guard.replace, with the original attribute restoration owned by the guard before mutation. `_start_guarded_call` asks guard.start to create/register the native participant. A Future transports the operation's result or BaseException; it owns no executor, thread join or resource cleanup. A result timeout or operation exception leaves the guard responsible for release/reap. Future completion alone is not treated as native termination: context exit still calls the actual guard's bounded join/is_alive protocol before restoration/closure.

On failed join or a still-live participant, the admitted guard raises `_UnknownReap` before any restorer/resource close. The inherited threaded_fixture attaches the case, stores the same sticky class stop, calls unittest result.stop and rethrows the KeyboardInterrupt subtype. Subsequent instance/class cleanup and next-test admission consult that same retained stop. The guard, participant references, allocation patch, full connection contexts and case stack remain retained. No force-close, signal, retry or secondary cleanup owner is supplied. Successful reap restores the patch and then closes the owned connection contexts in the existing guard order. Original result/exception propagation survives; a cleanup stop retains its original primary failure through the existing guard implementation.

The guard/custody implementations themselves are untouched. The corrected test contains no ThreadPoolExecutor or outer mock.patch context. No new busy loop was added; the original prospective blocker and clock-boundary loops remain byte-for-byte in their expressions/body except indentation. Native scheduling, driver behavior and join outcomes have not been observed.

## Frozen source and composition

| Leaf | Bytes | SHA256 |
|---|---:|---|
|packages/spine/tests/test_actual_backup_support.py|11128|5caedba39dcd3484555ecbc7b7c784ecfbbed176e9af995b2a1e9ff6c937421f|
|packages/spine/tests/test_backup_support_custody.py|4542|5d519b3b4ada7f96f4682a1adc338803b4bc2c960fea3a9fa36dbcd9ba8f77b6|

Both complete leaves are under6073/frozen/source-freeze-1/. The sole parent is6069/SOURCE-FREEZE-1.json SHA256 `7fa94a64b19a8f7ab81c0abe78c56c26bfa8257102b3ffd645c70edfae2e0103`. Replace only its test_actual_backup_support.py leaf with this successor and add the model-control leaf. Its other eight exact leaves remain unchanged inputs; no production source is duplicated as a newly authored successor. Root separately owns any6070/app/worker integration and must bind exact combined bytes.

The source freeze was sent to root immediately at18:11:40.554864UTC before final reporting. No later source edit is planned or armed. DIFF-test_actual_backup_support.patch is an exact preimage/successor text diff. All candidate/frozen source identities are rechecked at seal.

## Prospective controls, preservation and limits

The original eight controls retain their behavior discrimination: explicit support-only identity wait/refusal, supported release/ready positive, outright expiry/redaction, normal-time refusal, direct ready derivation and forbidden later submitting, direct permitted refusal/manual bookkeeping, existing-ready later claim without renewing the interval, and settings1656 versus capture1654 with identical resource bits. Their real pg_blocking_pids, exact pg_locks class/key/mode/holder, pending future, actual support/expiry boundary, one UUID, unsent/manual, root/evidence/pair/clock and no-port assertions are retained.

Nonexecuting AST comparison finds the same eight original method names and the identical assertion-call AST multiset in every existing method. Nine other existing methods, including seven behavior methods plus setup/state, are AST-identical; only boundary_case and the namespace method change custody. The public production source, all prior source checks and all previous assertions remain outside the edit.

Three new prospective controls exercise the **actual admitted guard and inherited custody methods with model participants**. The join-failure model raises KeyboardInterrupt from join while is_alive would remain true; the live-participant model returns from join but reports still alive. Both require release before join, the same retained `_UnknownReap`/case/fixture/class-stop identity, result.shouldStop, retained patch/restorer/resources, no resource close and refusal of subsequent test admission and instance/class cleanup. The positive reports known reap and requires release, join, not-alive, restored original attribute, resource close, no sticky class stop and an admissible next class check. Each intentional model stop uses a distinct local model class; no actual qualification class stop is reset.

These controls are not proof of native thread termination, actual interrupted-join behavior, PostgreSQL cancellation, process quiescence or successful cleanup in an installed environment. Their source-level use of actual helper methods is distinct from native worker evidence.0 tests were run; there is no RED/GREEN claim. The actual two worker sites are source-bound to guard ownership by separate static checks, not by an executed failure injection.

The new three-control file was authored and physically copied to drafts/initial-test_backup_support_custody.py at18:10:08.237516UTC. TESTS-FIRST.json records that the actual backup-support test still matched its genuine6069 preimage at that point. REPAIR-EDIT-START.json records the same preimage and physical draft before the corresponding custody edit. Final model-control bytes equal that initial physical draft; no post-start test addition/refinement, reconstructed draft or manufactured chronology is used. The6069 preimage was copied into before/ before changes and is retained exactly.

## Exact admitted inputs and checks

The whole6073 brief was read first, and its observed SHA256 `d3ec260fd027e4c2d0048ffec79476833395bd94564a606278dd4b38df9b153b` matched. The registration was read with original clocks. Whole6071 FINAL SHA256 `eceb8746e8bbae309af80ddc967478346cbdf4b24c784ae96b0ef21dc2081688`, whole6069 FINAL, whole6069 source manifest and all nine manifest leaf identities were verified. The actual9952-byte frozen test preimage SHA256 `8a94921582a7776e88307de57e0e5844fec5a7542e78f163cd9a72cc6cc5eecc` and configured fixture were read whole.

The admitted5734 test_command_runtime.py whole-file identity is `fb3be1ca9526559229431168282f8e800f935d1b7e023f7302f216a96d1cc331`; only `_RuntimeFixtureCustody`53–97 was read. The admitted shutdown whole-file identity is `ea394dcb05d5932833b89d4bf742ce98b51126233d4a9da696a2fa1b115f1971`; `_UnknownReap` and `_FixtureGuard` were read. Root then expressly extended admission to shutdown imports/WAIT/CLOSE_WAIT1–24 and `_FixtureCleanupFailure`36–41, plus the exact frozen AtomicPreparedAck.connection55–59 and setUp73–80 at SHA256 `a192f64d0568f9786714df6596ced6a453b6dd5ec47ce1c4259e1b15eec8c3ce`. SOURCE-EXTENSION.json records that extension. No guessed H shutdown alternate was accessed. No further delegated connection implementation was needed because the guard owns the complete context lifetime.

INPUTS.json lists16 exact identities with honest semantic coverage; unchanged source identities are not represented as fresh semantic reviews. STATIC-CHECKS.json records only nonexecuting AST/text comparisons and scope checks. No target import, eval, compile, discovery, test, SQL application, database/container/native/process/provider/browser/network/socket probe, activation, retry, fetch, session helper, Git mutation, publication, spend, host-setting or vault action occurred. No children, protected/stopped source, evolving6070, prior reconstructed drafts, unrelated workspace or memory were used. The retained door/Card/E2.1/adapter/handoff and all source walls remain binding. Plain file/text/hash/JSON and nonexecuting AST only.

## Handback and original clocks

This source-only successor is offered for independent P2 review; root alone adopts/integrates/publishes. It supplies no runtime permission or new authority. Native worker failure/success qualification, exact composed installation/ACL/SQL/blocker/timing evidence, lawful historical cohort controls, stopped execution holds, separate worker/application recovery and full platform acceptance remain unchanged open work. Root's accepted production6069 F1 closure is preserved.

REPORT.md equals FINAL.md. COMPLETION.json records actual completion and rechecked source/input/draft identities; OUTPUT-INDEX.json is a complete recursive own-output census with its own explicitly nonhashed entry. Original registration2026-10-23T18:08:41.438100UTC, mandatory18:28:41.438100UTC and hard18:33:41.438100UTC remain unchanged. No clock reset. Completion is before the original mandatory deadline.

**EXPLICIT STOP. No later firing, implementation, execution, retry or activation is armed. All target behavior UNRUN.**
