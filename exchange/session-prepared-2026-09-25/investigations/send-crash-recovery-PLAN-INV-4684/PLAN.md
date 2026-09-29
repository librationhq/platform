*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the investigator's hand-back message: the harness's standing instruction to sub-agents refuses a report file, and the investigator did not route around that. The harness indents every line of a hand-back by two spaces; that indentation is removed here and nothing else is changed.*

# PLAN — send-crash recovery (G-A10-a; serves AC-10, J-3.delivery, J-4). Investigator 4684, report-only.

## Basis

- **Interrupted and resumed.** A network failure stopped this run at about 01:02 IST, roughly forty-five minutes in. I resumed from what I had already read, without starting over. Before writing I re-verified the one fact that moved (below). My scratch directory holds only two files, both parse aids: `shards.py` (the partition computation below) and `handoff_2360c011.py` (an extract of the Cut C performer). I edited nothing anywhere, started no container, ran no database test and used no network.
- **W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`): `git rev-parse HEAD` = `9887e5b5f7db25fbf9efd8c1d5be397813971d72`, the brief's expected tip. It did not move during the run (re-checked on resume). Every `path:line` below is at this tip unless marked **@C**.
- **Cut C:** read only as immutable commits from W2's object store.
  - `2360c01182caf70b08b7f98855fc0b6a2a4f0f72` is the cure.
  - On resume I verified the new base `276fde735d2e0a0aef960a2f956c703a3ca380c2`. Its parent is `2360c011`, it has one commit ("chore: ARCHITECTURE_MAP.md regenerated for the cured emergency_handoff organ"), and it changes one file: `ARCHITECTURE_MAP.md | 5 ++---`.
  - Lines marked **@C** are at `276fde73`. The cure is unjudged.
- **Records checkout C** (`…/claude-continuation-20260923`) at `7edaf192`. I read PR-126 whole (`exchange/PRESUMED_RULINGS.md:1413-1419`), `exchange/HANDOFF-2026-09-29-cut-c-performer.md` (92 lines), and INV-4681 §4 plus its G-A10 rows (`REPORT.md:131-134`, `:341-350`).
- **Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.
- **What I verified from the brief's facts:**
  - Every line the brief gave for `send.py` holds: `run_send` :522, `_drive_queued` :803, `_activate` :1049, `resume_send` :1070, `release_deferred` :1119, `record_dlr` :1548, `mark_ambiguous` :1750.
  - "No production caller" holds. Outside `send.py` and the tests, both names appear only in prose: `worker.py:196-197`, `dispatch.py:466`, `restore_reach.py:669`, `app.py:1138`. The worker imports only `release_deferred, run_send` (`worker.py:273`).
  - `worker.py:196-200` is quoted correctly. Ruling 72's heading is at `RULINGS_2026-09-24.md:425`.
  - **One correction:** at W2, `class _Partial` is at `worker.py:1208` (`:1210` is inside its docstring). At **@C** it is at `:1210`. The phrase "some moved, then refused: both are true" is at `worker.py:1663`.

---

## §0 What exists

### The mechanisms this unit reuses or changes

- **`packages/spine/notify/send.py::_move:164`** — *"One honest state move + its seal, in ONE transaction; refuses when the row is not where the caller believed (the CAS discipline)."*
  - The compare-and-swap is `"AND state = %(expect)s"` (:225).
  - A lost race raises `EpochStale` (:245-250): *"something else moved it (a concurrent resumer or sweeper)"*.
- **`send.py::run_send:522`** — *"Drive one authorized outbox item to per-person, PER-CHANNEL outcomes."* In order:
  - claim (:545-546, `lease_seconds=60`), then the fence (:547-548);
  - reads that raise `ValueError` after the fence: no signed snapshot :571, the count belt :588, no campus timezone :633;
  - one dispatch transaction (:650-728): `UPDATE spine.notices SET state = 'dispatching' … AND state = 'approved'` (:659-662) plus every delivery row (:701, :713). These are the only production `INSERT INTO spine.delivery_projections` in `packages/` (grep);
  - the drive (:730), then `_activate` (:761).
- **`send.py::_drive_queued:803`** — *"The wire loop: every DUE queued row → one adapter call → one honest outcome, each move sealed."*
  - It selects `state = 'queued'` rows `ORDER BY recipient_ref, channel` (:927-929).
  - It commits `_move(expect="queued", to="sending")` (:1017-1019) **before** `seam.send` (:1021-1026).
- **`send.py::_activate:1049`** — *"dispatching → notice_active — the computed consequence … Rowcount 0 is lawful ONLY when the notice is already active."* It seals nothing (module docstring, point 5).
- **`send.py::resume_send:1070`** — *"Crash schedule (i)/(ii)'s recovery: a `dispatching` notice's queued rows are driven to outcomes and activation completes. Refuses any other state loudly."* Its head is `verify_hold_epoch` (:1095).
- **`send.py::release_deferred:1119`** — *"So this sweeper takes the notices the resume path may not: it works `notice_active` as well as `dispatching`."*
  - Its select is `d.state = 'queued' AND (d.deferred_until IS NULL OR d.deferred_until <= now()) AND n.state IN ('dispatching','notice_active')` (:1175-1177).
  - The beat calls it every time `_dispatch` runs (`worker.py:867`).
- **`send.py::mark_ambiguous:1750`** — *"rows STUCK in `sending` … sweep to `outcome_ambiguous`, each sealed. The threshold is the operator's promise."*
  - Its SELECT has no `ORDER BY`. It loops `_move` with no `except` (:1770-1774), so one lost compare-and-swap raises out of the whole sweep.
- **`send.py::record_dlr:1548`** — the provider's half. `_dlr_row` matches by `receipt_ref` and refuses an unknown ref (:1533-1537). PR59's delivered-receipt retry of the queued-sibling cancellation is at :1673-1678 and :1701.
- **`packages/spine/notify/dispatch.py`:**
  - `claim_for_send:704` — `UPDATE spine.outbox SET state = 'claimed' … WHERE … state = 'pending'` (:725-731).
  - `proceed_to_wire:738` — the courtesy check `if state != "claimed" or holder != claimant` (:773). The fence is `UPDATE spine.outbox o SET state = 'executed'` (:833) and includes `AND o.lease_expires_at > now()` (:1023).
  - `_release:1037` — *"Fail CLOSED"*, `claimed → pending` with `attempt_count + 1` (:1046-1058). The comment there: *"§5.7's recovery is `claimed → executed → acknowledged`; `executed → pending` is not in it."*
  - The header declares the gaps: **NO REAPER** (:53) and **NO DEAD-LETTER** (:61).
- **`packages/spine/worker.py`:**
  - `_arm_approved:716` uses a `NOT EXISTS` over the rail (:804).
  - `_pending_items:813` selects `state = 'pending'` only (:826).
  - `_dispatch:831` runs arm (:842), then the drain (:844), then `release_deferred` (:867).
  - `beat:1625` and `organ:1650`; the stop flag is checked between organs (:1655); the world path is `if conn.closed: raise psycopg.OperationalError` (:1677).
  - The header bullets this unit falsifies: :196-206.
  - **@C** adds `_handoff:1627` and the first, ungated organ `organ("emergency_handoff", …)` (:1714). It routes a `GovernedHandoffFake` away from the SMS organ: `sms_adapter = None if handoff_fake is not None else adapter` (:1675, used at :1730).
- **`packages/spine/notify/lifecycle.py`:**
  - `withdraw_from_approved_notice:449` — approved → withdrawn, a named human's act.
  - `resolve` acts only from `("notice_active",)` (:127).
  - `expire_due_notices:466` reads `state = 'notice_active'` only (:486).
  - `complete_recalls:560` dead-letters **pending** items of withdrawn or rejected notices. Its note: *"a claim whose dispatcher died is never released (dispatch.py's named no-reaper gap)"* (:580-581).
- **`packages/spine/notify/restore_reach.py`:**
  - `_REACHED:227`.
  - `_CLOSED:262` (`state = 'failed'` or an accept moment past its window).
  - The header, :64-67: *"a person whose only row is ambiguous has no accept moment and so no clock — … it is NOT ruled"*.
- **The Cut C discipline, @2360c011 `triage/handoff.py`:**
  - `_isolated:1377` — *"Contention is counted and the next row taken"*.
  - `sweep:1410` — *"Decisions read `clock_timestamp()`, never a worker `now`"*; every count is defined.
  - I reuse the discipline, not the code.

### The states, and what the schema admits

- **Delivery rows.** 0070 widened the states to `queued, sending, dispatched, gateway_accepted, carrier_delivered, confirmed_read, outcome_ambiguous, endpoint_suppressed, failed` (0070:46-50). The reason, 0070:14-15: *"bytes move only after queued→sending COMMITS, so a crash leaves evidence, never a guess"*.
- **Delivery edges.** The last definer of `spine.delivery_moves_are_lawful` is 0089 (:81). Its edge list (:131-150) is `queued→sending`, `queued→endpoint_suppressed`, `sending→{dispatched, gateway_accepted, failed, outcome_ambiguous}`, `gateway_accepted→{carrier_delivered, failed, confirmed_read}`, `carrier_delivered→confirmed_read`, `dispatched→{gateway_accepted, failed, confirmed_read, outcome_ambiguous}`, plus `OR OLD.state = NEW.state` (:151).
  - `outcome_ambiguous` has no way out, and nothing moves `sending` back to `queued`.
  - The trigger fires `BEFORE UPDATE` on the whole row, `ENABLE ALWAYS` (0071:56-60).
  - `detail`, `attempt_count` and `updated_at` are mutable (0089:84-87).
- **Outbox.** The states are `'pending','claimed','executed','acknowledged','dead_letter'` (0002:196-197). `lease_shape` requires a claimed row to carry a claimant, a lease and an epoch (0002:204-207). There is no transition trigger (grep of migrations).
  - No production code writes `acknowledged`.
  - The one writer of `dead_letter` is `complete_recalls`.
  - 0097's unique index `outbox_one_dispatch_per_notice` covers **every** state (:105-107); its header says *"a notice that has already been dispatched can never be re-armed"* (:52-57).
- **Notices.** The statespec admits `notice_active_{j}` *"§5.6: dispatching → notice_active"*, with no sealed literal (`statespec/model.py:650-652`, :845-858).
  - 0126 counts `approved`, `dispatching` and `notice_active` as live for the card's terminals (0126:50, :95). The serialize trigger touches the card only when hold membership changes (:127-139), so `dispatching → notice_active` does not touch it.

### What is witnessed today, and by which test

- `test_send_worker.py::SendWorker.test_a_TRANSPORT_DEATH_is_outcome_ambiguous` (:314): a library call of `mark_ambiguous` after it ages `updated_at` by SQL; it asserts `swept == 1` (:343-344).
- `test_send_worker.py::…test_a_MID_LOOP_freeze_STOPS_the_next_send_typed` (:470): `resume_send` called by hand after the thaw activates the notice.
- `test_send_deferral.py::…test_TRIPWIRE_the_ambiguity_sweep_never_reaches_a_HELD_row` (:298).
- The fence and lease tests in `test_notify_dispatch.py`, including the within-band refusal at :292-322.
- Journey 4's leg ④: a stalled claimant with a 1-second lease is refused the wire and `_release`d (`test_journey_4_maintainer_recovers.py:406-427`). Its docstring lists the crash, the reaper and the dead-letter as NOT walked (:58-66).
- Journey 3 pins that an ambiguous-only person gets no task (docstring :46-51).
- `test_terminal_organ.py:1538-1600` walks a recall with a stalled claimant (lease 600 s).
- `test_delivery_receipt_matrix.py` (from 14e09f56, 9cbbda78, 25b48aef) covers **only** receipt replay and a queued-sibling cancel recovered on a delivered-receipt retry. Its header: *"not whole-call atomicity, automatic recovery, or the full crash matrix"* (:1-11). **This unit adds nothing to DLR handling.**

### Measured by reading — three strands that exist today without any crash

1. **A freeze thrown mid-loop.** It raises out of `run_send` before `_activate` (`_move` at :236-241). `release_deferred` later drives the remaining rows but never activates, so the notice sits `dispatching` for good.
   - An operator reads the seated `notice_state:dispatching` = *"going out now"* (`web/src/console/lexicon.ts:325`) forever.
   - `resolve` cannot act on it (lifecycle.py:127), `expire_due_notices` never sees it (:486), and 0126 keeps the card from any terminal.
2. **A `ValueError` from `run_send` after the fence** (for example a campus with no timezone, :633). It leaves the item `executed` and its notice `approved` with no rows.
   - The beat reports it once, in `dispatch.refused`, and never again, because `_pending_items` lists only `pending`.
   - The timezone refusal's own remedy, *"re-dispatch goes through the FENCE with a fresh outbox item"* (:628-631), is impossible under 0097.
3. **A `dispatching` notice whose expiry passed.** `verify_hold_epoch` refuses it and says *"The expiry sweeper ends the notice"* (dispatch.py:531-541). That sentence is false for `dispatching`: the sweeper reads `notice_active` only.

---

## §1 The design

**The smallest mechanism:** three recovery steps at the head of the existing `dispatch` organ, plus one gated read. There is no migration, no new organ, no new literal, and no new path to `seam.send`.

### 1.1 The boundaries of one send (question 1)

Each row gives what is committed, the state left if the process dies there, whether the next beat can tell, and what it may lawfully do.

| # | Boundary (committed by) | State if the process dies right here | Can the next beat tell? | Lawful act |
|---|---|---|---|---|
| B0 | Approval (route; `notice.approved` sealed) | notice `approved`; no rail item | yes | arm (exists) |
| B1 | `_arm_approved` INSERT (autocommit) | item `pending` | yes | drain (exists) |
| B2 | `claim_for_send` (autocommit; lease 60 s, database clock) | item `claimed`; notice `approved`; no rows | yes: `claimed` with `lease_expires_at` in the past | **reap → `pending`**; nothing reached the wire, because the fence refuses an expired lease (:1023) |
| B3 | Fence (autocommit) | item `executed`; notice `approved`; **zero** delivery rows | yes: rows only mint in the transaction that leaves `approved` (:650-728) | **reset → `pending`** and re-fence (decision D1); nothing reached the wire |
| B4 | Dispatch transaction (notice `dispatching`, `notice.dispatched`, rows `queued`/`endpoint_suppressed`, their seals) | notice `dispatching`; rows `queued`; item `executed` | yes | drive due rows (`release_deferred` already does, :1177) **+ activate** |
| B5 | Consent withheld: `queued→endpoint_suppressed` (own transaction, :1000-1015) | row suppressed or still queued | yes | same as B4 |
| B6 | `queued→sending` committed; `seam.send` not yet called | row `sending` | **no**: indistinguishable from B7 | **mark ambiguous only**, after A seconds; never re-drive |
| B7 | `seam.send` ran (the bytes may have left); the answer not recorded | row `sending` | no | same as B6 |
| B8 | Answer recorded: `sending→accept rung/failed/outcome_ambiguous` | row final; later rows queued; notice `dispatching` | yes | B4's act for the rest |
| B9 | Every due row driven; `_activate` not yet run | notice `dispatching`; no due queued row | yes | **activate** |
| B10 | Provider DLR (webhook) | outside the beat; PR59 covers the sibling cancel | — | none here |

### 1.2 The steps, inside `_dispatch`, before arming

A step-level exception is caught. If `conn.closed`, it re-raises (the world path). Otherwise it is recorded, and the arm, drain and release still run. At the end `_dispatch` raises `_Partial(report, sentences)` (worker.py:1208), so the error reaches `errors["dispatch"]` beside what moved.

**(a) The reaper** — new `dispatch.py::reap_stale_claims(conn, *, tenant_id, grace_seconds) -> dict`, for `notice.dispatch` items only.
- It asserts the connection contract.
- It selects `outbox_id, state` where `state IN ('claimed','executed')` and `lease_expires_at < now() - make_interval(secs => R)`, `ORDER BY outbox_id`.
- For each row it runs one compare-and-swap UPDATE that re-checks the whole predicate and applies `_release`'s own column resets: `state='pending', claimant=NULL, claimed_at=NULL, lease_expires_at=NULL, claimed_epoch=NULL, attempt_count=attempt_count+1`.
  - A `claimed` row qualifies on the lease alone.
  - An `executed` row also needs `EXISTS` (its notice is `approved`) and `NOT EXISTS` (any delivery row for that notice). Both subqueries carry tenant legs, and the notice join keys on `payload_ref->>'notice_id'` (0097's own key).
  - An `executed` row with a NULL lease (a hand-inserted row) never matches.
- It returns:
  - `claims` — items this call moved `claimed → pending`;
  - `executed_strands` — items it moved `executed → pending`;
  - `contended` — rows it selected whose compare-and-swap then matched nothing;
  - `failures` — `[{outbox_id, error: TypeName}]` for any other per-row `psycopg.Error`.

**(b) The ambiguity sweep** — `send.py::mark_ambiguous(..., older_than_seconds=A, out=None)`.
- Per row it catches `EpochStale` from `_move` and continues.
- It returns the number of rows it moved (still an `int`, so `test_send_worker.py:343-344` holds). When `out` is given it increments `out["contended"]`.
- It adds `ORDER BY d.delivery_id`.

**(c) Resume = activation** — new `send.py::activate_stranded(conn, *, tenant_id) -> dict`.
- It asserts the tenant, selects `state='dispatching'` notices `ORDER BY notice_id`, and calls `_activate` on each.
- `_activate` returns `bool`: True when its UPDATE moved the notice, False when it was already `notice_active`.
- It returns:
  - `activated` — notices this call moved;
  - `contended` — notices found `dispatching` that someone else activated first;
  - `failures` — `_activate`'s `ValueError`, if the state is anything else.
- The rows still due are driven by the unchanged `release_deferred` (:867), which also re-verifies the hold epoch and seals `delivery.release_refused` on a refusal (:1215-1243).

**The worker's report:** `dispatch.recovered = {claims, executed_strands, ambiguous, activated, contended, failures}`. `ambiguous` counts rows this beat moved `sending → outcome_ambiguous`; `contended` is summed over the three steps.

**Every decision reads the database's `now()`.** None reads the beat's `now` (the witnesses pass the fixture `NOW` = 2026-08-12, `test_living_loop.py:558-567`). This is the `_expire` and `_mark_beat` precedent (worker.py:683-705, :1600-1620).

### 1.3 Thresholds (all PROVISIONAL under ruling 72 / SR-4)

- **A = `SEND_AMBIGUOUS_AFTER_SECONDS = 60`** (worker.py). Ratifying it means he promises: *"a send silent for 60 s after its bytes may have left is recorded as unknown, and the real adapter always answers or times out in less."* It must exceed the real adapter's slowest call, which does not exist yet; the wire gate owes that bound.
- **R = `STALE_CLAIM_GRACE_SECONDS = 30`** (worker.py), one `BEAT_SECONDS`. Ratifying it means: a claim whose claimant has been silent for its whole lease plus 30 s is returned to re-validation. A live but late claimant therefore gets the first chance to `_release` its own claim.
- **N = `REFUSED_AFTER_ATTEMPTS = 3`** (the new read module). Ratifying it means: after three fence refusals or reaps, the operator is shown the send as repeatedly refused. **Nothing is ended by it.**
- Two numbers already in the tree and unratified set the delay a person waits after a death at B2/B3: `run_send`'s lease of 60 s (:545-546) and `BEAT_SECONDS = 30` (worker.py:341). The worst case is about lease + R + beat ≈ 120 s.
- The register ruling 72 names, `exchange/PROVISIONAL_SETTINGS.md`, is **NOT FOUND** in W2, in checkout C, or in any ref of W2.

### 1.4 The read

New `packages/spine/console/dead_letter_read.py::read_dead_letter(conn, *, tenant_id) -> DeadLetter` (pydantic, `extra="forbid"`), served at `GET /api/console/dead-letter` behind `Depends(require_operator)`. It follows the `/quarantine` shape (`console_api.py:690-720`).

- **`refused`:** `[{outbox_id, notice_id, card_id, notice_state, rail_state, attempt_count}]` for `notice.dispatch` items in `pending`/`claimed` with `attempt_count >= N` **and** their notice `approved`. It is keyed on the notice state, as door 4613 A6 asks (ledger `L-S7.zero-audience`): a draft's live arm (`pending_approval`) and completed recalls are not listed.
- **`unknown`:** `[{notice_id, card_id, notice_state, channel, count, since}]` aggregating `outcome_ambiguous` rows of notices in `dispatching`/`notice_active`. `since` is `min(updated_at)`.
- **No person-data:** no `recipient_ref`, `endpoint`, `page_token` or `receipt_ref`.
- Every statement carries its tenant predicate, and the module spells `assert_session_tenant(cur, tenant_id)`.

### 1.5 Failure cases

- **The worker dies mid-recovery.** Every move is a single-row statement or `_move`'s own transaction, and every predicate excludes rows already moved. The next beat completes the work idempotently.
- **Two workers.** Each row or notice moves once (compare-and-swap), and the counts sum across the workers.
  - A late claimant after a reap hits `:773` or the fence and gets `EpochStale`; `_release`'s `AND claimant … AND state='claimed'` makes its release a no-op.
  - A sweep that races a live second worker's wire call longer than A leaves that worker's accept write refused (`EpochStale`) and the provider ref lost: less informative, **never** a second send.
  - Activating a notice another worker is still driving is harmless (`_activate` tolerates `notice_active`). The race between `release_deferred` and a live `run_send` already exists and is not added by this unit.
- **The database refuses.** A per-row failure is listed; a step failure goes through `_Partial` after the drain.
- **The seam is absent.** The dispatch organ reports `unconfigured`, so no recovery runs (decision D2).
- **The clock moves.** One clock, the database's. A jump forward can hasten a sweep but cannot pass the fence, which reads the same clock.
- **A human acts at the same moment.**
  - A withdraw racing an `executed` reset: the item is claimed and refused (`current_epoch`, dispatch.py:365-373), and `complete_recalls` ends it.
  - A freeze thrown mid-recovery: nothing in recovery sends; the drain and release refuse.
- **Locks.** Order is by `outbox_id`, `delivery_id`, `notice_id`. Each move is single-row. No timeouts are added. The ceiling: a long lock holder blocks the organ, as it does every organ today.
- **Stop flag.** Unchanged, because no organ is added.

---

## §2 What the machine may not do

- **Never sends twice.**
  - It adds no call to `seam.send` and no path into `_drive_queued` other than the existing drain and `release_deferred`.
  - Rows mint once per notice under the `approved` compare-and-swap (:659-662). Queued→sending is single-winner (:225). 0089 has no edge out of `outcome_ambiguous`.
  - It never re-drives a `sending` or ambiguous row. The resend is G-A10-b.
- **Never re-arms.** It never inserts an outbox row (0097).
- **Never ends a named human's approved send.** It writes no `dead_letter` (F-1); `complete_recalls` stays the only writer.
- **Never decides who is owed a last inch** (F-2), **never pages** (F-1), **never seals a new word.**
  - Reaps and activations are unsealed. The rail's moves are unsealed today too: `claim_for_send`, `_release` and `complete_recalls` write no event.
- **Never claims reach.** `notice_active` means in effect; reach stays in the per-person rows.
- **Never upgrades a swept row.** A later provider DLR for it is refused, because it has no `receipt_ref` (:1533-1537). Matching by `client_ref` is G-A10-b/c's work.
- **Never reads the beat's `now`,** never runs inside a caller's transaction (dispatch.py:154-221), never treats a `GovernedHandoffFake` as a wire (**@C** :1675), and never logs or serves person-data.

---

## §3 What a person sees

- **Recipient.**
  - Died at B2/B3: the notice arrives once, about 90–120 s late.
  - Died at B4/B5/B9: queued rows arrive once on the next beat (true before this unit too), and the notice now also activates.
  - Died at B6/B7: nothing more is sent. If the SMS arrived, their page works: it reads by token for any row, `LIVE_STATES` includes `notice_active` (`api/app.py`, the `LIVE_STATES` constant).
  - **If it did not arrive, nobody is told** (question 5, below).
- **Operator.**
  - A stranded notice stops reading *"going out now"* (seated, lexicon.ts:325) forever and reads *"live"* (seated, :332).
  - It can now be resolved or expired, and its card can close.
  - The case room's existing read (`GET /api/console/cards/{card_id}/notices`, console_api.py:962; aggregate at `notice_read.py:312-320`) already shows `outcome_ambiguous` counts, rendered raw.
  - The new API read lists the campus's unknown outcomes and repeatedly refused sends, with **no screen** (F-3).
  - The one act available on a refused item is the existing withdraw (`POST /api/console/notices/{notice_id}/withdraw`, :1607), which `complete_recalls` then completes (when the terminal organ is configured).
  - There is no act that reaches an ambiguous person.
- **Maintainer.** The beat log carries `dispatch.recovered`, and a recovery failure lands in `errors["dispatch"]`.
- **Verifier.** The export carries the sweep's `delivery.state_changed` (`sending→outcome_ambiguous`, detail `stuck in sending > 60s`, no `wire`) beside the move in (`queued→sending`, `wire: fake`). A reap and an activation are invisible to it.
- **Reporter.** Nothing changes.

**The words this unit would need, and whether each is seated:**
- `delivery:outcome_ambiguous` — null (lexicon.ts:370).
- `delivery:sending` — null (:372).
- `event:delivery.state_changed` — null (:191).
- A rail-state axis (`pending/claimed/executed/dead_letter`) — **NOT FOUND** in lexicon.ts.
- A heading and labels for the read — none.
- The sentence the screen must carry for `unknown` ("the machine does not know whether this reached them, will not send it again, and has asked no one to reach them") — unseated.
- The sentence for `refused` ("signed, refused N times at the fence, retried every beat, and withdrawing is the one act") — unseated.
- These are content requirements, not drafts: the words are his.
- `exchange/SEATED_SENTENCES_2026-09-24.md` has no entry for any of them (grep for ambiguity, dead-letter, strand and reaper returned nothing).

**Question 5, plainly.** A send marked ambiguous and never resent tells **nobody**.
- There is no resend (G-A10-b).
- There is no last-inch task: `_CLOSED` does not count the row closed, and it is not reached, so `derive_unreached` skips an ambiguous-only person (restore_reach.py:449-456). Journey 3 pins this.
- The console aggregate withholds who.
- Canon's own words describe exactly this state: *"an indefinite visible hold is a drop with a dashboard entry, and this machine does not take that trade for anyone"* (ARCHITECTURE.md:826-828).
- The audience slot: a human's resolve marks the slot `served` (lifecycle.py:159-165). That word is about the lifecycle, not reach; the per-person rows keep the unknown.
- 0126 does not hold a card on an ambiguous row. The crash-stranded rows simply join the class that `SendAmbiguous` already produces today (journey 3's Tam).

---

## §4 The paths

No migration.

**Files a maker may change:**
1. `packages/spine/worker.py` — `_dispatch` (recovery at its head, `_Partial` at its end, the `recovered` key); a private helper `_recover_sends`; A and R marked PROVISIONAL; header bullets :196-206 struck and replaced, following the file's `~~` convention.
2. `packages/spine/notify/dispatch.py` — `reap_stale_claims`; the header's NO REAPER paragraph (:53-59); the refusal sentence *"leaving a claim no reaper will ever return"* (:209). No test pins that text.
3. `packages/spine/notify/send.py` — `mark_ambiguous` (per-row isolation, `out=`, `ORDER BY`); `_activate` returns `bool`; `activate_stranded`; the module docstring's "THREE CRASH SCHEDULES" and "NO OPERATOR EVER LEARNS" paragraphs (:48-80).
4. `packages/spine/console/dead_letter_read.py` (NEW), holding N.
5. `packages/spine/api/console_api.py` — the route and its import.
6. `packages/spine/notify/lifecycle.py` — `complete_recalls` docstring :580-581 (prose only).
7. `ARCHITECTURE_MAP.md` — regenerated with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`.
8. `packages/spine/tests/test_send_crash_recovery.py` (NEW; decision D5).
9. Docstring prose only, with no assertion touched: `test_journey_4_maintainer_recovers.py:58-66`, `test_journey_3_recipient_guided.py:78-85`, `test_notify_dispatch.py:398`.

