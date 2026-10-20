Saved original 5611 handback 2026-10-20T22:58:50.203754+05:30; private record.

# 5611 — maker correction for the two supported installation-test findings

The one-path private source successor is prepared. It restores the inherited short-budget timing witness separately from the existing lock-cause witnesses, and guards both fixture mutations with independent, failure-preserving cleanup. This is a MAKER handback, not an independent source verdict. Fresh independent review of these exact bytes remains owed. All execution holds and5214r4 NOT_READY persist.

T2, off-cliff, STATIC, under the registered5611 brief and founder CONTINUE relayed by root. Only5611 was written. No production source, configuration, schema, floor, older package or report was edited. No source adoption, receipt, commit, push, publication or merge occurred. No target import, evaluation, compile, test, helper, scanner, SQL/DB/Docker/native/process inspection/probe/signal/browser/provider/network/build/install/host/account/spend action occurred. No retry, fallback, child or sibling current review.5607 was not started.

## Exact source and supplied changes

W=/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16.

The only candidate is5611/candidate/packages/spine/tests/test_command_installation.py:53665bytes; SHA256:1fba73fbaff3d11a9dbd3056f27019ae9a5c9a939f6851384ba4fe6894aefd1f.

Immediate5603 basis:51133bytes; SHA256:247ab391af8811788180561fcbc335a93a196b3dfc9af0d36e321ef37153f3d4. Cumulative5595 basis:46759bytes; SHA256:8d7be8e6a58fba231d4467c4a5b95e03b03a311180701887568c87bf8ec92683. SOURCE.patch is the exact5603 delta; CUMULATIVE-SOURCE.patch is the complete5595 delta. Both reconstruct the candidate bytes by inert textual comparison. SOURCE-MANIFEST.json pins the single path; OUTPUT-HASHES.json pins every authored output except itself.

The supported5604 report was read whole and matched SHA256:66b96105a0eda4ca9d8172c3f9131eb7ecaad10cad1c08d6058c80bfcce2b87f. It remains unchanged. Its two P2 findings motivated this correction; it is not a signature on5611.

## F1: timing and lock causality remain separate

The existing default-budget direct-fence test at309-333, request-admission fence test at764-790 and raw observation helper at792-812 are byte-for-byte identical to5603. Their actual raw SELECT observation, real LockNotAvailable/55P03 requirement, absence-of-schema-work check, unchanged-state assertions and post-release successful rotation remain intact. Each causal refusal/success pair retains Budget.start. No less-than-one-second predicate was imposed on the existing1000ms default lock timeout.

The new separate test at335-357 uses a fresh test fixture and real independent psycopg connection. It holds the real shared PostgreSQL fence, calls the real rotation adapter with Budget(time.monotonic()+0.03), expects ServiceUnavailable, and restores the exact original elapsed predicate self.assertLess(time.monotonic()-started,1.0). The future timestamp is prepared before the timed interval. There is no fabricated error, simulated adapter or injected timeout.

The short-budget refusal is explicitly a prompt-return witness, not independent proof that PostgreSQL's exclusive fence caused the refusal. The unchanged default-budget witnesses carry that causal requirement. Keeping it in a separate method also avoids sharing its failed-rotation admission state with the default-budget pair. The new method retains the earlier post-refusal inventory check, explicit reconciliation after releasing the shared fence, actual successful rotation and final inventory revision check. The30ms input and elapsed<1s assertion restore an inherited obligation; they are not new acceptance thresholds.

The unchanged production Budget and _BudgetCursor were read directly: remaining time is recomputed before each statement and actual lock/statement timeout settings use the lesser of policy and remaining budget. The provider takes the exclusive control fence before schema work, retained guarding or local inventory checks; a failed rotation clears its admission digest, so the retained post-release explicit reconciliation remains necessary. These are source observations. Actual scheduling, PostgreSQL error behavior, wall time and successful rotation remain UNRUN.

## F2: cleanup owns both mutations and preserves failures

The changed inventory witness at634-688 first obtains the original inventory and search_path without changing them. Its try now begins before the first search_path mutation and before the timestamp mutation. The subsequent journal/inventory reads and observer setup are inside that guard. Failure in either mutation or an intervening read therefore reaches cleanup.

