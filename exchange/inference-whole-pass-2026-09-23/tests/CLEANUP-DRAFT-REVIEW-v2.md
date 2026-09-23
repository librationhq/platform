# Independent cleanup draft additions review v2 — 2026-09-23

Reviewer: `/root/whole_pass_independent_review`; maker of none of the tests or product sources. T0, off-cliff, report-only. I performed source inspection only, with no target imports, SQL, tests or runtime probes and no product/test edits. The previous draft review remains preserved.

The requested draft initially had SHA-256 `ccd773f76d989b2b989b8dfb1c02cd001964893bcf22e511d4876d51a4ec27c8`. The root made the narrow timeout correction described below during this inspection. The reviewed current `test_whole_cleanup.py` is SHA-256 `98021cff2c191ef7eb7a5a5b49f005882a1f3f86bab09a1b8075445fe5106172`.

**Assessment: no remaining concrete source defect found in the two added discriminators after that correction.** The file now has five directly declared test methods, including the shutdown method's two subcases. `METHODS` remains empty and `load_tests` refuses execution. This is not an executable-selection review, a runtime pass, or certification of the complete F2 suite.

## Prior timing concern is corrected

The ready-child test now captures the actual `_finish_durable_thread` deadline argument and checks return against that absolute deadline, with the declared tolerance/overrun allowance. It still reports call duration separately. The previous 4.9-second minimum measured only inside the helper is gone. This addresses the P2 timing concern from the earlier draft review without changing the product clock.

## Active-owner exclusion uses a real independent caller

`test_concurrent_reconciliation_cannot_take_an_active_pass_owner` runs the actual pass in a separate test-owned thread. Its profile callback only holds actual U1 target entry and observes successful launch acknowledgment. Reconciliation runs normally on the main test thread, outside every instrumentation callback, while the caller still owns the active runtime.

The existing profile guard therefore covers the reconciliation call. Before/after snapshots bind the active flag, retained receipt keys, round identities and slot identities/attempt IDs. The test requires an immediate single `runtime_busy` response, no request while the child is held, and unchanged owner snapshot. It then releases the real child, waits for the test-owned caller, checks its actual result and requires the full seven called stages plus empty final recovery ownership.

The connection created by fixture setup is handed to one test-owned pass caller; the main thread's concurrent reconciliation uses the separate persistence-connection path and should return before opening it. The main thread does not concurrently issue statements on the pass caller's connection. The callback no longer calls product reconciliation while profiling is suspended. Exceptions from the caller are retained and raised by the main test. The bounded hold's result is asserted, so an expired hold cannot be reported as successful exclusion evidence.

This meaningfully tests the active-owner barrier that was absent from the prior three cases. It is not a claim that every possible partial-round mutation has independently been raced.

## Shutdown case uses the actual owned connection and permission failure

The shutdown discriminator runs actual `worker.run_forever(..., once=True)` in a test-owned caller. It uses the real `_STOPPING` fixture state so the actual beat skips its eight work organs while retaining its normal last-beat path. The profile guard separately refuses every work organ; the broader fold, outward-provider and legacy-path guards remain active. This intentionally qualifies a stopped-worker cleanup path, not an ordinary full beat.

The `_connect` return observer captures and temporarily holds the actual connection before assignment into `run_forever`. During that exclusive handoff interval, main enters the real `_card_lease` and changes only the disposable database's PUBLIC execute privilege on the exact `pg_catalog.pg_advisory_unlock(bigint)` function. It requires loss of the caller's actual execute privilege, the real `42501` exception, and retention of that exact open connection as the runtime's unresolved lease owner.

The test records the function's semantic ACL before the fault and compares it after granting PUBLIC execute back, before releasing the worker. A `finally` attempts the same restoration when the body fails. After worker cleanup, it again requires the original semantic ACL. `_STOPPING` is restored in an outer `finally`. These fixtures must remain restricted to the separately reviewed disposable database; the test source is not permission to change a host or production database.

After release, worker shutdown performs actual reconciliation and closes its own connection. The test requires that connection closed, the retained lease cleared, no fixture-assisted connection closure on a qualifying run, and independent successful acquisition/release of the card lock from another connection. It also checks unchanged terminal and provider-health rows.

The successful subcase requires a fresh empty post-close pending tuple and the actual returned output object. The failure subcase injects one explicit `ValueError` at entry to the fresh post-close status read, within the worker's protected caller region. It requires the identical exception object, unavailable pending status and the safe shutdown-status diagnostic. The profile callback captures the worker's real local output even on unwind; no connection, return value or status result is substituted. Exactly one fresh post-close read is required.

## Handoff timeout defect found and corrected during inspection

The initially supplied draft recorded `release.wait(15)` and resumed the worker even when that wait returned false. Main could still be using the same connection or restoring its ACL. A later failed hold assertion would make the test red, but would not prevent that unintended concurrent connection use.

The current observer records the wait outcome and raises a declared `RuntimeError` on timeout before the connection return is delivered to `run_forever`. The worker therefore cannot continue its beat using that handed-off connection. Main restores permissions, releases the event, waits for and joins the exact caller, and only then closes an actual leftover connection if necessary. A qualifying run requires `holds == [True]` and an empty fixture-closure record, so the failure cleanup cannot impersonate successful product closure. The correction is confined to fixture lifecycle control.

## Evidence still owed

These additions do not execute or qualify the earlier three cases, the complete worker lifecycle, or the full whole pass. Remaining F2/control obligations include interruption between multiple submissions and collection checkpoints; outstanding real transport during interruption; ordinary start failure versus ambiguous start; first-control precedence with a second control during gate opening, final landing or shutdown diagnostics; and finite progress through persistent ordinary cleanup/card-persistence failure. Lease-release failure while an original process control is already unwinding is distinct from the ordinary `42501` case here and remains separate evidence.

The current tests also do not establish failed connection closure, a failure in the logging handler itself, or all receipt/termination failures combined with a new late-child control. F1 exact-identity unknown-COMMIT recovery, whole-pass admission/conclusion/source/qualification behavior and the wider regression selection retain their own evidence requirements.

Review and bind the complete finite execution instrument, fixtures and exact test identities before execution. Actual failures must remain failures; this source inspection supplies no runtime pass or landing approval.

**Five draft methods inspected at source level; execution and complete cleanup qualification remain unestablished.**