**Sealed set:** none of these paths.

**Incumbent instruments the unit meets:**

| Instrument | Moved? |
|---|---|
| `test_migrations` | Not moved (no migration). Moves only under D4(B). |
| `test_tenant_coherence`, `test_rls_probe`, `test_access_matrix` | Not moved: no relation or grant (the matrix walks `pg_class`, :160-167). |
| `test_assignment_words` | Not moved: no literal. |
| `test_console_lexicon` and `design/console/DESIGN.md` §11 | Not moved: no literal, key or web surface. Moves under F-3. |
| `test_human_act_actor` | Not moved: every seal is the `system_job` `notify.send` of `_seal` (:156-161). |
| `test_notice_templates` | Not moved, provided no production file gains `spine.notice_templates`, `t.body` or `SELECT body` (the scan at :1782-1796). |
| `test_living_loop` organ list (:1285-1300) | Not moved under D2(A); one element (a checker change) under D2(B). |
| `test_archmap` | Moved: regenerate the map. |
| `test_suite_integrity` | New module collected; the class calls `start_db` explicitly, via the borrowed `setUpClass`. |
| `test_tenancy_guard` | Must be satisfied: both structural teeth (:537-601, :603-640). |
| `test_console_route_guard` | Derived; a gated route needs no exemption. |
| `test_capability_ledger` | Unchanged: no row edited. |
| `test_fictional_register` / pii-lint | Fictional data only. |
| `test_gate_shards` | The partition stays complete. |
| Journey 4 leg ④ | Its 1-second claim is not reaped by the held beat while R ≫ the seconds between that claim and the beat's dispatch organ. |
| `test_terminal_organ` | Leases of 600 s are not reaped. |
| `test_confession` | See §9. |

