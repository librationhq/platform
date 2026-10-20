# Preserved original 5647

Complete original read; every indexed output verified. Original follows unchanged. No adoption or execution follows.

---

# 5647 — maker correction of P1 test joins and fixture custody

**Two test successors are prepared for independent review. They are UNREVIEWED, UNRUN and NOT_READY.** The patch addresses the supported findings in frozen ordinary review 5642 and bypass review 5643 without changing production, settings or any other test file. This is a maker handback, not an independent sign-off or a claim that any target test passes.

I previously authored independent review 5642. That report remains preserved; after this reassignment I authored the corrections and cannot independently sign them. No other current reviewer or live 5641 work was read. No children were dispatched.

## Authority, identity and interval

This is the bounded T2 off-cliff STATIC MAKER assignment in 5647/BRIEF.md, read whole and verified: SHA256 08f6a1b8912d6f929710ff0317a059ed9908d770993f4b540104de91847dca1f, 5701 bytes. Actual start was 2026-10-20 19:49:35 UTC; the 45-minute deadline is 20:34:35 UTC; mandatory handback is 20:29:35 UTC. Final timing is recorded separately after final readback. Prior completed door, Card/E2, goal and handoff orientation remains binding. The complete platform and acceptance obligations remain the goal.

Public local basis is `7d9185acef112b0da5b3123350f9de6e9428066c`. Frozen composition manifest 5640/SOURCE-MANIFEST.json remains 31584 bytes, SHA256 071fca1ac001f61e15b552dabf34034f9e8c0d030300841f82877955f47925c6. Both complete review reports were read and verified: 5642 REPORT.md is 28136 bytes, SHA256 cf766b27a8fc8081ce4d7b88eeb54510d592d5e4db87df2af91c2a3043b6a517; 5643 REPORT.md is 22901 bytes, SHA256 f55701327ac5849464f955b029c7990a929db18e212857ef560bd0f279782f15.

The only candidate paths authored are:

| Path under candidate | Original bytes / SHA256 | Successor bytes / SHA256 |
|---|---|---|
| `packages/spine/tests/test_command_runtime.py` | 64719 / f4a257a00d714d3a2713fa54d9eb89b4b6fc42d97de99ae9ac9f603f4142ef63 | 75043 / fb3be1ca9526559229431168282f8e800f935d1b7e023f7302f216a96d1cc331 |
| `packages/spine/tests/test_command_installation.py` | 53665 / 1fba73fbaff3d11a9dbd3056f27019ae9a5c9a939f6851384ba4fe6894aefd1f | 57200 / f4ed9c4e1e0ef351d89cd7257083f52633bc3e6645ec85a0651d8aa722bf06e2 |

`SOURCE.patch` is the complete two-file patch against the exact frozen 5640 candidates. Its reconstruction was checked as text and exactly reproduces both successors. `SOURCE-MANIFEST.json` pins both bases, successors, selected unchanged dependencies, public db_util and the read-only installed unittest sources. `INPUT-IDENTITIES.json` freshly checks every one of the 44 frozen source identities; all still match. No original source or completed review was changed.

## 1. Actual Budget contract and reached composition

Addresses 5642 F1. At runtime successor line 1070, the post-composition test now uses an actual `tc.Budget` instance, including its original `end`. It saves the bound real remaining-time method and faults only the instance's later remaining-time observation. The wrapper calls the saved method until actual `CommandRuntime.__init__` has returned, then raises the intended exact primary. Production's SQLite progress handler can still read the actual original deadline.

The real `FictionalCommandInstallation.open_existing` runs. Its wrapper asserts that the supplied budget is the same instance, registers the returned actual owner's cleanup before further observations, and records it. The initializer verifies the real owner identity and records a constructed runtime only after the actual initializer succeeds. Assertions now require exactly one construction, the constructed runtime's actual installation owner, the unchanged deadline and exactly one patched Budget.start call.

