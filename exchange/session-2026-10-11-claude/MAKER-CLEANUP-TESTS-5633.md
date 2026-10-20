# 5633 — maker handback: cleanup witnesses retain their own custody

**Bounded source correction prepared; UNREVIEWED / UNRUN.** This one-file successor addresses root 5632 F1, a P2 defect in the 5620 prospective cleanup tests. This maker does not independently accept its own correction. All 28 tests remain UNRUN; 5214r4 remains NOT_READY. Unknown-reap recovery remains stopped and outside this assignment. No production source, installation state, authority, receipt or public artifact changed.

## Scope, basis and timing

Registered T2, off-cliff STATIC maker. Fresh start: 2026-10-20 18:49:57 UTC. The 35-minute allocation ends at 19:24:57 UTC; mandatory handback cutoff is 19:19:57 UTC. HANDOFF-TIMING.json records the actual handback observation. All writes belong to 5633. No children, sibling consultation, source adoption or self-signature occurred.

The complete brief, 5632 report, 5620 report and original cleanup test were read. All seven pinned inputs match, including the exact 5595 installation fixture whose setUp/install/reopen are borrowed. Its install and reopen register a returned owner's close only after successful return; the failed acquisition cases cannot rely on that registration. READ-PROVENANCE.json distinguishes complete reads, focused source reads and whole-file identity/AST coverage.

Only packages/spine/tests/test_command_store_cleanup.py is supplied as implementation. The 5620 provider and retained source are unchanged dependencies, not recopied or edited. Earlier 5626 ordinary acceptance and root 5632's bounded production judgment remain historical judgments of their exact bases; neither signs this successor or the later runtime composition.

## Concrete correction

The original tests intentionally prevented real resources from closing so assertions could inspect them. Their only independent cleanup followed those assertions. A failed assertion or incomplete evidence tree could therefore strand a raw SQLite handle, directory descriptor or replaced/held Python lock.

The successor establishes fixture custody before proxy construction, fault installation or the relevant field mutation. It preserves the original observation window: registered cleanup runs after test-body assertions, while existing explicit post-assertion cleanup/positive controls remain in place.

| Resource path | Guard and effect |
| --- | --- |
| Unreturned nested owner and reused interruption, successor lines 167 and 494 | wrap_connect now calls guard_connection at acquisition. It registers the exact raw connection's close before constructing ConnectionFaults, appending the probe or installing faults. Cleanup does not require an owner returned by production or a valid cleanup-evidence tree. The existing test bodies, including their evidence and open-handle assertions, are AST-identical. |
| Returned-owner close faults and transaction_owner | Known raw handles receive the same guard before proxy assignment or temporary-table setup. A failure of a proxy's production close cannot suppress the raw-handle finalizer. Returned owners retain their existing independent unittest registration. |
| Directory fsync plus failed close, line 373 | Each real descriptor receives a registered guard immediately after the tracked open and before list/dictionary bookkeeping completes. The mocked production close still fails before effect; the saved real close runs only after the causal assertions or through unittest cleanup if they fail. |
| Exclusive file close after effect, line 568 | The test tracks its actual opens. The fake close consumes that exact tracked entry before the real close attempt. The registered guard also consumes its pending custody before attempting close. A raised real close is never retried by the finalizer; unknown/repeated descriptor calls have no entry and cannot close another resource. The original failure identity, one observed successful close, file-preservation, uncertified-cleanup and descriptor-state assertions remain. |
| Failed lock release, line 409 | Before replacing owner._lock, separate callbacks register restoration of the original field and release of the known raw lock. The wrapper records only an observed successful acquisition. The finalizer releases only that recorded acquisition, consumes its state before attempting release, and cannot release an unacquired lock. LIFO order releases first; field restoration is independently attempted even if release fails. The existing post-assertion release/restoration and cross-thread positive control remain. |
| Cross-thread lock observation helper | A finally now releases a successfully acquired lock even if appending its observation fails. The 0.1-second acquisition control, one-second join and assertion are unchanged. |

The two new helpers solve distinct concrete ownership problems. guard_connection retains a known sqlite3.Connection object and registers its idempotent close, which is safe even when production already closed that same object. It never guesses a descriptor number. guard_descriptor retains one test-acquired descriptor and makes one real close attempt at most. It never scans process resources, retries an ambiguous production close, or manufactures production cleanup evidence.

