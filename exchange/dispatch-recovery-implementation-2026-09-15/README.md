# Dispatch recovery candidate — 2026-09-15

**T0/off-cliff, exchange-only preparation. Full dispatch, AC-2 and AC-10 remain incomplete. The strict post-entry authorization result is RED: three tested winning invalidations each still permit one adapter call.** This packet is reviewable engineering evidence, not a door, landing permission, policy amendment, provider qualification or comprehensive adversarial pass.

Own four targets: `notify/dispatch.py`, `notify/send.py`, `worker.py`, and `tests/test_dispatch_recovery.py` under `packages/spine`. The 61-target composition incorporates the exact server54/v3 base and shared receipt v2. No own migration, privilege, event literal or audience ledger was added. Shared `fold.py`, `fold_receipts.py` and migration 0128 are unchanged dependencies; their two bounded independent approvals were reported by root, not made by this author.

- Source manifest: `7b42a43a07849c2b615136a21bf7278c9830259f9ca036c6aa31339f056d1291`.
- Own four-target delta: `3d06df1aff13bc391a53779a32ad85a266e124cc84372ced6356bf79a6ce3836`.
- Cumulative 61-target patch: `52f781afecb02f6c169b9715efac6e590ba72cf98752afaa30cc95db0aa86e98`.

`patch-verification.json` records exact reconstruction of both patches in disposable copies, with no fuzz/offset and no product or Git application. `source-manifest.json` binds each original, selected parent and candidate. `evidence-summary.json` distinguishes final-source evidence from the preserved earlier candidate runs.

## Concrete behavior and limits

`dispatch_preparation` preserves the public idle-autocommit READ COMMITTED contract and owns the authorization/materialization transaction. It follows the existing lineage → notice → outbox → parent NO KEY UPDATE protocol and existing shared freeze locks. Authorization consumption, the initial notice transition, all recipient rows, staging, and the actual returned staging identity now commit together. A failure rolls that transaction back before releasing only its own claim. Each `run_send` attempt has a unique claimant identity, so an old attempt cannot release a later attempt that reused a worker label. The existing 60-second claim lease was not replaced with a new policy value; freshness uses the database wall clock after waits.

The regular worker reclaims only expired, still-claimed notice work using `FOR UPDATE SKIP LOCKED`. It never resets executed work or manufactures a new audience. `release_deferred` remains the sole regular queued-delivery driver. `continue_dispatching` selects only activation-ready notices: no sending row and no due queued row. A release completed this beat becomes eligible on the next beat. An unresolved sending row remains dispatching and visible in aggregate debt; it is not acknowledged as recovered.

`_begin_delivery` locks the notice and exact delivery row, takes the existing selected-parent freeze locks, then rereads current epoch and consent/withdrawal after those waits. STOP, declaration withdrawal, token revocation, expiry and supported freeze which win a row wait now prevent that adapter call. Signed content, recipient identity, approved snapshot, correction anchor and existing emergency/correction exceptions are preserved. Provider calls remain outside the database transaction.

The initial outbox payload carries `dispatch_preparation/v1` with exact staging/card/notice/approval IDs. Those operational IDs do not alter the approved artifact or rendering hash. `_reconcile_dispatch_receipt` uses the shared exact fold association, then checks this producer's event payload and actual notice/approval identity; a sibling event with the same card/literal/actor cannot substitute. Pending, quarantined, unavailable and legacy-unbound outcomes grant no permission to resend.

Acknowledgment here is a **candidate engineering meaning for the initial recorded work**: exact event sealed, notice lifecycle active/resolved/expired, and no queued, sending or outcome-ambiguous delivery row. It does not assert delivery, reading, protective completion, retry completion or human handoff. Later callbacks remain independent. Failed or suppressed delivery rows retain their own existing meanings and duties.

Receipt sweeping uses 100-row keyset pages up to an entry ordering watermark. Its `limit` caps successful acknowledgments, not examined rows or runtime. It returns category counts and at most `limit` acknowledged IDs, avoiding an unbounded returned row list. Blocked operations are unchanged and cannot exhaust the progress budget. The watermark is not a transaction-wide snapshot: concurrent changes may be observed or deferred to another sweep. Whole-cohort cost and capacity remain unqualified.

## Preserved evidence

All tests used fictional local PostgreSQL 18, the existing pinned image, Python 3.12.14, and fake adapters. Worker 4320 / loopback port 9821 had 1 GiB, 2 CPUs and 256-PID limits, no pulls, preflight absence checks and label-checked removal with volumes. No external provider, model, account, secret or real-person data was used.