The original two primary arms remain: ServiceUnavailable becomes the fixed configuration refusal while retaining the original primary; a non-Exception interruption remains the same object. Existing startup ownership, returned-owner cleanup, closed local/retained handles and released app-claim checks remain. No fabricated owner, extra budget, enlarged deadline, generic exception assertion or production change was introduced. Whether actual construction is reached under a qualified runtime is still UNRUN.

## 2. Explicit coordinated-source negative with a real positive precondition

Addresses 5642 F2 and the first instance of 5643 F1. The renamed installation test at line 234 retains the actual old-PostgreSQL/newer-durable-inventory setup, ordinary reconciliation refusal and unchanged PostgreSQL inventory. It no longer calls an obsolete incomplete `admit_restore` signature or claims that every known old source must be refused.

The test captures a genesis checkpoint, rotates the real owner, records the newer revision-2 public inventory, then rewinds only the named PostgreSQL key/control rows to revision 1. It calls the real coordinated restore entry point with all required arguments: the explicit old checkpoint, deliberately mismatching newer inventory and explicit None ready receipt. A wrapper around the actual bound `restore_source` checks that this exact source reaches the intended boundary under the real current revision-1 control.

Before the negative, that wrapper calls the actual read-only source checker with the matching older inventory obtained from the current fenced control and its actual ready receipt, using the exact same cursor, retained owner and supplied Budget. It requires the real checker to accept this precondition by returning None. It then calls the same checker with the deliberately newer inventory, requires ServiceUnavailable, and records the ordered `matching_inventory_accepted`, `mismatched_inventory_refused` observations. The expected mismatch therefore cannot be credited to a missing argument or to failure of the matching older source precondition. The source checker is read-only; the positive call is not a completed restore or a manufactured ready state.

The unchanged PG inventory is checked immediately after ordinary refusal and again after the explicit-source refusal. The key journal and retained checkpoint must also remain unchanged. No TypeError is caught as a policy refusal, no default is added to production, and no existing positive recovery test is removed. The entire selected 33-test restore file stays byte-identical. Its borrowed setup/install/reopen/rotation/source helpers remain compatible; shared installation helper definitions or class assignments are unchanged. The added checkpoint observations use the existing fictional 5000-ms observation allowance; both source-checker calls consume the same actual admission Budget.

## 3. Observe the actual exclusive-creation seam

Addresses the second instance of 5643 F1. At installation line 536, the same three invalid path pairs now observe `command_installation_fixture._create_exclusive_store_file`, which is the actual provider acquisition seam. The old nonexistent `installation.os.open` patch is gone.

For every invalid declaration, the real genesis entry must refuse with ServiceUnavailable before that helper is called. The helper's failure sentinel would expose unexpected acquisition; `assert_not_called` remains explicit. Both declared stores must remain absent and the PostgreSQL inventory must remain `(None, [])`.

The valid-path control now wraps the actual creation helper while running real installation. It requires revision 1, exactly one provider-helper call with the declared key Path, and existence of both stores. The exact one-call expectation follows the selected production implementation: the key provider invokes its own helper; retained-store creation invokes the retained module's separate helper. No alias is added to production merely to satisfy a stale patch name.

## 4. Both real read-only admission phases

Addresses the third instance of 5643 F1. At installation line 767, `_guard` is wrapped to label its actual restore-gate phase. The subsequent actual inventory-match phase is separately labeled. Every observed `_state` call must have `PRAGMA query_only == 1`, and an actual attempted SQLite UPDATE must raise OperationalError with `sqlite_errorcode == SQLITE_READONLY`.

Before actual discovery runs, the exact ordered observations must be `restore_gate/write_refused` then `inventory_match/write_refused`. The guard must have been called exactly once; after the request, the same exact two observations are required again. No phase may be omitted, duplicated or replaced by a generic failure/count lower bound.