---

## §5 The witnesses, red first

All go in one new class borrowing the living campus, journey 4's pattern (`test_journey_4_maintainer_recovers.py:171-189`):
- `setUpClass = loop.LivingLoop.__dict__["setUpClass"]` (test_living_loop.py:503; campus from `prepare_living_campus:404`);
- `setUp` :599, `_beat` :558, `_report` :702, `_notice_of` :639, `_rows` :679, `_sign_in` :696, `_authority` :2491, `_one_authority` :2578, `_skeptic` :2597.

The apparatus:
- **A durable fake wire: NOT FOUND in the tree.** The existing fakes keep calls in memory (`test_living_loop.py::FakeWire:139-154`, `test_delivery_receipt_matrix.py::FakeWire:40-53`). To be written: `wire = "fake"`; append each `client_ref` to a file with flush and fsync **before** returning; `os._exit(29)` after recording the Nth call.
- Child processes modelled on `test_governed_handoff_races.py::cutc_child:430` / `cutc_child_main:373` / `cutc_child_beats:440` (`python -c`, `timeout=120`, a bound reached is a failure).
- Connection-level kills via `cutc_watch:328` / `CutCWatch:294`, whose `'exit'` verdict calls `os._exit(31)` before COMMIT.
- Threads via `GovernedHandoffCutCConcurrency._thread:725` and `_until:736`.

