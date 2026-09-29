*Saved by the orchestrator from investigator 4684's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# PLAN v2 — send-crash recovery (G-A10-a; serves AC-10, J-3.delivery and J-4). Investigator 4684, report-only.

## Basis

- **Tips read.**
  - W2 at `276fde735d2e0a0aef960a2f956c703a3ca380c2`: HEAD confirmed by `git rev-parse HEAD`, working tree clean. Cut C's performer and cure are integrated here.
  - Checkout C: `PRESUMED_RULINGS.md` PR-129 read at `7838b25f`, PR-132 at `499d075c`.
  - The door's report is `…/scratchpad/4688/REPORT.md`, read whole.
- **Every line anchor below** was taken with `git -C W2 show 276fde73:<path> | grep -n …` in this run, never from memory.
  - `send.py`, `dispatch.py`, `lifecycle.py`, `restore_reach.py`, `console_api.py`, `notice_read.py`, `lexicon.ts` and every migration are byte-identical between `9887e5b5` and `276fde73`. `git diff --stat` names only `ARCHITECTURE_MAP.md`, `DESIGN.md`, `test_governed_handoff_races.py`, `test_living_loop.py`, `triage/handoff.py` and `worker.py`.
  - `worker.py` is re-anchored at the tip.
- **The pending test-only commit** that appends a class to `test_governed_handoff_races.py` moves none of the apparatus lines this plan imports (`:283-334`).
- **I ran nothing.**
  - No worktree, no container, no test.
  - My only scratch files are parse scripts: `4684/shards.py`, `4684/shards_v2.py` (the partition at the tip) and `4684/handoff_2360c011.py`.
  - The per-shard times I cite are the orchestrator's one local full-oracle run (`…/runs/oracle-276fde73-20260930/capture.txt:26`), read, not produced by me.
- **Every first RED below is "predicted, not run."**
- **Effort:** my definition pins extra-high; the founder asked for high. I ran as defined.
- **v1 was interrupted by a network failure and resumed. v2 was not interrupted.**
- **Two coordinator corrections are carried:**
  - The witnesses live in `test_send_deferral.py`, not in a journey module.
  - This unit changes none of the fourteen files bound by `tools/stranger_sources.json`, and assigns no binding to anyone (PR-132, FF-9).

---

## §0 What exists (at `276fde73`)

**The send path, and where each write commits:**
- `notify/send.py::run_send:522`. In order:
  - `_declared_wires` (:544);
  - `claim_for_send` (:545-546, `lease_seconds=60`);
  - `proceed_to_wire` (:547-548);
  - reads of the rail item for its payload only (:552-555);
  - post-fence refusals that raise `ValueError`: no signed snapshot (:571), the count belt (:588), no campus timezone (:633);
  - the dispatch transaction (:650-728), which opens with `UPDATE spine.notices SET state = 'dispatching' … AND state = 'approved' RETURNING expiry` (:659-662) and then inserts the rows (:701, :713), the only production inserts;
  - `_drive_queued` (:730), then `_activate` (:761).
- `send.py::_drive_queued:803` selects `state = 'queued'` rows (:927-929). It commits `_move(expect="queued", to="sending")` (:1017-1019) **before** `seam.send` (:1022, :1025), the only two wire calls in production.
- `send.py::_move:164`. Its compare-and-swap is `"AND state = %(expect)s"` (:225), inside its own transaction (:214). The UPDATE text begins `"UPDATE spine.delivery_projections SET state = %(to)s"` (:217).
- `send.py::_activate:1049` — *"dispatching → notice_active — the computed consequence … Rowcount 0 is lawful ONLY when the notice is already active"*. It seals nothing.
- `send.py::resume_send:1070`. `verify_hold_epoch` at :1096. No production caller.
- `send.py::release_deferred:1119` selects due `queued` rows of `n.state IN ('dispatching','notice_active')` (:1177). It catches only `EpochStale` (:1198), and on one seals `delivery.release_refused` (:1230).
- `send.py::mark_ambiguous:1750`. It has no `ORDER BY` and no `except`, and returns `len(stuck)` (:1775).
- `send.py::record_dlr:1548`. `_dlr_row` refuses an unknown `receipt_ref` (:1533).

**The rail (`notify/dispatch.py`):**
- `claim_for_send:704` calls `current_epoch` (:722) **before** its `UPDATE … SET state = 'claimed'` (:725). A refused claim writes nothing.
- `current_epoch:244` refuses a notice that is not approved (:359).
- `proceed_to_wire:738`: the courtesy check at :773, the fence `UPDATE spine.outbox o SET state = 'executed'` at :833 with `AND o.lease_expires_at > now()` at :1023, and the live-token compare at :860. The subsumption comment is at :861 (*"THIS LEG'S \*COMPARISON\* IS SUBSUMED BY THE ONE BELOW"*).
- `_release:1037` has `AND claimant = %s AND state = 'claimed'` (:1057-1058), under the comment *"`executed → pending` is not in it"* (:1049-1056).
- `verify_hold_epoch:455`. Its revocation leg (kind `'case'`, `any_revoked and not any_live`) is at :580-594. Its false sentence *"The expiry sweeper ends the notice"* is at :555.
- The header's gaps: NO REAPER (:53) and NO DEAD-LETTER (:61). The refusal sentence *"leaving a claim no reaper will ever return"* is at :209.

**The worker (`worker.py`):**
- The header bullets this unit falsifies: :196-206.
- `BEAT_SECONDS = 30` (:343); `_connect` (:374); `_arm_approved` (:718; "A posture is not a fence", :727).
- `_pending_items` selects `pending` only (:828).
- `_dispatch:833` runs arm (:844), then drain (:846; refusals appended at :855/:858), then `release_deferred` (:869).
- `class _Partial:1210`; `beat:1646`; the claimant defaults to `spine.worker:{os.getpid()}` (:1668); a Cut C fake is routed away with `sms_adapter = None if handoff_fake is not None else adapter` (:1675).
- `organ:1677`: the stop check at :1682, `_Partial` handling at :1690, the world path (`if conn.closed`) at :1704.
- The organs, in order: `emergency_handoff` :1714, `understanding` :1717, `lifecycle` :1725, `dispatch` :1730, `last_inch` :1734, `chain` :1736, `terminal` :1742.

**The schema:**
- Delivery states: 0070:46-50. `UNIQUE (tenant_id, notice_id, recipient_ref, channel)`: 0070:48-52. The no-delete trigger: 0070:94. 0070's reason (:14-15): *"bytes move only after queued→sending COMMITS, so a crash leaves evidence, never a guess"*.
- The last definer of the edge list is 0089:131-150: no edge out of `outcome_ambiguous`, none into `queued`; `OR OLD.state = NEW.state` at :151. The trigger is BEFORE UPDATE, ENABLE ALWAYS (0071:56-60).
- Outbox states: 0002:196-197. `lease_shape` binds `claimed` only (0002:204-207).
- No trigger on `spine.outbox`. No production writer of `acknowledged`. The only writer of `dead_letter` is `lifecycle.py:585`.
- 0097's index covers every state (:52-57).
- 0126 counts `approved`/`dispatching`/`notice_active` as live (:50, :95).

