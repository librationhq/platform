# 5635 — prospective shutdown ownership witnesses

**MAKER HANDOFF: three prospective tests are prepared in one new module.** They address the still-budgeted admitted maintenance waiter, failure of deferred owner closure, and fixture cleanup when both an assertion and another cleanup action fail. They use the fixed runtime classes, actual selected store adapters and real maintenance work. **All are UNRUN; independent review and the separately held execution route remain required.**

T2, off-cliff, STATIC. Only `5635/candidate/packages/spine/tests/test_command_runtime_shutdown.py` and owned 5635 records were written. Existing tests and production source were not edited. No receipt, adoption, public act or target execution occurred. All execution holds, unknown-reap STOP and 5214 round 4 NOT_READY remain.

Fresh UTC start: **2026-10-20 18:52:58**. Forty-minute deadline: **19:32:58**. Mandatory handback: **19:27:58**. TIMING.json records actual completion.

## Exact source and dependency boundary

W is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`.

| Candidate repository path | Bytes | SHA256 |
|---|---:|---|
| packages/spine/tests/test_command_runtime_shutdown.py | 19978 | ea394dcb05d5932833b89d4bf742ce98b51126233d4a9da696a2fa1b115f1971 |

SOURCE-MANIFEST.json pins the selected dependencies exactly: 5617 runtime and its existing tests; 5620 provider and retained implementation; 5622 commands; 5611 installation fixture; and 5623 settings record. The explicit 5635 assignment selects this combination. Older packet manifests with different dependency bases do not silently replace that selection or confer acceptance on this new composition.

The module constructs `CommandRuntime` directly over an explicit returned fictional genesis owner. It consumes the unchanged `CommandRuntime` and `_OwnedMaintenance` behavior; it does not call open_configured, configured_runtime, api_lifespan or the global app claim helper. RUNTIME-CONTRACTS.json pins all three fixed classes, including `_OwnedService`, as both exact source spans and nonexecuting AST identities for later composition checking.

I did not read live 5633/5634 source or any current sibling judgment. A later startup integration may consume these tests only after verifying the fixed interfaces and its complete actual dependencies. This maker task neither signs that integration nor proves removal of the older startup cleanup blocker.

The fixture borrows only class database setup/teardown and per-test synthetic tenant/declaration setup from exact 5611. Those hooks ultimately use the frozen 5587 CommandPostgresTest class fixture. It does not inherit or duplicate that fixture's existing test methods and does not call its synthetic ready-row per-test setup. Actual readiness/store creation goes through the selected provider's explicit `genesis`. The inherited class database helper lifecycle remains an execution-route prerequisite, not something run or requalified here.

## Witness 1: still-budgeted admitted maintenance waiter during shutdown

`test_admitted_still_budgeted_waiter_drains_after_shutdown` creates a real fictional installation and two separately owned PostgreSQL connections. Each participant obtains its own normal `Budget.start()` and its own MaintenanceProgress. The default five-second visit budget is neither enlarged nor restarted.

Visit A enters the actual owned maintenance scope and acquires the actual serialization lock. Its wrapper waits at a registered barrier before calling the captured real CommandMaintenance.visit. Visit B then enters the same actual runtime operation scope. The serialization observer makes a real nonblocking attempt against that same held lock; it must fail. Only then does it record the active count, state and B's remaining budget and signal the coordinating thread.

This supplies more than an invented active flag. The observation occurs from B inside the actual owned visit, after a real contended acquisition, while A is held inside its serialized scope. The test requires active count two, open runtime state, positive remaining budget and positive supplied lock timeout. The observer then delegates the real timed acquire, subtracting its own observation time from the supplied allowance. It never substitutes a successful lock result.

The coordinator asks the real runtime to close with the inherited 20 ms deliberate wait budget. It requires pending/closing, no actual store-close call, and both store handles still present. A truly late maintenance call must refuse at operation admission without reaching the captured real visitor.

Releasing A permits its real maintenance work to finish. B must then acquire serialization and call the same captured real visitor with the *same Budget object and unchanged deadline*. A timeout or earlier refusal is not accepted as the intended still-budgeted arm: B must complete its actual maintenance call while remaining time is still positive. The source records an actual B failure as the cause if that required observation does not arrive.

B is held after the real visit returns, while its runtime operation remains admitted. A's completion event is observed before asserting active count one, avoiding a race between A's mutex release and A's operation-count decrement. At that boundary no store close may have begun. Finally, B is released, both participants are reaped, their actual return values and connection/exception outcomes are inspected, and exactly B's last-operation exit must have performed the real store close. The runtime must report closed and both installation handles must be released.

Both successful visit results come from the real maintenance implementation, including its actual lifecycle/debt/admission/queue paths. The wrappers merely observe, hold and call through. No ready row, successful visit report, active counter, connection state or close result is fabricated.

## Witness 2: deferred owner-close failure remains a failed outcome

`test_last_owned_operation_preserves_deferred_close_failure` starts with another real installation and a separately owned PostgreSQL connection. The retained SQLite connection is wrapped by a narrow proxy that delegates ordinary operations but raises one named RuntimeError *before* native close has any effect. The real installation close remains the operation under observation; its error is captured and re-raised.

The admitted maintenance operation first calls the actual maintenance implementation and records its actual result, idle PostgreSQL state and remaining budget. It then waits while still holding its runtime operation. The coordinator verifies that no store close has run, requests close with the inherited 20 ms wait, and requires pending/closing with both handles still held.

Only after that boundary does the coordinator release the operation. The wrapper raises a separately recorded primary operation error after its real maintenance work. The last-operation finally then calls the real owner close. The retained close fails through the named proxy; the provider must still independently close the key store. The runtime must enter close_failed and raise ShutdownUnavailable.

The prospective assertions keep the facts separate:

- The actual maintenance result and its PostgreSQL idle observation are retained; they do not mean the outer owned call returned successfully.
- The deliberately injected primary operation error is retained by identity and required in the raised shutdown error's context.
- The captured real installation-close error carries the selected implementation's authentic private close evidence. Its close_retained child must retain the exact injected SQLite close failure; its scope is close and cleanup_complete is false.
- The key handle must be released, while the retained handle remains the proxy around the still-open raw SQLite connection. An explicitly owned cursor checks that raw connection only after the participant has been reaped.
- Later operation admission and another runtime close must refuse. Neither may call the provider close again; the runtime remains close_failed. There is no successful-close or rollback claim.

The raw handle is deliberately observed open before fixture cleanup. Its proxy restoration is registered before mutation. After assertions and confirmed reaping, the guard restores the field and invokes its already owned real installation cleanup. That is explicit fixture disposal of a known before-effect fault, not a production retry, an application reset or a runtime transition back to open.

This test does not inspect or create a global app claim and does not authorize a new owner. Global startup/claim behavior remains the separately reviewed integration's obligation; these tests bind only the fixed runtime ownership interface.

## Fixture ownership and its own failure witness

The new module has one small fixture guard. Returned store owners are registered before runtime construction or assertions. PostgreSQL connections are registered before configuration SQL. Fault restorers are registered before mutation. Participants are registered before thread start, and release barriers before participants can wait. The post-failure SQLite probe cursor is likewise registered before execution/assertion.

On ordinary or failing test exit, the guard independently attempts every release, then reaps every registered participant. Only after reaping is known does it restore fault replacements and independently attempt every resource close. It preserves the primary exception and the complete list of cleanup failures if an earlier cleanup action fails. A failed restoration does not skip later restoration/resource attempts; a failed resource cleanup does not skip the others. It does not claim cleanup succeeded merely because it was attempted.

An unknown or failed reap raises the explicit `_UnknownReap` KeyboardInterrupt subtype with the fixture, participant/failure records and original failure retained. This is a runner interruption, not a signal or forced termination. It stops before restoration or resource closure beneath a potentially live participant. A body-raised unknown-reap is propagated directly by the guard; it does not trigger a second reap attempt. The future execution route must preserve that STOP rather than catch it as an ordinary passing or retryable test outcome.

`test_fixture_reaps_and_closes_after_primary_and_cleanup_failure` exercises the guard's failure path with an actual runtime/store owner and real participant. It deliberately raises an AssertionError while the participant is in an owned operation, and separately registers a cleanup callback that raises. The witness requires the original assertion and cleanup error identities to survive, the participant to finish without its own hidden error, the fault replacement to be restored, and the real key and retained handles to be closed despite the earlier cleanup error.

That final check disposes of a private fixture after all participants are reaped. It does not rewrite the runtime state or present fixture disposal as a normal product shutdown/recovery result. Native acquisition/return gaps, process termination and a native close that cannot complete are not certified by this guard. Those remain qualifications, with failures reported honestly.

## Settings, scope and validation

The source reuses two-second event/join controls and the 20 ms deliberately exhausted close wait from PS-129. It uses the ordinary runtime visit budget unchanged. The serialization observer spends from the already supplied timeout; it does not add a new visit allowance. This is a new file-specific application of existing fictional harness controls, to be disclosed in the final settings composition before dependent landing. No new provisional numeric value, acceptance threshold, user deadline or performance floor is introduced.

A two-second fixture observation failure means the intended schedule was not established. It is not automatically evidence that a product acceptance deadline failed. Likewise, an actually exhausted visit budget is preserved as failure of the required still-budgeted witness, never counted as the intended arm.

The exact census is **three new directly defined test methods, one TestCase class and five helper classes**. Existing test methods modified: zero. The module borrows three fixture hooks and defines two small TestCase setup helpers; its imported fixture module is not itself copied or subclassed as a new test corpus. Runtime discovery remains UNRUN.

Fifteen maker-owned inert checks pass: assigned input identities, the one-file boundary, nonexecuting AST parsing, direct definition census, absence of inherited-test duplication, no startup/global-app dependency, no sleep/forced-termination calls, unchanged fixture controls, guarded test bodies, actual captured visitor calls and the three fixed runtime contracts. These checks establish identity/structure, not behavioral success or independent correctness.

SOURCE.patch is an addition against an empty file. SOURCE-MANIFEST.json and TEST-CENSUS.json describe the final frozen candidate. INITIAL-STATIC-CENSUS.json is a preserved earlier preparation snapshot, not the final source authority. FINAL-INPUT-RECHECK.json verifies all assigned inputs unchanged and pins the additional inherited fixture provenance.

The complete 5630 and root 5632 reports were read. READ-PROVENANCE.json records relevant production/fixture passages and distinguishes them from full-file identity checks. No live sibling source, current sibling review, hidden/protected/sealed/founder-lane, vault, prompt, environment-file or private test-custody material was accessed.

No target import, evaluation, compilation, helper/scanner/test, SQL/database, Docker/native/process inspection/probe/signal, browser/provider/network, build/install, host/account/spending/reset/credit or public act occurred. No service refusal, retry, billing fallback or route change occurred. The only code evaluated for preparation was inert file/hash/JSON/nonexecuting AST work and owned artifact writing.

## Handback

Root should preserve this maker original and commission an eligible independent review of the new module with the exact fixed runtime/store/command/fixture contracts. My earlier independent 5630 review cannot sign tests I have now authored, and my prior authorship of 5611/5622 is explicitly disclosed. Integration with the separately prepared startup work needs its own exact composition check.

REPORT.md equals FINAL-TEXT.md. OUTPUT-HASHES.json pins the final artifacts. **STOP at handback. No execution, acceptance, adoption or further firing is armed by this maker.**