The original post-assertion owner.close loops still run on the success path. They are no longer the sole resource protection. If such a loop fails, independently registered callbacks remain available. unittest records the body failure and each subsequent cleanup failure through its normal failure lifecycle; there is no swallowing or success substitution. Cleanup does not imply rollback, operation recovery, trusted production ownership release or permission to retry.

## Prospective failure-lifecycle witness

One test is added at line 592: test_unreturned_handle_cleanup_survives_assertion_and_cleanup_failure. It uses an actual retained-store constructor and real SQLite connection behind the existing fault proxy. The controlled failure occurs after the real PRAGMA synchronous=FULL; a before-close fault leaves the unreturned raw handle available for inspection.

An inner unittest case verifies that raw handle is still open, registers an additional failing cleanup, then raises a deliberately retained AssertionError. The earlier cleanup raises a distinct Interrupted object. A recording TestResult must retain the exact assertion and secondary exception objects separately, while the later raw-handle finalizer must close the actual SQLite connection. The outer witness checks the original acquisition interruption, exact failure/error lists, one acquisition and the closed-handle operation. Its own finalizer also retains exact raw-object custody if those outer checks fail.

This is a future behavioral witness involving a real target acquisition and actual connection state, not a test of helper counters alone. It is **UNRUN**. It does not establish actual descriptor/lock cleanup qualification or any full-platform acceptance. Physical termination, native acquisition/return gaps, asynchronous interruption outside unittest's normal failure processing and hard close latency remain unqualified.

During source preparation, inspection caught an initial draft fault label naming BEGIN IMMEDIATE, which this constructor does not use. The final witness names its actual configuration operation. No draft or final target was executed. A later descriptor-tracker refinement was incorporated into the regenerated final patch; no earlier generated patch is represented as final authority.

## Exact preservation and static verification

Nonexecuting AST comparison establishes:

- All 27 original test methods remain; the successor has 28 methods beginning test_. No original member was removed.
- All 133 original assertion calls across the existing class methods remain AST-identical, with the same order and multiplicity within each method. No original assertion was moved across a cleanup boundary; line numbers shift because guards were inserted.
- Every original constant in each original test remains with its multiplicity, including data, thresholds and budgets. No new platform acceptance threshold or production setting was introduced.
- Twenty-one original test methods are AST-identical. Six gain only the declared cleanup instrumentation: both single-store-close tests, directory fsync/close, both-store close failure, failed lock release and exclusive-file after-effect close.
- Three existing helpers change: wrap_connect, transaction_owner and assert_lock_released. Two helpers and one prospective test are added. The module docstring identifies this successor. The module outside that class and docstring is AST-identical, including ConnectionFaults and exception/evidence helpers.
- All pinned input files, including both production dependencies, retain their exact hashes. The final SOURCE.patch is generated from the exact old/new test bytes and only that repository path.

AST parsing and equality are source evidence only. No test passed or failed because none ran. No target import/eval/compile/helper/scanner, SQL/database, native/process/probe/signal, browser/provider/network, installation/configuration/host/account/spend or public act occurred. No service refusal occurred; no alternate route, retry or fallback was used.

## Frozen identities and next action

Candidate: candidate/packages/spine/tests/test_command_store_cleanup.py; 31,136 bytes; SHA256 40c602af6781c890e7891d6482321521f27f6d900a0cb1dd29c49a43636a3385.

Final patch: SOURCE.patch; 10,557 bytes; SHA256 6e39c0a365471a3360814afece0be7e2468c6a8b1ff7ef9874ca99ad6c74daf7.

SOURCE-MANIFEST.json: 4,000 bytes; SHA256 295f3cc33ede1a5e72b8b27414d4417483bd9467ebae1d06c1715fa885ccaaa3. INPUT-IDENTITIES.json records all seven exact inputs; STATIC-COMPARISON.json records the preservation checks. REPORT.md and FINAL-TEXT.md are identical. OUTPUT-INDEX.json labels each owned output and its exact bytes/SHA256; it excludes its own unavoidable self-reference and separately identifies the parent-owned brief.

Root should verify the preserved outputs and commission fresh independent source review of this successor. A reviewer should challenge resource registration before setup faults, no cleanup before causal assertions, independence when cleanup fails, descriptor at-most-once custody, lock restoration, and the new witness's actual operation path. This maker cannot mark 5632 F1 accepted as closed. Later execution still requires its separate prerequisites; the runtime composition and full platform remain unqualified.

The complete-platform goal remains active for the accountable hand. This bounded maker assignment stops at handback; no dependent act or automatic resumption is armed here.
