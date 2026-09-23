# Independent dispatch recovery design review — 2026-09-14

**Verdict: the current recovery claim is not earned. Prefer one owned transaction coupling authorization consumption to durable recipient work, followed by provider calls outside it.** A separate durable preparation stage can be sound, but adds generations, staging visibility and completion proofs without removing the need for final authorization checks.

Report-only; report T0/off-cliff, proposed implementation at least T2. Read against HEAD `8cdf05de0c1f59aa5f3cbb9bbba02f378873e233` plus the unchanged 21-file approval-cure submission; its file hashes were rechecked with no drift. I made no product, gate, canon or parked-package change and ran no DB, provider, kill probe or oracle in this design pass. Parent-reported exception evidence is not my independent process-kill evidence. D10 remains unanswered; this report neither closes that decision nor supplies missing policy authority.

## The actual gap and the governing rule

`send.py::run_send` calls `proceed_to_wire` at line 490; its autocommit `claimed → executed` fence commits before audience resolution and the notice/projection transaction at line 593. Death or a planning exception in between can leave `executed`, notice `approved`, and no delivery rows. `resume_send` accepts only `dispatching` (991–1010). `_pending_items` selects only `pending` (worker.py:730), and migration 0097's unique index covers every outbox state. The source's suggestion to create a fresh outbox row cannot recover that notice while preserving the actual uniqueness rule.

Do not overstate the other hole: `_dispatch` DOES call `release_deferred`, which selects due queued rows, including NULL-clock rows, on `dispatching` and `notice_active` notices. It can rescue some partial fan-outs. It does not repair the zero-row gap, sweep `sending` ambiguity, finish activation, or acknowledge the outbox. The standing worker omits `resume_send` and `mark_ambiguous`; no outbox lease reaper/acknowledger/dead-letter writer was found in the reviewed production path.

`ARCHITECTURE.md` §5.7 requires domain mutation plus its staged event in one PostgreSQL transaction, a recoverable transactional outbox, expiring single-claimant leases, and a current authorization epoch before the wire. §5.6 requires durable honest ambiguity after provider-accept/result-record uncertainty and bounded reconciliation/resend. **None of that requires the provider call to precede durable queued recipient work.** The assertion in `dispatch.py:74–95` that the architecture has already ruled that exact ordering is a maker inference. Provider result recording must be separable from the external call; durable preparation can precede both.

The floors are actual ratified requirements: DECISIONS D-058 item 19 adopts `exchange/MERGED_FLOORS_PROPOSAL.md`; AC-10 requires the 12-boundary × 250 = 3,000 matrix, channel depth, deterministic failpoints and retained random-kill seeds, the 100 CMMS race leg and the 15-minute ambiguity assertion. A small exception or OS-kill probe establishes a defect or local cure, not satisfaction of that floor. Migration 0097 is the operative one-outbox constraint; its header attributes founder C3-2. I did not independently recover that original utterance, and do not elevate source commentary into fresh authority.

## Design comparison

| Choice | Durable invariant | Cost and risk |
|---|---|---|
| **Owned authorization + materialization transaction — recommended** | A committed `executed` handoff always has a complete recipient/channel set, dispatch state and corresponding staged proof. Any precommit death leaves the original claim recoverable. | Smallest change to the existing all-at-once materialization transaction; requires separating the internal fence operation from its caller-transaction contract and preserving durable refusal after rollback. |
| Separate durable preparation stage | A preparation manifest, bound to outbox/notice/approval/snapshot/epoch/generation, becomes complete before authorization can consume it; partial preparation is never runnable. | Useful if fan-out must be chunked. Requires explicit prepared/completed/superseded state, a manifest/count completeness check, non-runnable preparation rows, and recovery for every prepare/authorize/finalize boundary. Reusing ordinary queued rows while a notice remains approved can collide with later reassessment and immutable recipient identities. |

Merely moving the existing fence after a separately committed `notice.dispatched` transaction is insufficient: a stale epoch would then leave dispatch records before authorization, contrary to the AC-2 invalidation leg. Merely deleting the idle/autocommit guard is also insufficient: exception rollback would erase the release, and a provider call inside that caller transaction could execute while its local record rolls back.

For the recommended design:

