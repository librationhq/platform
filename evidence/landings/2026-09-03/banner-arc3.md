> **⟢ 2026-09-02 · ARC 3 OF THE BACK HALF LANDED — A RECORDED CLOSE FINISHES
> THE RESOLVE TRACK.** `resolve_work_done` (§5.9's third transition, in_progress →
> work_done) gained its production caller, merged as PR #86 (`bee235f`) after
> gate GREEN, CI GREEN, and an independent door. Canon names this edge outright —
> ARCHITECTURE.md:328-330, verbatim: *a CMMS `closed` advances the resolve track
> to `work_done` only — never to `verified_resolved`, §5.4* — and :327-328:
> *their record wins on work-order fields (status, assignee, close/cancel)*.
> **THE CALLER:** `workorder/store.py::record_poll`, in the same transaction as
> the `workorder.closed` seal, card lock FOR UPDATE first: a foreign `closed` at
> `('active','in_progress')` fires `resolve_work_done`; at `('active','acknowledged')`
> — a fast job closed between polls, no `in_progress` ever polled — it walks
> through `resolve_start` then `resolve_work_done` in that same transaction, both
> INTERNAL. **THE DOOR JUDGED THE WALK LAWFUL, NOT A FORK:** canon names the
> destination with no source-state qualifier; the model has no direct edge, so
> composing its own two edges is the only lawful path; §5.4:360's *each
> transition clocked and sealed* is met, for INTERNAL edges, by the surrounding
> seal's clock (the model's own ratified law), exactly as arc 2 landed; a separate
> clock would record an `in_progress` nobody observed. At `owner_assigned` or any
> non-active base the tuple is left alone, the projection closes, the lease
> releases. **NOT FIRED, DETERMINED (arc 3's maker, driven):** our own
> `close_work_order` — a `system_job` lease release admitted from `status_synced`
> for a CMMS that went quiet; the row cannot tell that close from a finished one
> (0042's `abandoned` marks only never-crossed releases; both rows read
> `('closed', false)`); the resolve track has no backward edge; zero production
> callers. **F-008 OPENED ON HIS DESK** (`FORKS.md`): on a campus with no CMMS —
> where §5.3 says our own store is the projection — does our own `close` finish
> the work? (A) a typed cause on `close_work_order`, a `finished` close fires the
> edges; (B) only a lease release, the card waits for the AC-7 console close.
> Rec 1 = (A), moderate confidence; the build takes neither. Two text nits the
> door found in F-008 are corrected in this landing. **F-009 OPENED ON HIS DESK**
> (`FORKS.md`): how does a ride-back reply reach its card? At HEAD no
> reply-to-card correlation exists (`sms_inbound` files any non-consent text as
> a new report; `/n/{token}` is outbound only; §5.4 says *on their channel* and
> nothing of the return). (A) an opaque per-ask token link on the `/n/{token}`
> pattern; (B) free-text SMS reply parsed by number and window. Rec 1 = (A),
> high confidence; the build takes neither. Paired with it, his seating act: the
> per-leaf ride-back questions are ratified in the map (D-058, 2026-07-28) but
> not seated as sent sentences (`lexicon.ts` maps every `event:verification.*`
> to null). **REACH, SAID PLAINLY:** as in arc 2, `record_poll` has zero
> production callers until Phase 2's tracker — this edge is live in the code
> canon names and unfed. Also this arc: the `INTERNAL_ACTIONS` "(out of scope)"
> comment in `statespec/model.py`, stale since arc 1 and docketed in arc 2,
> struck-and-amended; the door's figures (eight interleavings, sixteen legacy
> scenarios, 7,144 reachable states) are the door's, per its report. **THE
> DOOR'S RESIDUE → ARC 3b, NEXT:** a late acknowledgment on a work order already
> `closed` leaves the card at `('active','acknowledged')` forever — `acknowledge`'s
> status-first probe tests only `status_synced`; arc 2's either-order symmetry is
> missing for `closed`. A small build by the door's own reasoning: the ack walks
> `resolve_ack → resolve_start → resolve_work_done`; an `abandoned` close does
> not. **THEN ARC 4a — OPERATOR ATTESTATION, the verification FLOOR and the
> loop's first true ending (work_done → verified_resolved).** Determined, no new
> fork: the verification map is live data (0005) ratified 2026-07-28 (D-058)
> with attestation's closed set of six reason codes; `resolve_verified` seals
> `verification.confirmed`; the code will disclose that §5.4's *never the default
> where a person can be asked* is unenforceable until the ride-back exists. The
> ⟢ arc-2 banner below stands; this supersedes it as the pointer.
