*Saved by the orchestrator from investigator 4684's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# PLAN v3 — send-crash recovery (G-A10-a; serves AC-10, J-3.delivery and J-4). Investigator 4684, report-only. One standing document; no new design.

## Basis

- **Tips.** The product checkout W2 is at `1be34465a26686865a02027b66069b2bfc4de706` (`git rev-parse HEAD`); the records checkout C is at `07ff40df`.
  - `git diff --stat 276fde73 1be34465` names one file: `packages/spine/tests/test_governed_handoff_races.py | 301 +`.
  - Every product file is byte-identical to `276fde73`.
  - **Every line anchor below was re-taken in this run with `git -C W2 show 1be34465:<path> | grep -n …`, never from memory.**
- **Texts consolidated, in precedence order** (a later text overrides an earlier one, and v3 carries only the later text):
  1. my plan v2 (`…/4684/PLAN-V2.md`);
  2. Amendment 1 (`…/4684/PLAN-V2-AMENDMENT-1.md`);
  3. door 4688's `RECHECK-REPORT.md`, whose advisories PR-136 adopted;
  4. door 4688's `RECHECK-2-REPORT.md` (SAFE), whose eleven advisories PR-137 (1) adjudicates;
  5. PR-134 (D10–D12, the cut), PR-136 and PR-137 in `PRESUMED_RULINGS.md` (`:1477`, `:1493`, `:1501`).
- **I ran nothing.** No worktree, no container, no test.
  - Door 4688 measured PostgreSQL 18.6 semantics on shaped tables (`drive_b1.log`, `drive_b1_amend.log`), and I cite its lines.
  - **Every first red below is predicted, not run.**
- **Effort:** my definition pins extra-high; the founder asked for high. I ran as defined.

---

## §0 What exists (at `1be34465`)

**The send path (`notify/send.py`):**
- `run_send:522` runs, in order:
  - the claim, with `lease_seconds=60` (`:545-546`);
  - the fence (`:547-548`);
  - a read of the rail item for its payload only (`:552-555`);
  - three post-fence `ValueError`s, at `:571`, `:588` and `:633` (no campus timezone for a held class);
  - the dispatch transaction (`:650`), whose first statement today is `UPDATE spine.notices SET state = 'dispatching' … AND state = 'approved'` (`:659-662`), followed by the only production row inserts (`:701`, `:713`);
  - `_drive_queued` (`:730`) and `_activate` (`:761`).
- `_move:164` commits in its own transaction (`:214`); its UPDATE text starts `"UPDATE spine.delivery_projections SET state = %(to)s"` (`:217`), and its compare-and-swap is `"AND state = %(expect)s"` (`:225`).
- `_drive_queued:803` commits `queued→sending` before `seam.send`, which is called at `:1022` and `:1025` and nowhere else in production.
- `_activate:1049` runs `UPDATE spine.notices SET state = 'notice_active'` (`:1055`) and seals nothing.
- `resume_send:1070` calls `verify_hold_epoch` at `:1096`. It has no production caller.
- `release_deferred:1119` covers `n.state IN ('dispatching','notice_active')` (`:1177`) and catches `EpochStale` only (`:1198`).
- `mark_ambiguous:1750` writes `detail = stuck in sending > {n}s` (`:1774`) and returns `len(stuck)` (`:1775`).
- `EpochStale` is imported at `:125-126`. The module-docstring paragraphs this unit rewrites are at `:51` and `:79`.

**The rail (`notify/dispatch.py`):**
- `_assert_connection_contract:154`, whose refusal sentence *"leaving a claim no reaper will ever return"* is at `:209`.
- `current_epoch:244`:
  - `expired = (n.expiry IS NOT NULL AND n.expiry <= now())` at `:262`;
  - the EXPIRED refusal at `:346`;
  - the "not approved" refusal at `:359`.
- `verify_hold_epoch:455`:
  - its expiry at `:527`;
  - its false sentence *"The expiry sweeper ends the notice"* at `:555`;
  - its revocation leg (`kind = 'case'`, `any_revoked and not any_live`) at `:580-594`.
- `claim_for_send:704` calls `current_epoch` (`:722`) before its `UPDATE … SET state = 'claimed'` (`:725`).
- `proceed_to_wire:738`:
  - the courtesy check at `:773`;
  - the fence `UPDATE spine.outbox o SET state = 'executed'` at `:833`, with the live-token compare at `:860`, the subsumption-comment convention at `:861`, and `AND o.lease_expires_at > now()` at `:1023`.
- `_release:1037`, whose comment *"`executed → pending` is not in it"* is at `:1049-1056`.
- The header's gaps: NO REAPER (`:53`), NO DEAD-LETTER (`:61`).

**The worker (`worker.py`):**
- Header bullets `:196-206`; `BEAT_SECONDS = 30` (`:343`); `_connect:374`, which sets no timeout.
- `_pending_items:815` selects `pending` only (`:828`).
- `_dispatch:833` runs arm (`:844`), the drain (`:846`; refusals at `:855`/`:858`) and `release_deferred` (`:869`).
- `class _Partial:1210`, taking one sentence (`:1215`).
- The terminal organ calls `complete_recalls` at `:1477`.
- `beat:1646`:
  - the claimant defaults to `spine.worker:{os.getpid()}` (`:1668`);
  - a Cut C fake is routed away with `sms_adapter = None if handoff_fake is not None else adapter` (`:1675`);
  - `organ:1677`, with the stop check at `:1682`, `_Partial` handling at `:1690` and the world path at `:1704`.
- The organs run in this order: `emergency_handoff` `:1714`, `lifecycle` `:1725`, `dispatch` `:1730`, `last_inch` `:1734`, `chain` `:1736`, `terminal` `:1742`.
- `main:2313` calls `run_forever(… understanding=…, window_at=…, sign=…, trusted_ca_pem=…)` at `:2412-2414` **with no adapter**.