1. Keep a top-level entry requiring an idle READ COMMITTED connection and owning its transaction. Claim the same existing outbox item. Give every claim a fresh persisted generation/token; claimant text alone is unsafe against delayed old workers and PID reuse. Every consume, release and reaper CAS must match that generation.
2. In the owned transaction, resolve and validate the exact approved artifact/audience; create the complete recipient/channel work; perform the authoritative epoch/lease/state comparison before committing; and couple outbox consumption, notice transition, projection creation and staged proof. Define and audit lock order. Do not run a provider or arbitrary callback in this transaction. If the guard still requires `approved`, check it before changing that state, with any preceding materialization still uncommitted.
3. **Time trap:** existing `now()` comparisons were fresh in autocommit but become transaction-start time in a long preparation transaction. Recheck lease and notice expiry using an explicitly current database clock after waits at the decisive boundary. Do not authorize a long-expired lease using the transaction's old start time.
4. On refusal or materialization failure, roll back that transaction first, then commit the same-generation fail-closed release separately on an idle connection. If the process dies before release, the expired-claim reaper must recover it. A lost commit acknowledgement is resolved by reading the durable state; it must not cause blind re-execution or `executed → pending`.
5. Only after committed recipient state exists may a due row acquire its durable `sending` attempt and call the provider. Record every result with the matching attempt generation plus its event atomically. Late results from an older attempt must not settle a newer attempt merely because the projection happens to be `sending` again.

## Recovery must be a worker capability

The standing worker must service expired claims, committed dispatch batches, due queued rows, stranded `sending` attempts, ambiguity reconciliation and final completion from durable state. Preserve the original outbox and per-person/channel identity. Already accepted/terminal rows are not resent by ordinary recovery; a durable `sending` row after death is uncertain, even if the process may have died before the actual call. Never label it a clean failure or blindly queue it again. Reconciliation/resend uses the canonical bounded duplicates-over-drops rule and records attempts; 0070 currently makes `outcome_ambiguous` terminal, so that mechanism needs an explicit product-state/schema implementation, not a silent bypass.

Use a real adapter maximum-call/deadline contract and durable attempt ownership to distinguish an expired attempt from a live slow worker. `mark_ambiguous`'s bare caller-supplied age is not that contract. The in-flight safety bound and the canonical 15-minute reconciliation window are different clocks. Do not invent a production timeout/retry ceiling from test values or assume D10 supplies it. Repeated poison needs durable bounded retries plus the actual visible page path; logging a refusal on every beat is insufficient.

Complete the outbox using a truthful definition of `acknowledged` tied to durable work/outcomes, never equating provider acceptance with confirmed receipt. Activation also needs a coherent proof decision: `_activate` is currently a standalone UPDATE (send.py:970), while its “computed consequence needs no event” justification is explicitly source interpretation. The literal §5.7 atomicity requirement is not proven by a dispatch event committed earlier. Use a lawful contemporaneous event/transition or an explicitly derived representation; do not silently claim an exemption. Expired `dispatching` work also needs an honest ending: the current lifecycle sweeper selects only `notice_active`.

## Preserve authorization on every recovery route

Frozen recipient identities do not preserve permission to send. `verify_hold_epoch` deliberately omits release comparison and checks current token/cap/freeze values rather than the full pinned epoch; `_move`'s final queued-to-sending CAS checks only freeze. They are not a complete recovery fence. Revalidate the pinned approval/snapshot/release and applicable token/cap/freeze versions, notice state/expiry, current endpoint consent and declaration withdrawal before new attempts, preserving ordinary versus confession lineage and the human-only confession arming boundary. Refusal remains durable and recoverable; it must not be converted into permission by replay.

The preparation transaction does not make the database and provider one atomic system. Retain the last per-person authorization boundary and explicitly exercise pauses/revocations after preparation, during holds and between recipients; do not claim that an earlier batch fence solves the later database-to-provider interval. Any stronger ordering that would block a kill switch behind a slow provider is a separate concrete design decision, not implied by this recommendation.

For the parent's fresh-process probe, the minimum useful cuts are after claim, inside materialization, after its commit/before any call, after durable `sending`/before call, after provider accept/before local result, and after final outcome/before completion. Restart the actual worker; assert unchanged outbox identity, complete accounting, zero unauthorized calls, no domain/event split, honest ambiguity and eventual governed recovery. Include a delayed old worker competing with its replacement. These cases supplement, never replace, the ratified AC-10 matrix.

Recorded stop: independent recovery design review complete. No implementation or recovery readiness verdict is claimed. The parent owns process-kill evidence and the concrete cure; reserved decisions and parked packages remain untouched.

## Addendum — independent audit of run-01 process-death evidence, 2026-09-14

I subsequently inspected the parent's complete `process_death_probe.py`, seven child logs, `run-01/results.json`, `run-01-driver.log`, provider journal and source manifest. I did not execute the probe or touch its database. **The retained evidence supports the reported recovery defects; no instrument flaw invalidates the stranded-state findings.** This is an independent audit of the instrument and saved evidence, not an independently repeated runtime experiment. The initial report's statement that I ran no probe remains true.