Every witness is finite: no skip, no clock override (the domain `NOW` is not the recovery clock), no trigger disablement, real waits on the database clock only.

**W1 — end to end.**
- **Failure modes:**
  - FM1: a notice left `dispatching` never activates.
  - FM2: a row left `sending` never reaches an honest state.
  - FM3: recovery resends a row that may have reached the wire.
  - FM4: the sweep takes a row younger than A.
  - FM5/6: the operator is not shown the unknown; the read is ungated or leaks a person.
- **Journey:**
  - `POST /api/reports`, then beat 1 (stub mind), then `POST /api/console/notices/{id}/approve`.
  - A child `worker.beat` with the durable wire (N=2) dies after recording Tam. Drive order is by `recipient_ref`: okafor, tam, wren; nadia said STOP at setup (`test_living_loop.py:495-500`).
  - Assert the child's exit code 29 and the state it left: okafor `gateway_accepted`, tam `sending`, wren `queued`, notice `dispatching`, item `executed`.
  - Parent beat 1 (sign):
    - (a) `errors == {}`;
    - (b) the file shows okafor 1, tam 1, wren 1;
    - (c) tam is still `sending`;
    - **(d) the notice is `notice_active`.**
  - Poll until the database's `now() > tam.updated_at + 60 s` (bound 120 s).
  - Parent beat 2: tam `outcome_ambiguous` with detail `stuck in sending > 60s`; the file is unchanged.
  - A cookieless `GET /api/console/dead-letter` is 401. Signed in, it is 200, listing this notice's sms `count: 1`, and the JSON text contains no `loop-` ref, no `+1555015` number and no `@example.edu`.
  - The existing notice read shows `notice_active`.
  - `_one_authority`, then `_skeptic` is GREEN. Tam's `delivery_id` has exactly one `queued→sending` (`wire` fake) and one `sending→outcome_ambiguous` (no wire), and nothing after.
