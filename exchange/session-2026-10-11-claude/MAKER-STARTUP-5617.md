# 5617 — maker cure for atomic global-app lifespan ownership

**MAKER SOURCE HANDOFF: the bounded 5609 F1 correction is prepared in three private successor files.** A unique claim now reserves the app before any store opening or status publication. Opening, active-unconfigured, active-configured and unfinished-finalizer lifespans exclude another opener. A pending shutdown retains the claim until real closure; failed close and uncertain startup retain it. This is authored source, not a successful execution or an independent verdict. Fresh review by a different agent remains owed.

T2, off-cliff, STATIC. I authored only the three permitted candidates and reports under 5617. Frozen 5600 and all prior outputs remain unchanged. No source adoption, root receipt, commit, push, publication, merge or runtime firing occurred. All execution holds and 5214 round 4 NOT_READY persist.

5609 F2 remains a separate open defect. No 5610/5620 live or replacement source was read, edited or substituted. Root confirmed the separate constructor-cleanup ownership scope during this assignment; later integration must consume an independently reviewed contract, not an unreviewed live candidate. My prior ordinary review is provenance, not a signature on my newly authored cure.

## Exact candidate

W is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`.

| Candidate relative to 5617/candidate | Bytes | SHA256 |
|---|---:|---|
| packages/spine/triage/command_runtime.py | 13327 | e2c5aefef6a65f07624c5b1aa237bba1ad892855910c35384c9310192621894a |
| packages/spine/tests/test_command_runtime.py | 40782 | 607df1c2d92de2fd45b8c6642f47f67177a8ca9ea49d65d184985a10c91403f5 |
| docs/fictional-command-installation.md | 13884 | 41ac2c4d39f0e840823df87a434f86a6776a75ef9e66389ece73f56b95505fe0 |

SOURCE-MANIFEST.json pins these files and their exact 5600 bases. SOURCE.patch is the complete 31,073-byte textual delta from those three originals. No other candidate path exists in 5617.

The unchanged 5600 app/router/worker composition is the integration basis. Production dependencies remain the exact 5595 commands/provider and 5587 retained fixture named by 5600; these identities were verified, not replaced with later work. Their known limits remain. Configuration, schema, migration, canonical settings, guards, bindings, installation tests and all other source paths are unchanged.

## Ownership invariant and transition design

The intended invariant is: **at most one live claim owns a given app's command lifespan, and only that exact claim may publish or clear shared command state. Claim release requires the old finalizer to have finished and, for a configured owner, actual successful runtime closure.**

`_claim_api_lifespan` at runtime lines 296–315 acquires one short process-local mutex and checks that app's current claim. It installs a fresh `_ApiLifespanClaim` object by identity before initial service/runtime/status publication. The claim object is the unique token; dataclass value equality is disabled. A module mutex protects transitions for individual apps and avoids a separate race to initialize per-app locks. Its critical sections contain no store opening/closing, operation drain wait or lifespan yield.

`api_lifespan` at 236–281 opens outside the mutex. It publishes the returned runtime/service only if its token is still current. Every later shared-state write checks the same identity. The unconfigured case publishes None as its runtime but retains an actual claim with phase `unconfigured`; None no longer means that another lifespan is free to enter.

The finalizer clears its service while still owning the claim, then calls the original runtime close outside the transition mutex. Even if the runtime has already reached `closed`, a concurrent opener is refused until the old finalizer completes its final protected publication/release. There are no later app-state writes after release. Identity checks also prevent a stale token from changing a different current claim.

If close returns pending, the finalizer ends but the claim remains. A future claim can replace it only when its phase is closing, its finalizer is done, its runtime exists, and that runtime actually reports closed. A timeout alone cannot satisfy these conditions. A failed runtime close does not satisfy them, including failure during later deferred cleanup. Runtime.state remains authoritative for current handle state; app admission status can remain stopped after deferred closure or failure.

The existing runtime-level ownership contract is preserved byte-for-byte. Its condition protects operation admission and active counting; already-admitted operations, including maintenance mutex waiters, remain owned and drain. Later operation admission refuses after runtime closing begins. The same incoming Budget controls a maintenance mutex wait. No waiter cancellation, detached opener/finalizer, forced closure, implicit genesis/restore or new hosted default was added.

## Concrete schedules the source is intended to enforce

| Schedule | Required result |
|---|---|
| A acquires its claim and pauses at the opener; B starts on another thread/event loop | B refuses before calling the opener. A alone proceeds through real opening and publication. |
| A is active with absent configuration and runtime None; B supplies configuration | B refuses because A's unconfigured claim is still live. A can exit normally; a later lifespan receives a different claim. |
| A's real runtime has closed, but A's close wrapper/finalizer is held before returning | B still refuses. Once A finishes its protected final publication/release, a later owner can publish without A subsequently overwriting it. |
| A's close wait expires while an admitted operation still owns its handles | The claim remains closing, service admission is cleared, and B refuses. The last real operation performs deferred closure; only closed state plus finished finalizer permits later re-entry. |
| Close fails or is interrupted | The runtime remains failed/unclosed; the claim remains reserved and another opener is refused. No successful closure is invented. |
| The opener raises before returning a runtime | The current claim becomes startup_failed and admission stays unavailable. The app does not guess that every partial acquisition was cleaned up. |

The mutex establishes transitions between lifespans; it does not claim that unrelated unlocked readers observe a multi-field snapshot or that different operating-system processes share this Python lock. Console request dispatch reads the service, then the unchanged owned-service operation scope decides whether that captured service may still admit work.

## Deliberate interim startup-failure boundary

`open_configured`, including its existing error handling, is unchanged. It cannot currently certify every interrupted partial constructor's cleanup, which is the separate 5609 F2 finding. Consequently any exception before the API opener returns leaves a `startup_failed` app claim. This conservatively includes failures that were harmless or whose returned installation was actually closed.

This is an availability limitation, disclosed in the guide and tests. The same app object cannot automatically retry such startup. There is no production reset method, hidden claim deletion, alternate app-instance recovery or callback that asserts cleanup. Current recovery requires ending the process and a separately authorized fresh process start under the existing exact-store recovery rules. That statement authorizes no process action and is not proof of rollback or durable acceptance. Later finer in-process recovery needs the separate acquisition/cleanup contract and reviewed integration.

Root explicitly acknowledged this interim boundary during the assignment. It is not a claimed repair of F2. It prevents this app from reopening over uncertain ownership while preserving the unresolved problem honestly. Worker `configured_runtime` behavior is not changed by this app-scoped cure.

## Prospective witnesses and existing-test preservation

Six tests were added, all UNRUN:

1. `test_concurrent_lifespan_claim_precedes_actual_store_open` uses two threads/event loops and a controlled opener barrier. Only the first invocation waits; an incorrectly admitted second invocation would reach the real opener rather than receive a fabricated refusal. It requires exactly one opener call, retained claim identity, the real published owner/service and eventual real closure.
2. `test_unconfigured_lifespan_owns_app_until_exit_and_refuses_configured_overlap` holds an actual unconfigured global-app lifespan, supplies configuration for the overlapping attempt, requires refusal before another opener call, then checks a distinct claim after ordinary unconfigured exit.
3. `test_closed_runtime_keeps_claim_until_old_finalizer_finishes` calls the real close before holding its return. It requires refusal while runtime.state is already closed but the old finalizer is unfinished, then opens a later real owner and checks its service/status.
4. `test_pending_app_claim_refuses_reentry_until_deferred_close_really_finishes` holds the real runtime's operation scope on another thread, uses the existing deliberately short close-wait control, requires pending ownership and no second opener, then releases the operation and checks actual deferred closure before reopening. This witnesses operation ownership, not a new SQL-handler execution; existing real-handler drain tests remain unchanged.
5. `test_startup_exception_retains_claim_even_when_returned_store_cleanup_succeeds` opens the actual installation, injects the existing composition-stage failure after ownership return, observes its real cleanup, and still requires the conservative startup_failed claim and no second opener. It does not simulate or cure the unreturned-constructor F2 path.
6. `test_failed_app_close_retains_claim_and_never_calls_another_opener` injects a close error around a real runtime, requires failed state/unavailable admission and a retained claim, then confirms another startup never calls the opener.

All old 16 test names remain. All original assertion ASTs, including failure sentinels and their multiplicities within each original method, remain. Nineteen existing directly defined test methods/helpers are AST-identical; only `test_global_lifespan_absent_and_broken_configuration_are_distinct` changes. Its deliberate missing-store section now isolates the private app claim, preserving all prior assertions on the actual global app and known-empty fixture.

That fixture isolation is necessary because the new production behavior deliberately retains an uncertain failed-start claim. It does not count as production recovery or evidence that an unknown constructor owner was closed. New failed-start/failed-close fixtures likewise restore isolated test state and explicitly clean up their known returned owners; the failed-close fixture restores the public runtime field as well, so a deliberately failed runtime is not silently carried into another test's baseline. No test clears a production claim to claim re-entry success.

METHOD-ACCOUNTING.json records the exact changes and preservation checks. TEST-CENSUS.json enumerates **16 original + 6 added = 22 directly defined runtime-test methods**, all UNRUN. This is not runner discovery, 22 passes or a complete platform/test-assembly count. No new numeric test control was introduced: two-second barrier/join bounds and the twenty-millisecond close-wait control already exist in the original test source. They remain harness controls, not product acceptance thresholds.

## Static verification, inspected joins and limits

STATIC-CHECKS.json contains 20 passing maker-owned inert checks. They cover the exact three-file boundary, Python AST parsing without execution, the narrow existing-definition change, unchanged runtime/drain/opener blocks, absence of opening/closing/wait/yield calls inside the five transition-lock blocks, unchanged outside-test structure, retained original assertions, numeric controls and the definition census. The fictional JSON example is byte-identical to 5600 and parses as inert JSON.

Only the existing `api_lifespan` definition changes in production runtime. `_ApiLifespanClaim`, `_claim_api_lifespan` and the transition mutex are added. Every other module structure remains unchanged. In particular CommandRuntime, `_OwnedService`, `_OwnedMaintenance`, `open_configured`, `configured_runtime` and `load_profile` match their original source bytes exactly. No test, helper, scanner or target module was imported, evaluated, compiled or run.

The complete original runtime, tests, guide, maker report, manifest, settings proposal and 5609 report were read. Actual app creation/lifespan import, complete console command routing/threadpool source and relevant worker main/run_forever/beat joins were inspected. The real global app and router remain the integration basis; neither routes nor OpenAPI closures were cloned. Worker signer ordering, separate ownership and maintenance injection are unchanged. The earlier 5609/5615 actual production reads remain first-hand context, distinguished from fresh complete coverage in READ-PROVENANCE.json.

The guide now explains atomic claims, active-unconfigured ownership, finalizer completion, deferred-close re-entry, failed/uncertain startup ownership and the precise maintenance admission boundary. It does not promise cancellation of every mutex waiter. Existing provisional configuration/settings registration remains required before dependent landing/use; this cure changes no setting number, canonical settings hash, public response vocabulary, schema or dependency.

Twenty input identities were recorded and are rechecked at handback. The whole current goal, supplied door, START_HERE and Codex adapter were read; their target instruments were not invoked. Card bytes strictly between the markers, including the immediate newline, remain 3,212 bytes with SHA256 `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`; opaque Vision SHA256 remains `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`.

This maker verification establishes identity and structure, not independent correctness or runtime outcomes. Actual concurrent scheduling, imports/driver compatibility, exception behavior, PostgreSQL/SQLite cleanup, physical crash/restart durability, separate processes, full startup acceptance and platform acceptance remain unqualified. The pending tests use controlled real threads and owners when later authorized; none ran here.

No SQL/DB/Docker/native/process inspection, probe, signal, browser, provider, network, JS/TS build, install, host/account/spend or public act occurred. No child or current sibling judgment was used. No protected/hidden/sealed/founder/DOSSIER/ANSWERS/sheets/.env/vault or prompt content was accessed. No retry, model/billing fallback, reset or credit action occurred.

## Handback and stop

Fresh start: 2026-10-20 17:41:25 UTC. Allocation deadline: 18:21:25 UTC. Mandatory handback: 18:16:25 UTC. TIMING.json records actual completion. REPORT.md equals FINAL-TEXT.md; OUTPUT-HASHES.json pins the authored outputs except itself.

Root should verify the originals and commission a different non-builder to review the exact three-file successor and relevant joins. This source must not be combined with a live constructor/restore candidate or treated as clearing F2. Any later composition needs its own exact identities, review and existing ceremony; all execution holds remain.

**STOP at handback. No source adoption, further work or runtime firing is armed by this maker.**