All seven case snapshots in the driver log match the structured results. Six distinct child PIDs reached their exact named, flushed milestone before the driver sent SIGKILL; each recorded return code is −9. The control returned 0 and completed. The inside-materialization milestone runs after an actual INSERT but before commit, so its rollback observation distinguishes a real database transaction boundary from a Python exception alone. The driver polls `lease_expires_at <= now()` until actual expiry, without aging a stored timestamp, and then calls the production dispatch organ again. The expired-claim snapshot in that log matches the results.

| Cut | State after measured recovery call | Durable deliveries | Recorded fake calls |
|---|---|---|---:|
| Control | executed / notice_active | 3 gateway_accepted | 3 |
| After claim | claimed / approved, including after real lease expiry | 0 | 0 |
| After authorization fence | executed / approved | 0 | 0 |
| Inside recipient transaction | executed / approved | 0 | 0 |
| Before first wire call | executed / dispatching | 3 gateway_accepted | 3 |
| After fake accept, before recording result | executed / dispatching | 2 gateway_accepted, 1 sending | 3 |
| Before activation | executed / dispatching | 3 gateway_accepted | 3 |

The three zero-row schedules contain no staged dispatch event. Each later schedule and the control retain one staged dispatch event. The recipient transaction rolls back coherently when killed inside it; the separately committed authorization is the strand. `release_deferred` recovers the queued rows in the later schedules, which is positive evidence about that path. It leaves lifecycle completion and the uncertain in-flight row unresolved. All outboxes remain executed after successful handoff, including the control; this run supplies no acknowledged-state completion witness.

The provider journal contains 12 records for 12 distinct delivery references, matching the four cases with three recorded calls each. A flushed, fsynced file survives the killed sender and is useful evidence for the accept/result-record cut. It is a fake local side effect, not proof of a remote SMS provider's receipt, deadline, retry or reconciliation contract. The run uses three fictional recipients per case, one schedule per cut and a privileged PostgreSQL test fixture. It neither qualifies email nor tests application-role access, database-server death, the sealed event fold, a supervisor restart or the full worker CLI. Recovery is a fresh call to `_dispatch` in the surviving parent process. The unchanged worker source explains why additional ordinary dispatch-organ passes would still omit the missing reaper, ambiguity sweep and activation step; the runtime observation itself is bounded to the measured passes.

Two measurement limits should remain explicit. First, run-01 filters provider counts through currently visible delivery IDs: a hypothetical provider call with no committed matching row would be excluded. Source ordering and the visible failpoints support the present zero-row findings, but this counter cannot qualify a general “zero orphan calls” assertion. Retain run-01; a new instrument version should count every per-scenario journal record and separately report unbound references. Second, the unchanged `artifact_hash` assertion compares the stored rendering-hash column, not a recomputed digest of full artifact bytes. It proves the stored approval identity and rendering hash stayed equal, as the README says; it does not alone prove the artifact bytes remained unchanged. These limits do not turn a stranded executed/approved row into recoverable work.

All five probe source-manifest hashes match the current files. Independently, all 21 submitted approval-cure file hashes still match `code-review-two-cure-manifest-final.json`; this audit changed no product bytes. The logged teardown verifies absence of the owned `spine-intake-test-pg-24140` container. Instrument exit 0 means the characterization completed, not that recovery passed.

Evidence digests at audit:

- `process_death_probe.py`: `416a0386fb62d71c2e926f718a01037b75d7d01192e8047bc08860b7b0c88e7d`
- `run-01/results.json`: `cda68e68100c299c13372d3e69f9dad5e322a54e1d352711a52ea1a9af181242`
- `run-01-driver.log`: `6a72f4dbcd0191457ecbff9db3828caab70c401deb1916c2b5cc2f7181213cb5`

The parent's README correctly separates this defect characterization from the AC-10 floor and gives an appropriate cure acceptance boundary. My recommendation is unchanged: owned authorization/materialization transaction plus durable regular-worker recovery, fenced attempts, current authority and honest completion. Neither this audit nor the stronger process-death evidence answers D10 or authorizes a gate/canon amendment. Recorded stop: report-only design and run-01 evidence audit complete; a new probe version or implementation requires its own review.

Accounting clarification, same audit: the independently counted 12 total journal records equal the 12 aggregate per-case counted calls, all with distinct references. That resolves an unaccounted journal-call concern for this saved run. The filtering limitation concerns the instrument as a general oracle, not an observed orphan call here. No second runtime run is needed for the stated defect findings.