- **First RED before the build:** (d), `'dispatching' != 'notice_active'`. Every assertion before it already holds, because `release_deferred` already drives a dispatching notice's due rows (send.py:1175-1177, worker.py:867).
- **σ:** remove the `activate_stranded` call from `_recover_sends`.
  - Further σs the witness refuses: drop the sweep call (red at beat 2); drop the age predicate (red at (c)); drop `Depends(require_operator)` (red at the 401).
- **Runtime:** about 80 s plus the class's database start, estimated from the waits and **not measured**.

**I-1 — isolated.**
- **Failure modes:**
  - FM7: a claim whose claimant died stays `claimed` forever (dispatch.py:53-59).
  - FM8: an `executed` item with its notice `approved` and no rows stays that way forever (0097; `resume_send` refuses `approved`, :1087-1091).
  - FM9: a reset sends a number twice.
- **Construction:**
  - Notice 1 goes report → beat → approve; then a child on `cutc_watch(before_statement=…)` exits 41 before the statement containing `SET state = 'executed'` (dispatch.py:833).
  - Notice 2 goes the same way; then a child exits at the COMMIT of the transaction whose statements include `SET state = 'dispatching'` (send.py:659).
  - First, a precondition read shows no strand of any class on the campus.
  - Poll until `now() > max(lease_expires_at) + 30 s` (bound 150 s); then one parent beat.
