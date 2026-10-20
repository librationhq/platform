Saved original 5615 handback 2026-10-20T23:09:34.355169+05:30; private record.

# 5615 — independent cumulative installation-test review

**ACCEPT, bounded to the cumulative test correction in frozen 5611.** I completed the ordinary STATIC source review against 5603 immediately and 5595 cumulatively. The new separate timing witness restores the missing obligation, and the changed inventory witness now protects both fixture mutations and independently attempts both restorations while retaining failures. I found no supported new finding in this correction. This judgment supports root's disposition of 5604 F1/F2; it does not rewrite those reports, certify execution, or authorize source adoption or a firing.

T2, off-cliff, independent non-builder. I made none of 5595, 5599, 5603 or 5611. Only 5615 reports were written. This review used actual source, exact comparisons and reviewer-owned inert AST/byte operations. It did not import, evaluate, compile or execute target code, tests, helpers or scanners. No SQL/DB/Docker/native/process inspection, probe, signal, browser, provider, network, build, install, host, account, spending or public action occurred. No child, current sibling judgment, retry or fallback was used.

All execution holds and 5214 round 4 NOT_READY persist. The known 5609 construction and startup findings remain separate and unresolved by this test-only change. No 5610 provider substitution or 5600 startup-review expansion occurred.

## Exact subject and basis

