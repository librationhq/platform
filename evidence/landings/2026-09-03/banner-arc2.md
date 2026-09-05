> **⟢ 2026-09-02 · ARC 2 OF THE BACK HALF LANDED — A RECORDED `in_progress`
> ADVANCES THE RESOLVE AXIS.** `resolve_start` (§5.9's second transition,
> acknowledged → in_progress) gained its production callers, merged as PR #84
> (`4b34610`) after gate GREEN, CI GREEN, and an independent door with
> concurrent-caller probes (11 interleavings, no deadlock; card → work_orders
> lock order everywhere). Canon makes the work-order projection drive the
> resolve track ("their record wins on status"); before this the store recorded
> the foreign status and never moved the card. **TWO CALLERS, ONE LOCK RULE:**
> `workorder/store.py::record_poll` fires it in the same transaction as the
> `workorder.status_changed` seal, card lock FOR UPDATE first; and
> `assign/store.py::acknowledge` fires it after `resolve_ack` iff the live work
> order already reads `status_synced` — the status-first ordering, driven, because
> the status event never re-fires (a merely-`linked` order does not count; no
> status was recorded — the door judged that the right reading of canon).
> **REACH, SAID PLAINLY: BOTH EDGES ARE UNFED UNTIL PHASE 2'S TRACKER** —
> `record_poll` has ZERO production callers, and the ack path (behind
> `POST …/acknowledge`) fires `resolve_start` only on a `status_synced` row,
> which nothing in production creates today. Live in the code canon names; fed
> by nothing yet. The arc-1 CAS-miss sentence is restored byte-for-byte for
> legacy callers (door's 16-scenario probe: arc 2 adds 0 write diffs and restores
> 3 messages; the one PRE→NEW write diff is arc 1's landed INTERNAL branch on a
> base-only call no production site makes; the arc-1 banner's "byte-equivalent"
> was write-equivalent). **CORRECTED ON THE RECORD, AND THE ERROR IS THE
> ORCHESTRATOR'S:** `work_orders.foreign_status` does not exist — 0048's header
> credits it to 0040, 0049 names that credit wrong, and the arc-2 brief relayed
> 0048 as fact; the maker verified against the schema. Class: relayed without
> re-deriving. F-007's stuck state is unchanged by this arc. **DOCKETED FOR ARC
> 3:** `statespec/model.py`'s `INTERNAL_ACTIONS` comment "(out of scope)" is stale
> for `resolve_ack`/`resolve_start` — strike-and-amend it in the arc that next
> touches the statespec. **NEXT: ARC 3 `resolve_work_done` (in_progress →
> work_done)** — canon: "a CMMS `closed` advances the track to `work_done` only";
> same projection path; determine first whether a foreign `closed` arriving at
> `acknowledged` walks through `in_progress` or is left (a small fork if canon is
> silent). The ⟢ 2026-09-02 arc-1 banner below stands; this supersedes it as the
> pointer.