The original empty discovery result, restored query_only value of 0, unchanged complete key-journal snapshot, and search-path protection remain. The actual discovery callback checks `spine, public`; the caller's session search path is checked again after the request and its original value is restored in finally. These are prospective causal assertions, not measured database outcomes.

## 5. Complete custody for the six existing threaded schedules

Addresses 5643 F2 across the whole affected runtime file. The original problem was broader than a late `assertFalse(thread.is_alive())`: mock context exit and unittest cleanup could already restore or close resources after a timed join left an unknown participant. An ordinary AssertionError does not stop unittest's registered cleanup.

The successor imports the exact unchanged shutdown test module as `_shutdown` and reuses its `_FixtureGuard`, `_UnknownReap` and `_FixtureCleanupFailure`. It does not expose another module's TestCase class for direct discovery or duplicate the guard framework. Five real-thread schedules use the guard's register-before-start helper. The cancelled-awaiter case instead registers explicit completion participants for both pool callables before submission. A completion marker means the named callable has left all fixture-using work, not that a shared native worker thread terminated.

At runtime lines 53–95, `_RuntimeFixtureCustody` binds the existing guard to the owning instance and class. On `_UnknownReap`, it retains the actual case with its ExitStacks on the same stop object, stores that object on the case's class, marks the active TestResult stopped, preserves any result-stop failure separately and re-raises the same KeyboardInterrupt-derived stop. The case's original ExitStack close is guarded by that sticky state. Class database cleanup is registered before database start and checks the same state before invoking db_util.stop_db. There is no reset, forced close, signal, recovery retry or route around an unknown reap.

The actual installed Python 3.14 unittest source was read: its test-part executor re-raises KeyboardInterrupt, its test run therefore skips ordinary doCleanups, and its suite propagates before final class teardown. The sticky checks additionally refuse explicit subsequent instance/class cleanup requests before resource effects. This is source reasoning about the actual inspected adapter, not a claim that a test execution occurred or that every external custom runner preserves it.

`THREADED-SCHEDULE-CUSTODY.md` maps all six schedules and their unchanged substantive assertions. They start at runtime lines 542, 573, 626, 720, 761 and 805. Known barriers are registered for release, mutations are registered for restoration before their effect, participants are registered before start/submission, and known reap precedes fault restoration and local or outer cleanup. The main ExitStack still owns environment restoration, temporary directory removal, PG connection, store closers and API stack; the custody check now prevents it from unwinding beneath an unresolved participant.

The cancellation schedule owns its event-loop cleanup explicitly, avoiding asyncio.run's automatic loop teardown before the callable-completion boundary is established. Both the request and the small background entry-wait have completion markers and remain unresolved if no completion evidence arrives. The pending-lifespan schedule likewise owns its loop and registers lifespan cleanup before entering. It does not retry an ambiguous `__aexit__`; it explicitly establishes known reap before testing the next lifespan. A first failed reap is retained and never repeated by guard exit.

The six existing test methods remain. Their original substantive assertions are retained. Two assertion expressions in the cancellation case are deliberately re-expressed: `entered.wait(2)` is now inside the completion-tracked wrapper but still must return true; the old `finished.wait(2)` assertion is replaced by the guard's same two-second join/is_alive refusal plus explicit assertions that both callable markers are set. This preserves the complete observation obligation while correcting cleanup order.

## One focused prospective failure-path witness

The single additional test, runtime line 1168, uses isolated fake participant/state and the actual guard, adapter and unittest suite. It combines the exact same original AssertionError with a separate release-callback RuntimeError in two branches.

With a known stopped fake participant, it requires the retained primary and cleanup failure, restored mutation, local close, instance ExitStack close, second case and class close in exact order. This verifies that the stop mechanism does not suppress normal cleanup merely because a test assertion failed.