W is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`.

The only candidate source is `5611/candidate/packages/spine/tests/test_command_installation.py`: 53,665 bytes; SHA256 `1fba73fbaff3d11a9dbd3056f27019ae9a5c9a939f6851384ba4fe6894aefd1f`.

The immediate 5603 file is 51,133 bytes; SHA256 `247ab391af8811788180561fcbc335a93a196b3dfc9af0d36e321ef37153f3d4`. The cumulative 5595 file is 46,759 bytes; SHA256 `8d7be8e6a58fba231d4467c4a5b95e03b03a311180701887568c87bf8ec92683`. The intermediate 5599 identity was also verified. Both supplied patches exactly equal independently generated textual differences of their declared actual source files; no patch was applied.

The brief, maker report, manifest, immediate and cumulative patches, complete current test source, admitted 5604 findings and 5596 causal finding were read. The maker report is a claim examined here, not a signature borrowed for this judgment. The unchanged production basis remains:

- 5595 `command_installation_fixture.py`: SHA256 `7ec3dbf4f39765cbaa81646ed7c6485c522a3c5f1b1a72d09d4648472567a7fe`.
- 5595 `commands.py`: SHA256 `7c394e63a098007781f3e4883fb31af08862b3d67ed511ef5a94b069c51007be`.
- 5587 `command_retained_fixture.py`: SHA256 `b4084074eb1da28cc1f51665d9d9133bb7d829639183c76a2f253c54ef35d429`.

INPUT-IDENTITIES.json contains 23 input identities, with all 20 supplied expected full-file hashes matched. The supplied door, START_HERE and Codex adapter were read, and the whole current objective was retained and freshly read. The Card was read and independently hashed using the bytes strictly between its literal comment markers, including the immediate newline: 3,212 bytes, SHA256 `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`. Opaque Vision bytes matched SHA256 `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`. These are identity checks, not acceptance.

## Causal lock witnesses remain credible prospective checks

Current test lines 309–333 and 764–790, and the observer at 792–812, are byte-identical to 5603. Each uses an actual independent psycopg connection, real rotation dispatch and the existing default Budget.start policy. They require an exact observed entry followed by actual LockNotAvailable with SQLSTATE 55P03, and require the wrapped real `_schema_owner` not to have been called.

The observer matches the complete tenant-bound exclusive-fence statement used by production `_entry`. It calls the underlying raw cursor's execute and observes its real return or real exception. It manufactures neither an error nor a successful acquisition. Unmatched statements, including the budget adapter's timeout configuration, delegate to the raw cursor unchanged. The cursor and connection attributes and context operations used by the inspected paths also delegate. Comparing the actual strings and joins matters: a generic sanitized ServiceUnavailable alone would still be insufficient.

Actual production ordering establishes the intended distinction. `commands.py` Budget/_BudgetCursor at 371–406 reapplies the lesser of policy and remaining time before each statement. The retained TC-DB policy is 1000/4000/5000 milliseconds. Provider `_entry` at 337–357 takes the exclusive control fence before schema checks. Local key-state, retained guarding and intent persistence occur later. Therefore a subsequent local-store refusal cannot supply the required raw exclusive-fence observation.

After the shared fence is released, each default-budget witness explicitly reconciles the same worker, then requires real successful rotation and two acquired observations. The two acquisitions correspond to the mutation transaction and `_confirm`'s separate committed-readback transaction. Reconciliation is meaningful here because the real failed-rotation exception path clears `_admitted`. It does not manufacture the refusal or bypass an outstanding shared fence.

The request-level case is reached from the real API comparison callback after the real `_pg` read, within the provider's read-only local transaction and the request's shared PostgreSQL fence. It preserves successful discover and unchanged key-journal checks, then requires successful rotation and another successful API discover after release. This supports resolution of the original 5596 generic-refusal causality concern. It remains prospective: actual driver behavior, lock contention, SQLSTATE and success outcomes have not been observed in this review.

## 5604 F1: the earlier timing obligation is restored separately

The added test at 335–357 retains the original 30ms Budget input and the exact earlier predicate `self.assertLess(time.monotonic()-started,1.0)`. A fresh fixture and real independent connection hold the shared PostgreSQL fence. The actual rotation path must refuse and return within that inherited bound. The future timestamp is prepared before timing starts. After releasing the fence, the original unchanged-inventory check, explicit reconciliation, successful real rotation and revision check remain.

This test expressly calls itself a timing witness. It does not claim that its short-budget ServiceUnavailable necessarily came from the exclusive SQL statement; budget exhaustion could precede it. The unchanged default-budget tests establish the stronger prospective cause requirement separately. No less-than-one-second predicate has been attached to the normal 1000ms lock timeout, and no new acceptance threshold is invented.

I independently verified the old elapsed predicate and the 30ms expression in the original source and in the added method. This restores the obligation identified by 5604 F1 without weakening the now-specific lock-cause checks.

## 5604 F2: cleanup covers setup and preserves failures

The corrected method at 634–688 obtains the original inventory and original search_path before mutations. Its restoration guard begins at 641, before the session search_path change at 643, the timestamp change at 644, and all subsequent inventory reads and observer setup. A failure in either mutation or an intervening read now reaches cleanup.

The main witness body remains meaningful. It uses the same injected API owner and class PostgreSQL connection, calls the original `_pg`, and records actual SQLite query_only and transaction state. The required observation is exactly `[((1,), True)]`. Refusal must leave no local transaction, restore query_only to OFF, leave PostgreSQL IDLE, preserve the selected path and leave both key journal and deliberately altered PG inventory unchanged.

It then explicitly restores the fixture's exact original timestamp and checks full original inventory before calling `prepared(card())`. This fixture correction is after the refusal and no-repair assertions. There is no reopen, lifecycle reconciliation, fake prepared response or admission-side repair in this method.

I traced the actual helpers and production path: `command_owner` installs the same owner in CommandService; borrowed call/prepared/card helpers use `self.conn`; handle/_attempt establishes a new real request transaction and calls admission; `_point` reaches `_prepare` for the new card; `_prepare` captures sources, takes a real current-key lease and writes command/binding/event/slot state before returning its prepared result. The provider compares the actual PG inventory with the committed local snapshot in its read-only transaction. The retained traffic guard and its transaction were also inspected. This is a useful prospective same-owner, same-connection recovery check, rather than an assertion on a constructed result.

The two cleanup operations are separate try blocks with separate cursors. An error restoring the timestamp is appended to a collection and does not skip the later original-path restoration attempt. An error from that second attempt is also retained. Neither successful cleanup nor a successful positive control erases an earlier assertion failure.

The exception handling has the required source behavior:

- If the witness fails and cleanup succeeds, its saved BaseException is re-raised unchanged.
- If the witness and cleanup both fail, the explicit BaseExceptionGroup contains the original failure first and every collected cleanup failure afterward.
- If only cleanup fails, the explicit group contains the cleanup failures.
- The primary exception is saved in a distinct variable before leaving its except block. Python's clearing of the except target does not clear that saved reference. `from None` suppresses the redundant implicit chain; the primary exception remains an explicit group member with its traceback.

The group may be an ExceptionGroup when all its members are ordinary Exceptions; BaseException members remain representable by BaseExceptionGroup. The admitted CI workflow selects Python 3.12 at line 53, which supports this construct. No interpreter was probed and no target was run to establish these statements.

This source does not promise restoration through a dead or unusable connection. It makes both attempts and exposes the failures; it does not reopen the connection or pretend restoration succeeded. It also does not establish process-wide interruption or test-runner cancellation behavior. The narrow judgment concerns preserving primary and cleanup failures in this witness.

These changes address 5604 F2's two specific gaps: mutations outside the guard and one cleanup failure preventing the other restoration attempt. The production BaseException construction gap already recorded in 5609 is not changed by catching BaseException in this test's cleanup.

## Preservation, coverage and verification limits

Reviewer-owned STATIC-VERIFICATION.json records 23 passing structural checks. Those checks establish source identity, exact patch reconstruction, inert parsing, unchanged boundaries and the explicit test census. They are not 23 behavioral test passes.

Against 5603, exactly one existing directly defined method changes: the inventory-refusal witness. All 51 other directly defined methods remain identical, and exactly one timing method is added. No prior method or test name is removed. Every immediate-basis assertion AST remains with its multiplicity. The old refusal/positive-control body is a contiguous unchanged AST sequence inside the new restoration guard.

Against 5595, exactly three existing methods change: the direct-fence test, changed-inventory test and request-fence test. The observer and timing method are the only additions. The entire remaining module AST is unchanged, including imports, class declarations and existing helper aliases. Thus there is no newly added broad test mirror or alias used to evade the method comparison. The cumulative request-observer label becomes more precise; it is backed by the added raw error requirement, not treated as proof by itself. The original elapsed assertion is preserved in the separate timing scenario described above.

TEST-CENSUS.json enumerates 44 installation, 55 unchanged command and 21 unchanged retention definitions: 120 directly defined test_ methods in module-level classes, **all UNRUN**. This is neither discovery output nor 120 passing tests, durable-provider acceptance cases or integrated coverage. Existing imported helper/class arrangements were inspected; no new alias changes that census.

READ-PROVENANCE.json separates complete current test/report/diff reads, actual fresh production/helper slices, whole-file hash/AST operations, and retained first-hand context from earlier reviews. This review covers the entire cumulative test correction and its relevant actual joins. It is not a fresh complete production audit, a startup/restore successor review, or a review of new 5610 ownership. Physical crash durability, separate-process behavior, actual PostgreSQL/SQLite timing, faulted-cleanup behavior, test-runner presentation of exception groups and comprehensive acceptance remain unestablished.

No protected, hidden, sealed, founder, DOSSIER, ANSWERS, sheets, .env, vault or prompt content was accessed. The supplied AGENTS text and the narrower STATIC assignment govern here; the generic door's target instruments were not run.

## Handback and explicit stop

Fresh start: 2026-10-20 17:29:11 UTC. Allocation deadline: 17:59:11 UTC. Mandatory handback: 17:54:11 UTC. TIMING.json records actual completion. REPORT.md and FINAL-TEXT.md are identical; OUTPUT-HASHES.json pins the authored outputs except itself.

Root may verify these originals and adjudicate the supported resolution of 5604 F1/F2 on this exact cumulative test successor. The independent production findings and execution-readiness prerequisites remain on their own paths. No receipt, source adoption, public act, runtime firing or acceptance follows automatically from this report.

**STOP at this handback. No further source/review/execution work or automatic continuation is armed.**