**Lifecycle, reach and holds:**
- `lifecycle.py`: `resolve` leaves `notice_active` only (:127); `withdraw_approved` leaves `approved` only, with no rows (:155); `_SERVES` (:165).
- `lifecycle.py`: `expire_due_notices` reads `notice_active` only (:486); `complete_recalls` (:560) moves `pending` → `dead_letter` (:585); its note on the missing reaper is at :580-581.
- `restore_reach.py`: `_CLOSED` (:262); the header says ambiguity is *"NOT ruled"* (:64-67).
- `confession.py`: `_PENDING = {"queued","sending","dispatched"}` (:1433); outcome `pending` (:1591) and `unknown` (:1595).
- `correction.py:471`: `reason = "unreached"  # a channel still live: the clock is running`.

**What follows, from the bytes.**
- **Every notice ever sent rests `executed` for good,** with `lease_expires_at` = claim + 60 s long past, because nothing writes `acknowledged`.
- **Three strands exist today with no crash:**
  1. A mid-loop freeze (`_move` :236-241). The notice stays `dispatching` for good, and the operator reads *"going out now"* (`lexicon.ts:325`).
  2. A post-fence `ValueError`. The item stays `executed`, the notice `approved`, with no rows. It is reported once and never re-listed (:828).
  3. An expired `dispatching` notice. `release_deferred` seals `delivery.release_refused` on every beat, forever.

**What is witnessed today:**
- `test_send_worker.py:314` (the sweep by hand, aging `updated_at` by SQL at :340-343) and :470 (`resume_send` by hand).
- `test_send_deferral.py:298` (the ambiguity tripwire).
- The fence tests in `test_notify_dispatch.py`.
- Journey 4 leg ④ (:397-438).
- `test_terminal_organ.py:1538-1600`.
- `test_delivery_receipt_matrix.py`: DLR replay and the sibling-cancel retry only (header :1-11). **This unit adds nothing to DLR handling.**

---

## §1 The design

All recovery runs at the head of the existing `dispatch` organ. There is no new organ, no migration, no new literal, and no new call to `seam.send`.

### 1.1 The boundaries of one send (question 1)

| # | Committed by | State if the process dies right here | Can the next beat tell? | Lawful act |
|---|---|---|---|---|
| B0 | Approval (route) | notice `approved`, no rail item | yes | arm (exists) |
| B1 | `_arm_approved` INSERT | item `pending` | yes | drain (exists) |
| B2 | Claim (:725, lease 60 s) | item `claimed` | yes: lease past | **reap → `pending`**. The fence refuses an expired lease (:1023), so nothing reached the wire. |
| B3 | Fence (:833) | item `executed`, notice `approved`, **zero** rows | yes: rows mint only in the transaction that leaves `approved` | **reset → `pending`**, re-fenced, under the item lock (§1.3) |
| B4 | Dispatch transaction | notice `dispatching`, rows `queued`, item `executed` | yes | drive due rows (`release_deferred` already does, :1177) **+ activate** |
| B5 | Consent withheld: `queued→endpoint_suppressed` (:980-1006) | row suppressed or still queued | yes | as B4 |
| B6 | `queued→sending` committed, wire not called | row `sending` | **no** | **mark ambiguous after A seconds; never re-drive** |
| B7 | Wire called, answer not recorded | row `sending` | no | as B6 |
| B8 | Answer recorded | row final, the rest queued | yes | as B4 |
| B9 | Due rows driven, `_activate` not yet run | notice `dispatching` | yes | activate |
| B10 | DLR webhook | outside the beat; PR59 | — | none |

### 1.2 The recovery steps, inside `_dispatch` (decision D2 FIRST)

**The new `_dispatch`:**
```python
def _dispatch(conn, *, tenant_id, adapter, claimant, email_adapter=None):
    recovered, trouble = _recover_sends(conn, tenant_id=tenant_id)
    armed = _arm_approved(...)            # unchanged
    ...                                     # the drain, unchanged
    try:
        released = release_deferred(...)
    except Exception as exc:                # A11: pre-existing escape, now reported
        if conn.closed:
            raise
        released = []
        trouble.append(f"release: {type(exc).__name__}: {exc}")
    report = {"recovered": recovered, "armed": ..., "dispatched": ...,
              "refused": ..., "released": released}
    if trouble:
        raise _Partial(report, "; ".join(trouble))   # _Partial takes one sentence (:1215)
    return report
```

**`_recover_sends` (new, `worker.py`)** runs three steps in order. Each step is wrapped so that a step that raises is recorded as `"<step>: TypeName: sentence"` (or re-raised when `conn.closed`), and the next step, the arm, the drain and the release still run.
1. `dispatch.reap_stale_claims(conn, tenant_id=…, grace_seconds=R)` (§1.3).
2. `send.mark_ambiguous(conn, tenant_id=…, older_than_seconds=A, out=report)`. It now carries `ORDER BY d.delivery_id`, catches `EpochStale` per row, increments `out["contended"]`, and returns the rows it moved (still an `int`).
3. `send.activate_stranded(conn, tenant_id=…)`. It selects `dispatching` notices `ORDER BY notice_id` and calls `_activate` on each; `_activate` now returns `bool`. The due rows are driven by the unchanged `release_deferred`.

**A11, said plainly.** A seal refusal inside `release_deferred` (:884-915) still stops the release of every later notice in that beat. This is pre-existing and not isolated per notice by this unit; the catch above only keeps the beat's report.

**The report, `dispatch.recovered` — each count by what the code counts:**
- `claims` — items this beat moved `claimed → pending`.
- `executed_strands` — items this beat moved `executed → pending` under the item lock, after a later statement found them still a strand (§1.3).
- `ambiguous` — rows this beat moved `sending → outcome_ambiguous`.
- `activated` — notices this beat moved `dispatching → notice_active`.
- `contended` — candidates this beat listed whose compare-and-swap, or whose locked re-read, found that something else had moved them first, summed over the three steps.

**Every decision reads the database's `now()`,** never the beat's `now` (the witnesses pass the fixture `NOW`), on the precedent of `_mark_beat` (:1602).

### 1.3 B1 — the reset is single-winner with its claimant (PR-129 (2), the first form)