With an unresolved fake participant, it requires the exact escaping `_UnknownReap`, original primary, release and still-alive evidence, stopped result, unchanged faulted state, only one join, no next test and no local/instance/class cleanup effects. The stop retains the guard, case, participants, restorers, resources and pending ExitStack callbacks. Explicit instance/class cleanup requests must re-raise the same object without a second reap or resource effect. This is one causal control pair, not a new coverage-count claim. Both branches remain UNRUN; neither demonstrates actual native termination, physical crash recovery or database behavior.

## Verification performed and exact limits

The following are completed inert source checks only:

- Whole brief and both frozen review identities matched their pins. Both original test identities matched. All 44 selected original files still match the frozen manifest.
- Both successor files parsed as Python AST without target import, compilation or execution. Their exact unified patch reconstructed the candidate bytes from the original bytes.
- Runtime direct test definitions changed from 35 to 36 solely because of the focused custody witness. Installation remains 44, with one existing test renamed to its truthful negative. This is not unittest discovery or a numerical acceptance census.
- 37 directly declared runtime functions remain AST-identical; eight existing functions change (setup, the six schedules and the Budget witness). Fifty installation functions remain AST-identical; three existing tests change. No directly declared function is removed after the explicit rename mapping.
- The assertion-expression comparison records all changes, including the two deliberate wait re-expressions and the strict two-phase read-only replacement. It is mechanical supporting evidence, not semantic proof by itself.
- Shared installation setup/install/reopen/rotation/inventory helpers and borrowed aliases remain unchanged; the 33-test restore file and shutdown guard file remain byte-identical. Module import-chain inspection found no new cycle in the examined helper chain.

No target import, compile, test, project helper, scanner, native/process probe, signal, SQL, database, Docker, browser, provider, network, install, build, host/account change, spending, publication, commit, push or merge occurred. Only owned inert preparation scripts ran; their operation is bytes/text/AST preparation. No sealed/hidden/vault/prompt/credential content was read or reproduced. All writes were confined to 5647's two successors and inert records.

`READ-PROVENANCE.md` distinguishes this interval's focused rereads from completed 5642 source coverage. This assignment did not freshly re-review every unchanged production path, all platform packages or other current work. Identity checks do not establish semantic acceptance. Actual DB semantics, native thread reaping, event-loop/backend cleanup, shared pool lifecycle, standard-runner witness behavior, source adoption and runtime qualification are still outstanding. In particular, the shared-pool completion adapter cannot establish thread death; it establishes only the expressly named callable boundary. A different outer runner must preserve STOP and custody and remains unqualified by this static review.

The unchanged PS-129 two-second observation and 20-ms pending-close controls are reused. `PROVISIONAL-APPLICATION-NOTE.md` identifies the new consumer placements for the accountable hand; no settings file was edited and no value was adopted. It also discloses the existing retained checkpoint observation allowance. No production value, broader visibility, policy, dependency or permission was introduced.

## Handback and next obligation

Use the two exact candidate files and SOURCE.patch, not the retained draft DIFF/CHECK artifacts. SOURCE-MANIFEST, INPUT-IDENTITIES, STATIC-COMPARISON, SHARED-FIXTURE-COMPATIBILITY, PATCH-IDENTITY-CHECKS, READ-PROVENANCE and THREADED-SCHEDULE-CUSTODY provide the reviewable record. REPORT.md and FINAL-TEXT.md are byte-identical. OUTPUT-INDEX records every output's actual bytes and SHA256 and distinguishes drafts from final deliverables.

The accountable hand may prepare the exact recomposition and accurate provisional application record within existing authority. Fresh independent ordinary and bypass reviews must assess the corrections and complete resulting source combination. Any later execution still requires the separately qualified, authorized route and fresh applicable checks. This maker work neither exercises the founder's conditional 5621 recovery grant nor resolves a previously refused runtime step. All platform acceptance floors, native/recovery obligations, P2/P3 work and the final comprehensive adversarial examination remain.

**Explicit stop: this bounded maker assignment ends at handback. No independent sign-off, runtime acceptance, platform acceptance or automatic follow-up is issued.**
