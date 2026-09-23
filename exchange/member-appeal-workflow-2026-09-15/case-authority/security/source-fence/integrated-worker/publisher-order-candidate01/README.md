# Publisher row-order cure: prepared, not executed

Root is maker. Prospective T2 source change, confined to exchange preparation.
The original v2 publisher and all executed baseline evidence remain unchanged.
The baseline's first six methods pass; its seventh shows actual ratifier
DeadlockDetected after publisher waits A, ratifier waits behind publisher on A,
and a separate B probe demonstrates the ratifier holds B. Independent outcome
review confirms those facts and complete cleanup.

Root cause: publication locks pending rows in clock/sequence order while the
ratifier locks overlapping source rows in UUID order. They can each hold one
row the other needs. Only fold_staging's selection changes: its materialized
locking read uses staging_id, then the outer query emits current locked values
in the existing created_at,staging_seq order. Chain-state serialization, tenant
filter, entire-batch transaction, per-row savepoints, actor/provenance checks,
receipt association and return shape stay unchanged. This creates no new
capability, policy, source-fence owner or schema.

Ratification identities are immutable under the current guard. Pending
non-ratification identities are not universally immutable; this cure makes no
claim about every maintenance order. The extra sort/materialization has a cost
that operational-volume qualification must measure; the previous implementation
already selected and held the whole pending batch in memory. No arbitrary batch
limit, skip-locked omission or retry that hides deadlock is introduced.

PostgreSQL documentation supports the mechanism, not a pass claim:
[consistent acquisition order](https://www.postgresql.org/docs/18/explicit-locking.html#LOCKING-DEADLOCKS)
and [locking reads, changed ordering values, and materialization](https://www.postgresql.org/docs/18/sql-select.html).
Actual qualification is still required. The latter explains why a locking
read may receive changed values after waiting while its earlier sort remains
stale; the separate outer sort preserves the required current clock order.

The same v3 test bytes are to run on old and candidate sources. The first six
method bodies stay exact. The seventh now observes either actual B-wait blocker
(publisher or ratifier), verifies the probe's real query and retains strict
no-database-error, final effects and canonical-chain assertions, adding exact
A,B publication order. It no longer labels the ratifier wait as necessarily A.
An eighth method holds a real clock/actor edit uncommitted, observes publication
waiting, commits it, and requires the current actor plus B,A clock order and
no duplicate publication. Original v2 tests and their RED remain preserved.

Full publisher receipt regressions, other writer orders, protected retention,
recovery/discharge, performance, whole heartbeat, canonical integration and
full oracle remain separate obligations. No landing follows this preparation.
The investigation skill's root-cause/test-before-fix method is applied here;
its global state, sync, telemetry and Git side effects are outside the current
exchange-only preparation boundary and are not run.

Review wording correction before execution: pg_blocking_pids reports an actual
blocking edge, including soft queue blockers; it is not alone proof that every
named PID holds the row lock. The shared schedule retains its exact assertions.
The saved image metadata identifies PostgreSQL18.6; the cited18 documentation
was checked for the same materialization, locking and ordering behavior.
