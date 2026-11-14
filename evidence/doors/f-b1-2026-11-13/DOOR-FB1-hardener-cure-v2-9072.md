*Saved verbatim from the report of door 9072 on F-B1; nothing below this line is added or removed.*

# Unit9007 hardener V2 — independent source review9072

Signed 2026-11-12, reviewer9072, requested Sol/high; served identity/effort unexposed. **SOURCE-CLEAR in the assigned restore/capacity/repeat/rollback vantage; no supported material source defect found. Runtime SAFE and acceptance remain withheld.** This is independent of maker9088 and checker9071. I did not author or execute the cure.

## Exact scope and observed failure

Whole maker REPORT.md (`5c5f4379eff144a62cdc3f49d57aa9efd19afe164b24504d4b534057e2aa4677`), whole V1-to-V2.diff (`5a83e86dbbd90e3322ccd9c53c88e7df1e9c1ce138716e9bb333aa5e878eb069`), both SQL snapshots and actual live0135 were read. Live SQL and snapshot both match `8ce5ae87d6fb91592fd434aa3af41a58a9c258c6889423dff0aaca4834968c61` before/after review; cmp confirms byte equality. Preserved V1 matches failed-source pin `2a4ad2f55650a5fbc85bb350e7ac6f8da11f6232806252ddc4e47a9a4f86c30f`. Unchanged restore/capacity witness remains `d222bdb001572bf586229e8aa57c7182299ec6a553b9f668f277a7f98e242c95` before/after. Owned clone is platform-f-9007-bootstrap-ri, base ba43394. This supersedes only0135's prior source pin; earlier consumer/boundary/tenant reviews retain their stated applicability and limits.

I read the relevant actual raw failure/context excerpts from the previously hash-verified hardener-312-v1 log (`a939c1eafa6ef8b7b9339d61af5a6676b9493d95a142098bee8d3a3e5e68d445`). Both explicit hardener calls failed with StatementTooComplex / stack depth2048kB: restore pending472 at1.443754s; capacity pending256 at1.675999125s. These were not120s timeouts. V2 has no execution result in this review; the separate tenant ordering failure is neither reclassified nor cured by this SQL.

## Grouping and recovery reasoning

The selected predicate and exact trigger/relation/name/constraint/function/internal/tenant recheck remain. Ordered relation/trigger OIDs make each relation contiguous. Only rows rechecked currently non-A append a fixed ENABLE ALWAYS TRIGGER action with its catalog name quoted via pg_catalog.format('%I',...). The final outer format quotes schema/table; its %s receives only this constructed action list. There is no caller SQL/action text, role/GUC bypass, event disable or new privilege.

On a relation transition, the previous nonempty group executes **before** the next buffered row is rechecked. Nested callback work can therefore harden later groups, and the resumed outer cursor observes their current A state and skips them. Moving that recheck before flush would have reused stale state; this candidate avoids that error. All actions for the prior relation are accumulated without intervening DDL, then issued as one command. The existing ddl_command_end callback remains installed and active; grouping deliberately changes its observation from each individual trigger to the completed relation command.

Initial null relation identity correctly starts the first group without executing anything. Zero selected rows leave actions empty. Buffered rows already A after nested work produce no actions. A single relation, or the final relation, is handled by the explicit post-loop nonempty flush; no empty ALTER is issued. A repeated invocation on a drained stable set is a no-op by the same zero-row path. Missing/replaced buffered identity still raises, rather than treating absence as A. These are source-path conclusions, not executed branch coverage.

No exception handler suppresses failure. A failed grouped ALTER or its callback propagates to the caller's statement/transaction. The migration still encloses replacement, explicit hardening and its ledger insertion in BEGIN/COMMIT; a failed migration cannot honestly commit that ledger row. Existing rollback-only capacity/tenant fixtures retain their transactions. Source reasoning about transactional rollback is not a captured fault/recovery result for a partially failing new batch; unchanged full-module cleanup and actual failures must still be observed.

## Material limits and acceptance

Grouping reduces commands for a finite stable backlog to pending relations, while retaining recursive callback nesting. It does not establish a stack, scan, lock, memory or time bound. The64-child capacity fixture includes the shared cards parent, so roughly65 relation groups is a source inference; the restore's actual pending-relation count and V2 depth are unmeasured. Arbitrarily larger relation counts may still exhaust stack; repeated scans remain. Do not raise120s/stack limits, reduce256/472 load, disable the callback or weaken assertions to claim clearance.

Identity observations are not a concurrency fence. Batching lengthens the interval between an early row's check and name-addressed ALTER. Concurrent rename/drop/recreate, partitions and other event-trigger behavior remain outside the stable ordinary-owner argument. An extra callback expecting intermediate per-trigger states now sees grouped completion. This callback-granularity change is material and disclosed, rather than an equivalence claim for arbitrary external DDL code.

The unchanged d222 module retains real256-trigger construction with origin restored before the call, full derived census/cardinality/posture checks, actual dump/reload, ledger/schema/data equality, explicit restored hardening and named replica-negative/positive controls. Its actual rerun under unchanged bounds must close the failed472/256 cases. Existing all-A callback paths, ordinary new-FK hardening, shadows/operator defenses, full repeat and rollback/cleanup must remain meaningful; a release repeat that skips an applied migration alone does not prove a hardener invocation's idempotence. Full applicable both-interpreter execution and the remaining shared-consumer/mutation/packaging obligations are still owed.

No tests/imports/compilation/builds, DB/Docker/process/resource operations, product edits, commits or release by9072. Only offline source/evidence reads, hashes/comparison and this report write occurred. Source-clear supplies no runtime, permanent-adoption, performance or authority conclusion.
