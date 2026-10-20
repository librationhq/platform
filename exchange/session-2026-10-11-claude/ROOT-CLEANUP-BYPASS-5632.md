# 5632 — independent cleanup bypass review

**CHANGES REQUESTED: one P2 prospective-fixture cleanup finding.** The bounded store implementation has no supported new bypass finding in this review. The complete four-file packet does not receive an unconditional signature: several tests deliberately retain resources and place their only independent cleanup after assertions. Correct that witness ownership before actual execution or acceptance of the full packet.

This is a T2, off-cliff, STATIC root review. Root authored neither 5620 nor its 5610/5587 store bases. Root's earlier intake and the complete 5626 ordinary judgment were admitted historical context; this review does not claim blinding. The separate runtime join is not implemented or approved here. All 27 prospective tests remain UNRUN. No target import, evaluation, compilation, helper/scanner/test, SQL/database, process inspection/control, native qualification, provider, network, host/account/spending or public act occurred.

## F1 — P2: deliberate test resources are not protected against assertion failure

Exact subject: `5620/candidate/packages/spine/tests/test_command_store_cleanup.py`, 26,703 bytes, SHA256 `ad547db6985d764d04a589acde10598ff7535161995f7157f524a9ac1964f4c9`.

The clearest case is `test_directory_fsync_and_close_failures_preserve_both`, lines 353–369. Its tracked `os.open` creates a real directory descriptor. Its replacement `os.close` always raises before closing it. Five subsequent inspection/assertion steps precede the only real `original_close` loop at line 369. There is no surrounding finalizer or registered descriptor cleanup. If, for example, the expected cleanup-failure record is absent and line 366 fails, the test leaves the real descriptor open. An exception/traceback is deliberately retained by `capture`, so discarding the local variable is not an explicit cleanup strategy; a raw integer descriptor has no connection-object destructor in any event.

Two related actual-store cases have the same gap. `test_nested_unreturned_owner_and_failed_close_are_retained`, lines 149–165, intentionally prevents the retained connection from closing, then performs assertions before obtaining the private owners and closing them. `test_reused_interrupt_cannot_reuse_a_stale_cleanup_certificate`, lines 457–477, also leaves that raw connection open and closes it only at line 476 after the assertions. The borrowed `reopen` helper in the exact 5595 fixture registers `other.close` only after `open_existing` returns. The failure cases never return that owner, so the fixture does not supply the missing guard. Its temporary-directory cleanup removes the path; it does not explicitly close this unreturned SQLite handle.

`test_failed_lock_release_is_recorded_after_other_cleanup`, lines 385–404, installs a wrapper whose release always raises. The real lock release and restoration of the original lock field occur only after all assertions, at line 403. A failing assertion skips both. The installation's registered close handles stores, not that Python lock or its replacement field. This is another instance of the same witness-ownership problem.

Falsifiable consequence: an intended failure test can fail its assertion while leaving a deliberately acquired descriptor, unreturned connection or lock behind. Later tests can then run under contaminated resource conditions, and failure of the test harness can obscure the behavior being examined. This is a source-level prospective defect; no test has been run and no actual leak is asserted.

Required correction: establish independent fixture cleanup at acquisition or before the first relevant mutation. Cleanup must run even if setup, an assertion or an earlier cleanup action fails; preserve the primary failure and any cleanup failures. Do not close or repair the resource before the assertions that must observe it open, and do not manufacture a production cleanup certificate. For the descriptor case, use the saved real close only for descriptors whose custody the test actually owns; do not introduce retries of an ambiguous production descriptor close. Preserve every causal assertion, existing budget/threshold and source behavior. Add a bounded meaningful witness that the fixture cleanup itself survives a deliberate assertion failure where needed. Recut the test and independently review it.

The broader borrowed installation fixture does register returned owners with unittest cleanup. That protection is useful and is why this finding is narrowly about resources deliberately retained before any successful return, and the deliberately replaced lock. It is not a claim that every explicit `owner.close()` after an assertion leaks.

The same general defect class was already corrected in the separate 5604/5611 installation-test sequence. That report was consulted after discovering this finding, as context; it does not establish the current finding. The current lines and the actual borrowed fixture independently establish it.

## Store acquisition and certificate bypass analysis

Both changed acquisition layers initialize handle fields before their guarded acquisition and catch BaseException. The parent tracks an unreturned child separately from its own returned owner. If the child fails, successful closure of the parent's key handle alone cannot certify closure of an unreturned retained handle. Missing child evidence stays unresolved. Nested private records retain the unreturned owner and the original failure.

Retained/key close attempts are independent. A failing retained close does not skip the key close. Each field is cleared only after its close returns. A close that takes effect then raises remains uncertain; no automatic retry or false success is introduced. Later successful parent cleanup does not erase a nested cleanup failure from the certificate.

The private predicate checks the exact internal record class, issuer identity, binding to the caught exception object, acquisition scope and literal true completion. A generic flag, copied record bound to a different exception, missing record and transaction/close-scope record do not establish acquisition cleanup. Reusing the same non-Exception interruption revokes its prior binding before replacement; refusal or suppression of the new attachment cannot keep the old certificate valid. An attachment failure follows the cleanup attempt and remains available in private traceback locals. Ordinary exceptions are sanitized to the existing ServiceUnavailable boundary; the primary non-Exception object itself is re-raised.