The actual refusal, query_only/transaction-state assertions, unchanged-state checks, exact fixture timestamp correction and successful prepare through the same real API owner and PostgreSQL connection are unchanged at AST level. They run before final cleanup. There is no reopen, lifecycle reconciliation or admission-side repair inserted into this witness. The real comparison still calls the original provider _pg inside the read-only SQLite transaction; the real prepare still reaches CommandService, its budgeted PostgreSQL transaction, installation admission, actual key lease and command insertion.

The finally has two separate try/except blocks and separate cursors: timestamp restoration first, search_path restoration second. A timestamp cleanup error is collected instead of preventing the second attempt. Both cleanup errors are retained. The main body's BaseException is saved and immediately re-raised; if cleanup succeeds, that original exception propagates unchanged. If cleanup fails, a BaseExceptionGroup contains the original failure, when present, followed by all cleanup failures. When only cleanup fails, the group contains those failures. Nothing converts a failed assertion or cleanup into success. The retained exceptions carry their tracebacks; suppressing the redundant implicit chain does not remove the original exception from the explicit group.

This deliberately catches BaseException only around the test's failure recording and restoration attempts, so interruption is not silently lost. It adds no shared abstraction or dependency. The admitted local CI workflow declares Python3.12, which supports the exception-group construct; no runtime/version configuration is changed or qualified here. If a connection is unusable, restoration may still fail. Both attempts and errors remain visible; this source cannot promise successful cleanup of a broken connection. Runtime exception behavior and cleanup fault schedules remain unrun.

## Fresh maker checks and honest census

STATIC-CHECKS.json records21 passing, nonexecuting structural checks. They establish identity, syntax parsing, exact textual patch reconstruction and the narrow change boundary. They do not execute target behavior and are not independent acceptance.

Only one existing method changes from5603: the changed-PG-inventory witness. All51 other directly defined methods are unchanged. One timing test is added; no method or prior test name is removed. Every5603 assertion AST is retained with its multiplicity. The refusal-and-positive-control body of the cleanup witness is unchanged at AST level. The whole module outside the permitted changed/added methods matches the immediate basis; cumulative comparison against5595 also preserves everything outside its three earlier changed methods and the observer/timing additions.

TEST-CENSUS.json records44 installation test methods,55 unchanged command test methods and21 unchanged retention test methods:120 definitions, all UNRUN. The installation count is43 inherited plus one restored timing witness. This is not120 durable-provider acceptance cases, executions, passes or integrated coverage. Actual adapter timing, cleanup recovery, physical crashes, separate processes, restart durability and full platform acceptance are not established by this package.

## Provenance, limits and handback

INPUT-IDENTITIES.json records16 exact files, including nine requested/inherited expected hashes that matched. READ-PROVENANCE.json distinguishes complete brief/report/manifest/diff/objective reads, selected fresh production/helper slices and whole-file hash/AST operations. Prior5597/5604 complete reads remain inherited context rather than newly claimed whole-file coverage. A truncated initial production output was reread in full for its selected spans. The absent pyproject.toml lookup is disclosed; the actual workflow version was read. No held readiness, protected/hidden/sealed/founder/DOSSIER/ANSWERS/sheets/.env/vault or prompt content was accessed.

The fresh marker-exclusive3212byte Card matched SHA256:e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a. The opaque24786byte Vision matched SHA256:512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21. The current objective was read before editing. These pins establish identity, not a runtime or independent source verdict.

Fresh start:2026-10-20 17:17:37 UTC. Allocation deadline:17:52:37 UTC. Required handback:17:47:37 UTC. Actual completion is in TIMING.json. REPORT.md equals FINAL-TEXT.md.

STOP at handback. Root must verify the original outputs and commission independent review of the cumulative successor. All runtime/NOT_READY holds remain; no firing or5607 work is armed. No separate supported issue was developed in this bounded maker correction. Any independent review finding must be adjudicated on its evidence; this maker record does not close5604 by self-signature.