| Evidence | Actual result and scope |
|---|---|
| `baseline/` | Current server54/v3: one control plus six real SIGKILL schedules. Expired claims, separately consumed authorization and notice activation stranded. Provider-accept-before-record left sending uncertainty. |
| `entry-baseline/`, `entry-baseline-withdrawal02/` | Five actual row-wait invalidations each allowed a call on the base. First capture: four assertion failures and one fixture-clock error; corrected withdrawal capture: one failure, zero errors. |
| `tests-run01/` | 24 methods: 22 passed, two fixture errors from UUID-shaped graph IDs matching the existing privacy detector. Sources and errors retained; corrected fixture uses letters, without weakening that detector. |
| `tests-run02/` | 29/29 actual PG methods before the final activation-return refinement. |
| `tests-run03/` | 42/42, 106.060 s: recovery, exact receipts, retained epoch/connection contract, signed body/hash refusals, email ceiling, correction anchors/sibling sends and STOP/withdrawal exception compatibility. **Before the liveness refinement.** |
| `candidate-run01/` | Earlier partial recovery capture retained. Its observation waited only the earliest claim expiry, and its activation still hid sending uncertainty. Neither is claimed fixed by that capture. |
| `candidate-run02/` | Before liveness refinement: one control plus six actual SIGKILLs. All three real claim leases expired; ordinary worker reclaimed all three. Six notices completed; exact recipient IDs and approved artifacts persisted; no duplicate or unbound fake-provider calls. Real fold sealed 69 records; a later worker acknowledged six. The lost-provider-result case stayed executed/dispatching with two accepted rows and one sending row. |
| `app-role01/` | Before liveness refinement: actual existing non-superuser `spine_app` worker/fold/receipt/late-DLR path passed, without grants. Foreign-tenant read empty and mismatched tenant refused. This is one role witness, not the full access matrix. |
| `starvation-red01/` → `starvation-green01/` | One method with two progress assertions: 101 earlier blocked notices formerly starved later activation and receipt acknowledgment. Both now pass on final source. Actual receipt accounting: scanned 102, incomplete 101, acknowledged 1; blocked rows unchanged. Final fixture measured activation 3.8 ms and receipt scan 435 ms; neither is a production SLO. |
| `liveness-compat01/` | Final source: 7/7 affected receipt/continuation methods, 17.667 s; all 277 inputs unchanged at completion; worker removed. No repeat of the unaffected 42-method population is claimed. |

The initial generator/sandbox failures and all prior sources/captures remain. `freeze_candidate.py` and the instruments describe their finite reproduction mechanics. Only `tests/test_dispatch_recovery.py` is a proposed product test; the process and gap instruments are packet evidence, not automatically enrolled AC gates.

## Strict fence and dispatch-record mismatch — still RED

`post-entry-gap01/` contains **three failed zero-call assertions, zero fixture errors**, 16.531 s. After `_begin_delivery` really committed `sending`, a second connection committed STOP, supported `set_freeze`, or token revocation, then the original adapter invocation proceeded. Each made one fake call. Each retained database snapshot also contains one `notice.dispatched` staging row. The call assertion was the executed test; the additional record mismatch is grounded in the captured database counts and the governing zero-record requirement.

[ARCHITECTURE §5.7](../../ARCHITECTURE.md#57-prove--the-sealed-spine), lines 878–900, requires both atomic domain/staging work and **zero provider calls and zero dispatch records** if authorization invalidation wins between claim and wire. Calling the pre-provider event a “preparation” does not change the existing `notice.dispatched` literal's authority. A call-only fence would not by itself settle this mismatch. No literal has been redefined here. The relevant final `_begin_delivery`, `_drive_queued`, `_move`, `run_send` ASTs and all `dispatch.py` bytes match the measured gap source; the liveness refinement did not cure that gap.

**There is currently no fence held through adapter entry.** The next cohesive unit must establish both correct event timing/meaning and actual writer coverage. Root's finite investigation identifies these obligations: selected-parent freeze writers already pair shared/exclusive advisory scope locks; `_sms_consent` changes member-contact belief before endpoint suppression, so a late lock inside suppression alone is insufficient; token INSERT changes the live-token set, so revocation-only locking misses phantoms; notice ending updates notice then queued rows. Declaration/membership, graph release and policy-cap writer coverage is not established by this packet. A wire-held fence also needs an actual bounded transport and cleanup contract; session advisory locks alone do not qualify a pooler, external call duration or liveness. Root is investigating whether the existing delivery-preparation vocabulary suffices; a new literal or new authority is not presumed necessary or granted.

Full provider ambiguity reconciliation, lawful retry/failover, bounded poison handling with actual operator paging, legacy executed/approved orphan reconciliation, and inherited policy-floor/store/terminal dependencies remain unfinished. `dispatch_recovery_debt` is aggregate visibility, not their implementation. The [ratified floors](../MERGED_FLOORS_PROPOSAL.md), lines 54 and 62, still require the complete AC-2 matrices/races and AC-10's 12 × 250 = 3,000 crash matrix, per-channel coverage, 100 CMMS races and ambiguity-window assertion. No hidden cases, full oracle, provider qualification or comprehensive pass was run.

## New copy and reserved boundary

These nine new internal refusal strings are proposed routine factual diagnostics under the selected D10 direction; two independent classifications and any reserved initial enactment remain separate. They attribute no human decision, reveal no recipient detail, grant no new action and do not claim zero effects outside the named operation:

- “No dispatch claim is readable in this tenant.”
- “The dispatch claim changed before preparation.”
- “Dispatch authority changed during preparation.”
- “The dispatch lease expired during preparation.”
- “Recovery batch size must be a positive integer.”
- “The dispatch preparation reference could not be recorded.”
- “The notice is unavailable at delivery entry.”
- “The delivery changed before this attempt entered.”
- “The delivery changed before its withholding was recorded.”

The diagnostics describe their explicit row/epoch/clock/CAS predicates; `unavailable` and `not_acquired` accounting never mean no effects. No member-facing notice words changed.

After the final fixture, the founder instructed root's migration 0124→0125 renumbering and P0-first allocation. That collides with this historical parent's 0125–0128 candidate stack. **This packet preserves those reviewed bytes and is not a qualification of the successor numbering.** No parent numbering, parked package, product, canon, Git, gate or session state was changed here. The final fixture and input verification completed and worker 4320 was removed; no new runtime starts followed. The authored successor follow-through and updated aggregate-role instruments were not run after that stop. Root owns the separately versioned numbering and subsequent qualification. The full dispatch task is not marked complete.