This contract is expressly limited to the error just caught from the exact trusted acquisition invocation. It is not a security boundary against arbitrary in-process code, and it supplies no authority for an unrelated error, operation retry, PostgreSQL cleanup, global application release or startup success. The future caller must preserve the private failure and account separately for its other resources. The current runtime does not yet implement that join.

Descriptor creation uses one exclusive open and one close attempt. An ambiguous close is retained and is not retried. Directory synchronization independently attempts close after fsync failure and retains both errors. Failed descriptor cleanup propagates through nested acquisition evidence without becoming a clean certificate.

## Transaction and PostgreSQL boundaries

Both callers of `_finish_store_transaction` were traced, including their before-BEGIN, attempted-BEGIN, body, attempted-COMMIT and observed-COMMIT phases. Progress removal, transaction inspection, eligible rollback, query-only removal and lock release are independently attempted. An earlier cleanup failure does not skip later independent actions. Failed inspection does not become an inactive-transaction observation.

A BEGIN with an after-effect failure can be observed active and rolled back. A COMMIT that raises after possibly taking effect remains unknown if the connection is inactive; the code does not invent rollback. A returned COMMIT remains observed even if the following budget check fails. A failed/after-effect rollback stays unknown with a recorded error. An inconsistent active state after observed COMMIT is refused without further mutation. The helper's complete flag is separate from the transaction outcome: inactive resources can be cleaned while work outcome remains unknown.

The immediate genesis body preserves its primary failure when cursor close and the surrounding PostgreSQL unwind also fail. That improvement does not certify the unchanged `_entry`, `_confirm`, restore or rotation helpers. No whole-PostgreSQL or whole-application cleanup result follows. Native acquisition/return/assignment gaps, interpreter/process termination, physical fsync behavior and hard cleanup latency remain unqualified as the maker explicitly records.

The unchanged methods include identity, schema/owner, authorization, restore/retention, key inventory and operation accounting logic. Static comparison found exactly the six provider changes and five retained-class changes declared by the maker; 53 and 34 existing directly defined functions/methods respectively remain AST-identical. The eight added helpers/representation methods implement the private cleanup boundary. No existing functions were removed. Original CREATE literals remain present unchanged. All original restore methods are unchanged.

## Prospective-test value and limits

The tests use real SQLite connections behind fault proxies and the existing fictional PostgreSQL fixture. The proxy distinguishes before/after actual operations, retained raw connections remain observable, and the primary exception plus traceback remain alive during assertions. Cross-thread RLock acquisition avoids a same-thread reentrant false positive. Before/after COMMIT and ROLLBACK, independent cleanup failures, ordinary-error sanitization, copied/stale/refused-attachment records and explicit creation are meaningful causal scenarios.

These strengths do not cure F1. The witness must be safe and informative when it fails. All 27 methods remain prospective, including their timing, driver/catalog behavior, discovery and fixture cleanup. No physical crash, production custody, acceptance floor, full startup or platform completion is established.

## Identity, provenance and disposition

The final four-file SOURCE.patch was independently regenerated as inert text from the exact two bases and two empty new-file bases. All 57,638 bytes match. The two preserved per-file `.diff` files are explicitly historical snapshots and differ from final source; they were not used as final implementation authority. All eight manifest inputs and four outputs match their sizes and SHA256 values. The three candidate Python files parse as nonexecuting AST; this is not execution or behavioral validation.

Final candidate identities:

| Repository path | Bytes | SHA256 |
| --- | ---: | --- |
| packages/spine/triage/command_installation_fixture.py | 61904 | 7ccabdbeea169d29b02283d5b18567d7687482b196d542826e7296cd48ba43ef |
| packages/spine/triage/command_retained_fixture.py | 71298 | 2525bd7339d4f6c2a2a5a789d3064c8c15249cda3e8a2971c868e923380cbed9 |
| packages/spine/tests/test_command_store_cleanup.py | 26703 | ad547db6985d764d04a589acde10598ff7535161995f7157f524a9ac1964f4c9 |
| docs/fictional-command-store-cleanup.md | 7601 | b381ae67e3932ebc3c859706d13c0e3777aa2818ca5a0b1360bd72682bc2f039 |

READ-PROVENANCE.json distinguishes full new-test/document/report reads and all changed implementation paths from selected unchanged dependencies and identity/AST-only whole-file coverage. This is a complete bypass review of the four-file change, not a fresh line-by-line review of every unchanged provider/retained function. An initially guessed source filename was absent; the actual manifest/file inventory resolved it. A combined display clipped retained source; focused reads recovered the changed paths. No source or service refusal occurred.

Start registered 2026-10-20 18:36:14 UTC; 35-minute allocation; mandatory handback 19:06:14 UTC. Final timing and the output index are separate records. REPORT.md and FINAL-TEXT.md must match.

Preserve this judgment alongside 5626's bounded ordinary acceptance. Correct F1 in a new test successor, retain the unchanged production-source judgment within its precise scope, and obtain fresh independent review of the replacement. The later runtime composition and its source review remain owed. No source adoption, receipt, target execution, public landing or acceptance follows from this report. Root review is excluded from agent-handback totals.