- **First RED:** notice 1's recipients have 0 calls in the file. Before the build `_pending_items` lists only `pending` (worker.py:826).
- **Then:** notice 2's recipients each have 1; both items `executed` with `attempt_count` 1; `recovered.claims == 1` and `executed_strands == 1` (exact, given the precondition).
- **σ:** remove the claimed arm (red first). Removing the executed arm reddens notice 2's count.
- **Runtime:** about 105 s.

**I-2 — isolated.**
- **Failure mode:** FM10: a second worker's sweep, finding a row already moved, fails its beat (the raise out of :1770-1774) or seals twice.
- **Construction:**
  - A child dies after recording its first call (okafor `sending`). Wait until A has passed.
  - Two threads beat on owner-DSN watched connections. Worker A pauses in `before_statement` at its first `UPDATE spine.delivery_projections SET state`. BEGIN has been sent, but no lock is held (door 4659 A1).
  - Release A when B's thread ends.
  - Assert `paused.is_set()`.
- **Assertions:** both beats have `errors == {}`; exactly one staged `sending→outcome_ambiguous` for okafor's delivery; `ambiguous` counts sum to 1; A's `contended ≥ 1`; each recipient appears once in the file.
- **First RED before the build:** the one-seal count (0).
- **σ:** remove the per-row `except EpochStale` in `mark_ambiguous`. A's `errors["dispatch"]` then carries the sentence.
- **Runtime:** about 70 s.