**The claimant's side: `run_send`'s dispatch transaction.** Its FIRST statement, inside `with conn.transaction(): with conn.cursor() as cur:` at `send.py:650-651`, before the notice UPDATE at :659, is new:
```sql
SELECT o.outbox_id FROM spine.outbox o
 WHERE o.tenant_id = %s AND o.outbox_id = %s
   AND o.side_effect_type = 'notice.dispatch'
   AND o.state = 'executed' AND o.claimant = %s
 FOR UPDATE
```
If no row comes back, it raises `EpochStale` (already imported at `send.py:125-126`): *"outbox item … is no longer this claimant's executed claim — it was returned to re-validation: this dispatch mints nothing; the item's next claimant re-validates it at the fence."* The transaction rolls back and nothing is minted, and `_dispatch` lists the refusal in `refused` (:855).

**The reaper's side: `dispatch.py::reap_stale_claims(conn, *, tenant_id, grace_seconds) -> dict` (new).**
- **Statement 0** — autocommit, plain, after `_assert_connection_contract` and `assert_session_tenant(cur, tenant_id)`:
  ```sql
  SELECT o.outbox_id, o.state FROM spine.outbox o
   WHERE o.tenant_id = %(t)s AND o.side_effect_type = 'notice.dispatch'
     AND ((o.state = 'claimed'
           AND o.lease_expires_at < now() - make_interval(secs => %(grace)s))
          OR (<_EXECUTED_STRAND>))
   ORDER BY o.outbox_id
  ```
- **A `claimed` candidate** gets one autocommit compare-and-swap. On rowcount 1 it counts `claims += 1`; on 0 it counts `contended += 1`.
  ```sql
  UPDATE spine.outbox SET state = 'pending', claimant = NULL, claimed_at = NULL,
         lease_expires_at = NULL, claimed_epoch = NULL, attempt_count = attempt_count + 1
   WHERE tenant_id = %(t)s AND outbox_id = %(o)s AND state = 'claimed'
     AND lease_expires_at < now() - make_interval(secs => %(grace)s)
  ```
- **An `executed` candidate** gets its own transaction, `with conn.transaction():`
  - **Statement 1 — lock:**
    ```sql
    SELECT 1 FROM spine.outbox o
     WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s AND o.state = 'executed'
     FOR UPDATE
    ```
    No row → `contended += 1`, leave.
  - **Statement 2 — re-read, a LATER statement, so a new READ COMMITTED snapshot:**
    ```sql
    SELECT 1 FROM spine.outbox o
     WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s AND <_EXECUTED_STRAND>
    ```
    No row → `contended += 1`, leave.
  - **Statement 3:**
    ```sql
    UPDATE spine.outbox SET state = 'pending', claimant = NULL, claimed_at = NULL,
           lease_expires_at = NULL, claimed_epoch = NULL, attempt_count = attempt_count + 1
     WHERE tenant_id = %(t)s AND outbox_id = %(o)s AND state = 'executed'
    ```
    This counts `executed_strands += 1`, then COMMIT.
- **`_EXECUTED_STRAND`** is one module constant, used by both statement 0 and statement 2, so that one hunk changes both:
  ```sql
  o.state = 'executed'
  AND o.lease_expires_at < now() - make_interval(secs => %(grace)s)
  AND EXISTS (SELECT 1 FROM spine.notices n
              WHERE n.tenant_id = o.tenant_id
                AND n.notice_id::text = o.payload_ref->>'notice_id'
                AND n.state = 'approved'
                AND NOT EXISTS (SELECT 1 FROM spine.delivery_projections d
                                WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id)
                AND NOT (EXISTS (SELECT 1 FROM spine.approval_tokens t
                                 WHERE t.tenant_id = n.tenant_id AND t.approval_id = n.approval_id
                                   AND t.kind = 'case' AND t.revoked_at IS NOT NULL)
                         AND NOT EXISTS (SELECT 1 FROM spine.approval_tokens t
                                 WHERE t.tenant_id = n.tenant_id AND t.approval_id = n.approval_id
                                   AND t.kind = 'case' AND t.revoked_at IS NULL)))
  ```
  - The last clause is `verify_hold_epoch`'s revocation leg (`dispatch.py:580-594`), carried in under A2.
  - The notice join uses the tree's own spelling (`lifecycle.py:590`, `worker.py:806`).
  - The rows leg is **declared subsumed** by the notice leg, in the tree's convention (`dispatch.py:861`): rows exist only after `approved → dispatching` (C4, by code). The maker measures that its σ survives, and says so.
  - It must never contain `t.body` or `SELECT body` (`test_notice_templates.py:1782-1796`).

**Why the reset is single-winner.** Under READ COMMITTED each statement reads what was committed before it began.
- **The reaper locks first.** Its statement 2 sees the notice `approved` with no rows, and statement 3 commits `pending`. The claimant's lock statement waits on the row lock; PostgreSQL then re-checks the *updated* row version, finds `state = 'pending'`, returns no row, and the claimant mints nothing.
- **The claimant locks first.** The reaper's statement 1 waits. The claimant commits `dispatching` plus its rows. Only after that does statement 1 return, and statement 2 — a new statement, therefore a new snapshot — sees them and spares the item.
- **Why statements 1 and 2 must not be merged.** A single `SELECT … FOR UPDATE` carrying the predicate evaluates its subqueries against the snapshot taken before it waited. Because the claimant never updates the outbox row, that snapshot is never refreshed, so it would still see the claimant's uncommitted work as absent, and the item would be reset. This is the door's B1, reasoned; witness I-B1b drives it through the σ that merges them.

**Lock orders, and why they cannot deadlock:**
- The claimant's dispatch transaction takes the outbox item, then the notice row (:659). 0126's trigger makes no card write, because `approved→dispatching` keeps hold membership (0126:127-139). Then it inserts new rows.
- The reaper's per-item transaction takes the outbox item only; statement 2 is a plain read (it never waits); statement 3 updates the row it already holds.
- The claimed-arm compare-and-swap, the claim, the fence, `_release` and `complete_recalls` are each a single autocommit statement that locks only outbox rows and waits for nothing else while holding them.
- No production transaction locks a notice or card and **then** an outbox row. `_end_notice` (lifecycle.py:217) touches no outbox row; the confession path only INSERTs an outbox row. This census is by `git grep "spine.outbox"`, non-test.
- A wait-for cycle needs some transaction that holds one lock while waiting for another held by the next. The only transaction that ever waits while holding is the claimant, at the notice UPDATE, holding the item. What it waits for is a notice lock whose holders never wait on an outbox row. **So no cycle is possible.**

**The never-twice mechanisms, and which case each holds (A1):**
- **The fence** (:833, :1023) holds claimants not yet past it. A reaped claim's late claimant is refused there.
- **The notice compare-and-swap** (:659-662), with 0070's UNIQUE (:48-52) and the no-delete trigger (:94), holds the reset's race whenever two dispatchers reach it. That can happen through a PID collision (A15) or if the new lock were removed. Exactly one mints.
- **The row compare-and-swap** (:225) holds concurrent drivers of one row.
- **0089's edge list** holds against re-queueing.
- **The new lock holds the RECORD, not the send.** Never-twice would hold without it; what it adds is that the rail never says `pending` over a dispatched notice.

