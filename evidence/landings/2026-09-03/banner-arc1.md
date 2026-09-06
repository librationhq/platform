> **⟢ 2026-09-02 · ARC 1 OF THE BACK HALF LANDED — A CARD'S RESOLVE AXIS MOVES
> FOR THE FIRST TIME.** `resolve_ack` (§5.9's opening transition, owner_assigned →
> acknowledged) gained its first production caller: `assign/store.py::acknowledge`
> now takes the card lock ONCE, FOR UPDATE, first, and in the same transaction as
> the row CAS, the clock, and the `assign.acknowledged` seal fires
> `commit_action("resolve_ack")` iff the card is `('active','owner_assigned')`.
> Merged as PR #82 (`fc5d53b`) after gate GREEN, CI GREEN, and two door
> passes. **THE DOOR EARNED ITS COST:** the first draft locked FOR SHARE then
> upgraded — a lock-order inversion the door drove to `DeadlockDetected` against
> every concurrent sibling act with the assignee's own acknowledgment as the
> victim, invisible to every unit test; the door's own cure (take the lock once,
> strongest, first) was driven before it was prescribed, and every interleaving
> now matches HEAD with deadlocks empty. The engine (`route/apply.py`) widened by
> one opt-in axis, legacy callers byte-equivalent (driven: 0 diffs / 15
> scenarios). **F-007 OPENED ON HIS DESK** (`FORKS.md`): does a proxy
> acknowledgment (`acknowledge_on_behalf`, the dispatcher's own act per 0122)
> open the resolve track? Driven consequence under this build: after an
> on-behalf close the card is STUCK — row `assignee_acknowledged`, tuple
> `owner_assigned`, second-assign/reassign/owner-ack all refused, the row's clock
> stopped. Both options priced; the build takes neither. **DOCKETED FOR ARC 2:**
> the CAS-miss 409 detail now renders `('triaged', None)` in a human sentence
> (cosmetic; 2 of 15 legacy messages) — polish when `resolve_start` exercises the
> same path. **NEXT: ARC 2 `resolve_start` (acknowledged → in_progress)**, one
> doored arc, never batched. The ⟢ 2026-09-01 banner below stands; this
> supersedes it as the pointer.
