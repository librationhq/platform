# 5604 — cumulative installation-test correction review

**CHANGES REQUESTED: two P2 prospective-test findings.** The bounded ordinary source review of the complete5595→5599→5603 test correction is complete. All three changed methods, the added observer and the required unchanged production joins were reviewed. The actual exclusive-fence observation resolves5596's original generic-refusal causality concern, but the cumulative package removes an earlier elapsed-time assertion and its new cleanup witness does not guard all fixture mutations. I withhold an unconditional source signature on these exact bytes until these findings are corrected or explicitly adjudicated. This is not an observed test failure or a production-admission defect.

T2, off-cliff, STATIC, independent non-builder. I built none of5595/5599/5603. Only5604 reports were written. No target import, evaluation, compile, test, helper, scanner, SQL/DB/Docker/native/process/probe/signal/browser/provider/network/build/install/host/account/spend/public act occurred. No children or current sibling review were consulted. All execution holds and5214round4 NOT_READY remain. All119 defined test methods are UNRUN, not119 durable-provider acceptance cases.

The founder requested a clean pause while final report preparation was underway. Subject review was already complete; I stopped further review and finalized this existing judgment and evidence. No5607 work began. No further review, source change or execution is armed; resume requires founder CONTINUE through root.

## Exact subject

W=/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16. Explicit local public basis7d9185acef112b0da5b3123350f9de6e9428066c; no fresh remote assertion.

-5604 BRIEF SHA256:d1e4b0af6b987a7c33874ee2f481d622c190d43d5a28e57e8a6f721c6b1ca991.
-5603 candidate/packages/spine/tests/test_command_installation.py:51133bytes; SHA256247ab391af8811788180561fcbc335a93a196b3dfc9af0d36e321ef37153f3d4.
-5599 intermediate test:48960bytes; SHA256655f9d14735c4e66bfa27e404048ee9d4340cfe4ff774dc79e63448669edbaea.
-5595 original test:46759bytes; SHA2568d7be8e6a58fba231d4467c4a5b95e03b03a311180701887568c87bf8ec92683.
-5603 SOURCE-MANIFEST SHA25677d447a66331f0a1f64392471f63ddff04d1a324b474d41666b5757e33aa2cf8; maker REPORT SHA256fc3d540f2ac486a447d7c31b5d76d4f1861414f9dbac2776ee9ef24b00087397.
-Unchanged5595 provider SHA2567ec3dbf4f39765cbaa81646ed7c6485c522a3c5f1b1a72d09d4648472567a7fe; commands SHA2567c394e63a098007781f3e4883fb31af08862b3d67ed511ef5a94b069c51007be.
-Unchanged5587 retained fixture SHA256b4084074eb1da28cc1f51665d9d9133bb7d829639183c76a2f253c54ef35d429.

Current objective, supplied door, START_HERE and Codex adapter were read. The complete marker-exclusive3212byte Card hashes toe6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a; opaque Vision hashes to512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21. Exact identities and read extents are saved separately.

## F1 — P2: the cumulative cure drops the existing elapsed-time check

Evidence: original5595 test_command_installation.py:317-323 starts a clock, uses the30ms remaining-budget scenario and asserts elapsed<1second. Both5599 and5603 remove that assertion. Current5603:309-333 checks exact lock entry/refusal, absent schema work, state preservation and post-release success, but makes no elapsed-time assertion. Independent AST assertion comparison identifies the removed predicate precisely: self.assertLess(time.monotonic()-started,1.0). This conflicts with5599 BRIEF's express no-weakened-assertions condition and5604's requested old-assertion preservation check.

Falsifiable consequence: an actual55P03 refusal followed by excessively delayed error unwinding can satisfy the new event sequence, sanitized ServiceUnavailable, unchanged state and later independent success without failing any elapsed predicate. The earlier bounded-refusal check would reject the elapsed result. Exact SQLSTATE establishes refusal cause; it does not establish prompt return or remaining-budget compliance.

The correction must not simply restore elapsed<1second around the new default-budget causal arm. Unchanged commands.py:24-25 specifies TC-DB=(1000,4000,5000), and _BudgetCursor:398-406 applies the1000ms lock timeout under Budget.start. Such a mechanically restored threshold would collide with the intended ordinary lock-timeout behavior. Keep the failed/successful causal pair under the same existing Budget.start policy. Preserve the earlier bounded-refusal obligation as a clearly separate budget scenario, or obtain explicit root adjudication of its replacement and provide a reviewed check for the retained obligation. Do not represent all prior assertions as preserved. No new acceptance floor or runtime authority is proposed here.

## F2 — P2: fixture restoration does not cover all setup failures

Evidence: current5603:614-617 saves the path, changes session search_path using set_config(...,false), and changes the PG timestamp. The restoration try begins only at624, after key_journal()/pg_inventory() at618 and other setup. The finally at644-647 restores timestamp first and session path second in one sequential cursor block.

Falsifiable consequences: if the timestamp mutation or either intervening inventory read raises after the session setting changed, control never enters the finally, leaving the altered path and possibly altered metadata behind. If timestamp restoration at646 raises, path restoration at647 is skipped. The actual borrowed setUpClass creates one class-wide self.conn; ordinary setUp changes the tenant setting but does not restore search_path. A failed witness can therefore contaminate later test conditions or obscure the original failure. This is a source-level cleanup gap, not a claim that such an error occurred.

