# Draft factory entry — prospective source change

T0/off-cliff exchange preparation. The source adds one admission call after the
existing urgency validation and before the first assessment read, lineage lock,
seal or audience foreign-key write. The captured compose hook is later in this
call chain and cannot supply that ordering on its own. Empty-audience assessment
also enters the fence; it is a real source-dependent seal even without a notice.

The selected source-fence helper requires an actual caller-owned READ COMMITTED
tenant transaction and explicitly bootstrapped fence row. The caller must enter
this path before conflicting identity/source/lineage locks; a prior shared source
mode refuses an upgrade. Repeated exclusive entry reacquires the actual lock.
This is transaction ordering, not actor or case permission.

The unchanged historical F6 comment below the hook describes the old autocommit
path's separate commits. In this prospective composition, the caller owns the
commit: inner writer transactions are savepoints. This function adds neither a
whole-function savepoint nor an independent commit, and does not promise atomic
rollback if a caller catches an exception and subsequently commits its own unit.
Callers must deliberately choose and verify their unit boundary. The captured
helper refuses an unowned connection before the assessment can write.

All AST nodes other than the import and entry call are unchanged, including
argument refusals, source selection, no-impact result, drafting and return shape.
Original source is preserved. No imports, SQL or tests were executed.

Two concrete canonical worker callers remain to adapt: worker._understand and
worker._route_ratified. This capture does not modify or qualify them, wrap a model
or provider loop, complete draft retry/recovery, implement doubt expansion, change
thresholds, or establish runtime/deployment/landing acceptance. The instruction
fixture may select this capture only through explicit reviewed bindings; an early
fixture fence by itself never establishes production caller completion.