**A15, the claimant is a PID.** This argument does not lean on the claimant string: the load-bearing leg of the claimant lock is `state = 'executed'`, which a reset changes. The claimant leg makes a stale claimant fail closed when another claimant re-fenced. On a PID collision across containers, the stale claimant can dispatch on its own earlier fence. Once still holds (the notice compare-and-swap) and the record stays true (the item really is `executed`). The authorization between its fence and its dispatch is not re-verified, which is exactly today's gap for any claimant.

### 1.4 The read (A8: a neutral name)

**The name.**
- Proposed: `GET /api/console/rail`, served by `packages/spine/console/rail_read.py::read_rail` with model `RailRead`. "§5.7's rail" is the tree's word for the outbox (`worker.py:30`, `:719`, `:819`; `lifecycle.py:508`).
- Alternative: `GET /api/console/in-flight` ("in flight", as in `lifecycle.py`'s `recall_in_flight`). It is less exact, because unknown outcomes are not in motion.

**The route** is behind `Depends(require_operator)`, on the `/quarantine` shape (`console_api.py:691`), using `_conn()` (:341). The model is `extra="forbid"`. The module spells `assert_session_tenant(cur, tenant_id)`, and every statement carries `tenant_id = %(t)s`.

**`refused`:** `[{outbox_id, notice_id, card_id, notice_state, rail_state, attempt_count}]`.
```sql
… FROM spine.outbox o
  JOIN spine.notices n ON n.tenant_id = o.tenant_id
                      AND n.notice_id::text = o.payload_ref->>'notice_id'
 WHERE o.tenant_id = %(t)s AND o.side_effect_type = 'notice.dispatch'
   AND o.state IN ('pending','claimed','executed') AND o.attempt_count >= %(n)s
   AND n.state = 'approved'
 ORDER BY o.attempt_count DESC, o.outbox_id
```
Including `executed` is B3's cure: an `executed` item whose notice is still `approved` is a strand in its retry loop.

**`unknown`:** `[{notice_id, card_id, notice_state, channel, count, since}]` for `outcome_ambiguous` rows of notices in `dispatching`/`notice_active`, `since = min(updated_at)`.

**The contract says (A9):** *"a notice that is resolved or expires leaves `unknown` although its people's outcomes stay unknown and untasked; the per-person truth stays in the rows, the case room's aggregate and the export."*

**No person-data:** no `recipient_ref`, `endpoint`, `page_token` or `receipt_ref`.

### 1.5 Thresholds (all PROVISIONAL, ruling 72; D4 FIRST, with ruling 72's "in the row" read as the register's row)

- **A = `SEND_AMBIGUOUS_AFTER_SECONDS = 60`** (`worker.py`, beside `BEAT_SECONDS` :343). Ratifying it means promising that a send silent for 60 s is recorded as unknown, and that the real adapter always answers or times out sooner.
- **R = `STALE_CLAIM_GRACE_SECONDS = 30`** (`worker.py`). Ratifying it means a claim silent for its whole lease plus 30 s returns to re-validation.
- **N = `REFUSED_AFTER_ATTEMPTS = 3`** (`rail_read.py`). Ratifying it means that after three attempts a send is shown as repeatedly refused. **Nothing is ended by it.**
- **What `attempt_count` counts:** fence refusals (`_release`) plus reaps.
- **Already in the tree and unratified:** `run_send`'s 60-s lease (:545-546) and `BEAT_SECONDS`. A person's worst delay at B2/B3 is about lease + R + one beat.
- **The register** (`exchange/PROVISIONAL_SETTINGS.md`) is NOT FOUND; the hand creates it (D8).

### 1.6 Failure cases

- **The worker dies mid-recovery.** Every move is one statement or one row transaction, and every predicate excludes what already moved. The next beat completes the work.
- **Two workers.** Each row, item or notice moves once, and the counts sum. For a stale claimant past the fence, see §1.3.
- **The database refuses.** The step is recorded; the drain still runs (witness A5).
- **The seam is absent, or is the Cut C fake** (:1675). Nothing is recovered. This is D2's recorded cost.
- **The clock moves.** A forward jump of at least lease + R reaps live claims. At B2 the fence refuses anyway. At B3 the claimant fails closed at its lock, so the record stays true. Never twice.
- **A human acts at the same moment.**
  - A withdraw before the reset: the notice leg spares the item, which stays `executed` for good (witness I-B2's S1).
  - A withdraw after the reset: `claim_for_send` refuses in `current_epoch` (:359) before any write, so the item stays `pending` until `complete_recalls`, which runs only in the terminal organ.
- **Strand 3's cost (A12).** Activation caps the `delivery.release_refused` seals of an expired `dispatching` notice at one. The next beat's lifecycle then ends the notice.

---

## §2 What the machine may not do

- **Never sends twice** (§1.3). The unit adds no call to `seam.send`.
- **Never leaves `pending` over a dispatched notice** (the lock).
- **Never re-drives** a `sending` or ambiguous row. The resend is G-A10-b.
- **Never re-arms** (0097).
- **Never ends a named human's approved send.** It writes no `dead_letter` (F-1).
- **Never pages** (F-1), **never tasks** (F-2), **seals no new word.** Reaps and activations are unsealed, like every rail move today.
- **A2, named.** A strand whose case token was revoked after its first fence would, if reset, be re-claimed with an empty pinned token list and fly, because the fence compares lists (:860). The unit therefore spares such a strand: it rests `executed`, listed nowhere, since it gains no attempts. **The same hole already exists for any `pending` item** (pre-existing, not widened). No production code writes `revoked_at`.
- **Never reads the beat's `now`,** never runs inside a caller's transaction, and serves no person-data.
- **A swept row is never upgraded:** a later DLR for it is refused for lack of a `receipt_ref`.

**What the machine CAN now do, said:**
- send a claimed or executed strand late;
- make a stranded notice resolvable or expirable, after which its card can close and its slot read `served`;
- through that resolve or expiry, withdraw a formerly stranded notice's `queued` rows;
- mark unknown a row whose live worker's wire call runs longer than A.

---

## §3 What a person sees

- **Recipient.**
  - B2/B3: the notice arrives once, about 90–120 s late.
  - B4/B5/B9: it arrives once on the next beat.
  - B6/B7: nothing more is ever sent. If the text arrived, the recipient's page works for any row (`app.py` `LIVE_STATES`).
  - **Nobody is told otherwise.** This is canon's *"an indefinite visible hold is a drop with a dashboard entry"* (`ARCHITECTURE.md:827-828`).
- **Operator.**
  - A stranded notice now reads *"live"* (seated, `lexicon.ts:332`) where it read *"going out now"* (`:325`) forever.
  - The case room's open read (`GET /api/console/cards/{card_id}/notices`, `console_api.py:962`) renders `outcome_ambiguous` raw.
  - The new read is API only.
  - The one act available is the existing withdraw (`POST /api/console/notices/{id}/withdraw`, :1607).
- **Maintainer:** `dispatch.recovered` in the beat log; step failures in `errors["dispatch"]`.
- **Verifier:** sees the sweep's `delivery.state_changed` (no `wire` key). It cannot see a reap or an activation.
- **Two readers whose answers move (A10; they belong to F-2).**
  - `confession_reach`: a stranded harmed person's tally reads `pending` (`sending` ∈ `_PENDING`, :1433), and after the sweep reads `unknown` (:1595). Both are ratified words.
  - `correction_holds`: an ambiguous-only harmed person is held under `unreached`, whose comment says *"the clock is running"* (:471). That is false for them. The hold is the safe direction.

**Words, and whether each is seated:**
- `delivery:outcome_ambiguous` — null (:370).
- `delivery:sending` — null (:372).
- `event:delivery.state_changed` — null (:191).
- A rail-state axis — NOT FOUND.
- Labels for the read — none.
- `SEATED_SENTENCES_2026-09-24.md` has none of these.
- **Nothing in this unit authors a sentence.**

---

## §4 The paths

No migration.

**Files a maker may change — none of them bound:**

| Path | Change | Bound? |
|---|---|---|
| `packages/spine/notify/send.py` | the claimant lock in `run_send`; `mark_ambiguous`; `_activate → bool`; `activate_stranded`; prose at :51-63 and :79-85; `resume_send`'s docstring → "the single-notice library door" | no |
| `packages/spine/notify/dispatch.py` | `reap_stale_claims`, `_EXECUTED_STRAND`; prose at :53-76, :209, :1049-1056 | no |
| `packages/spine/worker.py` | A, R; `_recover_sends`; `_dispatch`; prose at :196-206 | no |
| `packages/spine/console/rail_read.py` | new | no |
| `packages/spine/api/console_api.py` | the route | no |
| `packages/spine/notify/lifecycle.py` | prose at :580-581 | no |
| `packages/spine/tests/test_send_deferral.py` | a new class and module-level apparatus, inserted **before** `if __name__ == "__main__":` (:327) | no |
| `packages/spine/tests/test_notify_dispatch.py` | docstring prose at :398 | no |
| `ARCHITECTURE_MAP.md` | `python3 tools/archmap.py > ARCHITECTURE_MAP.md` | no |

**Prose that must survive every rewrite (A7):**
- nothing is dead-lettered for failing;
- nothing pages;
- there is no screen;
- an ambiguous person is never re-sent to and never tasked;
- `executed → pending` is taken only by the reaper, under the item lock, never by a fence's loser.

**The fourteen bound files — each unchanged by this unit** (`tools/stranger_sources.json`; `tools/stranger.py::check_source:132`): `tests/__init__.py`, `db_util.py`, `local_tsa.py`, `stranger_capture.py`, `test_capability_ledger.py`, `test_journey_1…5`, `test_living_loop.py`, `test_third_party_verifier.py`, `tools/stranger.py`, `verifier/verify_libration_export.py`.
- The witnesses **import** `test_living_loop` and `test_third_party_verifier` (as journeys 4 and 5 do) and never edit them.
- Journeys 3 and 4 carry docstring sentences this unit makes stale: journey 4 `:58-66` and journey 3 `:78-85`. **They are not edited** (D10).

**Incumbent instruments:**

| Instrument | Moved? |
|---|---|
| `test_stranger` | Not moved; nothing bound changes. The tip is RED on Cut C's line (PR-132), unchanged by this unit. |
| `test_living_loop` organ list | Not moved (no organ). |
| `test_suite_integrity` (:282-342) | The class names no `DSN`, no `TENANT` and no `.connect(`. It uses `os.environ["SPINE_DATABASE_URL"]`, `loop.T1`, `worker._connect`, `races.cutc_watch` (A3). |
| `test_tenancy_guard` (:537-640) | Satisfied: both teeth. |
| `test_console_route_guard` | Derived; the route is gated. |
| Journey 1's `SESSIONLESS` (:178-190, :512) | Not moved (gated). |
| `test_archmap` | Regenerate. |
| `test_migrations`, access matrix, RLS, tenant coherence | Not moved (no relation or grant). |
| `test_assignment_words`, `test_console_lexicon`, `test_human_act_actor` | Not moved. |
| `test_notice_templates` | Not moved (substring discipline above). |
| `test_capability_ledger` | Not moved (no row edited). |
| `resume_send` callers | 14 lines in 5 modules (`git grep -cE "resume_send\("`); unchanged. |
| `mark_ambiguous` callers | `test_send_worker.py:343` (`swept == 1`: still an `int`, one row moved); `test_send_deferral.py:316`. |

**Every incumbent test that reads the rail item's state after a send, and why it still holds:**
- **`test_confession.py:531, :548, :584, :605, :607, :648`** — `_drive` (:443-453) claims and fences only, so it never reaches the new lock. The reaper runs only inside a beat.
  - The class's only beat is at :1723 (#10). It could reset #8's strand only if #9 took more than lease + R; then it would send #8's confession inside #10's beat.
  - #10's assertions (:1724-1797) read only `orphan` and `real`, so they hold. The timing is unmeasured (§9).
- **`test_notify_dispatch.py:168, :386, :588`; `test_send_policy.py:166, :395`; `test_walk_join.py:310`; `test_walking_skeleton.py:209`** — the fence or the walk; no `run_send`, no beat. They hold.
- **Journey 4:**
  - :404 `pending`: the claim was refused before any write (:722).
  - :426 `pending`: after `_release`.
  - :438 `executed`: the send commits the claimant lock on its own `executed` claim; the lease is fresh.
  - The held beat (:415, 1-s lease at :413) cannot reap unless its dispatch organ starts more than 31 s after the claim.
  - The later real processes (:463, :506) carry no wire, so no recovery runs.
- **`test_terminal_organ.py`:**
  - :1531 `pending`: a draft's arm; the reaper takes only `claimed`/`executed`.
  - :1574 `claimed`: a 600-s lease (:1553-1554).
  - :1587-1588 and :1646-1647 `dead_letter`: never touched.
- **Counts only** — `test_living_loop.py:1536-1652`, `test_console_reject.py:497`, `test_lifecycle.py:1133`, `:1209`: the unit inserts or deletes no rail row.
- **The claimant lock on every incumbent `run_send`:** each one reaches its dispatch transaction only after its own claim and fence committed under its own claimant, so the lock always finds its own `executed` claim. No test patches `claim_for_send` or `proceed_to_wire` (grep).

---

## §5 The witnesses, red first

**Where they live.** One new class, `SendCrashRecovery`, at the end of `packages/spine/tests/test_send_deferral.py` (shard 4 of 6 at the tip; `shards_v2.py` replicates `statespec_shards.py::partition:268-282`). Its subject already covers the ambiguity sweep and the release path (module header :10-19).

**What it borrows:**
- the living campus, on journey 4's pattern (`test_journey_4…:184-200`): `setUpClass = loop.LivingLoop.__dict__["setUpClass"]` (:503, `prepare_living_campus` :404), `tearDownClass` (:508), `setUp` (:599), `_beat` :558, `_understanding` :513, `_report` :702, `_notice_of` :639, `_rows` :679, `_sign_in` :696, `_authority` :2491, `_one_authority` :2578, `_skeptic` :2597, `_close_the_circuit` :1847, `_health_outcomes` :1824;
- `_until = races.GovernedHandoffCutCConcurrency._until` (`test_governed_handoff_races.py:736`);
- `races.cutc_watch` (:328) — `CutCCursor.execute`'s `before_statement` hook (:290); `CutCWatch`'s at-commit `'exit'` → `os._exit(31)` (:320).

**Module-level apparatus, to be written:**
- `DurableWire`: `wire = "fake"`; appends each `client_ref` with flush and fsync, then `os._exit(29)` after its Nth call. NOT FOUND in the tree.
- `sendcrash_child_main(spec)`: modes `die_after_call`, `die_before_fence` (exit 41 before the statement containing `SET state = 'executed'`) and `die_before_dispatch_commit` (at-commit on a transaction containing `SET state = 'dispatching'`).
- Run like `cutc_child:430`: `subprocess.run(..., timeout=120)`.

**Rules for every witness:**
- Isolated witnesses age `lease_expires_at` and `updated_at` by SQL (A13; precedents `test_send_worker.py:340-343`, `test_send_deferral.py:311-314`; `spine.outbox` has no trigger).
- W1 keeps one real wait.
- Every wait has a named bound. Every pause is released in `addCleanup`, and every thread is joined with a bound.
- Each test first reads a precondition — no claimed item, no `executed` item whose notice is `approved` with no row, no `sending` row, no `dispatching` notice — so its counts are exact. It ends by withdrawing its own strands through the route.

**W1 — end to end.** *Failure modes:* a stranded `dispatching` notice never activates; a `sending` row never reaches an honest state; recovery resends a row that may have reached the wire; the sweep takes a young row; the operator is not shown the unknown.
- **Construction:** `POST /api/reports`, then a beat, then `…/approve`. A child beat with `DurableWire(N=2)` dies after recording Tam (order `loop-okafor`, `loop-tam`, `loop-wren`; Nadia said STOP at `test_living_loop.py:495-500`).
- **The child's exit and the state it left:** exit code 29; okafor `gateway_accepted`, tam `sending`, wren `queued`, notice `dispatching`.
- **Parent beat 1 (with `sign`):**
  - (a) `errors == {}`;
  - (b) the file has okafor, tam and wren once each;
  - (c) tam is still `sending`;
  - **(d) the notice is `notice_active`.**
- **Then:** poll the database until `now() > tam.updated_at + 60 s` (bound 120 s). Parent beat 2: tam `outcome_ambiguous`, detail `stuck in sending > 60s`; the file is unchanged.
- **The read and the proof:**
  - A cookieless `GET /api/console/rail` answers 401. This is a carved-out security refusal; its σ is not counted (A4), because journey 1 and the route guard already refuse it.
  - Signed in, the read lists this notice's sms `count: 1`, and its text holds no `loop-`, `+1555015` or `@example.edu`.
  - `_one_authority`, then `_skeptic` is GREEN, with tam showing exactly one `queued→sending` (`wire` fake) and one `sending→outcome_ambiguous`.
- **First RED, (d) — predicted, not run.** Every earlier assertion holds already, because `release_deferred` drives wren today.
- **σ:** remove the `activate_stranded` call. Further σs that redden W1: the sweep call; the age predicate (red at (c)).
- **About 75 s.**

**I-1 — isolated.** *Failure modes:* FM7, a dead claimant's item stays `claimed` forever; FM8, a strand stays `executed` forever.
- **Construction:** notice 1, then a `die_before_fence` child. Notice 2, then a `die_before_dispatch_commit` child (exit 31). Age both leases by SQL; one parent beat.
- **First RED — predicted, not run:** notice 1's recipients have 0 calls in the file (`_pending_items`, :828).
- **Then:** notice 2's recipients once; both items `executed`, `attempt_count` 1; `recovered.claims == 1`, `executed_strands == 1`.
- **σ:** remove the claimed arm. Removing the executed arm reddens notice 2's count.
- **About 10 s.**

**I-B1a — isolated, driving the race.** *Failure mode:* a claimant past its fence wakes after a reset and dispatches over a `pending` item.
- **Construction:**
  - Worker X beats on `races.cutc_watch(..., before_statement=…, before_begin=…)`. It sets a flag when the fence statement runs, then pauses at the next BEGIN (its dispatch transaction), holding no lock.
  - Age X's lease by SQL.
  - Worker Y beats on a watched connection that pauses before its first `UPDATE spine.outbox SET state = 'claimed'`.
  - `_until(y_paused or Y done, 60)`.
- **First RED — predicted, not run:** `assertTrue(y_paused)`. Before the build nothing returns X's item.
- **Then:**
  - The item reads `pending`.
  - Release X: X's run raises `EpochStale` naming the item; its notice is still `approved` with zero rows; `dispatch.refused` names it.
  - Release Y: Y claims, fences and sends.
  - Across both wires each recipient appears once; the item is `executed` under Y's claimant; `attempt_count` 1; the notice `notice_active`.
- **σ-B1-1:** delete the claimant lock statement. Red at "X minted nothing" — X dispatches, Y's claim is refused, and the item stays `pending`. **Never-twice stays green under this σ, which is right: it is held by the notice compare-and-swap.**
- **About 10 s.**

**I-B1b — isolated, driving the race.** *Failure mode:* a reset lands over a claimant that holds its dispatch transaction open.
- **Construction:**
  - X pauses at BEGIN after the fence. Age the lease by SQL. Release X to a second pause before `UPDATE spine.notices SET state = 'dispatching'`; after the build, X then holds the item lock.
  - Y beats on `worker._connect`.
  - `_until(Y blocked or Y done, 60)`. "Blocked" is read from `pg_stat_activity` for `y_conn.info.backend_pid` with `wait_event_type = 'Lock'`.
  - X is released only on that observed condition (door 4659 A1's rule).
- **First RED — predicted, not run:** `assertTrue(y_blocked_seen, "the reaper never waited on the claimant's lock")`.
- **Then:** the item stays `executed` under X; rows minted once; each recipient once; Y's `recovered == {claims: 0, executed_strands: 0, ambiguous: 0, activated: 0, contended: 1}`.
- **σ-B1-2:** merge statements 1 and 2 into one `SELECT … FOR UPDATE` carrying the predicate. It is red at "item `executed`", because the reset lands over the dispatched notice. **This drives the door's READ COMMITTED reasoning.**
- **σ-B1-3:** drop statement 2. Also red.
- **About 10 s.**

**I-B2 — isolated.** *Failure mode:* the reset takes an item whose notice has left `approved`. **Every notice ever sent rests `executed` with a long-expired lease, so this guard is all that stands between the reaper and every past send.**
- **Construction — a population, not one item:**
  - Three dispatched notices D1–D3, sent by one normal beat.
  - Four strands S1–S4, made by one beat on a watched connection whose hook raises `RuntimeError` at the dispatch transaction's `UPDATE spine.notices SET state = 'dispatching'`. The item stays `executed`, the notice `approved`, zero rows.
  - S1 is withdrawn through the route.
  - S3 is given a `case` token that is then revoked (fixture: `test_epoch_hold.py:170-174`, `test_notify_dispatch.py:142`).
  - Age by SQL the leases of D1–D3, S1, S2 and S3. Leave S4 fresh. One normal beat.
- **First RED — predicted, not run:** S2 is re-sent (rows exist, each recipient once, `attempt_count` 1). Before the build it has 0 rows.
- **Then:** D1–D3, S1, S3 and S4 all stay `executed` with `attempt_count` 0 and no new rows; `executed_strands == 1`.
- **σs:**
  - drop `n.state = 'approved'` → red at S1;
  - drop both the notice and rows legs → red at D1–D3;
  - drop the lease-and-grace leg → red at S4;
  - drop the revocation clause → red at S3, which flies (A2).
- **The rows leg's σ alone survives** → declared subsumed.
- **About 20 s.**

**I-R — isolated: the read (B3 and FM11/12).**
- **Construction:**
  - Item P: a within-band fence refusal. A newer ordinary-lineage snapshot is inserted by fixture (the shape of `test_notify_dispatch.py:306-313`, small count). It rests `pending`.
  - Item E: a post-fence refusal. A `routine` notice (`_beat(urgency="routine")`) with `spine.tenants.timezone = NULL` (the fixture of `test_cascade_wire.py:442`, restored in cleanup). It raises at :633 and rests `executed`.
  - Control C: refused 3 times, then retouched to `pending_approval` (fixture `test_terminal_organ.py:1501-1506`).
  - Three cycles, each: age E's lease by SQL, then beat.
- **First RED — predicted, not run:** after cycle 1, E's `attempt_count == 1` (0 before the build).
- **Then:**
  - `GET /api/console/rail` lists P (`pending`, 3) and E (`executed`, 3), both `approved`, and not C.
  - Withdraw P and E through the route; the read drops them, and neither was ever ended by the recovery.
- **σs:** drop `executed` from the rail states → red at E (B3); drop `n.state = 'approved'` → red at C.
- **About 15 s.**

**I-2 — isolated.** *Failure mode:* FM10, a second worker's sweep fails its beat or seals twice.
- **Construction:**
  - A normal beat whose wire raises `RuntimeError` on its first call (precedent `test_send_worker.py:330-337`) leaves one row `sending`. Age its `updated_at` by SQL.
  - Worker A pauses at its first `UPDATE spine.delivery_projections SET state` (:217), holding no row lock.
  - `_until(paused, 60)`. Worker B beats. `b.join(60)`, then release A. `a.join(60)`.
- **First RED — predicted, not run:** exactly one staged `sending→outcome_ambiguous` for the row (0 before the build).
- **Then:** both beats `errors == {}`; `ambiguous` sums to 1; A's `contended ≥ 1`.
- **σ:** remove the per-row `except EpochStale` in `mark_ambiguous`.
- **About 5 s.**

**A5 — isolated.** *Failure mode:* FM13, a failing recovery step stops the drain.
- **Construction:** one approved notice; one beat whose hook raises `RuntimeError("fictional fault")` at the reaper's statement 0 (text containing `FROM spine.outbox o` and `make_interval(secs => %(grace)s)`).
- **Assertions:** the notice was sent; `errors["dispatch"]` contains `reap: RuntimeError: fictional fault`; `dispatch.recovered` is present.
- **First RED — predicted, not run:** at the `errors` sentence, because before the build the hook never fires.
- **σ:** let a step's exception propagate out of `_recover_sends` → red at "sent".
- **About 5 s.**

**Projected wall time added to shard 4: about 140 s (110–160 s).**
- The components:
  - W1's single real wait of about 60 s;
  - one container build, 127 migrations and the living campus: bounded by `test_living_loop`'s whole-module 25.05 s (INV-4507, table line 91, at `cc207fd5`, a different tree);
  - about 25 beats, sub-second each on this campus;
  - three child processes and one verifier subprocess, unmeasured.
- Shard 4 measured 553.0 s in the one local oracle run (`capture.txt:26`), so it would stand near 700 s. Shard 6 is at 1214.5 s and the cap is 1,800 s.
- **This is a projection, not a measurement.**

---

## §6 Decisions for the orchestrator

**Decided in PR-129; carried, not re-opened:**
- D1 in B1's first form.
- D2, D3 (`resume_send` stays, its docstring corrected), D4, D6, D8 — FIRST.
- D7 FIRST, with B3's widening and A9 stated.
- D9: the bypass door is charged with B1's interleavings (§1.3) and A1's list.
- D5 is superseded by the coordinator's correction: the class is appended to `test_send_deferral.py`.

**Still open:**
- **D10 — stale prose in two bound files.** Journey 4 `:58-66` and journey 3 `:78-85` go stale.
  - (A) Leave them untouched, and the hand dockets the sentences for the next binding act, which is the founder's (FF-9).
  - (B) Edit them. That is not possible without his authorization.
  - First (A).
- **D11 — which module.**
  - (A) `test_send_deferral` (shard 4, 553.0 s; its subject is the sweep and the release).
  - (B) `test_send_policy` (shard 5, 596.1 s; subject: freeze and cap).
  - First (A).
- **D12 — the read's name.** (A) `rail`. (B) `in-flight`. First (A).

---

## §7 Forks for the founder (none built by this unit)

### F-1 — repeatedly refused sends

Canon: *"a repeatedly-failing item dead-letters VISIBLY on the §8.1 page list, never silently"* (`ARCHITECTURE.md:909-911`).

**(a) Show only** (this unit: the read at N; a human's withdraw ends the send).
- *Cost:* no one is pushed; an operator must look.
- *Forecloses:* nothing.
- *Recommendation:* second.
- *Judgment asked:* "May a repeatedly refused send stay retried and merely listed, with neither a dead-letter nor a page?" **This departs from canon's letter on both counts.**

**(b) Dead-letter at N, plus a page subject** (a migration widening `pages.subject_kind`, the 0121 precedent).
- *Cost:* a migration, and an on-call page.
- *Forecloses:* **any later flight on that approval**, because 0097 forbids re-arming.
- *Recommendation:* not recommended.
- *Judgment asked:* "May the machine end a named human's approved send after N refusals?" This is the letter of canon.

**(c) Page at N, never end.**
- *Cost:* a migration and a page.
- *Forecloses:* nothing.
- *Recommendation:* **first.**
- *Judgment asked:* "Is paging without dead-lettering an acceptable reading of §5.7?" **It departs from canon's letter, "dead-letters" (A14).**

### F-2 — is a person whose only row is ambiguous owed a last inch before G-A10-b?

restore_reach says *"NOT ruled"*. The two readers that move (A10) are `confession_reach` (pending → unknown) and `correction_holds` (`unreached`, whose own comment promises a clock that never runs).

**(a) A swept row counts as closed** in `_CLOSED`, with reason `unreached_timeout` (seated, `lexicon.ts:402-404`; whether it fits is his to say).
- *Cost:*
  - a task per unknown person;
  - `correction_holds` then reads `last_inch_open`, which is true;
  - journey 3's disclosure pin (`:46-51`) must move — and **journey 3 is bound, so that unit's integration waits on his authorization of a re-binding (FF-9).**
- *Forecloses:* nothing.
- *Recommendation:* **first.**
- *Judgment asked:* "Is an unknown outcome a closed channel for the last inch, and does that sentence fit it?"

**(b) Nobody is tasked until the resend exists.**
- *Cost:* canon's drop with a dashboard entry, and the false `unreached` word stands.
- *Forecloses:* nothing.
- *Recommendation:* second.
- *Judgment asked:* "May unknown people wait untasked until G-A10-b?"

**(c) A new reason word.**
- *Cost:* a migration, a lexicon key, §11, his sentence.
- *Forecloses:* nothing.
- *Recommendation:* third.
- *Judgment asked:* "Do you want a distinct word for 'unknown' on the last inch?"

### F-3 — the screen for the read

The words listed in §3 are unseated.

**(a) Seat words for a minimal list.**
- *Cost:* his sitting.
- *Forecloses:* none.
- *Recommendation:* first.
- *Judgment asked:* "Will you seat the list's words?"

**(b) Ship raw literals.**
- *Cost:* an operator reads machine terms.
- *Forecloses:* none.
- *Recommendation:* third.
- *Judgment asked:* "May this screen render raw?"

**(c) API only until the words are seated.**
- *Cost:* the list is invisible to anyone without an API client.
- *Forecloses:* none.
- *Recommendation:* second.
- *Judgment asked:* "May the read stay API-only?"

### SR-4's weekly batch (not forks)

A, R and N, plus the existing unratified lease of 60 s and `BEAT_SECONDS`.

---

## §8 The cut

- **U1 — the witnesses (maker 1, ordinary door).** Commit 1 adds the class and the apparatus to `test_send_deferral.py` on a branch off `276fde73`. *Done:* each witness's run line is red at its named first assertion, and the reds are kept.
- **U2 — the build (maker 2; an ordinary door plus the never-twice bypass door).**
  - *Done:*
    - U1 is green;
    - every σ is kept as a diff with its red run line;
    - these modules pass whole: `test_send_deferral`, `test_send_worker`, `test_confession`, `test_notify_dispatch`, `test_terminal_organ`, journeys 1–5, `test_living_loop`, `test_tenancy_guard`, `test_console_route_guard`, `test_archmap`, `test_suite_integrity`, `test_stranger` (RED only on PR-132's cause);
    - the root runs the full oracle.
  - U2 is not built beside the SMS distress unit (PR-126 (6)). U1 may run beside anything.
- **U3 — the hand's records.**
  - Register entries (D8) and presumed rulings D10–D12.
  - E\* admission of W1 after landing.
  - F-1 to F-3 into the digest.
  - A docket line for D10's stale prose.

---

## §9 What I could not establish

1. **Every first RED and every σ outcome.** Nothing was run; each is predicted from reading.
2. **B1 rests on PostgreSQL READ COMMITTED semantics** — a waiting `SELECT FOR UPDATE` re-checks only an updated target row version, and a later statement takes a new snapshot. This is reasoned. I-B1a and I-B1b exist to drive it.
3. **Runtimes:** the class's projected 140 s and shard 4's resulting time.
4. **test_confession's #9 duration**, and so whether #10's beat resets #8's strand.
5. **Journey 4's held-beat latency on CI** (a margin of 31 s, reasoned).
6. **The real adapter's slowest call** (A).
7. **Whether a zero-row dispatched notice can exist** (the notice leg covers it regardless).
8. **psycopg's `_exec_command` path**, relied on by `CutCWatch` — not re-measured.
9. **Whether `pg_stat_activity`'s `wait_event_type` reads `Lock` on this server version** for a row-lock wait — not run.
10. **Whether the SMS distress unit touches `worker.py`** — not read.

---

## What changed since v1

- **B1** → §1.3: the claimant lock, the reaper's lock then later re-read, both SQL texts, the lock orders, the no-deadlock argument; witnesses I-B1a and I-B1b with σ-B1-1 to σ-B1-3.
- **B2** → §1.3 (`_EXECUTED_STRAND`, subsumption declared) and §5 I-B2 (a population, four σs).
- **B3** → §1.4 (`executed` in `refused`) and §5 I-R.
- **A1** → §1.3's per-case table.
- **A2** → §1.3's revocation clause, §2, I-B2's S3.
- **A3** → §4 and §5 (no `DSN`/`TENANT`/`.connect(` in the class).
- **A4** → §5 W1 (the 401 leg kept, its σ not counted).
- **A5** → §5 A5.
- **A6** → corrected: `dispatch.py:555`, `:359` ("never claimed", §1.6), `send.py:980-1006`, `:1096`, @C organ `:1730`.
- **A7** → §4's list of prose that must survive, and `dispatch.py:1049-1056` added.
- **A8** → §1.4 (`rail`; `in-flight` as the alternative).
- **A9** → §1.4's contract sentence.
- **A10** → §3 and F-2.
- **A11** → §1.2 (the catch, and the pre-existing limit named).
- **A12** → §1.6.
- **A13** → §5 (aging by SQL, every bound named).
- **A14** → F-1.
- **A15** → §1.3.

## The cut — the maker's commits and paths

1. **Commit 1 (U1, red):** `packages/spine/tests/test_send_deferral.py` only.
2. **Commit 2 (U2):**
   - `packages/spine/notify/dispatch.py`
   - `packages/spine/notify/send.py`
   - `packages/spine/worker.py`
   - `packages/spine/console/rail_read.py` (new)
   - `packages/spine/api/console_api.py`
   - `packages/spine/notify/lifecycle.py` (prose)
   - `packages/spine/tests/test_notify_dispatch.py` (docstring :398 only)
3. **Commit 3 (U2):** `ARCHITECTURE_MAP.md`, regenerated.

**No other path.** None of the fourteen bound files. No sealed path. No binding of any kind.