Required correction: establish the restoration guard before the first session/metadata mutation, and make the original path restoration independently attempted even when timestamp restoration fails. Preserve the primary failure and any cleanup failure; do not repair an admission failure before the assertions or positive control in a way that manufactures success. Fixture cleanup after a failed assertion is distinct from the forbidden admission-side repair. Recut and independently review the corrected test.

## What the causal correction gets right

Both exclusive-fence witnesses use an actual independent psycopg connection. rotation_fence_observer:751-771 wraps raw execute, matching the exact tenant-bound SELECT ... FOR UPDATE OF x string used by the real provider _entry:337-357. Unmatched statements, including _BudgetCursor's timeout set_config statements, delegate unchanged. The wrapper records entry, an actual psycopg.errors.LockNotAvailable and its SQLSTATE, or successful raw return. It manufactures no exception or acquisition. Cursor context entry/exit, fetch/description/close and connection transaction/autocommit/info calls used by these paths delegate to the real objects.

Each refusal now requires exactly ['entered',('lock_refused','55P03')] and requires _schema_owner not called. Production _entry takes that exclusive fence before schema, retained traffic guard, local key state and intent persistence. Thus a later SQLite-window or admission failure cannot supply the accepted observed cause. Both failed and successful rotations use the existing Budget.start policy and the same precomputed future instant. This resolves the original5596 F1 causal objection, separately from5604 F1's lost timing predicate.

After releasing the shared fence, each test explicitly reconciles the worker, then performs full real rotation. The successful observation must contain two acquisitions: the mutation transaction and committed-readback _confirm transaction. State revision and the request-level next API admission are checked. The request-level observer runs after actual api._pg inside the real local read window; its successful discover and unchanged key journal assertions survive. Runtime driver adaptation, actual55P03 behavior, scheduling and timeout outcomes remain unqualified.

## What the recovery extension gets right

The mismatch is a real PGcreated_at mutation for the actual installed key. observe_comparison calls the original api._pg, records the actual SQLite query_only and transaction state after it returns, and returns its unchanged value. No error is injected. The test requires exactly [((1,),True)], then query_onlyOFF, no SQLite transaction, PGIDLE and the selected search_path. Journal and tampered PG inventory must remain unchanged after refusal.

The actual provider admit_command:296-324 compares the real public PG inventory to the committed local snapshot inside its read-only _transaction. That transaction:175-197 rolls back failures, clears its progress handler and resets query_only before releasing the mutex. CommandService._attempt:564-608 owns the outer PG transaction and preserves the same request Budget; a failing admission aborts before command work. The retained traffic guard was read directly, not assumed from its name.

After explicitly restoring the exact original timestamp, the test checks full original inventory and calls prepared(card()) through the same injected CommandService/API owner and class connection. The borrowed call/prepared/card helpers and actual _point/_prepare joins were read: this is genuine command preparation through fresh admission and a key lease, not a fabricated prepared result. There is no reopen, reconciliation or admission repair in this source path. Successful command preparation and unchanged key journal/PG inventory are useful same-handle recovery assertions. They do not cure F2's fixture guard gap or establish any runtime result.

## Static verification and scope

All requested pins match.5603 contains only the one candidate test file. Exact textual reconstruction of5599 SOURCE.patch,5603 SOURCE.patch and5603 CUMULATIVE-SOURCE.patch produces the corresponding actual target bytes. No subject patch was applied or executed.

Nonexecuting AST comparison shows exactly two changed existing methods from5595 to5599, only the cleanup method changed from5599 to5603, and one added observer helper. All51 other directly defined class methods are identical between5599 and5603. The entire module AST outside the three cumulative changed methods and added observer is identical to5595. Both fence methods and observer are unchanged between5599 and5603. The existing43 installation names survive:33 inherited plus10 later additions. Unchanged55 command and21 retention definitions give119 total, all UNRUN. No new timing threshold or production/config/schema/floor change is present; F1 records the removed timing assertion.

STATIC-VERIFICATION.json contains15 successful identity/structural checks. CAUSAL-AND-CLEANUP-REVIEW.json contains five successful causal-source checks and exact finding loci. Passing those structural checks is compatible with the two semantic findings; it is not a runtime pass.

READ-PROVENANCE.json distinguishes complete fresh current test/provider reads and complete brief/report/diff/manifest reads from selected unchanged command/retained/helper slices. Full unchanged implementation had been read first-hand under5597; that retained context is disclosed rather than represented as fresh complete5604 coverage. Prior5596 and5597 reports were expressly admitted antecedents, not current signatures. Current-read source spans and28 input identities are recorded. No unrelated held readiness packet or protected/hidden/sealed/founder/vault/credential content was read.

Fresh start2026-10-18 22:34:49 UTC;30minute deadline23:04:49; required handback22:59:49. Final timing is in TIMING.json. REPORT.md equals FINAL-TEXT.md; OUTPUT-HASHES.json pins the owned outputs.

STOP under the founder pause. After founder CONTINUE, root may adjudicate/correct F1/F2 and commission review of the exact replacement. No current source adoption, target firing,5607 work, publication, deployment or platform acceptance follows from this report.