**I-3 — isolated.**
- **Failure modes:**
  - FM11: a send refused at every fence retries forever and no human is shown it (dispatch.py:61-69, worker.py:201-206).
  - FM12: the read lists a draft's live arm, or the machine ends a named human's approved send.
- **Construction:**
  - report → beat → approve.
  - A newer ordinary-lineage snapshot is inserted by SQL fixture, in the shape of `test_notify_dispatch.py:306-313` but with a small count, so the fence refuses after every claim.
  - Three beats; `attempt_count` reaches 3 and the item is still `pending`.
  - The read lists it under `refused` with `notice_state 'approved'`.
  - A control notice is refused 3 times, then retouched to `pending_approval` (the fixture shape of `test_terminal_organ.py:1501-1506`); it is not listed.
  - `POST …/withdraw`; the read no longer lists the item, and the recovery never ended it.
- **First RED before the build:** the route answers 404, not 200.
- **σ:** drop `n.state = 'approved'` from the read (red at the control).
- **Runtime:** about 15 s.

**Not written, by doctrine:**
- The never-twice property has **no one-hunk σ in this unit's code**: the fence, the notice compare-and-swap, the row compare-and-swap and 0089 each hold it independently. It is carried as a guard assertion inside W1 and I-1, and no σ is claimed for it.
- Lease-predicate removal is refused by journey 4 (E\*), so no witness is owed.
- B6 shares B7's code path.
- **Placement:** the module lands in **shard 4**, beside journey 4 and the living loop. `test_governed_handoff` stays in shard 6. Adding it moves **36** modules between shards; my `shards.py` replicates `statespec_shards.py::partition:268-282` over the 153 modules at W2. Per-shard wall-clock is unmeasured.

---

## §6 Decisions for the orchestrator

- **D1 — executed strands.**
  - (A) Reset to `pending` and re-fence, under the proof "notice approved, zero rows".
  - (B) Leave them for a human: visible, the human withdraws.
  - (C) Replay from `executed` after `current_epoch`. **Rejected:** it bypasses the fence's lineage legs.
  - First (A), second (B).
  - It contradicts the comment at dispatch.py:1049-1054. If §5.7's *"claimed → executed → acknowledged"* (ARCHITECTURE.md:895-898) is read as exhaustive, this becomes a fork.
- **D2 — placement.**
  - (A) Inside `_dispatch`: gated on the seam, no organ-list change, `_Partial` after the drain.
  - (B) Its own organ before `dispatch`: ungated, but the living-loop element is a checker change under PR-115/FF-3.
  - First (A), second (B).
  - Cost of (A): an expired stranded notice seals one `delivery.release_refused` before the next beat's lifecycle ends it; and a campus without a seam recovers nothing.