**The schema (unchanged since v2's reading):**
- Delivery states are defined at 0070:46-50. `UNIQUE (tenant_id, notice_id, recipient_ref, channel)` is at 0070:48-52, and the no-delete trigger at 0070:94.
- The last definer of the edge list is 0089:131-150: there is no edge out of `outcome_ambiguous` and none into `queued`.
- Outbox states: 0002:196-197. `spine.outbox` carries no trigger. Nothing in production writes `acknowledged`. The one writer of `dead_letter` is `lifecycle.py:585`. 0097's index covers every state.
- 0064's live-token index is partial, `WHERE revoked_at IS NULL` (`0064:26-28`).
- 0126 counts `approved`, `dispatching` and `notice_active` as live (`:50`, `:95`).

**Lifecycle and neighbours:**
- `lifecycle.py`: `resolve` leaves `notice_active` only (`:127`); `withdraw_approved` leaves `approved` only (`:155`); `_SERVES` is at `:165`; `expire_due_notices` reads `notice_active` only (`:486`); `complete_recalls:560`.
- `restore_reach.py` locks a notice `FOR NO KEY UPDATE` (`:760`), then reads in a separate statement (`:762`).
- `store/fold.py` holds `chain_state … FOR UPDATE` for the whole fold (`:229-237`).
- `triage/handoff.py` bounds its own waits with `SET LOCAL lock_timeout = '250ms'` (`:212`, `:749`).

**What follows, from the bytes.**
- Every notice ever sent rests `executed` with a long-expired lease.
- Three strands exist today with no crash:
  1. a mid-loop freeze leaves the notice `dispatching` forever;
  2. a post-fence `ValueError` leaves the item `executed` and the notice `approved` with no rows, reported once;
  3. an expired `dispatching` notice gets a `delivery.release_refused` sealed on every beat, forever.
- **In production only a confession is `approved` with an expiry:**
  - `compose.py:547-553` inserts none;
  - ordinary notices get theirs at dispatch (`send.py:658-660`);
  - the only other writer is `confession.py:1386`.

---

## §1 The design

All recovery runs at the head of the existing `dispatch` organ. There is no new organ, no migration, no new literal and no new call to `seam.send`.

### 1.1 The boundaries of one send

| # | Committed by | State if the process dies right here | Can the next beat tell? | Lawful act |
|---|---|---|---|---|
| B0 | Approval (route) | notice `approved`, no rail item | yes | arm (exists) |
| B1 | `_arm_approved` INSERT | item `pending` | yes | drain (exists) |
| B2 | Claim (`:725`, lease 60 s) | item `claimed` | yes: the lease has passed | **reap → `pending`**. The fence refuses an expired lease (`:1023`). |
| B3 | Fence (`:833`) | item `executed`, notice `approved`, **zero** rows | yes: rows mint only when the notice leaves `approved` | **reset → `pending`** under the item lock (§1.3), then re-fenced |
| B4 | Dispatch transaction | notice `dispatching`, rows `queued` | yes | drive (`release_deferred`, `:1177`) **+ activate** |
| B5 | Consent withheld (`:980-1006`) | row suppressed or still queued | yes | as B4 |
| B6 | `queued→sending` committed, wire not called | row `sending` | **no** | mark ambiguous after A; **never re-drive** |
| B7 | Wire called, answer not recorded | row `sending` | no | as B6 |
| B8 | Answer recorded | the rest still queued | yes | as B4 |
| B9 | Due rows driven, not yet activated | notice `dispatching` | yes | activate |
| B10 | DLR webhook | outside the beat (PR59) | — | none |

### 1.2 Recovery inside `_dispatch`

```python
def _dispatch(conn, *, tenant_id, adapter, claimant, email_adapter=None):
    recovered, trouble = _recover_sends(conn, tenant_id=tenant_id)
    armed = _arm_approved(...)                      # unchanged
    ...                                              # the drain, unchanged
    try:
        released = release_deferred(...)
    except Exception as exc:                         # pre-existing escape, now reported
        if conn.closed:
            raise
        released = []
        trouble.append(f"release: {type(exc).__name__}: {exc}")
    report = {"recovered": recovered, "armed": armed, "dispatched": dispatched,
              "refused": refused, "released": released}
    if trouble:
        raise _Partial(report, "; ".join(trouble))
    return report
```

**`_recover_sends(conn, *, tenant_id) -> tuple[dict, list[str]]`** runs three steps in order. Each step is wrapped: an exception is recorded as `"<step>: TypeName: sentence"` with steps `reap`, `sweep` and `activate`, or re-raised when `conn.closed`. The next step, the arm, the drain and the release still run.
1. `dispatch.reap_stale_claims(conn, tenant_id=…, grace_seconds=STALE_CLAIM_GRACE_SECONDS)`.
2. `send.mark_ambiguous(conn, tenant_id=…, older_than_seconds=SEND_AMBIGUOUS_AFTER_SECONDS, out=recovered)`.
   - It adds `ORDER BY d.delivery_id`.
   - It catches `EpochStale` per row, as `out["contended"] += 1`.
   - It returns the rows it moved, still an `int`.
3. `send.activate_stranded(conn, tenant_id=…)`.
   - It selects `dispatching` notices `ORDER BY notice_id` and calls `_activate` on each.
   - `_activate` now returns `bool`: True when its own UPDATE moved the notice.
   - Due rows are driven by the unchanged `release_deferred`.

**Pre-existing, said plainly:** a seal refusal inside `release_deferred` (`:884-915`) still stops the release of every later notice in that beat. The catch above keeps only the report.

**`dispatch.recovered` — each count by what the code counts:**
- `claims` — items moved `claimed → pending` by this beat;
- `executed_strands` — items moved `executed → pending` by this beat, under the item lock, after a later statement found them still a strand;
- `ambiguous` — rows moved `sending → outcome_ambiguous` by this beat;
- `activated` — notices moved `dispatching → notice_active` by this beat;
- `contended` — candidates this beat listed that it did not move: their compare-and-swap matched nothing, their lock was held (skipped), or the locked re-read found them no longer a strand. Summed over the three steps.

**Every decision reads the database's `now()`,** never the beat's `now`.

### 1.3 The item lock — both sides skip a locked item

**The claimant's side.** A new FIRST statement goes inside `run_send`'s dispatch transaction (`send.py:650-651`), before `:659`:
```sql
SELECT o.outbox_id FROM spine.outbox o
 WHERE o.tenant_id = %s AND o.outbox_id = %s
   AND o.side_effect_type = 'notice.dispatch'
   AND o.state = 'executed' AND o.claimant = %s
 FOR UPDATE SKIP LOCKED
```
- If no row comes back, it raises `EpochStale` with a sentence that names the outbox id and carries, verbatim: **"returned to re-validation, or held by another process at this moment; this dispatch mints nothing"**.
- The transaction rolls back, nothing is minted, and `_dispatch` lists the refusal in `refused` (`:855`).

**The reaper's side: `dispatch.py::reap_stale_claims(conn, *, tenant_id, grace_seconds) -> dict`.**
- **Statement 0** — autocommit and plain, after `_assert_connection_contract(conn)` and `assert_session_tenant(cur, tenant_id)`:
  ```sql
  SELECT o.outbox_id, o.state FROM spine.outbox o
   WHERE o.tenant_id = %(t)s AND o.side_effect_type = 'notice.dispatch'
     AND ((o.state = 'claimed'
           AND o.lease_expires_at < now() - make_interval(secs => %(grace)s))
          OR (<_EXECUTED_STRAND>))
   ORDER BY o.outbox_id
  ```
- **A `claimed` candidate** gets one autocommit compare-and-swap. Rowcount 1 counts `claims`; rowcount 0 counts `contended`.
  ```sql
  UPDATE spine.outbox SET state = 'pending', claimant = NULL, claimed_at = NULL,
         lease_expires_at = NULL, claimed_epoch = NULL, attempt_count = attempt_count + 1
   WHERE tenant_id = %(t)s AND outbox_id = %(o)s AND state = 'claimed'
     AND lease_expires_at < now() - make_interval(secs => %(grace)s)
  ```
- **An `executed` candidate** gets its own `with conn.transaction():`
  - **Statement 1:**
    ```sql
    SELECT 1 FROM spine.outbox o
     WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s AND o.state = 'executed'
     FOR UPDATE SKIP LOCKED
    ```
    No row → `contended += 1`, leave. A locked item is, by construction, not a strand to reset at that moment.
  - **Statement 2 — a separate, LATER statement:**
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
    Then `executed_strands += 1` and COMMIT.
- **`_EXECUTED_STRAND`** is one module constant, used by statement 0 and statement 2:
  ```sql
  o.state = 'executed'
  AND o.lease_expires_at < now() - make_interval(secs => %(grace)s)
  AND EXISTS (SELECT 1 FROM spine.notices n
              WHERE n.tenant_id = o.tenant_id
                AND n.notice_id::text = o.payload_ref->>'notice_id'
                AND n.state = 'approved'
                AND (n.expiry IS NULL OR n.expiry > now())
                AND NOT EXISTS (SELECT 1 FROM spine.delivery_projections d
                                WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id)
                AND NOT (EXISTS (SELECT 1 FROM spine.approval_tokens t
                                 WHERE t.tenant_id = n.tenant_id AND t.approval_id = n.approval_id
                                   AND t.kind = 'case' AND t.revoked_at IS NOT NULL)
                         AND NOT EXISTS (SELECT 1 FROM spine.approval_tokens t
                                 WHERE t.tenant_id = n.tenant_id AND t.approval_id = n.approval_id
                                   AND t.kind = 'case' AND t.revoked_at IS NULL)))
  ```
  - **The expiry clause** is the exact complement of `current_epoch`'s `expired` (`dispatch.py:262`), on the same clock. An expired strand is not reset, because re-validation would refuse it at the claim before any write, on every beat, for ever. It bites only on confessions in production (§0).
  - **The revocation clause** is `verify_hold_epoch`'s leg (`:580-594`). A rotated token (revoked, then re-issued live) is reset.
  - **Declared, in the tree's convention (`dispatch.py:861`), not witnessed:**
    - The **rows leg** is subsumed by the notice leg: the one writer of `'approved'` moves only from `draft` or `pending_approval`. Its σ survives, and the maker says so.
    - The constant's own **`o.state = 'executed'`** is subsumed by statement 1's state leg.
    - **σ-B1-2**, statements 1 and 2 merged into one `… FOR UPDATE SKIP LOCKED` carrying the predicate. The door MEASURED it wrong even while skipping: B6, *"the reset lands over the dispatched notice"* (`RECHECK-2-REPORT.md` §C). A product witness cannot place a commit between that statement's snapshot and its lock.
  - The constant must never contain `t.body` or `SELECT body` (`test_notice_templates.py:1782-1796`).

**Single-winner, case by case** (the door's measurements are from `drive_b1_amend.log`):
- **The reaper holds the item.** The claimant skips it, gets no row and mints nothing (B1). The reaper resets it.
- **The claimant holds the item.** The reaper skips it (B3, 0.4 s). If the claimant commits, the next statement 0 no longer lists the item; if it rolls back, the next beat resets it.
- **The claimant committed between the reaper's statements 0 and 1.** Statement 1 takes the now-free lock, and statement 2's new snapshot sees the dispatched notice and spares the item (B5). Without statement 2 the reset lands over the dispatched notice (B5s, the σ of I-B1c).
- **Two reapers.** The second skips (B4, 0.002 s).

**What the skip costs.** In the double race (B2): a second reaper that listed the item before the first reset it, against a fresh claimant.
- The fresh claimant can meet that reaper's lock, fail closed, and leave its freshly fenced item a strand until lease plus grace.
- The send is late by about lease + grace + one beat, and is sent once.
- There is no deterministic livelock. Each round needs a fresh coincidence inside a millisecond lock window, and every round ends with one send.

**The invariant (PR-137):**
- "no waiter on an `executed` item's lock; every other outbox-row wait is between single autocommit statements that hold nothing";
- an INSERT never waits on a row's lock. So the confession's arming transaction (`confession.py:1386`, `:1416`), which holds its notice and inserts an outbox row, cannot wait on an existing row.
- The claimant, once it holds its item, may wait at the notice update and at its inserts.
- **No cycle can pass through an outbox row.** The bypass door is charged with attacking exactly this.

**Which never-twice mechanism holds which case:**
- **The fence** (`:833`, `:1023`): claimants not yet past it.
- **The notice compare-and-swap** (`:659-662`), with 0070's UNIQUE and the no-delete trigger: the reset's race whenever two dispatchers reach it — for example after a PID collision, or if the claimant's lock were removed.
- **The row compare-and-swap** (`:225`): concurrent drivers of one row.
- **0089's edge list:** re-queueing.
- **The item lock holds the RECORD.** The rail never reads `pending` over a dispatched notice.

**The claimant is a PID (A15).** The claimant lock's load-bearing leg is `state = 'executed'`, not the claimant string. On a PID collision across containers, a stale claimant can dispatch on its own earlier fence. It still sends once, the record stays true, and the gap between its fence and its dispatch is today's gap.

**The frozen-claimant ceiling (A2).**
- A claimant that never lets go strands its item until its session ends.
- The reaper's `contended` count, each beat, is the only signal. The read does not list the item (`attempt_count` 0, no expiry).
- The database's own bound is `idle_in_transaction_session_timeout` on the worker's role. That is a deployment decision and the founder's; it goes with E-26.

### 1.4 The read: `GET /api/console/rail`

- **Where:** `packages/spine/console/rail_read.py::read_rail(conn, *, tenant_id) -> RailRead`, with pydantic `extra="forbid"`.
- **The route:** `@router.get("/rail", response_model=RailRead)` behind `Depends(require_operator)`, on the `/quarantine` shape (`console_api.py:691`, `_conn` at `:341`).
- **Tenancy:** the module spells `assert_session_tenant(cur, tenant_id)`, and every statement carries `tenant_id = %(t)s`.

**`refused`:** `[{outbox_id, notice_id, card_id, notice_state, rail_state, attempt_count, expired}]`
```sql
… FROM spine.outbox o
  JOIN spine.notices n ON n.tenant_id = o.tenant_id
                      AND n.notice_id::text = o.payload_ref->>'notice_id'
 WHERE o.tenant_id = %(t)s AND o.side_effect_type = 'notice.dispatch'
   AND o.state IN ('pending','claimed','executed') AND n.state = 'approved'
   AND (o.attempt_count >= %(n)s OR (n.expiry IS NOT NULL AND n.expiry <= now()))
 ORDER BY o.attempt_count DESC, o.outbox_id
```
Here `expired = (n.expiry IS NOT NULL AND n.expiry <= now())`.

**`unknown`:** `[{notice_id, card_id, notice_state, channel, count, since}]` for `outcome_ambiguous` rows of notices in `dispatching` or `notice_active`, with `since = min(updated_at)`.

**The contract, in the module's docstring:**
- A notice that is resolved or expires leaves `unknown`, although its people's outcomes stay unknown and untasked. The per-person truth stays in the rows, the case room and the export.
- A claim refused for a reason other than expiry (a cap or a freeze) leaves no count and is not listed. The beat's own `dispatch.refused` names it on each beat.
- An expired item appears only transiently while it does not need a human: a claimant that fenced before the expiry and is dispatching after it, for milliseconds.
- It carries no `recipient_ref`, `endpoint`, `page_token` or `receipt_ref`.

### 1.5 Thresholds (PROVISIONAL under ruling 72; "in the row" is read as the register's row)

- **`SEND_AMBIGUOUS_AFTER_SECONDS = 60`** (`worker.py`, beside `:343`). Ratifying it means a send silent for 60 s is recorded as unknown, and the real adapter always answers sooner.
- **`STALE_CLAIM_GRACE_SECONDS = 30`** (`worker.py`). Ratifying it means a claim silent for its lease plus 30 s returns to re-validation.
- **`REFUSED_AFTER_ATTEMPTS = 3`** (`rail_read.py`). Ratifying it means that after three attempts a send is shown as refused. Nothing is ended by it.
- `attempt_count` counts fence refusals (`_release`) plus reaps.
- **Already in the tree and unratified:** the 60-s lease and `BEAT_SECONDS`.
- The register `exchange/PROVISIONAL_SETTINGS.md` is NOT FOUND; the hand creates it.

### 1.6 Failure cases and ceilings

- **The worker dies mid-recovery.** Each move is one statement or one row transaction, so the next beat completes the work.
- **Two workers.** Each row, item or notice moves once, and the counts sum.
- **The database refuses.** The failing step is recorded; the drain still runs (witness A5).
- **The seam is absent, or is the Cut C fake** (`:1675`). Nothing is recovered.
- **The clock moves.** A forward jump of at least lease + R reaps live claims. At B2 the fence refuses anyway; at B3 the claimant fails closed at its lock. Never twice.
- **A human acts at the same moment.**
  - A withdraw before the reset: the notice leg spares the item, which stays `executed`.
  - A withdraw after the reset: `current_epoch` refuses at the claim before any write (`:359`), and the item stays `pending` until `complete_recalls`, which runs only in the terminal organ.
- **Strand 3's cost.** Activation caps its `delivery.release_refused` seals at one; the next beat's lifecycle ends the notice.
- **The lock-wait ceiling (PR-137 A1; not cured per step).** **The unit's claim is: nobody waits on the rail item.** A healthy worker can still be stalled by a frozen peer in three places:
  - the sweep's `_move` (`send.py:214-228`), on a peer frozen inside its own `_move` on the same `sending` row;
  - `_activate` (`send.py:1053-1058`), on a peer frozen holding the notice — for example `restore_reach.py:760`'s `FOR NO KEY UPDATE`;
  - **before this unit and wider:** every beat's fold, which holds `chain_state … FOR UPDATE` for the whole fold (`store/fold.py:229-237`).

  The class is cured once, as its own unit: residual **E-26**, a bound on the worker's lock waits as a whole.

---

## §2 What the machine may not do

- **Never sends twice.** It adds no call to `seam.send`.
- **Never leaves `pending` over a dispatched notice.**
- **Never re-drives** a `sending` or ambiguous row (G-A10-b).
- **Never re-arms** (0097).
- **Never ends a named human's approved send.** It writes no `dead_letter` (F-1).
- **Never pages, never tasks, seals no new word.** Reaps and activations are unsealed.
- **Never makes one worker wait on the rail item** (§1.3). The other waits are the stated ceilings (§1.6).
- **A2's hole, named.** A strand whose case token was revoked with none live is spared: it rests `executed`, listed nowhere.
  - A revocation **before** a claim is not refused at all: the claim pins an empty live list, and the fence compares lists (`:860`). This is pre-existing for any `pending` item.
  - A revocation between claim and wire is a counted fence refusal.
  - Nothing in production writes `revoked_at`.
- **It never reads the beat's `now`, never runs inside a caller's transaction, and serves no person-data.** A swept row is never upgraded: a later DLR for it is refused (`_dlr_row`, `:1533`).
- **What it CAN now do, said plainly:**
  - send a claimed or executed strand late;
  - make a stranded notice resolvable or expirable, so its card can close and its slot read `served`;
  - withdraw a formerly stranded notice's `queued` rows through that resolve or expiry;
  - mark unknown a row whose live worker's wire call outlasts A.

---

## §3 What a person sees

- **Recipient.**
  - B2 or B3: the notice arrives once, late by about lease + R + a beat.
  - B4, B5 or B9: it arrives once on the next beat.
  - B6 or B7: nothing more is ever sent. If the text arrived, the recipient's page works for any row (`app.py` `LIVE_STATES`).
  - **Nobody is told otherwise:** *"an indefinite visible hold is a drop with a dashboard entry"* (`ARCHITECTURE.md:827-828`).
- **Operator.**
  - A stranded notice now reads *"live"* (`lexicon.ts:332`, seated) where it read *"going out now"* (`:325`) forever.
  - The case room's open read (`console_api.py:962`) renders `outcome_ambiguous` raw.
  - The new read is API-only.
  - The act available is the existing withdraw (`:1607`).
- **Maintainer:** `dispatch.recovered` in the beat log; step failures in `errors["dispatch"]`.
- **Verifier:** sees the sweep's `delivery.state_changed` with no `wire`; cannot see a reap or an activation.
- **Two readers whose answers move** (they belong to F-2):
  - `confession_reach`: a stranded harmed person reads `pending` (`confession.py:1433`), then `unknown` after the sweep (`:1595`).
  - `correction_holds`: `unreached`, *"a channel still live: the clock is running"* (`correction.py:471`), is false for an ambiguous-only person.
- **Words:** `delivery:outcome_ambiguous` is null (`lexicon.ts:370`), `delivery:sending` is null (`:372`), `event:delivery.state_changed` is null (`:191`). There is no rail-state axis and no label for the read. **The unit authors no sentence.**

---

## §4 The paths

No migration.

**Files a maker may change — none of them bound:**

| Path | Change |
|---|---|
| `packages/spine/notify/send.py` | the claimant lock in `run_send`; `mark_ambiguous`; `_activate → bool`; `activate_stranded`; prose at `:51`, `:79`; `resume_send`'s docstring → "the single-notice library door" |
| `packages/spine/notify/dispatch.py` | `reap_stale_claims`, `_EXECUTED_STRAND`; prose at `:53-76`, `:209`, `:1049-1056`, `:555` |
| `packages/spine/worker.py` | the two constants; `_recover_sends`; `_dispatch`; prose at `:196-206` |
| `packages/spine/console/rail_read.py` | new |
| `packages/spine/api/console_api.py` | the route |
| `packages/spine/notify/lifecycle.py` | prose at `:580-581` |
| `packages/spine/tests/test_send_deferral.py` | U1 only: one class plus module-level apparatus, inserted before `if __name__ == "__main__":` (`:327`, the module's final lines `:327-328`) |
| `packages/spine/tests/test_notify_dispatch.py` | docstring prose at `:398` |
| `ARCHITECTURE_MAP.md` | `python3 tools/archmap.py > ARCHITECTURE_MAP.md` |

**Prose that must survive every rewrite:**
- nothing is dead-lettered for failing;
- nothing pages;
- there is no screen;
- an ambiguous person is never re-sent to and never tasked;
- `executed → pending` is taken only by the reaper, under the item lock;
- nobody waits on the rail item, and the other waits are a stated ceiling.

**The fourteen bound files (`tools/stranger_sources.json`; `tools/stranger.py::check_source:132`) are unchanged:** `tests/__init__.py`, `db_util.py`, `local_tsa.py`, `stranger_capture.py`, `test_capability_ledger.py`, `test_journey_1…5`, `test_living_loop.py`, `test_third_party_verifier.py`, `tools/stranger.py`, `verifier/verify_libration_export.py`.
- The witnesses **import** `test_living_loop` and never edit it.
- Journey 4 `:58-66` and journey 3 `:78-85` go stale and are docketed, not edited (D10).

**Incumbent instruments:**
- **Not moved:** `test_stranger` (RED only on PR-132's cause), the living-loop organ list, journey 1's `SESSIONLESS` (`:178-190`, `:512`), `test_migrations`, the access matrix, RLS, tenant coherence, `test_assignment_words`, `test_console_lexicon`, `test_human_act_actor`, `test_notice_templates`, `test_capability_ledger`.
- **Satisfied:**
  - `test_suite_integrity` (`:282-342`): the class names no `DSN` or `TENANT` and calls no `.connect(`.
  - `test_tenancy_guard` (`:537-640`).
  - `test_console_route_guard`: derived, and the route is gated.
- **Regenerated:** `test_archmap`.
- **`resume_send` callers:** 14 lines in 5 modules, unchanged.
- **`mark_ambiguous` callers:** `test_send_worker.py:343` still gets `swept == 1`; `test_send_deferral.py:316`.

**Every incumbent assertion of a rail state after a send, and why it still holds:**
- **`test_confession.py:531, :548, :584, :605, :607, :648`.** `_drive` (`:443-453`) claims and fences only. The class's only beat is at `:1723`.
  - #9 (`:2920-2982`) has no sleep, no beat and no subprocess.
  - #10's assertions (`:1724-1797`) are scoped to `orphan`, `real` and `ev`, so it holds whether or not a reset fires.
- **`test_notify_dispatch.py:168, :386, :588`; `test_send_policy.py:166, :395`; `test_walk_join.py:310`; `test_walking_skeleton.py:209`:** no beat.
- **Journey 4:**
  - `:404` `pending`: the claim was refused before any write;
  - `:426` `pending`: `_release`;
  - `:438` `executed`: its own claim finds its own lock;
  - the held beat (`:415`, 1-s lease at `:413`) reaps only if its dispatch organ starts more than 31 s later;
  - the real processes (`:462`, `:506`) run `main`, which passes no adapter (`worker.py:2412-2414`), so no recovery runs.
- **`test_terminal_organ.py`:** `:1531` `pending`; `:1574` `claimed` (600-s lease); `:1587-1588`, `:1646-1647` `dead_letter`.
- **Counts only:** `test_living_loop.py:1536-1652`, `test_console_reject.py:497`, `test_lifecycle.py:1133`, `:1209`.
- **The claimant lock on every incumbent `run_send`** finds its own `executed` claim. No test patches the claim or the fence.

---

## §5 The witnesses (U1), red first

**Where:** one class, `SendCrashRecovery`, in `packages/spine/tests/test_send_deferral.py` (shard 4). It is inserted before `if __name__ == "__main__":` at `:327`, with the module-level apparatus above it.

**Imports** (modules only, so no TestCase is collected twice):
- `from packages.spine import worker`
- `from packages.spine.tests import test_living_loop as loop`
- `from packages.spine.tests import test_governed_handoff_races as races`

**Borrowed from `test_living_loop.py`** (the pattern of `test_journey_4…:184-200`):
- `setUpClass = loop.LivingLoop.__dict__["setUpClass"]` (`:503`, which calls `start_db` and `prepare_living_campus:404`); `tearDownClass` (`:508`); `setUp` (`:599`);
- `_beat:558`, `_understanding:513`, `_report:702`, `_notice_of:639`, `_rows:679`, `_sign_in:696`;
- `_authority:2491`, `_one_authority:2578`, `_skeptic:2597`;
- `_close_the_circuit:1847`, `_health_outcomes:1824`;
- `loop.FakeWire:139` and `loop.T1:100`.

**Borrowed from `test_governed_handoff_races.py`:**
- `_until = races.GovernedHandoffCutCConcurrency._until` (`:736`, which calls `self.fail` on its bound);
- `races.cutc_watch(dsn, tenant, **hooks)` (`:328`), with its hooks `before_statement(text)` (`CutCCursor.execute`, `:290`), `before_begin()` (`:314`) and `at_commit(seen)`, whose `'exit'` becomes `os._exit(31)` (`:320`).

**Module-level apparatus, to be written (NOT FOUND in the tree):**
- **`DurableWire(path, die_after=None)`:**
  - `wire = "fake"`;
  - `send(*, endpoint, body, client_ref)` appends `client_ref + "\n"`, flushes and fsyncs, and calls `os._exit(29)` after its `die_after`-th call in the process;
  - it returns `f"SM-{client_ref[:8]}"`.
- **`sendcrash_child_main(spec)`** is run as `python -B -c "import sys; from packages.spine.tests.test_send_deferral import sendcrash_child_main; sys.exit(sendcrash_child_main(sys.argv[1]))" <spec>`, with `cwd` = the repository and `subprocess.run(..., timeout=120)`. Its modes:
  - `die_after_call` — `worker._connect`, then `DurableWire(die_after=n)`;
  - `die_before_fence` — `races.cutc_watch(before_statement=…)` calls `os._exit(41)` on the statement containing `SET state = 'executed'`;
  - `die_before_dispatch_commit` — `at_commit` returns `'exit'` when a statement containing `SET state = 'dispatching'` was seen, giving exit 31.
  - Each mode then runs `worker.beat(conn, tenant_id=tenant, adapter=DurableWire(path…), claimant="fictional-child")`.

**Rules binding every witness:**
- **Connections and ids:** `os.environ["SPINE_DATABASE_URL"]`, `loop.T1`, `worker._connect` and `races.cutc_watch` only. Never `DSN`, `TENANT` or `.connect(` in the class body (`test_suite_integrity.py:320-342`).
- **Before the build nothing may ERROR:**
  - import no new name;
  - read new report keys with `.get(…, {})` at every level;
  - compare the route's status code;
  - create the durable file empty before any child runs.
- **Aging.** Isolated witnesses age `lease_expires_at` and `updated_at` by SQL to 10 minutes in the past (precedents `test_send_worker.py:340-343`, `test_send_deferral.py:311-314`; `spine.outbox` has no trigger). W1 keeps the one real wait.
- **Threads and cleanup:**
  - every thread is a daemon;
  - every bounded join is registered with `addCleanup` BEFORE the release that frees it, so the release runs first (last in, first out);
  - every pause is released in cleanup.
- **Preconditions.** Each test first asserts the campus holds none of these:
  - a `claimed` item;
  - an `executed` item whose notice is `approved` with no row;
  - a `pending` item whose notice is `approved`;
  - a `sending` row;
  - a `dispatching` notice.

  Each test ends by withdrawing its own leftover strands through `POST /api/console/notices/{id}/withdraw`.
- **Surfaces read:**
  - the database through `self.conn` (the borrowed campus connection);
  - the beat's returned dict;
  - the durable file;
  - route JSON;
  - the verifier's output.

---

**W1 — end to end.**
- **Failure modes:** a stranded `dispatching` notice never activates; a `sending` row never reaches an honest state; recovery resends a row that may have reached the wire; the sweep takes a young row; the operator is not shown the unknown.
- **Construction:**
  - `_report(…)`, then `_beat()`, then `_sign_in()`, then `POST …/notices/{n}/approve`.
  - A `die_after_call` child with `n=2`. Recipients are driven in the order `loop-okafor`, `loop-tam`, `loop-wren`; Nadia said STOP at `test_living_loop.py:495-500`.
  - The child exits 29 with okafor `gateway_accepted`, tam `sending`, wren `queued` and the notice `dispatching`.
  - `sign, ca, ca_path = self._authority()`.
- **Parent beat 1:** `_beat(wire=DurableWire(path), sign=sign)`, then:
  - (a) `errors == {}`;
  - (b) the file (delivery ids mapped to recipients by SQL) has okafor, tam and wren once each;
  - (c) tam is `sending`;
  - **(d) the notice is `notice_active`.**
- **Wait:** poll `SELECT now() > updated_at + make_interval(secs => A)` for tam, with `A = getattr(worker, "SEND_AMBIGUOUS_AFTER_SECONDS", 60)`. The wait is about 60 s, bounded at 120 s.
- **Parent beat 2:** tam is `outcome_ambiguous` with detail `stuck in sending > 60s`; the file is unchanged.
- **The read and the proof:**
  - A cookieless `GET /api/console/rail` answers 401. This is a carved-out security refusal, and its σ is not counted.
  - Signed in, the read's `unknown` lists this notice's sms `count: 1`, and its JSON text contains no `loop-`, no `+1555015` and no `@example.edu`.
  - `_one_authority(sign)`, then `_skeptic(card, ca_path)` is GREEN, with exactly one `queued→sending` and one `sending→outcome_ambiguous` for tam's delivery.
- **First red — predicted, not run:** (d), `'dispatching' != 'notice_active'`. It is a FAIL because (a)–(c) already hold: `release_deferred` drives wren today.
- **σ:** remove the `activate_stranded` call.
- **Waits:** child 120 s; poll 120 s.
- **About 75 s.**

**I-1 — isolated.**
- **Failure modes:** a dead claimant's item stays `claimed` forever; a post-fence strand stays `executed` forever.
- **Construction:**
  - Notice 1: approve, then run a `die_before_fence` child (exit 41).
  - Notice 2: approve, then run a `die_before_dispatch_commit` child (exit 31).
  - Age both items' leases by SQL. One parent beat with `DurableWire(path)`.
- **First red — predicted, not run:** each of notice 1's recipients appears once in the file. Before the build there are 0 lines, because `_pending_items` never lists a `claimed` item (`worker.py:828`); the file exists, so this is a FAIL.
- **Then:** notice 2's recipients once each; both items `executed` with `attempt_count` 1; `recovered.claims == 1` and `executed_strands == 1` (read with `.get`).
- **σ:** remove the claimed arm.
- **Waits:** children 120 s each.
- **About 10 s.**

**I-B1a — a stale claimant wakes after a reset.**
- **Failure mode:** a claimant past its fence dispatches over a `pending` item.
- **Construction:**
  - X runs a daemon-thread beat on `cutc_watch`: it sets a flag on the statement containing `SET state = 'executed'`, then pauses at the next BEGIN, holding nothing.
  - Age X's lease by SQL.
  - Y runs a daemon-thread beat on `cutc_watch`, pausing before the first statement containing `UPDATE spine.outbox SET state = 'claimed'`.
  - `_until(y_paused or not y.is_alive(), 60)`.
- **Assertions:**
  1. `assertTrue(y_paused)`;
  2. the item reads `pending`;
  3. release X and join it within 60 s: X's `dispatch.refused` names the item, and the notice is still `approved` with zero rows;
  4. release Y and join it within 60 s: across both wires each recipient appears once; the item is `executed` under Y's claimant with `attempt_count` 1; the notice is `notice_active`.
- **First red — predicted, not run:** (1). It is a FAIL because before the build nothing returns X's item and Y has nothing to claim.
- **σ:** delete the claimant's lock statement. That is red at "the notice is `approved` with zero rows"; never-twice stays green, held by the notice compare-and-swap.
- **Waits:** 60 s each.
- **About 10 s.**

**I-B1b — the reaper never waits, and never resets a held item.**
- **Failure modes:** a reset lands over a claimant holding its dispatch transaction; a healthy worker's beat waits on a stalled claimant's lock.
- **Construction:**
  - X pauses at BEGIN after the fence; age its lease by SQL.
  - Release X to a second pause before the statement containing `UPDATE spine.notices SET state = 'dispatching'`. After the build, X then holds the item.
  - Y runs a whole beat on `worker._connect` in a daemon thread, joined within 60 s **while X is still paused**.
- **Assertions, in order:**
  1. Y's beat returned inside 60 s;
  2. `recovered.contended >= 1` and `recovered.executed_strands == 0` (read with `.get`);
  3. the item is `executed` under X's claimant;
  4. release X and join it within 60 s: rows minted once, each recipient once.
- **First red — predicted, not run:** (2). It is a FAIL because before the build Y's beat returns carrying no `recovered`, so the `.get` gives 0.
- **σ (the only one):** remove `SKIP LOCKED` from statement 1. Y blocks and (1) is red, "the reaper waited on a held item"; cleanup releases X, then joins Y.
- **Waits:** 60 s each.
- **About 10 s.**

**I-B1c — statement 2 is what spares a dispatched notice.**
- **Failure mode:** a claimant commits between the reaper's statements 0 and 1, and the reset lands over the dispatched notice.
- **Construction:**
  - X pauses at BEGIN after the fence; age its lease by SQL.
  - Y runs on `cutc_watch`: `before_statement` sets a flag on the first statement containing `make_interval(secs => %(grace)s)` (statement 0), and `before_begin` pauses at the next BEGIN (the per-item transaction).
  - `_until(y_paused or not y.is_alive(), 60)`.
  - Release X, and **join X's whole beat within 60 s** before releasing Y. Then release Y and join it within 60 s.
- **Assertions:**
  1. `assertTrue(y_paused)`;
  2. the item is `executed` under X's claimant with `attempt_count` 0;
  3. the notice is `dispatching` or `notice_active`;
  4. each recipient appears once on X's wire and never on Y's;
  5. Y's `recovered.executed_strands == 0` and `contended >= 1`.
- **First red — predicted, not run:** (1). It is a FAIL because that text exists only in the new code (the claim and the sweep spell `%s`).
- **σ-B1-3:** drop statement 2. The reset lands and (2) is red (door B5s).
- **Waits:** 60 s each.
- **About 10 s.**

**I-B1d — the claimant never waits.**
- **Failure mode:** a claimant waits without bound on a reaper that holds its item.
- **Construction:**
  - X pauses at BEGIN after the fence; age X's lease by SQL.
  - Y runs on `cutc_watch` and pauses before its statement 2 — the first statement containing both `o.outbox_id = %(o)s` and `make_interval(secs => %(grace)s)` — so Y holds the item.
  - `_until(y_paused or not y.is_alive(), 60)`.
  - Release X into its dispatch transaction and join X within 60 s while Y is still paused.
- **Assertions:**
  1. `assertTrue(y_paused)`;
  2. X's beat returned inside the bound;
  3. X's `dispatch.refused` names the item;
  4. the notice is `approved` with zero rows;
  5. release Y and join it within 60 s: Y resets the item, and **Y's own drain, in the same beat,** claims, fences and sends it once; the item is `executed` under Y with `attempt_count` 1.
- **First red — predicted, not run:** (1). It is a FAIL because Y never pauses before the build.
- **σ:** remove `SKIP LOCKED` from the claimant's lock. X waits and (2) is red; cleanup releases Y, then joins X.
- **Waits:** 60 s each.
- **About 10 s.**

**I-B2 — the guard that stands between the reaper and every past send.**
- **Failure mode:** the reset takes an item that must be spared. **Every notice ever sent rests `executed` with a long-expired lease, so this guard is all that stands between the reaper and every past send; the witness uses a population.**
- **Construction, in order:**
  1. Eight reports, then one `_beat()`, which drafts D1–D3 and S1–S5 (`worker.CARDS_PER_BEAT = 10`).
  2. Approve D1–D3, then `_beat(wire=FakeWire())`, which sends them and folds the approvals.
  3. S6 as a confession, by the incumbent route recipe of `test_living_loop.py::LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it:1356-1380`:
     - read D1's `notice.approved` from `GET …/cards/{card}/ledger`;
     - `POST …/cards/{card}/corrections` with `harmed_recipients: [loop.OKAFOR]`;
     - one beat folds it;
     - `POST …/cards/{card}/confessions` with a future expiry, which arms S6's item.
  4. Approve S1–S5.
  5. One beat on `cutc_watch` whose `before_statement` raises `RuntimeError("fictional fault before the notice move")` on the statement containing `UPDATE spine.notices SET state = 'dispatching'`. S1–S6 become strands: `executed`, `approved`, zero rows, `attempt_count` 0.
  6. Adjust the strands:
     - withdraw S1 through the route;
     - S3: insert a `case` token and revoke it (`test_epoch_hold.py:170-174`, `test_notify_dispatch.py:142-143`);
     - S5: insert, revoke, then insert a new live token (0064's partial index admits it);
     - S6: write `expiry = now() - interval '1 hour'` by SQL **after the strand formed** (precedent `test_living_loop.py:1414-1419`).
  7. Age by SQL the leases of D1–D3, S1, S2, S3, S5 and S6. Leave S4 fresh. One `_beat(wire=FakeWire())`.
- **First red — predicted, not run:** S2 is re-sent — its rows exist, each recipient once, `attempt_count` 1. It is a FAIL: before the build there are 0 rows, counted by SQL.
- **Then:**
  - S5 is re-sent (`attempt_count` 1);
  - D1–D3, S1, S3, S4 and S6 stay `executed`, `attempt_count` 0, with no new rows;
  - `executed_strands == 2`.
  - Withdraw S3, S4 and S6 at the end.
- **σs — one per assertion class:**
  - drop `n.state = 'approved'` → S1 red;
  - drop the notice and rows legs → D1–D3 red;
  - drop the lease leg → S4 red;
  - drop the revocation clause → S3 red (it flies);
  - drop the clause's "no live token" half → S5 red;
  - drop the expiry clause → S6 red (reset, then refused at the claim, `attempt_count` 1).
- **Declared subsumed:** the rows leg alone, and `o.state = 'executed'`.
- **Waits:** none.
- **About 25 s.**

**I-R — the read.**
- **Failure modes:** a send retried past the threshold, or an approved send past its expiry, is shown nowhere; the read lists a draft's live arm.
- **Construction, in this order (A8):**
  1. Report E, then `_beat(urgency="routine")`.
  2. Reports D, P and C, then `_beat()`.
  3. Set `spine.tenants.timezone = NULL` (`test_cascade_wire.py:442`; restored in cleanup). Approve D and E.
  4. **b3:** `_beat(wire=FakeWire())` sends D, while E raises at `send.py:633` and rests `executed` with `attempt_count` 0.
  5. Correct D's approval via the corrections route. Approve P and C. Insert newer ordinary-lineage snapshots for P's and C's cards (`test_notify_dispatch.py:306-313`, small count).
  6. Age E's lease. **b4:** E 1, P 1, C 1 (the correction folds).
  7. `POST …/confessions` on D's card with a future expiry → Q, then write Q's expiry to the past by SQL. Age E's lease. **b5:** E 2, P 2, C 2; Q is refused at the claim with EXPIRED and `attempt_count` 0.
  8. Age E's lease. **b6:** E 3, P 3, C 3.
  9. Retouch C to `pending_approval` (`test_terminal_organ.py:1501-1506`).
- **First red — predicted, not run:** after b4, E's `attempt_count == 1`. It is a FAIL: before the build it is 0, read by SQL.
- **Then** `GET /api/console/rail` `refused` lists:
  - P (`pending`, 3, `expired` false);
  - E (`executed`, 3, `expired` false);
  - Q (`pending`, 0, `expired` true);
  - and not C.

  Withdraw P, E and Q through the route; the read drops them.
- **σs:**
  - drop `executed` from the rail states → E red;
  - drop the expiry arm → Q red;
  - drop `n.state = 'approved'` → C red.
- **Waits:** none.
- **About 25 s.**

**I-2 — two workers sweep one row once.**
- **Failure mode:** a second worker's sweep fails its beat or seals twice.
- **Construction:**
  - One `_beat` whose wire raises `RuntimeError` on its first call (precedent `test_send_worker.py:330-337`) leaves one row `sending`. Age its `updated_at` by SQL.
  - Worker A runs on `cutc_watch` and pauses before its first statement containing `UPDATE spine.delivery_projections SET state = %(to)s` (`send.py:217`). BEGIN has been sent; A holds nothing.
  - `_until(paused, 60)`. Worker B beats; join B within 60 s. Release A; join A within 60 s.
- **First red — predicted, not run:** exactly one staged `sending→outcome_ambiguous` for the row. It is a FAIL: 0 by SQL.
- **Then:** both beats have `errors == {}`; `ambiguous` sums to 1; A's `contended >= 1`.
- **σ:** remove the per-row `except EpochStale` in `mark_ambiguous`.
- **Waits:** 60 s each.
- **About 5 s.**

**A5 — a failing step leaves the drain running.**
- **Failure mode:** a recovery step's failure stops fresh sends.
- **Construction:** one approved notice. One beat on `cutc_watch` whose `before_statement` raises `RuntimeError("fictional fault")` on the reaper's statement 0: text containing `make_interval(secs => %(grace)s)` and NOT `o.outbox_id = %(o)s`.
- **Assertions:**
  - the notice was sent;
  - `out["errors"].get("dispatch", "")` contains `reap: RuntimeError: fictional fault`;
  - `out.get("dispatch", {}).get("recovered")` is present.
- **First red — predicted, not run:** the errors sentence. It is a FAIL because the hook never fires before the build.
- **σ:** let a step's exception propagate out of `_recover_sends` → "sent" is red.
- **Waits:** none.
- **About 5 s.**

**Projected wall time added to shard 4: about 210 s (180–240 s).**
- W1's 60-s wait, plus one database build and the living campus (bounded by `test_living_loop`'s whole module, 25.05 s at `cc207fd5`, INV-4507 line 91), plus about 40 beats, 3 child processes and one verifier subprocess.
- Shard 4 measured 553.0 s (`runs/oracle-276fde73-20260930/capture.txt:26`), so it would stand near 760 s, against shard 6's 1214.5 s and the sealed 1,800-s cap.
- **A projection, not a measurement.**

---

## §6 Decisions — all fixed

- **D1:** B1's first form, with both sides skipping (PR-129, PR-136).
- **D2:** recovery inside `_dispatch`.
- **D3:** activation plus the existing release; `resume_send` stays.
- **D4:** constants plus the register.
- **D6:** per-row isolation in `mark_ambiguous`.
- **D7:** the read's scope, with the executed, expiry and contract lines.
- **D8:** the hand creates the register.
- **D9:** an ordinary door, plus a bypass door charged with the §1.3 invariant.
- **D10–D12 (A) (PR-134):** bound prose docketed; `test_send_deferral`; `rail`.
- **Per-step lock-wait cures:** not built (PR-137 A1; E-26).

---

## §7 Forks for the founder (none built by this unit)

### F-1 — repeatedly refused sends

Canon: *"a repeatedly-failing item dead-letters VISIBLY on the §8.1 page list, never silently"* (`ARCHITECTURE.md:909-911`).

**(a) Show only** (this unit).
- **What:** the read lists retries at N and expired approvals; a human's withdraw ends the send. A claim refused before any write is never counted, so this shows an expired approval and does not show a send refused at the claim for any other reason.
- **Cost:** nobody is pushed.
- **Forecloses:** nothing.
- **Recommendation:** second.
- **Judgment asked:** "May a refused send stay retried and merely listed, with neither a dead-letter nor a page?" **It departs from canon's letter on both counts.**

**(b) Dead-letter at N, plus a page** (a migration widening `pages.subject_kind`; 0120:108, 0121:28-29).
- **Cost:** a migration and an on-call page.
- **Forecloses:** any later flight on that approval (0097).
- **Recommendation:** not recommended.
- **Judgment asked:** "May the machine end a named human's approved send after N refusals?" This is canon's letter.

**(c) Page at N, never end.**
- **Cost:** a migration and a page.
- **Forecloses:** nothing.
- **Recommendation:** **first.**
- **Judgment asked:** "Is paging without dead-lettering an acceptable reading of §5.7?" **It departs from canon's letter, "dead-letters".**

### F-2 — is a person whose only row is ambiguous owed a last inch before G-A10-b?

restore_reach says *"NOT ruled"*. The readers that move are `confession_reach` (pending → unknown, `:1433`/`:1595`) and `correction_holds` (`unreached`, *"the clock is running"*, `correction.py:471`, false for them).

**What migration 0094 already decided, quoted separately:**
- the CHECK arm's comment, `0094:90-91`: *"the channel timeout elapsed from ACTUAL DISPATCH with no projection at gateway-accepted-or-better"*;
- the column comment, `0094:115-116`: *"a ratified clock ran out (unreached_timeout)"*;
- its header, `0094:44-47`: *"Recording either as `unreached_timeout` would tell the human working the last inch that a clock ran out. No clock ran out. … the allowlist widens rather than the meaning of an existing word stretching quietly."*
- For a swept row no ratified clock has run out, because A is provisional.

**(a) A swept row counts as closed**, with reason `unreached_timeout` (`lexicon.ts:402-404`).
- **Cost:** a task per unknown person. `correction_holds` then reads `last_inch_open`, which is true. Journey 3's pin (`:46-51`) moves — **journey 3 is bound, so that unit waits on FF-9.**
- **Forecloses:** nothing.
- **Recommendation:** first.
- **Judgment asked:** "Is an unknown outcome a closed channel, and may it borrow a word 0094 defines as a ratified clock running out?"

**(b) Nobody is tasked until the resend exists.**
- **Cost:** canon's drop with a dashboard entry; the false `unreached` word stands.
- **Forecloses:** nothing.
- **Recommendation:** second.
- **Judgment asked:** "May unknown people wait untasked until G-A10-b?"

**(c) A new reason word**, 0094's own precedent.
- **Cost:** a migration, a lexicon key, §11 and his sentence.
- **Forecloses:** nothing.
- **Recommendation:** third.
- **Judgment asked:** "Do you want a distinct word for 'unknown' on the last inch?"

### F-3 — the screen for the read

**(a) Seat the words for a minimal list.**
- **Cost:** his sitting.
- **Forecloses:** none.
- **Recommendation:** first.
- **Judgment asked:** "Will you seat them?"

**(b) Raw literals.**
- **Cost:** an operator reads machine terms.
- **Forecloses:** none.
- **Recommendation:** third.
- **Judgment asked:** "May it render raw?"

**(c) API-only.**
- **Cost:** invisible without an API client.
- **Forecloses:** none.
- **Recommendation:** second.
- **Judgment asked:** "May it stay API-only?"

### Also his

- **SR-4's weekly batch (not a fork):** A, R, N, the 60-s lease and `BEAT_SECONDS`.
- **With E-26:** `idle_in_transaction_session_timeout` on the worker's role.

---

## §8 The cut (PR-134, PR-137)

- **U1 — the witnesses (one maker, now).**
  - One commit to `test_send_deferral.py` on a branch off `1be34465`, the class inserted before `:327`, committed red.
  - **Done:** every witness's first red is a FAIL at its named assertion, never an ERROR; the incumbent `Deferral` tests stay green. Both are shown by run lines.
- **U2 — the build (a second maker).**
  - Built after the ride-back pair integrates, **re-anchored on that tip**.
  - **Done:** U1 green; every σ is kept as a diff with its red run line; these modules pass whole: `test_send_deferral`, `test_send_worker`, `test_confession`, `test_notify_dispatch`, `test_terminal_organ`, journeys 1–5, `test_living_loop`, `test_tenancy_guard`, `test_console_route_guard`, `test_archmap`, `test_suite_integrity`, and `test_stranger` (RED only on PR-132's cause); then the root's full oracle.
  - Judged by an ordinary door and a bypass door charged with the §1.3 invariant.
- **U3 — the hand's records.** Register entries; E\* admission of W1 after landing; F-1 to F-3 into the digest; D10's docket line; E-26 recorded.

---

## §9 What I could not establish

1. Every first red and every σ outcome on the real schema. They are predicted; the door measured the lock semantics on shaped tables only (18.6; the suite's `pgvector/pgvector:pg18` minor version is unchecked).
2. The class's runtime and shard 4's resulting time.
3. Journey 4's held-beat latency on CI (a margin of 31 s, reasoned).
4. The real adapter's slowest call (A).
5. Whether a zero-row dispatched notice can exist (the notice leg covers it regardless).
6. psycopg's `_exec_command` path, relied on by `CutCWatch` (not re-measured).
7. That the confession recipe builds S6 and Q on this campus as I sequence them. The route calls are the incumbent test's, but I did not run them.
8. The sweep's and activation's lock waits: reasoned from the statement texts, not driven.

---

## THE INTERFACE THE WITNESSES FIX

**Functions:**
- `packages.spine.notify.dispatch.reap_stale_claims(conn, *, tenant_id: str, grace_seconds: int) -> dict` → keys `claims`, `executed_strands`, `contended` (ints).
- `packages.spine.notify.send.activate_stranded(conn, *, tenant_id: str) -> dict` → keys `activated`, `contended`.
- `packages.spine.notify.send.mark_ambiguous(conn, *, tenant_id: str, older_than_seconds: int, out: dict | None = None) -> int` → rows it moved; `out["contended"] += 1` per lost compare-and-swap.
- `packages.spine.notify.send._activate(conn, *, tenant_id, notice_id) -> bool`.
- `packages.spine.worker._recover_sends(conn, *, tenant_id) -> tuple[dict, list[str]]` (private).
- The module constant `_EXECUTED_STRAND` in `dispatch.py`, used by statements 0 and 2.

**The beat's report:**
- `out["dispatch"]["recovered"]` = `{"claims", "executed_strands", "ambiguous", "activated", "contended"}` (ints). It is present even when a step failed.
- A step failure is `out["errors"]["dispatch"]` = `"; "`-joined `"<step>: TypeName: sentence"`, with step in `reap`, `sweep`, `activate`, `release`.
- A claimant's refusal is `out["dispatch"]["refused"]` item `{"outbox_id": …, "refused": <EpochStale sentence naming the outbox id and containing "this dispatch mints nothing">}`.

**Constants:**
- `worker.SEND_AMBIGUOUS_AFTER_SECONDS = 60`
- `worker.STALE_CLAIM_GRACE_SECONDS = 30`
- `console.rail_read.REFUSED_AFTER_ATTEMPTS = 3`

**The route:** `GET /api/console/rail`, gated (401 without a session).
- `{"refused": [{outbox_id, notice_id, card_id, notice_state, rail_state, attempt_count, expired}], "unknown": [{notice_id, card_id, notice_state, channel, count, since}]}`
- Served by `packages.spine.console.rail_read.read_rail(conn, *, tenant_id) -> RailRead`.

**SQL text the hooks key on (the build must keep them):**
- incumbent: `SET state = 'executed'`, `UPDATE spine.notices SET state = 'dispatching'`, `UPDATE spine.outbox SET state = 'claimed'`, `UPDATE spine.delivery_projections SET state = %(to)s`;
- the reaper's statement 0 contains `make_interval(secs => %(grace)s)` and not `o.outbox_id = %(o)s`;
- statement 1 contains `o.outbox_id = %(o)s` and `FOR UPDATE SKIP LOCKED`, and not `make_interval`;
- statement 2 contains both `o.outbox_id = %(o)s` and `make_interval(secs => %(grace)s)`;
- the per-item transaction is opened with `conn.transaction()`, so its BEGIN is visible;
- the claimant's lock contains `o.claimant = %s` and `FOR UPDATE SKIP LOCKED` and is the first statement of the dispatch transaction.

---

## What changed since v2

- **Both sides skip a locked item; statement 2 stays separate; the cost of the double race is stated** — Amendment 1 §1; door RECHECK A7 → §1.3.
- **The claimant's refusal sentence covers both cases** — PR-137 A3 → §1.3, INTERFACE.
- **The frozen-claimant ceiling** — PR-137 A2 → §1.3, §7.
- **The sweep's and activation's lock waits get no per-step cure; their ceiling is stated beside the fold's; the claim is "nobody waits on the rail item"; E-26** — PR-137 A1 → §1.6, §2.
- **The invariant, as PR-137 quotes it, plus "an INSERT never waits on a row's lock"** — Amendment 1 §4; PR-137 A11 → §1.3.
- **The merged-statement σ is declared, citing the door's B6** — Amendment 1 §2; PR-137 → §1.3.
- **The expiry clause in `_EXECUTED_STRAND`, and the read's `expired` class** — Amendment 1 §3 → §1.3, §1.4.
- **The read's contract drops "a revoked token"** — PR-137 A4 → §1.4.
- **`o.state = 'executed'` declared subsumed; the rotated-token strand S5** — RECHECK A3; Amendment 1 §2 → §1.3, I-B2.
- **I-B1a's precondition widened** — RECHECK A2; Amendment 1 §2 → §5 rules.
- **I-B1b re-cut, with one σ (the first)** — Amendment 1 §2; RECHECK A1; PR-137 A6 → §5.
- **I-B1c new; the reaper is released after the claimant's whole run** — Amendment 1 §2; PR-137 A7 → §5.
- **I-B1d new; it ages the lease; the reaper's own drain sends in the same beat** — Amendment 1 §2; PR-137 A5 → §5.
- **Bounded joins registered before the releases; daemon threads** — PR-137 A8 → §5 rules.
- **S6's past expiry written after the strand forms; S6 is a confession; only confessions are approved with an expiry in production** — Amendment 1 §3; PR-137 A9 → §0, §1.3, I-B2.
- **I-R's construction order stated; Q, the expired case** — RECHECK A8; Amendment 1 §2–3 → §5 I-R.
- **F-1 (a) says what is not shown; F-2 (a) quotes 0094's comments separately** — Amendment 1 §5; PR-137 A10 → §7.
- **D10–D12 fixed** — PR-134 → §6.
- **The cut: U1 now, U2 after the ride-back pair, re-anchored; every first red a FAIL** — PR-134, PR-137 (3) → §8, §5.
- **Anchors re-taken at `1be34465`; the durable file created before children; `.get` reads; W1's wait takes A from the constant with a default** — this consolidation → throughout.

## For the orchestrator — conflicts found in consolidation

1. **PR-137 A9's "if an incumbent fixture allows it".** No borrowable fixture *function* builds a confession on the living campus. The incumbent *route recipe* does, inline in `test_living_loop.py::…EXPIRED_APOLOGY…:1356-1380`. v3 builds S6, and I-R's Q, by repeating that recipe's route calls, so neither is a fixture-only shape; only their past expiry is written by SQL. If "fixture" was meant strictly, S6 would instead be an ordinary fixture-only shape, and the sentence in §5 would change.
2. **The amendment's projected "+15 s" does not survive the counted construction.** The confession recipes add beats to I-B2 and I-R. v3 projects about 210 s (180–240), not about 155 s. Both are projections.
3. **Amendment 1 §1's sentence "a claimant that finds its item locked has met a reaper in the act of returning it to re-validation"** is not true in every case (door RECHECK-2 §B: a same-string claimant after a PID collision, or a reaper that will spare). v3 carries PR-137 A3's sentence only.