- **D3 — resume.**
  - (A) Activate, plus the existing `release_deferred`.
  - (B) `resume_send` per notice, as the ledger's words say.
  - First (A): `release_deferred` already drives these rows, and `resume_send`'s head refusal would strand an expired `dispatching` notice forever (lifecycle.py:486). Second (B).
- **D4 — thresholds.** (A) Module constants marked PROVISIONAL, plus the register. (B) `send_policy` rows via 0128, widening the typed CHECK (latest definer 0120:142-175). First (A), second (B).
- **D5 — module.** (A) The new module (shard 4; 36 modules reshuffle). (B) A new class at the end of journey 4's module (also shard 4; no reshuffle). First (A), second (B).
- **D6 — `mark_ambiguous` contention.** Isolate per row inside it with `out=` (first), or leave it and accept an error per race (second).
- **D7 — read scope.** Only what needs a human now (first), or full history keyed by notice state (second).
- **D8 — the register.** The hand creates `exchange/PROVISIONAL_SETTINGS.md` as a records act.
- **D9 — doors.** An ordinary door, plus a door charged only with "enumerate every path to a seam call before and after".

---

## §7 Forks for the founder

**F-1 — repeatedly refused sends: end them, page, or show?**
- Canon: *"a repeatedly-failing item dead-letters VISIBLY on the §8.1 page list, never silently"* (ARCHITECTURE.md:910-911).
- The page lane's subject classes are his (paging.py header; 0121 widened `subject_kind` on his "Both, staged" ruling). The machine ending an approved send forecloses any later flight (0097).
- Options:
  - (a) Show only: this unit; the human's withdraw ends it.
  - (b) The machine dead-letters at N, plus a page (a migration).
  - (c) Page at N and never end.
- First (c), second (a).
- **Buildable without him:** the read.

**F-2 — is a person whose only row is ambiguous owed a last-inch task before G-A10-b?**
- restore_reach: *"NOT ruled"* (:64-67). Journey 3's disclosure pin says ④ *"must move with it"* (:46-51).
- Options:
  - (a) A swept row counts as closed, with the seated `reason:unreached_timeout` (*"the channel window ran out and the machine could not confirm reaching them — the last inch is a human's to walk"*, lexicon.ts:402-404). Whether that sentence fits is his to say.
  - (b) Nobody is tasked until the resend exists.
  - (c) A new reason word (unseated, plus a migration).
- First (a), second (b).
- **Buildable without him:** the sweep and the read.

**F-3 — the screen for the read.**
- The words listed in §3 are unseated, like FF-6.
- Options: seat the words for a minimal list; allow raw literals; or API only.
- First: seat the words. Second: API only.
- **Buildable without him:** the API.

**His weekly batch (SR-4), not forks:** A, R and N, plus the existing lease of 60 s and `BEAT_SECONDS`.

---

## §8 The cut

- **Precondition, not part of this plan:** Cut C integrated at a judged tip that includes `276fde73`, with its full oracle and acceptances run (PR-126 (2)). This plan's anchors move with it (for example `_dispatch` :833 and `_Partial` :1210 **@C**); the maker re-anchors by symbol.
- **U1 — witnesses (one maker, one door).**
  - The new module: W1, I-1, I-2, I-3 and the durable wire, committed red on the integrated tip.
  - **Done:** each witness's run line is red at its named first assertion; the door signs.
  - May run beside the ride-back unit.
- **U2 — the build (another maker; D9's two doors).**
  - The §4 paths; U1 turns green; every σ is a one-hunk diff, red alone; the map is regenerated; the E\*-relevant modules plus test_confession, test_send_worker, test_tenancy_guard, test_console_route_guard, test_archmap and test_suite_integrity are green.
  - The root runs the full sharded statespec and records per-shard wall-clock.
  - Not beside the SMS distress unit (PR-126 (6)). It uses no migration slot.
- **U3 — the hand's records.** Register entries; presumed rulings D1–D9; a dated E\* append for W1 after landing; F-1 to F-3 in the digest. No ledger row is edited.
- **Follow-on units, after his rulings:** F-1, F-2 (restore_reach plus journey 3's pin), F-3, and G-A10-b.
- **Scope.** AC-10 is **not** met by this unit: there is no reconcile and no 12×250 matrix (G-A10-b, G-A10-d).

---

## §9 What I could not establish

1. The witnesses' runtime and the six shards' wall-clock after the reshuffle. I ran nothing; the §5 figures are estimates from the stated waits.
2. Journey 4's timing margin on CI hardware: that its held beat reaches the recovery within 30 s of its 1-second claim. Reasoned, not measured.
3. test_confession: #8 (`test_a_SECOND_confession…`) leaves an `executed` strand through `_drive` (:443-453). If #9 takes 90 s or more, #10's beat (:1723) would reset it and fly it. By reading, none of #10's assertions (:1724-1797) reads that notice. Running the module whole on the built tip settles it.
4. The real adapter's slowest call, and therefore whether A = 60 is safe with two workers.
5. psycopg's `_exec_command` path for autocommit BEGIN/COMMIT, which `CutCWatch` relies on. The Cut C doors checked it; I did not re-measure it.
6. Whether any test builds claims dynamically and then beats past lease + R. My census was a text grep.
7. The Cut C cure's final judged form. If the doors change it, `beat`'s lines move.
8. FM13, a recovery step failing while the drain proceeds. I found no lawful way to construct it without a planted refusal, so it is not witnessed.
9. Whether his promotion process accepts D3(A) as meeting the ledger's words "`resume_send` … wired".
