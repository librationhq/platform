*Saved by the orchestrator from investigator 4684 (the send-crash recovery plan v4)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 5 of 5 in that transcript.*

# PLAN v4: send-crash recovery (G-A10-a; rulings 130 and 131; serves AC-10, J-3.delivery and J-4). Investigator 4684, report-only.

This plan consolidates plan v3, its Amendment 1, door 4688's judgment of that amendment (`AMENDMENT-1-REPORT.md`: REFUSED on B1; advisories A1–A11), the hand's decisions (PR-182), and the founder's ruling 151. A maker reads only this document.

## Read first: where the hand's decisions and the bytes differ

- **The r17 tip moved twice after the first brief.**
  - `claude/r17-integration` went `8255e63d` → `9133c95e` → `fc7782e3…`. `git rev-parse` gives `fc7782e36257ec80994bf163e0258a5015ae37c5`.
  - `git diff --stat 8255e63d fc7782e3` names two files: `ARCHITECTURE.md`, the three ride-back texts ruled in 150, and `design/console/DESIGN.md`, §11-A35's heading without the pair's parenthetical.
  - **v4 is anchored at `fc7782e3`,** as the second message directs.
- **`store/fold.py` has one literal class, not two.**
  - It holds `HUMAN_ACT_LITERALS` (`fold.py:82-191`). `MIXED_ACTOR_LITERALS` lives in `test_human_act_actor`.
  - A machine-only literal joins neither set. Nothing is seated. §1.6 gives the reasons.
- **Canon enumerates no restore-reach reason and no page subject kind.**
  - `git show fc7782e3:ARCHITECTURE.md | grep -n` for `channel_failed`, `unreached_timeout`, `restore_reach_high_need`, `fold_quarantine` and `subject_kind` prints nothing.
  - So ruling 151 attaches to exactly one canon cell, the ended-send word's (§4.2).
- **"The chain then reads approved (A) → send_ended → approved (B) or rejected"** holds for ordinary notices. A confession is not moved and so seals nothing; §7 carries that as a fork.
- **`1be34465` is not an ancestor of r17** (`merge-base --is-ancestor` → 1). The ten committed witnesses (`55a1000c`, parent `1be34465`) are therefore re-cut by cherry-pick. `test_send_deferral.py` is byte-identical at both commits, so the cherry-pick applies cleanly.

Nothing else in the decisions contradicts the bytes.

## Basis

- **Tips.**
  - Product: r17 `fc7782e3` in W2's object store, read with `git -C W2 show fc7782e3:<path>`. No worktree was created: every question was settled by reading. `git worktree list | grep -c 4684` → 0.
  - Records C: `9062cac4`, with the rulings of batch 8 read at `61a18f7f`.
  - Witnesses: `55a1000c` (branch tip unchanged: `rev-parse` → `55a1000c…`).
- **Anchors in files unchanged since `1be34465` were checked by hash, not assumed.** `shasum -a 256` of `git show <sha>:<path>` was equal at both commits for:
  - `dispatch.py`, `send.py`, `compose.py`, `reassess.py`, `lifecycle.py`, `restore_reach.py`, `correction.py`, `confession.py`, `locking.py`, `paging.py`, `dispatch_read.py`, `escalation_read.py`;
  - `db/apply_harness.py`, `test_send_deferral.py`, journey 3, journey 4, `test_living_loop.py`;
  - `test_terminal_organ.py`, `test_confession.py`, `test_notify_dispatch.py`, `test_send_worker.py`, `test_paging.py`, `test_restore_reach.py`, `test_walked_reach.py`, `test_console_lexicon.py`, `test_schema_immutability.py`, `test_assignment_words.py`, `test_suite_integrity.py`, `test_tenancy_guard.py`, `test_notice_templates.py`, `Escalations.tsx`.
  - Their anchors are the same bytes as v3's.
  - **Changed and re-anchored here:** `worker.py`, `console_api.py`, `holds.py`, `escalation.py`, `freeze.py`, `fold.py`, `model.py`, `test_statespec.py`, `test_human_act_actor.py`, `test_governed_handoff_races.py`, `test_tenant_coherence.py`, `test_migrations.py`, `lexicon.ts`, `DESIGN.md`, `ARCHITECTURE.md`, `stranger_sources.json`, 0127.
- **Computed, not run.**
  - The canon-leg parse of `test_assignment_words.py:87-118` was re-implemented in `python3` over the text of `git show fc7782e3:ARCHITECTURE.md` to check the drafted cell (§4.2).
  - The shard partition of `evals/statespec_shards.py:268-282` was re-implemented over `git ls-tree -l` (§5.4).
  - I ran no test, no container and no database. **Every first red and every sabotage outcome below is predicted.**
- **This run was compacted and resumed once.** Every anchor was re-taken after the resume. Clock: 2026-09-30, about 17:20–17:40 IST, read with `date`.
- **Effort:** my definition pins extra-high. I ran as defined.

## What changed from v3 + Amendment 1

| Change | Where | Cause |
|---|---|---|
| The ending of an ordinary notice's send is sealed in its own transaction under a new literal `notice.send_ended`; payload names the superseded approval, the counted failures and their span | §1.5 D3, §1.6 | B1; decision 1 |
| The spelling `notice.send_ended` (first) / `notice.dead_lettered` (second), with reasons | §1.6 | decision 1 |
| The literal's homes: 01NN's `event_literals` row; `model.py` edge `notice_send_ended_{j}` + `CLOSED_LITERALS` + `REFINEMENT`; `TRANSITIONS.generated.md`; `lexicon.ts` `null`; DESIGN §11-A20/A35 list and counts only | §1.6, §4.1 | decision 1; PR-118's bound |
| The fold class: none; `test_human_act_actor` then requires nothing | §1.6 | decision 1 |
| Canon's cell enacted in the unit as its own `canon:` commit by the builder, door-checked against 130/131 and the store; the digest line drafted | §4.2, §8 | ruling 151 |
| No "second red word": `test_assignment_words` is green at the unit's tip | §4.2, §8 | ruling 151, (c) |
| A model witness for the new edge, and DL-1/DL-2 skeptic legs reading A → `send_ended` → rejected / B | §5.3 | decision 1; B1 |
| The count stays one number, and the record says what it counts: payload key `counted_failures`; register row and digest words drafted; the fork for re-validation-only counting | §1.4, §1.11, §7 | A8; decision 2 |
| Re-anchored at r17 `fc7782e3`: `worker.py`, `console_api.py`, organs, 0127 CHECK `:1897-1899`, lexicon 120/26/94, DESIGN NINETY-FOUR / 120 / 125, ALWAYS 106 → 107, governed FKs 53 (unmoved), migration `01NN` after 0128 | throughout | A1; decision 3 |
| Two `KNOWN_WIDENINGS` entries | §4.1 row 13 | A2 |
| `_dispatch` merged with the ride-back ask's send: recovery → arm → drain → release → ask; `ride_back._send_one`'s wire call in the bypass census | §1.2, §8 | A3 |
| DL-2 and DL-4 arm the item with `worker._arm_approved` before their stall cycles | §5.3 | A4 |
| DL-1 (7) scoped to `subject_kind = 'send_dead_letter'` | §5.3 | A5 |
| Every first red re-taken on r17 by the witness maker, and U1′'s `test_stranger` baseline too | §8 | A6 |
| The dead confession's surfaces named in §7's fork | §7 | A7 |
| Ruling 147 does not attach, and why | §3, §7 | A9 |
| D1's ceiling widened to any card-holder | §1.12 | A10 |
| D16 is `dispatch.py::_release` (never `freeze.py`); FC gains a claim-time leg | §1.4, §5.3 | A11 |
| The stale-draft clock named: 30 min urgent/critical/unclassified, 240 min otherwise (0115:144-145; ratified 0118:22-29) | §1.12 | settles v3's could-not-verify |
| An isolated `outcome_unknown` witness dropped: journey 3's move refuses its sabotage | §5.3 | the doctrine's signal rule |

---

## §0 What exists (at r17 `fc7782e3`)

**The send path (`notify/send.py`).**
- `run_send:522` runs, in order:
  - claim with `lease_seconds=60` (`:545-546`);
  - fence (`:547-548`);
  - payload read (`:552-555`);
  - three post-fence `ValueError`s (`:571`, `:588`, `:633` "no campus timezone for a held class");
  - the dispatch transaction (`:650`), whose first statement is `UPDATE spine.notices SET state = 'dispatching' … AND state = 'approved'` (`:659-662`);
  - the only production row inserts (`:701`, `:713`);
  - `_drive_queued` (`:730`) and `_activate` (`:761`).
- Channels are `["sms"] + (["email"] if email_adapter is not None else [])` (`:598-599`).
- `_move:164` commits in its own transaction (`:214`). Its UPDATE text is `"UPDATE spine.delivery_projections SET state = %(to)s"` (`:217`), with compare-and-swap `AND state = %(expect)s` (`:225`).
- `_drive_queued:803` commits `queued→sending` before `seam.send` (`:1022`, `:1025`, the only calls).
- `_activate:1049` runs `UPDATE spine.notices SET state = 'notice_active'` (`:1055`) and seals nothing. `:34-40` states that reading.
- `resume_send:1070` (verify at `:1096`) has no production caller.
- `release_deferred:1119` covers `dispatching`/`notice_active` (`:1177`) and catches `EpochStale` only (`:1198`).
- `mark_ambiguous:1750` writes `stuck in sending > {n}s` (`:1774`) and returns `len(stuck)` (`:1775`).
- A freeze mid-loop leaves rows `queued` under a `dispatching` notice (`:236-241`).

**The rail (`notify/dispatch.py`).**
- `EpochStale` `:223`; `_assert_connection_contract:154`, whose refusal sentence is at `:209`.
- `current_epoch:244`:
  - `expired` at `:262`, raised at `:345-352`;
  - not approved at `:353-361`;
  - policy rows missing or malformed at `:393-416`;
  - campus freeze version defaults to 0 (`:420`);
  - live freeze at `:421-425`;
  - over-cap at `:436-441`;
  - returned epoch with `freeze_state.{global,tenant}.version` and `policy_cap.version` (`:442-452`).
- `verify_hold_epoch:455`: expiry `:527`, a false sentence at `:555`, revocation leg `:580-594`.
- `claim_for_send:704` calls `current_epoch` (`:722`) **before** `UPDATE spine.outbox SET state = 'claimed' … AND state = 'pending'` (`:725-730`). Its refusal is at `:731-734`.
- `proceed_to_wire:738`:
  - first statement `SELECT payload_ref, claimed_epoch, state, claimant FROM spine.outbox …` (`:756`);
  - courtesy check `:773`;
  - recompute → `_release` (`:780-785`);
  - compare → `_release` (`:786-791`);
  - fence `UPDATE spine.outbox o SET state = 'executed'` (`:833`), with freeze legs `:840-846`, token compare `:860`, subsumption convention `:861`, lease leg `:1023`;
  - rowcount 0 → `_release` (`:1026-1033`).
- `_release:1037`: `attempt_count = attempt_count + 1` (`:1045-1048`), guarded `AND state = 'claimed'`, comment `:1049-1056`.
- Header gaps: NO REAPER (`:53`), NO DEAD-LETTER (`:61-68`, `:70-76`).
- The machine re-touch note is at `:984-1003`: "an edge NO statespec Action carries", `:993`.

**The worker (`worker.py`, r17).**
- Header bullets `:196-207` ("`resume_send` and `mark_ambiguous` are not run"; "No dead-letter, no reaper").
- `CARDS_PER_BEAT=10` (`:340`), `BEAT_SECONDS=30` (`:344`), `_connect:375` (no timeout).
- `_arm_approved:732` (SQL `:806-826`), `_pending_items:829` (pending filter `:842`).
- `_dispatch:847`:
  - docstring `:849-857`;
  - arm `:858`, drain `:859-875`, release `:883-884`;
  - the ride-back ask's send in its own catch (`:885-892`), reported under `ride_back` only when non-zero (`:893-894`).
- `RATIFIED_PER_BEAT=10` (`:900`); `_Partial:1232`; the terminal organ's `complete_recalls` (`:1511`).
- `beat:1694`:
  - claimant `spine.worker:{pid}` (`:1716`);
  - Cut C fake routed away (`:1722-1723`);
  - `organ` (`:1725`): stop `:1730`, `_Partial` `:1738`, world `:1752`.
- Organ order (unchanged): `emergency_handoff :1762`, `understanding :1765`, `lifecycle :1773`, `dispatch :1778-1781`, `last_inch :1782`, `chain :1784`, `terminal :1790`, `ratified :1806`, `workorder :1816`, `stale :1827`, `page :1836-1839` (only with a `window_at` seam).
- `_sweep:1857`. `main:2361` calls `run_forever(…)` at `:2460-2462` with **no adapter**.

**The ride-back ask's wire path (the pair).**
- `ride_back._send_one`'s first transaction takes the card `FOR UPDATE`, then the ask (`_lock`, `:394-405`), and marks `sending` (`:624-627`).
- `adapter.send` at `:636`.
- The second transaction's compare-and-swap is `AND state = 'sending'` (`:652-658`).
- The ask writes its own `spine.approvals` rows (`:541-549`).

**Approval and lifecycle.**
- `console_approve_notice` (`console_api.py:1775`) → `record_approval` (`compose.py:573`):
  - admits `draft`/`pending_approval` only (`:748-759`, Q-19 F3's fresh gate);
  - newest lineage snapshot (`:739`), artifact (`:760`), `lock_notice_parent` (`:788`);
  - inserts `approvals` with `rendering_hash = artifact_hash(artifact)` and `snapshot_digest` (`:850-858`);
  - compare-and-swap to `approved` (`:859-867`);
  - stages `notice.approved {notice_id, approval_id, _actor human}` (`:891-896`).
- `approvals.approved_at DEFAULT now()` (0006:24); insert-only (`test_schema_immutability.py:170`); composite unique `approvals_tenant_approval_unique` (0006:37-38).
- `reassess.py`: the machine re-touch compare-and-swap (`:326-331`), `complete_protect` (`:343`), `impact.reassessed` staged in the same transaction (`:359`), confessions refused (`:68-84`). **No production caller** (`escalation.py:38-42`).
- `lifecycle.py`:
  - `_ACTS`: withdraw from draft/pending (`:130`), reject from draft/pending (`:142`), withdraw_approved from approved (`:155`);
  - the withdrawal payload's `from_state` and `superseded_approval_id` (`:390-399`);
  - `complete_protect:168`;
  - `_REST_REASON`/`rest_holds` (`:516-557`);
  - `complete_recalls:560`, UPDATE `:585-594`, ponytail `:577-581`.
- `locking.lock_notice_parent` (`:17-43`): card `FOR NO KEY UPDATE`, then notice `FOR NO KEY UPDATE`.
- Console routes (r17):
  - `_conn:351`;
  - `/escalations :632`, `/quarantine :701`;
  - `/cards/{card}/ledger :905`, `/cards/{card}/notices :972`, `/cards/{card}/holds :1397`, `/cards/{card}/export :1506`;
  - withdraw `:1617` (approved only, `:1636`), resolve `:1687`, approve `:1775`, reject `:1871` (`RejectIn` a reason only, `:1855`);
  - escalation resolve `:2128`, freeze `:2410`/lift `:2467`, `/dispatch :2817`, page ack `:2859`.
- `holds.py` lists `in_flight` from `NOTICE_IN_FLIGHT` (`model.py:124`, approved/dispatching/notice_active; `holds.py:99`, `:251`, `:298`).
- Lexicon: `notice_state:approved` "signed, not yet sent" (`lexicon.ts:337`); `pending_approval` "awaiting signature" (`:348`).
- The stale sweep's draft arm escalates `draft`/`pending_approval` notices older by `created_at` than the approval SLA (`escalation.py:159-191`).

**The page lane (`paging.py`).**
- `sweep_pages:86`:
  - stale arm, window-blind and subject-agnostic (`:109-151`);
  - contact read, which returns `unconfigured: "oncall_contact"` before any sending arm (`:155-162`);
  - arm 3, any hour (`:165-199`);
  - window gate (`:201-206`);
  - arms 1–2 (`:208-244`).
- `_page:249` (`ON CONFLICT ON CONSTRAINT page_one_per_subject DO NOTHING`, `:264`; returns 0 on conflict, `:268-270`); `acknowledge_page:297`.
- `dispatch_read._PAGES` (`:49-55`); `subject_kind` rendered raw (`:99-104`; `Dispatch.tsx:653`).
- Schema: `oncall_contacts` (0120:86-91, `channel='seam'`); `pages` (0120:105-127, `page_one_per_subject` `:121-122`).
- The subject CHECK was last defined at 0127:1897-1899: four kinds.

**The last inch (`notify/restore_reach.py`).**
- `_REACHED` `:227`; `_CLOSED` `:262-265` (comment `:244-261`).
- `derive_unreached:396` (SQL `:439-462`, reason `:563-570`).
- Opener `:667` (notice lock `:757-760`, resolved check `:764-770`, insert `:771-779`); resolve `:803`.
- "NOT ruled" `:64-67`; "dropped PERMANENTLY" `:98`.
- The reason CHECK was last defined at 0094:86-99: three words.
- `correction.py:471` `reason = "unreached"  # a channel still live: the clock is running`; its word defined at `:197-199`.
- `escalation_read` orders `high_need DESC, opened_at, member_ref` (`:166`); comment `:192-196`.

**The model and the literal homes.**
- `model.py` notice actions `:612-669`:
  - approve `_prog(j, PENDING_APPROVAL)` (`:616-620`);
  - reject `_has(j, DRAFT, PENDING_APPROVAL)` (`:626-639`);
  - withdraw_approved `_has(j, APPROVED)` (`:643-657`).
- `CLOSED_LITERALS` `:684-771` (notice words `:718-720`), `INTERNAL_ACTIONS` `:788-801`, `REFINEMENT` `:806-869` (notice rows `:856-868`).
- `explore.py` invariants I1–I7 (`:34-97`) and diamonds (`:142-177`).
- `TRANSITIONS.generated.md` header: "7144 reachable states · 30036 transitions · 46 actions"; `notice_approve_0`, `notice_dispatch_0` and `notice_withdraw_approved_0` each fire 292 (`:51`, `:54`, `:55`).
- `test_assignment_words`: mirror leg `:71-84` (DB = `CLOSED_LITERALS`); canon leg `:87-118` (DB = canon's table). **At `fc7782e3` canon has 93 words and equals the mirror** (computed).
- `test_console_lexicon`: derives the registries (`:77-89`, `:188-205`) and literals (`_LITERAL` `:235`); A20's anchors (`:784-845`).
- `lexicon.ts` (r17):
  - header `:36-67`: "118 keys · 26 with a sentence · 92 `null`";
  - slot counts `:77-83` ("reason axis (3 of 3)… Those two slots are total", "`event` 9 of … **93**", "**eighty-four**");
  - notice event keys `:228-242`; reason keys `:405-418`.
- `DESIGN.md` (`fc7782e3`):
  - §11-A20 (`:914`): "TOTAL over 118 words"; "(`spine.event_literals` 93 · `notices.state` 9 · `notices.urgency` 4 · `delivery_projections.state` 9 · `.channel` 5 · `restore_reach_tasks.reason` 3, **123 in all**)"; "it is 93 event literals and 123 words in all"; "92 still wait".
  - §11-A35 (`:930`): "NINETY-TWO … and 0128's `verification.negative`."; "TOTAL over **118 words** (the six registries' 123, minus the five raw ones)"; the list is 84 `event:`, 6 `delivery:`, 2 `channel:`.
- Canon: the closed literal table `ARCHITECTURE.md:985-1075` (the `notice.` cell `:995-997`); the atomicity law `:891-894`; the dead-letter sentence `:909-911`; the taxonomy shorthand `:951-975` (`notice.*` a wildcard).

**Schema.**
- `spine.outbox` (0002:187-209): states at `:197`, `attempt_count` `:201`, `dead_lettered_at` `:202`, `lease_shape`. No trigger on it.
- 0097's one-item-per-notice index (`:106`) covers every state. Grants are table-level (0116:50).
- 0068's trigger bumps `version` on every write to `send_policy`/`tenant_send_freeze`. A campus's first freeze inserts version 1 (door 4688's reading: 0067:40, 0068:32-50).
- Delivery edges were last defined at 0089. There is no edge out of `outcome_ambiguous`.

**What follows.** Every notice ever sent rests `executed` with a long-expired lease. Three strands exist today with no crash at all:
1. a freeze mid-loop leaves a notice `dispatching` for ever;
2. a post-fence `ValueError` leaves the item `executed` and the notice `approved` with no rows;
3. an expired `dispatching` notice gets `delivery.release_refused` sealed every beat.

In production, only a confession is `approved` with an expiry (`confession.py:1386`).

---

## §1 The design

**Everything runs at the head of the existing `dispatch` organ.** There is:
- one migration (01NN);
- no new organ, and no new table;
- one new literal (`notice.send_ended`), one reason word (`outcome_unknown`) and one page kind (`send_dead_letter`);
- no new call to a wire.

### 1.1 The boundaries of one send

| # | Committed by | If the process dies here | Next beat can tell? | Lawful act |
|---|---|---|---|---|
| B0 | approval route | notice `approved`, no item | yes | arm (exists) |
| B1 | `_arm_approved` | item `pending` | yes | drain (exists) |
| B2 | claim (`:725`, lease 60 s) | item `claimed` | yes, lease past | **reap → `pending`** (the fence refuses an expired lease, `:1023`) |
| B3 | fence (`:833`) | item `executed`, notice `approved`, zero rows | yes | **reset → `pending`** under the item lock (§1.3), re-fenced |
| B4 | dispatch transaction | notice `dispatching`, rows `queued` | yes | drive (`release_deferred`) **+ activate** |
| B5 | consent withheld | row suppressed or queued | yes | as B4 |
| B6 | `queued→sending` committed, wire not called | row `sending` | **no** | mark ambiguous after A; **never re-drive** |
| B7 | wire called, answer unrecorded | row `sending` | no | as B6 |
| B8 | answer recorded | rest queued | yes | as B4 |
| B9 | due rows driven, not activated | `dispatching` | yes | activate |
| B10 | DLR webhook | outside the beat | — | none |

### 1.2 `_dispatch`, merged with the ride-back ask (A3)

```python
def _dispatch(conn, *, tenant_id, adapter, claimant, email_adapter=None):
    recovered, trouble = _recover_sends(conn, tenant_id=tenant_id)          # NEW, first
    armed = _arm_approved(conn, tenant_id=tenant_id)                         # unchanged
    dispatched, refused = [], []
    for outbox_id in _pending_items(conn, tenant_id=tenant_id): ...         # the drain, unchanged
    try:
        released = release_deferred(conn, tenant_id=tenant_id, adapter=adapter,
                                    email_adapter=email_adapter)
    except Exception as exc:              # pre-existing escape, now reported
        if conn.closed:
            raise
        released = []
        trouble.append(f"release: {type(exc).__name__}: {exc}")
    try:                                  # the pair's ask send, unchanged, last
        asks = ride_back.send_due(conn, tenant_id=tenant_id, adapter=adapter,
                                  claimant=claimant, limit=RATIFIED_PER_BEAT)
    except Exception as exc:  # noqa: BLE001
        asks = {"errors": [{"code": "send", "error": type(exc).__name__}]}
    report = {"recovered": recovered, "armed": armed, "dispatched": dispatched,
              "refused": refused, "released": released,
              **({"ride_back": asks} if asks else {})}
    if trouble:
        raise _Partial(report, "; ".join(trouble))
    return report
```

The order is recovery → arm → drain → release → the ask's send.

**`_recover_sends(conn, *, tenant_id) -> tuple[dict, list[str]]`** runs five steps in order. Each is wrapped: an exception is recorded as `"<step>: TypeName: sentence"`, or re-raised when `conn.closed`. The later steps, the arm, the drain, the release and the ask still run.
1. `reap`: `dispatch.reap_stale_claims(conn, tenant_id=…, grace_seconds=STALE_CLAIM_GRACE_SECONDS)` (§1.3).
2. `dead_letter`: `dispatch.dead_letter_refused(conn, tenant_id=…)` (§1.5).
3. `rearm`: `_rearm_dead_letters(conn, tenant_id=…)` (§1.7).
4. `sweep`: `send.mark_ambiguous(conn, tenant_id=…, older_than_seconds=SEND_AMBIGUOUS_AFTER_SECONDS, out=recovered)`. It adds `ORDER BY d.delivery_id`, catches `EpochStale` per row (`out["contended"] += 1`), and still returns an `int`.
5. `activate`: `send.activate_stranded(conn, tenant_id=…)`. This selects `dispatching` notices `ORDER BY notice_id` and calls `_activate`, which now returns `bool` (True when its own UPDATE moved the notice).

**`recovered`: each count, as defined by what the code counts.**
- `claims`: items moved `claimed → pending`.
- `executed_strands`: items moved `executed → pending` under the item lock.
- `dead_lettered`: items this beat ended (§1.5).
- `rearmed`: dead items returned to the rail under a fresh approval (§1.7).
- `ambiguous`: rows moved `sending → outcome_ambiguous`.
- `activated`: notices moved `dispatching → notice_active`.
- `contended`: candidates listed and not moved, because their compare-and-swap matched nothing, their lock was held (skipped), or a later statement found them no longer a candidate. Summed across the steps.

**Every decision reads the database's `now()`,** never the beat's `now`.

**Pre-existing and said plainly:** a seal refusal inside `release_deferred` still stops the release of every later notice in that beat. The catch keeps only the report.

### 1.3 The item lock: both sides skip a locked item

**The claimant.** A new FIRST statement goes in `run_send`'s dispatch transaction (`send.py:650-651`, before `:659`):
```sql
SELECT o.outbox_id FROM spine.outbox o
 WHERE o.tenant_id = %s AND o.outbox_id = %s AND o.side_effect_type = 'notice.dispatch'
   AND o.state = 'executed' AND o.claimant = %s
 FOR UPDATE SKIP LOCKED
```
- If no row comes back, it raises `EpochStale` naming the outbox id and containing **"returned to re-validation, or held by another process at this moment; this dispatch mints nothing"**.
- The transaction rolls back and `_dispatch` lists the refusal under `refused`.

**The reaper: `dispatch.reap_stale_claims(conn, *, tenant_id, grace_seconds) -> {"claims","executed_strands","contended"}`.** It starts with `_assert_connection_contract` and `assert_session_tenant`.

- **Statement 0** (autocommit):
  ```sql
  SELECT o.outbox_id, o.state FROM spine.outbox o
   WHERE o.tenant_id = %(t)s AND o.side_effect_type = 'notice.dispatch'
     AND ((o.state = 'claimed' AND o.lease_expires_at < now() - make_interval(secs => %(grace)s))
          OR (<_EXECUTED_STRAND>))
   ORDER BY o.outbox_id
  ```
- **A `claimed` candidate** gets one autocommit compare-and-swap:
  ```sql
  UPDATE spine.outbox SET state = 'pending', claimant = NULL, claimed_at = NULL,
         lease_expires_at = NULL, claimed_epoch = NULL, attempt_count = attempt_count + 1
   WHERE tenant_id = %(t)s AND outbox_id = %(o)s AND state = 'claimed'
     AND lease_expires_at < now() - make_interval(secs => %(grace)s)
  ```
  Rowcount 1 counts `claims`; 0 counts `contended`.
- **An `executed` candidate** gets its own `with conn.transaction():`
  - **Statement 1:** `SELECT 1 FROM spine.outbox o WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s AND o.state = 'executed' FOR UPDATE SKIP LOCKED`. No row → `contended`.
  - **Statement 2, a separate LATER statement:** `SELECT 1 FROM spine.outbox o WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s AND <_EXECUTED_STRAND>`. No row → `contended`.
  - **Statement 3:** the same SET as the claimed compare-and-swap, `WHERE tenant_id = %(t)s AND outbox_id = %(o)s AND state = 'executed'`. Then `executed_strands += 1`.
- **`_EXECUTED_STRAND`** is one module constant, used by statements 0 and 2:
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
  - The expiry clause is the complement of `current_epoch`'s (`:262`).
  - The revocation clause is `verify_hold_epoch`'s leg (`:580-594`); a rotated token resets.
  - Declared subsumed, in the tree's `:861` convention: the rows leg (the one writer of `approved` moves only from draft/pending), the constant's own `o.state = 'executed'` (statement 1), and **σ-B1-2**, merging statements 1 and 2 (door-measured B6: "the reset lands over the dispatched notice").
  - It must never contain `t.body` or `SELECT body` (`test_notice_templates.py:1782-1796`).

**Single-winner, case by case** (door 4688, `drive_b1_amend.log`):
- **Reaper holds the item:** the claimant skips and mints nothing.
- **Claimant holds it:** the reaper skips. On commit, statement 0 no longer lists the item; on rollback, the next beat resets it.
- **Claimant commits between statements 0 and 1:** statement 2's new snapshot spares the item.
- **Two reapers:** the second skips.
- **Cost:** a double race can strand a freshly fenced item until lease + grace. It is late once, never twice. There is no deterministic livelock.

**The invariant:**
- no waiter on an `executed` item's lock;
- every other outbox-row wait is between single autocommit statements that hold nothing;
- an INSERT never waits on a row's lock.

**Which never-twice mechanism holds which case:**
- the fence (claimants not yet past it);
- the notice compare-and-swap with 0070's UNIQUE and the no-delete trigger (dispatchers racing past the lock);
- the row compare-and-swap `:225` (drivers of one row);
- 0089's edge list (re-queueing);
- the item lock (the RECORD never reads `pending` over a dispatched notice).

**The claimant is a PID.** On a collision, a stale claimant can dispatch on its own fence. It sends once, and the record stays true.

**Frozen claimant.** Its item is stranded until its session ends. `contended` each beat is the only signal. `idle_in_transaction_session_timeout` is the founder's, with E-26.

### 1.4 Counting (A8, A11, D16)

**Counted:** every write that returns the item to re-validation.
- (a) `dispatch.py::_release` (`:1037`), called at `:784` (recompute refused), `:787` (epoch moved) and `:1027` (fence matched nothing), **except when the freeze or the cap moved since the claim**;
- (b) the reaper's two resets (§1.3): a claim a dead worker left behind, and a post-fence strand.

**Not counted:**
- (a) every refusal inside `claim_for_send`, since `current_epoch` (`:722`) raises before the UPDATE (`:725`) writes anything: expiry, not-approved, a live freeze, over-cap, bad policy rows, and the claim's compare-and-swap. The last now also refuses a due item (§1.7).
- (b) a fence-window `_release` under `_HELD_SINCE_CLAIM`.

**D16 is in `dispatch.py::_release`, never `freeze.py`.** `_release`'s SET becomes `attempt_count = attempt_count + CASE WHEN <_HELD_SINCE_CLAIM> THEN 0 ELSE 1 END` (a SET expression reads the OLD row, so `claimed_epoch` is still the claim's), with:
```sql
(SELECT p.version::text FROM spine.send_policy p WHERE p.policy_key = 'global_send_freeze')
    IS DISTINCT FROM outbox.claimed_epoch->'freeze_state'->'global'->>'version'
OR COALESCE((SELECT f.version FROM spine.tenant_send_freeze f
             WHERE f.tenant_id = outbox.tenant_id), 0)::text
    IS DISTINCT FROM outbox.claimed_epoch->'freeze_state'->'tenant'->>'version'
OR (SELECT p.version::text FROM spine.send_policy p WHERE p.policy_key = 'blast_radius_cap')
    IS DISTINCT FROM outbox.claimed_epoch->'policy_cap'->>'version'
```

**A freeze after the fence cannot feed a reset:** `_move`'s freeze legs leave rows `queued` under a `dispatching` notice, which is never a strand (`send.py:236-241`).

**So a freeze or a cap ends no send.** This makes true the sentence told to the founder with ruling 130. The correction is recorded (`RULINGS_2026-09-30.md`, CORRECTION of 23:56 UTC).

### 1.5 The dead letter (ruling 130)

**The mark.**
- `spine.outbox.state = 'dead_letter'`, `dead_lettered_at = now()` (0002:197, :202).
- Plus a new column `spine.outbox.dead_letter_approval_id uuid` (01NN), holding the approval this dead letter ended.
  - Non-null tells a ruling-130 dead letter from a recall's (`complete_recalls`, null). It keys the page and the read after the notice's own `approval_id` is cleared.
  - No FK: the value is copied under the notice lock from `notices.approval_id`, which already references `approvals`, and approvals are insert-only. *ponytail: a composite FK is possible (0006:37-38) but moves `test_tenant_coherence`'s pin 53; add it if a second writer appears.*

**Due.** One constant `_DEAD_LETTER_DUE`, qualified by the table name so one text serves the claim, D0 and D2:
```sql
outbox.attempt_count >= %(n)s
AND EXISTS (SELECT 1 FROM spine.notices dn
              JOIN spine.approvals da ON da.tenant_id = dn.tenant_id
                                     AND da.approval_id = dn.approval_id
             WHERE dn.tenant_id = outbox.tenant_id
               AND dn.notice_id::text = outbox.payload_ref->>'notice_id'
               AND dn.state = 'approved'
               AND da.approved_at <= now() - make_interval(secs => %(age)s))
```
- `n` is `REFUSED_AFTER_ATTEMPTS` and `age` is `DEAD_LETTER_MIN_AGE_SECONDS`. Both are read as module attributes at call time.
- The age runs from the notice's CURRENT approval's `approved_at`, on the database clock.

**The function that ends the item:** `dispatch.dead_letter_refused(conn, *, tenant_id) -> {"dead_lettered": int, "contended": int}`. It starts with `_assert_connection_contract`, then `assert_session_tenant`.

- **D0** (autocommit):
  ```sql
  SELECT outbox_id::text, payload_ref->>'notice_id' FROM spine.outbox
   WHERE tenant_id = %(t)s AND side_effect_type = 'notice.dispatch' AND state = 'pending'
     AND <_DEAD_LETTER_DUE> ORDER BY outbox_id
  ```
- **Per candidate, `with conn.transaction():`**
  - **D1:** `lock_notice_parent(cur, tenant_id=…, notice_id=…)` (card `FOR NO KEY UPDATE`, then notice `FOR NO KEY UPDATE`, PR-38's parent order). A `LookupError` counts as `contended`.
  - **D2, a separate, later statement, and THE statement that ends the item:**
    ```sql
    UPDATE spine.outbox SET state = 'dead_letter', dead_lettered_at = now(),
           dead_letter_approval_id = %(a)s
     WHERE tenant_id = %(t)s AND outbox_id = %(item)s AND state = 'pending'
       AND <_DEAD_LETTER_DUE>
    RETURNING attempt_count, dead_lettered_at
    ```
    `a` is `locked.approval_id`. No row means `contended`; roll back.
  - **D3, ordinary notices only** (`not locked.harm_correction`), in order:
    1. reassess's compare-and-swap text (`reassess.py:326-331`): `UPDATE spine.notices SET state = 'pending_approval', approval_id = NULL WHERE tenant_id = %s AND notice_id = %s AND state = 'approved' AND approval_id = %s` with A. Rowcount ≠ 1 means raise, the whole transaction rolls back, and the item is not ended.
    2. **Stage the proof event in the same transaction** (§5.7's atomicity law, `ARCHITECTURE.md:891-894`; B1):
       ```python
       cur.execute("INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                   "VALUES (%s, %s, 'notice.send_ended', %s)",
                   (tenant_id, locked.card_id, json.dumps({
                       "notice_id": notice_id, "from_state": "approved",
                       "superseded_approval_id": str(A), "outbox_id": item,
                       "counted_failures": attempt_count,
                       "approved_at": approved_at.isoformat(),      # A's, read under the lock
                       "ended_at": dead_lettered_at.isoformat(),
                       "count_threshold": REFUSED_AFTER_ATTEMPTS,
                       "min_age_seconds": DEAD_LETTER_MIN_AGE_SECONDS,
                       "_actor": {"type": "system_job", "ref": "notify.dispatch"}})))
       ```
    3. `complete_protect(cur, tenant_id=…, card_id=locked.card_id)`. This is U11g's law, as `reassess.py:343`. The slot is unserved, so the track does not complete.
  - **A confession gets no D3 and no event.** Its notice stays `approved` under A (reassess's lineage law, `reassess.py:68-84`). Only a rail row moved, which §5.7's law does not seal (the reaps' precedent). §7 carries the question.
  - COMMIT, then `dead_lettered += 1`.
- **The span, said honestly.** The counter stores no per-failure times. Every counted failure of an item happened after it was armed, which is after A. So `[approved_at, ended_at]` contains all of them.
- **Where it runs.** After `reap_stale_claims` returns (statements 0–3) and before the sweep. A strand reset this beat to a due count is ended before the drain can claim it.
  - Its texts carry no hook text of the committed witnesses: no `make_interval(secs => %(grace)s)`, no `o.outbox_id = %(o)s`, no `SET state = 'claimed'`/`'executed'`.
  - D2 carries `SET state = 'dead_letter'` and `%(age)s`. `complete_recalls`' text has only the first.
- **Locks.** Card, then notice, then item. D1 may wait (§1.12). D2 waits only on a concurrent claim's single autocommit compare-and-swap. A claimant never shares a notice with D1 (0097; D1 takes only `pending` items).
  - **No cycle, by reading.** Every writer takes card before notice: `lock_notice_parent`, `record_approval`, `_end_notice`, `reassess`, `ride_back._lock`, approve. The bypass door attacks this.

### 1.6 The new literal: `notice.send_ended` (B1, decision 1)

**Spelling.**
- **First choice: `notice.send_ended`.**
  - The founder's own verb in ruling 130 ("End it visibly"; "the machine ends a send a human approved").
  - Namespace `notice.`, because it is the notice that moves.
  - The shape `<noun>_<participle>` is 0002's own (`clarify_sent`, `stale_escalated`, `addition_dispatched`; `model.py:718-720`).
  - It is true to a skeptic: the SEND ended; the notice lives on at the gate.
- **Second choice: `notice.dead_lettered`.**
  - Canon's own verb (`ARCHITECTURE.md:910` "a repeatedly-failing item dead-letters VISIBLY").
  - But "dead letter" already names the rail state that recalls also take (`lifecycle.py:585`) and the quarantine's dead letters (0101, 0110). A skeptic would read it as a rail row's or a report's fate, and it says nothing of the notice returning for a signature.
- **Refused:**
  - `notice.updated`: the update send class's word (`ARCHITECTURE.md:798`, `:807`); it would tell a skeptic guidance was updated.
  - `notice.withdrawn`: nothing was withdrawn, and it is a human act (`fold.py:156`).

**The literal's homes** (all U2, the builder):
1. **01NN:**
   ```sql
   INSERT INTO spine.event_literals (literal, namespace, added_version, note) VALUES
     ('notice.send_ended', 'notice', '01NN-send-crash/v1', '<note>')
   ```
   - This is the shape `test_console_lexicon.py:235`'s `_LITERAL` reads.
   - The note is the build's, not his words (the pair's form, 0128:164-177). It must name: the ruling; the move `approved → pending_approval`; the payload keys; what `counted_failures` counts ("refusals at re-validation after a claim, and claims a dead worker left behind"); card-scoped; actor `system_job`/`notify.dispatch`, never a human act.
   - `notice.` is not a card-free namespace, so `card_scope` requires the card, which D3 supplies.
2. **`statespec/model.py`**, one action after `notice_withdraw_approved_{j}`:
   ```python
   add(Action(f"notice_send_ended_{j}",
              "ruling 130: approved → pending_approval — the MACHINE ends an approved "
              "send after the provisional count of counted failures over the "
              "provisional minimum age (notice.send_ended); the approval is SUPERSEDED "
              "(the runtime clears approval_id and the event names it) and the approval "
              "event STANDS; Q-19 F3's fresh gate is the only way back to approved. "
              "Disposal-shaped (_has, like withdraw_approved). The runtime refuses it "
              "for a confession (reassess's lineage law): it refuses more than the "
              "model, never less",
              _has(j, Notice.APPROVED),
              (lambda j: lambda s: _notice_set(s, j, Notice.PENDING_APPROVAL))(j)))
   ```
   - Plus `"notice.send_ended"` in `CLOSED_LITERALS`, among the notice words with a comment naming 01NN and rulings 130 and 151.
   - Plus `"notice_send_ended_": ("notice.send_ended",)` in `REFINEMENT`.
3. **`TRANSITIONS.generated.md`**, regenerated with `python3 -m packages.spine.statespec.table > packages/spine/statespec/TRANSITIONS.generated.md`. **Predicted by reading:**
   - 7144 states, unchanged: every target is a `pending_approval` state the submit path already reaches;
   - **30,328 transitions (+292)**: the guard is identical to `notice_withdraw_approved_0`'s, which fires 292 (`:55`);
   - **47 actions**, every one reachable.
   - The generator's printed numbers go in the commit.
   - Invariants I1–I7 hold by reading: `pending_approval` is not live, so I5 and I6 cannot fail. The diamonds hold: overlay moves leave `_has`'s guard unchanged. `explore` is the authority.
4. **`store/fold.py`: nothing.** Its one class, `HUMAN_ACT_LITERALS` (`:82-191`), is derived from what every production writer supplies (`:27-36`). This word's only writer supplies `system_job`, so it belongs to no class and seals as its declared machine actor (`test_human_act_actor`'s test 2, `:685`).
   - **`test_human_act_actor` then requires nothing.** Tooth two counts `"human"` constants per module (`:755-825`). `dispatch.py`, `worker.py` and `rail_read.py` carry 0 and must stay at 0. `paging.py` (1), `restore_reach.py` (1) and `correction.py` (2) are unchanged by this unit (AST count at r17).
5. **`web/src/console/lexicon.ts`:**
   - `'event:notice.send_ended': null,` between `event:notice.resolved` (`:239`) and `event:notice.stale_escalated` (`:240`);
   - `'reason:outcome_unknown': null,` between `endpoint_suppressed` and `unreached_timeout` (`:413-418`);
   - each with an indent-2 leading note: 01NN; `null` because he has drawn and ratified no sentence; raw is the safe direction; §11-A35 carries it.
   - The header's counts are struck and re-counted by its own rule: **120 keys · 26 with a sentence · 94 `null`**; `event` 9 of **94**; "eighty-four" → **eighty-five**; the reason axis "(3 of 3) … Those two slots are total" becomes 3 of 4, with only `notice_state` total.
6. **`design/console/DESIGN.md`, in the register's own form: list and counts only** (PR-118's bound; no provenance parenthetical, no mark; `9133c95e`'s correction).
   - §11-A20 (`:914`): `TOTAL over 120 words`; `(… 94 · … · \`restore_reach_tasks.reason\` 4, **125 in all**)`; `it is 94 event literals and 125 words in all`; `94 still wait`.
   - §11-A35 (`:930`): "NINETY-FOUR …"; the clause "0127's three governed-handoff words and 0128's `verification.negative`." becomes "0127's three governed-handoff words, 0128's `verification.negative` and 01NN's `notice.send_ended` and `outcome_unknown`."; "TOTAL over **120 words** (the six registries' 125, minus the five raw ones)".
   - The list gains `event:notice.send_ended` (after `event:notice.rejected`) and `reason:outcome_unknown` (after the `channel:` entries, the map's axis order).
   - Every number is re-derived by the maker from the test's own functions.
7. **Canon's cell:** its own `canon:` commit (§4.2).

**The chain against the model.** For an ordinary notice the sealed record reads:
- `notice.approved` (A) — `notice_approve_0`, `pending_approval → approved`, `:616-620`, REFINEMENT `:857`;
- then **`notice.send_ended`** — `notice_send_ended_0`, `approved → pending_approval`;
- then either:
  - `notice.approved` (B) — `notice_approve_0` again, whose guard `_prog(j, PENDING_APPROVAL)` admits it — then `notice.dispatched` (`:640-642`); or
  - `notice.rejected` — `notice_reject_0`, guard `_has(j, DRAFT, PENDING_APPROVAL)`, `:638`.

**Without this word** the record read A then B or rejected, which the model forbids (approve and reject leave `draft`/`pending_approval` only). That was B1. The draft-side withdraw (`:621-625`) is also admitted by the model, but the console's withdraw route takes `approved` only (`console_api.py:1636`).

### 1.7 A stale approval can never fly late

**The store's guard** (01NN):
```sql
CREATE FUNCTION spine.outbox_dead_letter_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.state = 'pending' AND NEW.attempt_count = 0
     AND NEW.claimant IS NULL AND NEW.claimed_epoch IS NULL
     AND NEW.tenant_id = OLD.tenant_id AND NEW.payload_ref = OLD.payload_ref
     AND NEW.side_effect_type = OLD.side_effect_type
     AND NEW.dead_lettered_at IS NOT DISTINCT FROM OLD.dead_lettered_at
     AND NEW.dead_letter_approval_id IS NOT DISTINCT FROM OLD.dead_letter_approval_id
     AND EXISTS (SELECT 1 FROM spine.notices n JOIN spine.approvals a
                   ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id
                  WHERE n.tenant_id = OLD.tenant_id
                    AND n.notice_id::text = OLD.payload_ref->>'notice_id'
                    AND n.state = 'approved' AND NOT n.harm_correction
                    AND a.approved_at > OLD.dead_lettered_at) THEN
    RETURN NEW;
  END IF;
  RAISE EXCEPTION 'outbox item %: a dead letter returns to the rail only under a fresh human approval of its ordinary notice (ruling 130)', OLD.outbox_id;
END $$;
CREATE TRIGGER outbox_dead_letter_guard BEFORE UPDATE ON spine.outbox
  FOR EACH ROW WHEN (OLD.state = 'dead_letter') EXECUTE FUNCTION spine.outbox_dead_letter_guard();
ALTER TABLE spine.outbox ENABLE ALWAYS TRIGGER outbox_dead_letter_guard;
```
- It uses `CREATE FUNCTION`, never `CREATE OR REPLACE`, in 0127's idiom.
- Its legs are mutually subsumed in every constructible case and are witnessed as one (σ: the trigger removed).

**What else refuses a dead letter:**
- the claim takes `pending` only (`:728`);
- `_pending_items` (`worker.py:842`);
- the reaper takes `claimed`/`executed` only;
- `resume_send`/`release_deferred` act on `dispatching`/`notice_active` notices;
- 0097 forbids a second item;
- `_arm_approved`'s `NOT EXISTS`;
- **for an ordinary notice, D3 has detached A,** so `current_epoch` refuses it outright (`:353-361`). `record_approval` always inserts a new approval (`:850-858`), so A is never re-attached.

**The belt.** `claim_for_send`'s UPDATE gains `AND NOT (<_DEAD_LETTER_DUE>)`.
- Its parameters become named: `%(t)s`, `%(item)s`, `%(claimant)s`, `%(lease)s`, `%(epoch)s`, `%(n)s`, `%(age)s`. Never `%(o)s` or `%(grace)s`.
- Its text still begins `UPDATE spine.outbox SET state = 'claimed'`.
- Its refusal keeps `was not pending` and adds `, or is due to be dead-lettered (ruling 130)`. No test reads the sentence.
- So no worker claims a due item, even while the dead-letter step fails or before it runs.

**A fresh human approval — the existing machinery only.**
- Ordinary notice: it now reads `pending_approval`. The fresh approval is Q-19 F3's gate, by the incumbent route `POST /api/console/notices/{notice_id}/approve` (`console_api.py:1775`) and `record_approval`, **unchanged**:
  - the newest lineage snapshot;
  - the rendered artifact;
  - a new `approvals` row with `rendering_hash = artifact_hash(artifact)` and `snapshot_digest`;
  - a compare-and-swap to `approved`;
  - `notice.approved` (B) under the witnessed session's name.
  - The labels "G-1/D10" are NOT FOUND by grep; the binding is described by its bytes.
- **The re-arm:** `worker._rearm_dead_letters(conn, *, tenant_id) -> int`, step `rearm`. It is one statement, and the guard admits exactly it:
  ```sql
  UPDATE spine.outbox o SET state = 'pending', attempt_count = 0
    FROM spine.notices n JOIN spine.approvals a
           ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id
         JOIN spine.cards c ON c.tenant_id = n.tenant_id AND c.card_id = n.card_id
   WHERE o.tenant_id = %s AND n.tenant_id = %s
     AND o.side_effect_type = 'notice.dispatch' AND o.state = 'dead_letter'
     AND n.notice_id::text = o.payload_ref->>'notice_id'
     AND n.state = 'approved' AND NOT n.harm_correction
     AND c.base <> ALL(%s) AND a.approved_at > o.dead_lettered_at
  ```
  - `OFF_SPAN` is as in `_arm_approved`. The `OFF_SPAN` and freshness legs are belts subsumed by `record_approval` and D3.
  - The next claim pins B. This fulfils `lifecycle.py:510-512`'s "flies on that item the moment a human signs it again".
- **Or a human rejects it** (`console_api.py:1871`). A dead item holds nothing (`rest_holds` counts `pending`/`claimed`).
- **Confession:** its notice stays `approved` under A, and `record_approval` refuses re-signing it (`:748-759`). Its lawful ends are a withdraw (`:1617`), or a NEW correction and confession, because the guard refuses re-confessing the same correction while its dead item exists (`confession.py:1306-1347`). No machine path re-arms a confession (the ARC-ε law, `worker.py` `_arm_approved`'s docstring).

### 1.8 The page (ruling 130)

- **Subject.** 01NN re-states `pages_subject_kind_check`, keeping 0127's four kinds byte-identical (0127:1897-1899) and appending `'send_dead_letter'`.
- **Arm 4 in `sweep_pages`,** after arm 3 and above the window gate: any hour.
  - Reasons: the ruling names no window; arm 3 and pass 5 are the window-blind precedents.
  - Moving it below the gate is one hunk if he rules otherwise.
  - Nominate query:
    ```sql
    SELECT o.dead_letter_approval_id, n.card_id, n.notice_id, o.outbox_id, o.attempt_count,
           a.approved_at, o.dead_lettered_at
      FROM spine.outbox o
      JOIN spine.notices n ON n.tenant_id = o.tenant_id AND n.notice_id::text = o.payload_ref->>'notice_id'
      JOIN spine.approvals a ON a.tenant_id = o.tenant_id AND a.approval_id = o.dead_letter_approval_id
      LEFT JOIN spine.pages p ON p.tenant_id = o.tenant_id AND p.subject_kind = 'send_dead_letter'
                             AND p.subject_id = o.dead_letter_approval_id
     WHERE o.tenant_id = %s AND <DEAD_LETTER_AWAITING> AND p.page_id IS NULL
     ORDER BY o.dead_lettered_at, o.outbox_id
    ```
  - `DEAD_LETTER_AWAITING` is one constant in `dispatch.py`, over aliases `o` and `n`, imported by `paging.py` and `rail_read.py`:
    ```sql
    o.side_effect_type = 'notice.dispatch' AND o.state = 'dead_letter'
    AND o.dead_letter_approval_id IS NOT NULL
    AND ((NOT n.harm_correction AND n.state = 'pending_approval' AND n.approval_id IS NULL)
         OR (n.harm_correction AND n.state = 'approved' AND n.approval_id = o.dead_letter_approval_id))
    ```
  - Each row is paged with `_page(…, subject_kind='send_dead_letter', subject_id=<the ended approval>, card_id=<the notice's card>, extra={"class": "send_dead_lettered", "notice_id", "outbox_id", "attempt_count", "approved_at", "dead_lettered_at"})`.
  - `out["dead_letter_pages"]` is always present.
- **Who.** The campus's one on-call contact (`oncall_contacts`), on the seam.
- **Facts.** `page.sent` carries those keys plus paging's own: `page_id`, `subject_kind`, `subject_id`, `contact`, `channel`, `ack_deadline`, `_actor`. It is card-scoped. **No member ref, endpoint, body or approver handle.**
  - It is acked by the existing route.
  - It goes stale by the subject-agnostic stale arm (30 min, `oncall_page_ack`).
- **No contact.** `sweep_pages` returns `unconfigured: "oncall_contact"` before arms 3–4 (`:160-162`). The dead letter stands unpaged, and the read shows `paged: false`. The first beat after a contact exists pages it while it still awaits a human (pass 5's pattern).
  - **With no window seam the page organ never runs** (`worker.py:1836-1839`). Arm 3 has the same ceiling today.
- **One page per ENDED APPROVAL** (`page_one_per_subject`). Keying on the outbox id would silently page 0 on a second dead letter after a fresh approval (`:268-270`).
- **Ruling 128** (coalescing) is for emergencies, so this subject need not coalesce. Nothing forecloses it: a distinct kind, nominated then paged like arm 3.
- **Ruling 129** bears by analogy only. One page per ended approval is one page per transfer. Its "resolved on resumption" fact is that unit's migration; the re-arm is this subject's resumption when it lands.
- Whichever unit lands second re-anchors on the other's migration (SR-3).

### 1.9 The unknown outcome (ruling 131)

**The word.**
- **First: `outcome_unknown`.** His word ("OUTCOME IS UNKNOWN"). The tree already spells it, with the same meaning, in the handoff's `manual_reason` (0127:178), which is no lexicon registry.
- **Second: `outcome_ambiguous`.** The row's own word, but it would put one word in two lexicon registries, the hazard `lexicon.ts:29-34` names.
- **Migration.** 01NN re-states `restore_reach_tasks_reason_check` by 0094's discipline:
  - the three prior arms byte-identical, with their comments;
  - one arm appended, commented `-- ruling 131 (2026-09-30): a send left and its answer never came back (outcome_ambiguous is terminal by 0089's edge list); no clock ran out and no channel is known dead`;
  - the reason column's COMMENT refreshed;
  - the `CHECK (reason IN (…))` shape kept, as the lexicon test's regex reads it.

**The rule** (`restore_reach.py`).
- A new constant `_TIMED_OUT` holds today's clock clause verbatim.
- `_CLOSED = f"(d.state IN ('failed', 'outcome_ambiguous') OR {_TIMED_OUT})"`.
- `derive_unreached` adds `bool_or(<_TIMED_OUT>)`.
- The reason at `:566` becomes `"channel_failed" if any_dead else ("unreached_timeout" if any_timed_out else "outcome_unknown")`. Dead beats clock beats unknown, so every word stays literally true.
- **For whom:** a person with no row at the bar (`_REACHED`) whose rows close under R5's unchanged split — high-need at the first closed channel, ordinary only when every channel is closed — with `outcome_ambiguous` now closed beside `failed` and a lapsed clock, and with no dead channel and no lapsed clock among the closures.
  - `sending` and `queued` rows close nothing.
  - The suppression arm is unchanged.
- **When:** immediately. There is no edge out of `outcome_ambiguous` (0089), so no clock helps (R6's reasoning, `:34-44`). The task opens in the same beat, because `last_inch` follows `dispatch` (`worker.py:1778-1783`).
- **Idempotent** by the existing machinery: 0091's partial index, the notice lock, G-J3-e's resolved check, one seal per task opened.
- **Closed** by a named human (`POST /api/console/escalations/{task_id}/resolve`, `:2128`). The machine closes nothing.
  - When G-A10-b (resend) lands, whether a resend closes the task is that unit's question.
- **Prose, appended as corrections:** `:64-67`, `:98`, `_CLOSED`'s comment `:244-261`, and `escalation_read.py:192-195`.

**`correction.py:471`.** The ambiguous-only harmed person now has a task, so `_reach_holds` reads `last_inch_open` (`:462-463`), which is true.
- `:471` keeps its code. Its comment and the word's definition (`:197-199`) are corrected: `unreached` now means "a channel still live, or a closure the last-inch sweep has not yet turned into a task".
- Residuals: the moment between the dispatch organ and `last_inch` in one beat; a notice whose derivation was refused (pre-existing).

### 1.10 The read and the showing

**`GET /api/console/rail`:**
- `packages/spine/console/rail_read.py::read_rail(conn, *, tenant_id) -> RailRead`, pydantic `extra="forbid"`;
- `@router.get("/rail", response_model=RailRead)` behind `Depends(require_operator)`, on `/quarantine`'s shape (`:701`, `_conn :351`);
- `assert_session_tenant`, and every statement carries `tenant_id = %(t)s`.

The three lists:
- **`refused`: `[{outbox_id, notice_id, card_id, notice_state, rail_state, attempt_count, expired}]`**
  ```sql
  … FROM spine.outbox o JOIN spine.notices n ON n.tenant_id = o.tenant_id
                                             AND n.notice_id::text = o.payload_ref->>'notice_id'
   WHERE o.tenant_id = %(t)s AND o.side_effect_type = 'notice.dispatch'
     AND o.state IN ('pending','claimed','executed') AND n.state = 'approved'
     AND (o.attempt_count >= %(n)s OR (n.expiry IS NOT NULL AND n.expiry <= now()))
   ORDER BY o.attempt_count DESC, o.outbox_id
  ```
  Here `expired = (n.expiry IS NOT NULL AND n.expiry <= now())`.
- **`unknown`: `[{notice_id, card_id, notice_state, channel, count, since}]`**, over `outcome_ambiguous` rows of notices in `dispatching`/`notice_active`, with `since = min(updated_at)`.
- **`dead_lettered`: `[{outbox_id, notice_id, card_id, notice_state, attempt_count, approval_id, approved_at, dead_lettered_at, paged}]`**
  - `JOIN spine.approvals a ON a.approval_id = o.dead_letter_approval_id WHERE … <DEAD_LETTER_AWAITING>`.
  - `paged` = `EXISTS` a `send_dead_letter` page for the ended approval. Ordered by `dead_lettered_at, outbox_id`.

The first two lists keep exactly their fields (the witnesses fix them).

**The docstring's contract:**
- a send in `refused` at the count is ended at `approved_at` + the minimum age, then listed in `dead_lettered`;
- a dead letter leaves when a human re-approves, rejects or withdraws;
- a recall's dead letter never appears;
- a resolved or expired notice leaves `unknown` while each such person keeps a last-inch task (`outcome_unknown`) until a named human closes it;
- a claim refused for a cap or freeze leaves no count and is not listed (the beat's `dispatch.refused` names it);
- no `recipient_ref`, endpoint, `page_token` or receipt.

**Other reads, all in existing shapes:**
- `GET /api/console/dispatch` lists the page (kind raw, `subject_id` the ended approval, card) and its ack act.
- The case room shows an ordinary dead-lettered notice as `pending_approval`, "awaiting signature" (`lexicon.ts:348`), which is true. A confession shows `approved` (§7).
- The ledger renders `notice.send_ended` raw.
- `GET /api/console/escalations` lists an unknown person with `reason: "outcome_unknown"`, rendered raw (`Escalations.tsx:343`). A high-need one is paged by arm 3.

### 1.11 Provisional numbers (ruling 72) and what the count counts (A8)

| Constant | Home | Value | Ratifying it means |
|---|---|---|---|
| `SEND_AMBIGUOUS_AFTER_SECONDS` | `worker.py` | 60 | a send silent 60 s is recorded unknown |
| `STALE_CLAIM_GRACE_SECONDS` | `worker.py` | 30 | a claim silent for lease + 30 s returns to re-validation |
| `REFUSED_AFTER_ATTEMPTS` | `dispatch.py` (moved from v3's `rail_read.py`, which imports it; `console.rail_read.REFUSED_AFTER_ATTEMPTS` still resolves) | 3 | **three counted failures** end a send once its approval is old enough, and list it before then |
| `DEAD_LETTER_MIN_AGE_SECONDS` | `dispatch.py` | 1800 | an approval that could not fly for thirty minutes, after three counted failures, is stale |

- Each is marked `# PROVISIONAL (ruling 72, SR-4)` on its own line and read as a module attribute at call time.
- 1800 is the one ratified number in this lane for how long a person may wait (SMS channel timeout, ruling 4).
- Already in the tree and unratified: the 60-s lease and `BEAT_SECONDS`.
- The register `exchange/PROVISIONAL_SETTINGS.md` is NOT FOUND in C. The hand creates it.

**The register row, drafted for `REFUSED_AFTER_ATTEMPTS` (A8):**
> "3 — PROVISIONAL (ruling 72). Counts every write that returns a send to re-validation: a refusal at re-validation after the claim (`dispatch.py::_release`, unless the freeze or cap moved since the claim) and a claim a dead worker left behind (the reaper's two resets). What would change it: a ratified number, or his ruling to count re-validation refusals only (plan v4 §7)."

**The digest words, drafted:**
> "A send is ended after three counted failures to put it on the wire over at least 1,800 s — refusals at re-validation and claims a dead worker left behind both count."

### 1.12 Failure cases and ceilings

- **Worker dies mid-recovery:** each move is one statement or one row transaction, so the next beat completes it.
- **Two workers:** single-winner per row. Counts sum.
- **The database refuses:** the step is recorded and the drain runs (A5).
- **Seam absent or the Cut C fake:** nothing recovered.
- **A clock jump of at least lease + R** reaps live claims. The fence or the claimant's lock still refuses. Never twice.
- **A human acts at the same moment:** a withdraw before a reset spares the item. After a reset, the claim refuses, and `complete_recalls` ends it.
- **Strand 3's cost:** one `delivery.release_refused` seal, then the lifecycle ends the notice.
- **The lock-wait ceiling (E-26; widened, A10).** Nobody waits on the rail item. A healthy beat can still stall on a frozen peer at:
  - the sweep's `_move` (`send.py:214-228`);
  - `_activate` (`send.py:1053-1058`, e.g. behind `restore_reach.py:760`);
  - **D1: any transaction holding the card or the notice.** That includes route/apply, assign, a human act, record_approval, and `ride_back._send_one`'s first transaction, which holds the card `FOR UPDATE` (`ride_back.py:394-405`, `:600-632`).
  - And before this unit: every beat's fold, which holds `chain_state … FOR UPDATE` (`store/fold.py`).
  - **A frozen holder stalls the beat.** The cure is E-26's, once.
- **A2's hole:** a strand whose case token was revoked with none live rests `executed`, listed nowhere, never counted. Nothing in production writes `revoked_at`.
- **An expired approval** (in production, only a confession) is refused at the claim, never counted, never ended. It is listed in `refused` (`expired: true`). Its end is a human's withdraw.
- **Double page after hours.** A re-touched notice is escalated by the stale sweep once its `created_at` passes the ratified approval SLA: 30 min for urgent/critical/unclassified, 240 min otherwise (0115:144-145; ratified 0118:22-29). That seals `notice.stale_escalated`, and arm 1 pages it after hours. Two pages about two facts. For an urgent notice this happens in the very beat of the dead letter.
- **Carry-over.** A count carried across a reassess re-touch (no production caller) could end a later approval at its first failure after the age. This is unreachable today; named.
- **A burst of dead letters** pages once per ended approval.

---

## §2 What the machine may not do

- **Never sends twice.** It adds no wire call. The ride-back ask's `adapter.send` (`ride_back.py:636`) is the pair's and is unchanged.
- **Never leaves `pending` over a dispatched notice.**
- **Never re-drives** a `sending` or ambiguous row.
- **Never re-arms,** except a dead letter under a fresh approval of an ordinary notice, which the store's guard admits and nothing else.
- **Ends a named human's approved send only** after `REFUSED_AFTER_ATTEMPTS` counted failures AND `DEAD_LETTER_MIN_AGE_SECONDS` since the approval. The ending is **shown** (the read, the case room, the dispatcher), **paged** (when a contact and window exist) and **sealed** (`notice.send_ended`, ordinary notices). The machine never undoes it.
- **Never counts a freeze or a cap,** at the claim or at the fence.
- **Never lets a stale approval fly:** a due item is not claimed; a dead item leaves only under a fresh approval.
- **Never re-touches, re-arms or seals a confession's ending** (§7).
- **Mints three words:** the literal, the reason and the page kind. It seals only `notice.send_ended`, `page.sent` and `restore_reach.opened`. Reaps and activations stay unsealed rail moves.
- **Never reads the beat's `now`,** never runs inside a caller's transaction, and serves no person-data.
- **What it CAN now do:**
  - send a claimed or executed strand late;
  - make a stranded notice resolvable or expirable;
  - withdraw a formerly stranded notice's queued rows through that end;
  - mark unknown a row whose live wire call outlasts A;
  - end a send;
  - task an unknown person.

## §3 What a person sees

- **Recipient.**
  - B2/B3: the notice arrives once, late by about lease + R + a beat.
  - B4/B5/B9: once, next beat.
  - B6/B7: nothing more is sent. If the text arrived, the page link works.
  - **An unknown person is now reached by a human under `outcome_unknown`.**
- **Operator.**
  - An ended ordinary send reads `pending_approval` ("awaiting signature"); the act is approve (it flies once) or reject.
  - A dead confession reads `approved`, "signed, not yet sent", and is listed `in_flight` until withdrawn (§7).
  - The on-call sees and acks the page.
  - A stranded notice reads "live" (`:346`) where it read "going out now" for ever.
  - The case room renders `outcome_ambiguous` raw.
- **Maintainer:** `dispatch.recovered`, and step failures in `errors["dispatch"]`.
- **Verifier:** sees `notice.send_ended` between the two approvals, `page.sent`, and `restore_reach.opened`. Reaps and activations are not visible.
- **Ruling 147 does not attach (A9).**
  - No operator screen is new or changed. The web changes are lexicon data (two `null` keys) and raw words through unchanged components (`Escalations.tsx`, `Dispatch.tsx`, `Ledger.tsx`).
  - The rail read is API-only.
  - F-3's screen, when built, owes a design door and the mark "DRAFT, not locked".

---

## §4 The paths

### 4.1 What the builder changes, by file and function (U2)

| # | Path | Change |
|---|---|---|
| 1 | `db/migrations/01NN_<name>.sql` (numbered at integration, after 0128) | (a) `pages_subject_kind_check` + `'send_dead_letter'`; (b) `restore_reach_tasks_reason_check` + `'outcome_unknown'`, reason COMMENT refreshed; (c) `ALTER TABLE spine.outbox ADD COLUMN dead_letter_approval_id uuid` + COMMENT; (d) the guard function, trigger and `ENABLE ALWAYS`; (e) the `notice.send_ended` literal row |
| 2 | `packages/spine/notify/dispatch.py` | the two constants; `_HELD_SINCE_CLAIM` in `_release`; `_DEAD_LETTER_DUE`; `DEAD_LETTER_AWAITING`; `_EXECUTED_STRAND`; `reap_stale_claims`; `dead_letter_refused`; `claim_for_send`'s WHERE, named params and sentence; prose appended at `:53-76`, `:209`, `:555`, `:1049-1056` |
| 3 | `packages/spine/notify/send.py` | the claimant lock in `run_send`; `mark_ambiguous(out=None)` with `ORDER BY` and per-row catch; `_activate → bool`; `activate_stranded`; prose `:51`, `:79`; `resume_send`'s docstring ("the single-notice library door") |
| 4 | `packages/spine/worker.py` | `SEND_AMBIGUOUS_AFTER_SECONDS`, `STALE_CLAIM_GRACE_SECONDS`; `_recover_sends`; `_rearm_dead_letters`; `_dispatch` as §1.2; prose `:196-207`, `:849-857` |
| 5 | `packages/spine/paging.py` | arm 4; `dead_letter_pages`; docstrings |
| 6 | `packages/spine/console/rail_read.py` (new) + `packages/spine/api/console_api.py` | the read, and the `/rail` route |
| 7 | `packages/spine/notify/restore_reach.py` | `_TIMED_OUT`, `_CLOSED`, the aggregate and reason; appended prose |
| 8 | `notify/correction.py`, `console/escalation_read.py`, `console/dispatch_read.py`, `notify/lifecycle.py` | prose only: `:197-199`/`:471`; `:192-195`; `:99-100`; `:577-581` (the failing dead letter is told apart by `dead_letter_approval_id`) |
| 9 | `packages/spine/statespec/model.py`, `TRANSITIONS.generated.md` | the action, `CLOSED_LITERALS`, `REFINEMENT`; regenerated |
| 10 | `web/src/console/lexicon.ts` | two `null` keys; header counts |
| 11 | `design/console/DESIGN.md` | §11-A20 and §11-A35, list and counts only |
| 12 | `packages/spine/tests/test_notify_dispatch.py` | docstring prose `:398` |
| 13 | `packages/spine/tests/test_migrations.py` | `ALLOWED_WEAKENINGS["01NN"] = ["DROP CONSTRAINT", "DROP CONSTRAINT"]` with its reason (the 0094/0121 shape, `:555`, `:640`); **two `KNOWN_WIDENINGS` entries beside it (A2)**: `("01NN", "spine.pages.subject_kind", "0127", ("send_dead_letter",))` and `("01NN", "spine.restore_reach_tasks.reason", "0094", ("outcome_unknown",))`; **the ALWAYS anchor 106 → 107 in all three places** (`_WEAKENING`'s note `:1355-1356`, the docstring `:1709-1711`, the assertion `:1726-1731`), dated; RLS stays 64 |
| 14 | `db/apply_harness.py` | `probe_01NN_send_crash()` called from `main` (0127's shape `:204-294`, `:2589`): `bogus_kind` refuses `named='pages_subject_kind_check'` and `send_dead_letter` lands; `seemed_quiet` refuses `named='restore_reach_tasks_reason_check'` and `outcome_unknown` lands on a real task row; a dead-letter move with no fresh approval refuses, naming `outbox_dead_letter_guard` |
| 15 | `packages/spine/tests/test_governed_handoff.py` | `:3168` and `:3187` compare `sweep_pages`' return EXACTLY; each gains `'dead_letter_pages':0`. The method (`acceptance_…`, `:3141`) is collected by no loader, but must stay true |
| 16 | `ARCHITECTURE_MAP.md` | `python3 tools/archmap.py > ARCHITECTURE_MAP.md` |
| 17 | `ARCHITECTURE.md` | **the `canon:` commit only** (§4.2) |

**Unmoved, with reasons:**
- `test_schema_immutability` (the literal `ENABLE ALWAYS` keeps declared = live);
- `test_tenant_coherence` (no FK; 53 stands);
- `test_access_matrix` (no table, no grant; table-level grants 0116:50);
- `test_store_hold_upgrade` (it censuses triggers on cards/audiences/notices only);
- `test_statespec`'s incumbent tests (the third exit from `approved` breaks none of `:296-438`; `TestGeneratedTable` reads the regenerated file);
- `test_restore_reach` (no ambiguous row);
- `test_paging` and `test_walked_reach` (per-key asserts);
- `test_notify_dispatch.py:388` (the compare-and-swap guard is unchanged);
- journey 4 (its freeze is claim-time; its stalled release counts 1; its approval is seconds old);
- the pair's `test_verification.py:2814` (the unconfigured case).

### 4.2 The canon commit (ruling 151)

- **Every canon enumeration this migration outgrows,** checked against `git show fc7782e3:ARCHITECTURE.md`:
  1. **§5.7's CLOSED LITERAL TABLE** (`:985-1075`), the `notice.` cell (`:995-997`). **A closed word table under ruling 151**, held equal to the store by `test_assignment_words` (canon leg `:87-118`; the mirror leg `:71-84` holds `CLOSED_LITERALS`, which is code). **Outgrown by `notice.send_ended`. The one cell.**
  2. §5.7's taxonomy shorthand (`:951-975`): `notice.*` is a wildcard with no member list. **Not outgrown**, and no test parses it.
  3. §5.6's events line (`:806-808`, `notice.drafted/approved/…/resolved/clarify_sent`): **prose.** It already lacks `stale_escalated` and `addition_dispatched`, no test holds it, and it stays his (ruling 151 is not authority over prose).
  4. Restore-reach reasons and page subject kinds: **canon enumerates neither** (grep, 0 hits). Nothing to enact.
  5. The register (`DESIGN.md` §11-A20/A35) is not canon. It is held by `test_console_lexicon` and moved by the guard (§1.6).
- **The commit.** Its own commit, subject `canon: notice.send_ended — the machine's ended send enters the closed table (the founder's ruling 130; his ruling 151)`, made by the builder the orchestrator names. It replaces **one line**, `ARCHITECTURE.md:997` at `fc7782e3`: 70 bytes, sha256 `4cbbd4b206182db9898c50fe119a72a1a19dce9f5c1033a7bc17fb8ffe99a9bd`, `resolved · clarify_sent · stale_escalated · addition_dispatched ·`. The replacement is this text, 676 bytes with its trailing newline, sha256 `6d475dbd866a1e64aa1e24184277b4f9b7778a0768cfed11acdce416d32a56a8`:
  ```
  resolved · clarify_sent · stale_escalated · addition_dispatched ·
  send_ended
  *(minted in 0129 — the founder's ruling 130 of 2026-09-30, the cell
  enacted under his ruling 151: after a provisional count of counted
  failures to put an ordinary approved notice's send on the wire, over at
  least a provisional minimum age since its approval, the machine ends that
  send and returns the notice from approved to pending_approval for a fresh
  human approval, sealed in the same transaction as that move. Card-scoped,
  the notice's own card; the payload names the superseded approval, the
  counted failures and their span; actor the system_job notify.dispatch,
  never a human act)* ·
  ```
- **Parse check, computed.**
  - It is in the form of the enacted `verification.negative` cell (`fc7782e3`, `:1045-1052`) and the three 0127 cells.
  - `test_assignment_words.py:87-118`'s parse, re-implemented over the replaced text: canon goes from 93 to 94 words and adds exactly `notice.send_ended`. Canon then equals `CLOSED_LITERALS ∪ {notice.send_ended}`, which equals the store after 01NN.
  - The gloss holds no `)` and no `·`, which the parse's `\*\([^)]*\)\*` and cell split require.
  - If integration numbers the migration other than 0129, the bytes and the digest change, and the builder re-computes both.
- **Digest line, in his plain words (drafted):**
  > "New word in canon's closed table: `notice.send_ended` — the machine ended an approved notice's send because it failed three counted times to go out over at least thirty minutes, and put the notice back for a fresh signature. It rests on your ruling 130 and was enacted under your ruling 151; strike it and it is renamed by one migration."
- **Two report lines beside it** (no canon cell exists for either):
  > "`outcome_unknown` — the last-inch reason for a person nobody can say was reached; your ruling 131; its sentence waits for you."

  > "`send_dead_letter` — the page kind for an ended send; your ruling 130."
- **With the cell in the unit, `test_assignment_words` is green at the unit's tip** (both legs). The unit waits on no ratification.

### 4.3 The journey file (ruling 131, then ruling 123)

**What moves.**
- Journey 3 at digest `6a16e7bf…` (unchanged at r17: `stranger_sources.json:19`) sends Tam `SendAmbiguous` at the wire in ② (`:295`).
- The beat is SMS-only: `beat(phones)` passes no mail, so `send.py:598-599` mints no email row. So the dispatching beat now opens Tam's task.

**The assertions** (the witness maker's, U1′):
- `:349`: `self.assertEqual(dispatched["last_inch"]["opened"], 2)` → `3`.
- `:355-359`: the expected list gains `(TAM, "outcome_unknown", False)` after Nadia. The order: `escalation_read.py:166`, with one transaction per task in `recipient_ref` order. The message's "or it holds Tam, whom nothing tasks today (the pin)" becomes "or Tam is not on it under his own word for an unknown outcome (ruling 131)".
- `:370`: `[(NADIA, …)]` → `[(NADIA, "endpoint_suppressed", False), (TAM, "outcome_unknown", False)]`.

**The prose** (struck with `~~ ~~` and appended to, by the file's own convention `:57-62`):
- `:39` (④'s row);
- `:46-50` (THE DISCLOSURE PIN → "THE PIN, MOVED (ruling 131, 2026-09-30) … the day a resend on ambiguity lands (G-A10-b), ④ moves again");
- `:78-81` (`mark_ambiguous` is now run by the worker);
- `:82-85` (a reaper and a dead letter exist; ⑦'s apology is refused at the claim, which counts nothing, so it is retried and never dead-lettered);
- `:127-129` (a dated note: that measured sabotage is now the law; its reverse is caught at `:349`; not re-measured).

⑤, ⑦ and ⑨ are unchanged. ⑨'s ordered walk (`:488-496`) tolerates Tam's extra `restore_reach.opened`.

**The re-binding** (U3, the hand).
- `tools/stranger_sources.json:19` only. Line 17 is the pair's re-binding; line 22 is `99b3b45b`'s.
- `99b3b45b`'s shape: one digest, one file.
- Ruling 123's conditions, in order:
  1. the refusal recorded first: `test_stranger` on U1′'s tip, with `source differs from reviewed contract: packages/spine/tests/test_journey_3_recipient_guided.py`, captured with sha and command;
  2. an ordinary door's signature on the changed bytes;
  3. a second door answering in writing: (a) the digest is `shasum -a 256` of exactly the doored bytes at the landing commit, and no later commit touches the file; (b) no weakening, since every changed assertion demands more (opened 2 → 3; two queue lists each gain a person), nothing is removed, and `required_ids` and the other thirteen digests are unchanged;
  4. a register entry;
  5. `git revert` as the path back;
  6. a digest line.

### 4.4 Bound and sealed

- **Sealed** (`tools/session.py` SEALED): none touched. The cap `timeout=1800` (`evals/run_evals.py:267`) is read only.
- **Bound:** journey 3 changes and is re-bound by the hand. `test_living_loop` is imported only. Journey 4's stale prose (`:58-66`) stays docketed (D10).

**Prose that must survive every rewrite:**
- a send is ended only after the count AND the age, visibly and sealed;
- a freeze or a cap is never counted;
- a dead letter returns to the rail only under a fresh human approval of its ordinary notice;
- the machine never re-touches or re-arms a confession;
- an unknown outcome is tasked under its own word and never re-sent;
- nobody waits on the rail item.

---

## §5 The witnesses, by test id

Unless stated, every id is `packages.spine.tests.test_send_deferral.SendCrashRecovery.<name>`.

### 5.1 The ten committed at `55a1000c`: all KEEP, re-cut on r17

First reds are as maker 4702 ran them at `1be34465`. **They are to be re-taken on r17 (A6).** The door found them standing by reading.

| Test (line) | Failure mode | First red (4702, `1be34465`) | σ |
|---|---|---|---|
| `test_A5_a_FAILING_RECOVERY_STEP_leaves_the_DRAIN_running` (`:885`) | a recovery step's failure stops sends | `'reap: RuntimeError: fictional fault' not found in ''` | let a step's exception escape `_recover_sends` → "sent" red |
| `test_I_2_TWO_WORKERS_sweep_ONE_ROW_once` (`:931`) | a second worker's sweep fails or seals twice | `0 != 1` (one staged `sending→outcome_ambiguous`) | drop `mark_ambiguous`'s per-row `except EpochStale` |
| `test_I_B1a_a_STALE_CLAIMANT_woken_after_a_RESET_MINTS_NOTHING` (`:1029`) | a claimant past its fence dispatches over `pending` | `(1) Y never reached a claim` | delete the claimant's lock → red at "approved with zero rows" |
| `test_I_B1b_the_REAPER_never_WAITS_and_never_RESETS_a_HELD_item` (`:1106`) | a reset over a held claimant; the beat waits | `0 not greater than or equal to 1` (contended) | drop `SKIP LOCKED` from statement 1 → (1) |
| `test_I_B1c_STATEMENT_2_spares_a_DISPATCHED_notice` (`:1186`) | a commit between statements 0 and 1, reset over it | `(1) Y never listed the item and opened its per-item transaction` | σ-B1-3, drop statement 2 → (2) |
| `test_I_B1d_the_CLAIMANT_never_WAITS` (`:1260`) | a claimant waits on the reaper | `(1) Y never reached its statement 2 holding the item` | drop the claimant's `SKIP LOCKED` → (2) |
| `test_I_B2_the_GUARD_spares_EVERY_PAST_SEND` (`:1348`) | the reset takes an item it must spare | `{} != {…}` (S2 re-sent) | one per leg: `n.state='approved'` → S1; notice+rows → D1–D3; lease → S4; revocation → S3; "no live token" → S5; expiry → S6 |
| `test_I_R_the_READ_shows_what_only_a_HUMAN_can_end` (`:1480`) | a retried or expired send is shown nowhere | `('executed', 0) != ('executed', 1)` (E after b4) | drop `executed` → E; the expiry arm → Q; `n.state='approved'` → C |
| `test_W1_a_SEND_CRASH_recovered_ONCE_and_a_STRANGER_verifies_it` (`:1605`) | stranded `dispatching`; a `sending` row never honest; a re-send; a young sweep; the unknown not shown | `'dispatching' != 'notice_active'` at (d) | remove the `activate_stranded` call |
| `test_the_DEAD_CLAIMANT_and_the_POST_FENCE_STRAND_are_each_SENT_ONCE_I_1` (`:1713`) | a dead claim stays claimed; a strand stays executed | `[] != [('loop-okafor', …)]` | remove the reaper's claimed arm |

**Why each still holds after the whole build:**
- counts reach at most 3 while approvals are seconds old, under 1800;
- the new steps target `pending`/`dead_letter` rows only, run after `reap`, and carry no hook text;
- `recovered` only gains keys, read by `.get`;
- a swept person now gets a task (`outcome_unknown`) and no error;
- W1's page organ is unconfigured (no `window_at`), so `errors == {}` holds;
- no assertion counts tasks or pages.

### 5.2 Rules binding every witness (unchanged, plus two apparatus changes)

**Rules:**
- Connections: `os.environ["SPINE_DATABASE_URL"]`, `loop.T1`, `worker._connect`, `races.cutc_watch` only. Never `DSN`, `TENANT` or `.connect(` in the class body (`test_suite_integrity.py:320-342`).
- **Before the build, nothing ERRORS:**
  - no new name imported;
  - new keys read by `.get(…, {})`;
  - new constants patched with `mock.patch.object(dispatch, name, value, create=True)`;
  - new functions reached only through beats or routes;
  - the durable file created empty before any child.
- **Ageing:** leases by SQL (10 minutes past). `approvals` is insert-only, so the minimum age is patched, never written.
- **Threads:** daemons; each bounded join registered with `addCleanup` BEFORE the release that frees it; every pause released in cleanup.
- **Preconditions:** each test first reads QUIET.
- **Cleanup:** each test ends its own residue through incumbent doors (`_end_own`).
- **Borrowed:**
  - from `test_living_loop`: `setUpClass`/`tearDownClass`/`setUp`, `_beat`, `_understanding`, `_report`, `_notice_of`, `_rows`, `_sign_in`, `_authority`, `_one_authority`, `_skeptic`, `_close_the_circuit`, `FakeWire`, `T1`;
  - from `test_governed_handoff_races` (r17): `_until` (`:736`), `cutc_watch` (`:328`), with hooks `before_statement` (`CutCCursor.execute`, `:286`), `before_begin` (`:314-315`), `at_commit` (`:317-319`, `'exit'` → `os._exit(31)`).
- **Order:** the loader sorts by name. I-1 is named to sort last (4702's departure, adopted). Every new witness is named to sort before `test_the_…`.

**Apparatus changes** (no committed assertion moves):
- **QUIET** gains `"a dead letter awaiting a human"`: `SELECT count(*) FROM spine.outbox o JOIN spine.notices n … WHERE … o.state = 'dead_letter' AND n.state IN ('pending_approval','approved')`. It uses no new column.
- **`_end_own`** gains `pending_approval` → `POST …/notices/{id}/reject` (`RejectIn`, a reason).
- **New module constants:** `RAIL_DEAD` (the `dead_lettered` fields), `PAGE_FACTS` (§1.8's keys), `SEND_ENDED_KEYS` (§1.5's payload keys), `DL_END = "SET state = 'dead_letter'"`, `AGE = "%(age)s"`, `WIRE_ENTRY = "SELECT payload_ref, claimed_epoch, state, claimant"` (incumbent `dispatch.py:756`).
- **Imports:** `from unittest import mock`; `from packages.spine.notify import dispatch`; `from packages.spine.notify.dispatch import claim_for_send, proceed_to_wire`; `from packages.spine.notify.freeze import set_freeze`; `run_send`, `resume_send`, `release_deferred` from `send`. All incumbent names.

### 5.3 New witnesses (U1′)

**Two shared constructions:**
- **Refused at the fence:** `_approved_notice(text)`, then `_newer_snapshot(card)` (`55a1000c:1463`). Every beat's fence then refuses on the snapshot leg, and `_release` counts.
- **A stall cycle (A4):** first `self.assertEqual(worker._arm_approved(self.conn, tenant_id=loop.T1), 1)` (the precedent is `test_terminal_organ.py:1500`, `test_living_loop.py:1533`). Then, per cycle:
  - `claim_for_send(self.conn, tenant_id=loop.T1, outbox_id=item, claimant="fictional-stalled", lease_seconds=600)`;
  - `_age_lease(notice)`;
  - `assertRaises(EpochStale): proceed_to_wire(…, claimant="fictional-stalled")`, counting +1 on the lease leg (journey 4's precedent, `:412-426`). The cause vanishes, so a fresh approval flies.

**`test_DL_1_a_send_REFUSED_past_its_COUNT_is_ENDED_SEALED_SHOWN_PAGED_and_a_STRANGER_verifies_it`**
- **Failure modes:** a send refused again and again is retried for ever on its approval; ended before its count; ended silently (unsealed, unlisted, unpaged); the page or the event carries person-data.
- **Construction:**
  - refused at the fence;
  - `sign, ca, ca_path = self._authority()`;
  - `DEAD_LETTER_MIN_AGE_SECONDS` patched to 0 (`create=True`);
  - assert no on-call contact exists, then insert `fictional-oncall-dl` (the `test_paging.py:58` idiom), deleted in cleanup;
  - A = the notice's `approval_id` by SQL;
  - beats b1–b5: `worker.beat(self.conn, tenant_id=loop.T1, adapter=loop.FakeWire(), window_at=lambda _: "business_hours", sign=sign, now=loop.NOW)`. Business hours proves any-hour and keeps arms 1–2 shut.
  - A human rejects after b4. b5 folds the page's seal (the page organ runs after chain).
- **Assertions:**
  1. after b1 `('pending', 1)`, after b2 `('pending', 2)` (the count leg; holds on base);
  2. after b3 `('pending', 3)`;
  3. **after b4 `('dead_letter', 3)`**;
  4. every wire empty;
  5. the notice reads `('pending_approval', None)`, and A's approvals row stands;
  6. b4: `recovered.dead_lettered == 1` and `page.dead_letter_pages == 1`; b5: `0`; `errors.get("dispatch")` and `errors.get("page")` are None;
  7. **exactly one `spine.pages` row WHERE `subject_kind = 'send_dead_letter'` (A5)**, with `(A, card)`;
  8. the read's `dead_lettered` holds exactly this entry (`RAIL_DEAD`; `pending_approval`, 3, A, `paged` true), `refused` omits it, and the JSON has no `loop-`, `+1555015` or `@example.edu`;
  9. `POST …/reject` answers 200, and the read then omits it;
  10. `_one_authority(sign)`; `_skeptic(card, ca_path)` is GREEN; this notice's literals in order are `notice.approved`, **`notice.send_ended`**, `notice.rejected`. The `send_ended` payload's keys equal `SEND_ENDED_KEYS`, with `superseded_approval_id` A, `counted_failures` 3 and `from_state` `approved`, and no person marks. Exactly one `page.sent` with `subject_id` A has keys `PAGE_FACTS`.
- **First red on base (predicted):** (3), `('pending', 4) != ('dead_letter', 3)`. A FAIL.
- **σs** (one hunk each):
  - delete the `dead_letter` call → (3);
  - drop `outbox.attempt_count >= %(n)s` → (1), `('dead_letter', 0)`;
  - skip D3's compare-and-swap → (5);
  - **drop D3's staging → (10)** (B1's own σ);
  - delete arm 4 → (6)/(7);
  - delete the `dead_lettered` query → (8).
- **About 18 s.**

**`test_DL_2_a_DEAD_LETTER_flies_by_NO_PATH_until_a_FRESH_APPROVAL_and_then_ONCE`**
- **Failure modes:** the stale approval flies later by any path (drain, direct `run_send`, `resume_send`, `release_deferred`, reaper, arming, SQL); the fresh approval cannot send, sends twice, or flies under A.
- **Construction:**
  - `_approved_notice` → L; `sign` from `_authority()`;
  - M patched to 0;
  - arm + three stall cycles (`('pending', k)`, holds on base);
  - A by SQL; w = `FakeWire()`;
  - b1 = `_beat(wire=w, sign=sign)`.
- **Assertions:**
  1. **after b1 `('dead_letter', 3)`**, `w.sent == []`;
  2. b2 moves nothing;
  3. `run_send(self.conn, tenant_id=loop.T1, outbox_id=item, claimant="fictional-late", adapter=w)` raises `EpochStale`;
  4. `resume_send(…, notice_id=L, adapter=w)` raises (`EpochStale`, `ValueError`);
  5. `release_deferred(…)` releases nothing for L;
  6. `UPDATE spine.outbox SET state = 'pending', attempt_count = 0 WHERE …` raises `psycopg.errors.RaiseException`, whose text names `outbox_dead_letter_guard`;
  7. approve route 200;
  8. b3: `recovered.rearmed == 1`; w carries Okafor, Tam and Wren once each; the item reads `('executed', 0)` with `claimed_epoch→approval→approval_id` = the new approval ≠ A;
  9. b4 sends nothing;
  10. `_one_authority(sign)`, `_skeptic`: L's literals in order are `notice.approved` (A), `notice.send_ended`, `notice.approved` (payload `approval_id` ≠ A), `notice.dispatched`.
- **First red on base:** (1). On base, b1 sends L, giving `('executed', 3)`. A FAIL.
- **σs:**
  - drop `CREATE TRIGGER` → (6);
  - delete `rearm` → (8);
  - skip D3 → (7), 409.
- **About 15 s.**

**`test_DL_3_the_MINIMUM_AGE_holds_a_send_back_from_its_end`**
- **Failure mode:** a burst of failures right after a signature ends a fresh approval.
- **Construction:** refused at the fence; M patched to 3600; b1–b4.
- **Assertions:**
  1. after b4 `('pending', 4)` (holds on base);
  2. set M = 0; **b5 `('dead_letter', 4)`**.
- **First red on base:** (2), `('pending', 5)`.
- **σ:** drop `da.approved_at <= now() - make_interval(secs => %(age)s)` → (1).
- **About 6 s.**

**`test_DL_4_a_DUE_send_is_never_CLAIMED_while_its_ending_FAILS`**
- **Failure mode:** between the count and the ending (a failing step, or a second worker) the stale approval flies.
- **Construction:**
  - notice K; arm + three stall cycles; M patched to 0;
  - one beat on `self._watch(before_statement=…)`, whose hook raises `RuntimeError("fictional fault")` on the first text containing both `DL_END` and `AGE`, i.e. D2;
  - `worker.beat(conn, tenant_id=loop.T1, adapter=w, claimant="fictional-dl4", now=loop.NOW)`.
- **Assertions:**
  1. **`"dead_letter: RuntimeError: fictional fault" in out["errors"].get("dispatch", "")`**;
  2. `w.sent == []`;
  3. `('pending', 3)`;
  4. `_refusals(out, item)` carries `due to be dead-lettered`;
  5. a plain beat gives `('dead_letter', 3)`, with nothing sent.
- **First red on base:** (1). A FAIL.
- **σ:** drop `AND NOT (<_DEAD_LETTER_DUE>)` from the claim → (2).
- **About 4 s.**

**`test_DL_5_a_dead_lettered_CONFESSION_keeps_its_approval_and_ends_only_by_a_HUMAN`**
- **Failure mode:** the machine re-touches or re-arms a named human's confession, so a re-approval binds a sibling's snapshot (`reassess.py:68-84`), or the record claims a move that did not happen.
- **Construction:**
  - an ordinary notice sent by `_beat(wire=loop.FakeWire())`;
  - `_correct(card, notice)`; `_beat()`; `q = _confess(card)`, whose item the route arms;
  - three stall cycles on q's item; M patched to 0; one beat.
- **Assertions:**
  1. **q's item `('dead_letter', 3)`**;
  2. q reads `('approved', A)`;
  3. no `notice.send_ended` is staged for q (SQL on `spine.event_staging`);
  4. approve route 409;
  5. the SQL write refuses, naming the guard;
  6. withdraw 200, and the read omits q.
- **First red on base:** (1), `('executed', 3)`.
- **σs:**
  - apply D3 to confessions → (2);
  - stage the event for confessions → (3).
- **About 8 s.**

**`test_FC_a_FREEZE_or_a_CAP_counts_nothing_at_the_CLAIM_or_the_FENCE_and_ends_no_send`**
- **Failure mode:** a freeze or cap is counted, so freezes and caps end approved sends.
- **Construction:** notice F; M patched to 0. Each hook fires once. Cleanup reads each switch before lifting, since `set_freeze` refuses a no-op (`freeze.py:43-59`).
  - **t0 (claim-time, A11):** throw the campus freeze via `POST /api/console/send-posture/freeze` (journey 4's route), run one beat, then lift.
  - **t1:** a beat on `self._watch(before_statement=hook)`, whose hook at `WIRE_ENTRY` throws the campus freeze by the route; lift after.
  - **t2:** at `WIRE_ENTRY`, lower `blast_radius_cap` to `{"cap": 1}` by SQL (`test_governed_handoff_races.py:1014-1017`, restore registered first).
  - **t3:** at the `FENCE` text, `set_freeze(self.conn, actor_ref="ops-lead", reason="fictional fence-window freeze", frozen=True)` (global); lift after.
  - **t4:** a plain beat.
- **Assertions:**
  1. after t0 `('pending', 0)`, and the beat's refusal names `FREEZE` (holds on base);
  2. **after t1 `('pending', 0)`**;
  3. after t2 `('pending', 0)`;
  4. after t3 `('pending', 0)`;
  5. t4: F is sent once (three recipients), `('executed', 0)`, never `dead_letter`.
- **First red on base:** (2), `('pending', 1)`.
- **σs:**
  - t0's: count every claim attempt (`UPDATE spine.outbox SET attempt_count = attempt_count + 1 …` before `claim_for_send:722`) → (1);
  - drop `_HELD_SINCE_CLAIM`'s tenant leg → (2); its cap leg → (3); its global leg → (4);
  - drop the CASE entirely → (2)–(4), and at t4, with M = 0 and N = 3, F is dead-lettered → (5).
- **About 8 s.**

**`packages.spine.tests.test_statespec.TestSendEndedEdge.test_the_MACHINE_ends_an_APPROVED_send_back_to_the_GATE_and_nothing_else_moves`** (new class in `test_statespec.py`; shard 2)
- **Failure mode:** the edge is wider than `approved`, moves another axis, maps to no closed word, or leaves a chain the model forbids.
- **Construction:** `actions()`; states walked as `TestWithdrawFromApproved` does (`:303-310`): drafted, pending, approved, dispatching (from approved), withdrawn.
- **Assertions:**
  1. **`assertIn("notice_send_ended_0", names)`**;
  2. the guard is true only at approved;
  3. `replace(effect(s), notices=s.notices) == s` and `effect(s).notices[0].state is Notice.PENDING_APPROVAL`;
  4. after it, `notice_approve_0` and `notice_reject_0` are enabled and `notice_dispatch_0` is disabled;
  5. `REFINEMENT["notice_send_ended_"] == ("notice.send_ended",)`, and the word is in `CLOSED_LITERALS`.
- **First red:** (1). A FAIL (the `TestReopenEdge` precedent, `:551-607`).
- **σs:** the guard widened to `APPROVED, DISPATCHING` → (2); the effect set to `WITHDRAWN` → (3).

**`packages.spine.tests.test_journey_3_recipient_guided.RecipientGuided.test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them`** (CHANGE, §4.3)
- This is ruling 131's end-to-end verdict, ending in the export verified in its own process.
- **New first red on base (predicted):** `:349`, `AssertionError: 2 != 3`. A FAIL; ①–③ hold.
- **σ:** drop `'outcome_ambiguous'` from `_CLOSED` → `:349`.

**Not witnessed, declared:**
- σ-B1-2 (above I-B1c);
- `_EXECUTED_STRAND`'s subsumed legs (above I-B2);
- the guard's mutually subsumed legs;
- the re-arm's belts;
- the reason precedence for a person with a dead or lapsed channel AND an unknown one (no fixture makes that mixed person without a second losing wire).

**An isolated `outcome_unknown` witness was designed and dropped:** journey 3 refuses its sabotage, and the R5 split is one uniform `_CLOSED` that `test_restore_reach` covers. **No witness for `correction.py:471`:** the task's sabotage is journey 3's, and `test_living_loop.py:2856` refuses a `_reach_holds` that ignores an open task.

### 5.4 Runtime (a projection, not measured)

- **Shard placement.** Re-implemented over `git ls-tree -l fc7782e3 packages/spine/tests/`: 153 modules. `test_send_deferral` is in shard 4 (25 modules), as at `1be34465`. `test_statespec` and `test_migrations` are in shard 2; journey 3 and `test_console_lexicon` in shard 3; `test_assignment_words` in shard 6.
- **Bases.**
  - Shard 4 measured 553.0 s (`S/runs/oracle-276fde73-20260930/capture.txt:26`); the brief said 545.2 s. Neither is measured at r17.
  - The module at base: 16.285 s. The ten under 4702's build-emulation (not a build): 87.144 s, W1 about 63 s.
- **New:** about 60 s of beats and two verifier runs, plus up to about 60 s of `_admitted` waiting. Six more reports makes 27, against the damper's 20 per 60 s.
- **Class:** about 150–210 s. **Shard 4:** about 700–765 s, against the 1,800 s bound. The one real wait is still W1's 60 s.
- The model witness and `explore` add under a second to shard 2.

---

## §6 Decisions

- **D1:** both sides skip a locked item.
- **D2:** recovery inside `_dispatch`, merged with the ask (A3).
- **D3:** activation plus the existing release.
- **D4:** constants plus the register.
- **D6:** per-row isolation in the sweep.
- **D7:** the read's three lists.
- **D8:** the hand creates the register.
- **D9:** an ordinary door, plus a bypass door (§8).
- **D10–D12:** bound prose docketed; `test_send_deferral`; the `rail` read.
- **D13:** an ended ordinary send returns to Q-19's fresh gate, with the approval machinery unchanged.
  - The second option was a widened `record_approval` for an approved dead notice: no notice move, but every surface keeps reading "approved".
- **D14:** the page lives in the page lane (arm 4, any hour).
- **D15:** one count for "shown" and "ended".
- **D16:** `dispatch.py::_release` does not count a freeze or cap that moved since the claim.
- **D17:** the ending is sealed under `notice.send_ended` in D3's transaction (B1). Its cell is enacted in the unit (ruling 151).
- **Per-step lock-wait cures:** none; E-26.

---

## §7 For the founder: what is still his

1. **SR-5 words** — DRAFT, not seated; carried in no code, and the lexicon keys stay `null`:
   - `reason:outcome_unknown`:
     > *"nobody can say whether the guidance reached them — the send left and its answer never came back, so the last inch is a human’s to walk."*
   - `event:notice.send_ended`, the ledger headline:
     > *"Send ended — it could not go out and waits for a fresh signature."*
   - The page, ordinary:
     > *"A send of protective guidance was ended: it failed {count} counted times since it was approved at {approved_at}, and it will not go out on that approval. A named human may approve it afresh, or reject it — open the case."*
   - The page, confession:
     > *"…and it will not go out on that approval. A named human may withdraw it; a new apology needs a new correction."*
2. **The provisional numbers (ruling 72):** the four of §1.11, including the drafted row and the digest words for the count.
3. **The count fork (A8).**
   - **(a) As built: one count.** Refusals at re-validation and claims a dead worker left behind both count. A poison item — say a campus with no timezone for a held class, which strands after every fence (I-R's E) — or a crash loop is ended, shown and paged like any refused send.
   - **(b) Re-validation refusals only.** The reaper's resets count 0.
     - Costs: a crash-looping or poison send is retried every lease + grace for ever, never listed (its count never reaches 3), never ended, never paged; only each beat's per-item error says so.
     - I-R's E-assertions change.
     - A second counter would be a migration.
   - **Recommendation:** (a) first; (b) second. The ruling's question is "refused again and again at re-validation", and (b) is its literal reading; (a) is canon §5.7's "repeatedly-failing item".
4. **The confession fork, with the door's A7.** A dead-lettered confession keeps its approval A; the machine does not re-touch it.
   - **Until a human withdraws it:**
     - the kicker reads "signed, not yet sent" (`lexicon.ts:337`);
     - the holds read lists it `in_flight` (`holds.py:298`; `NOTICE_IN_FLIGHT`, `model.py:124`), and 0126 holds its card, **although it will never fly on that approval**;
     - its ending is sealed nowhere (only a rail row moved; the page, where configured, is its one sealed trace);
     - a fresh apology needs a NEW correction and confession, because the guard refuses re-confessing the same correction while its dead item exists (`confession.py:1321-1347`).
   - **(a) As built.** Recommendation: first. Every alternative either binds a sibling's snapshot or claims a move that did not happen.
   - **(b) A machine withdraw of the dead confession.** It would end the in-flight reading and seal `notice.withdrawn`, but withdraw is a human act (`fold.py:156`).
   - **(c) Let the same correction be re-confessed once its prior confession is dead-lettered.** This is a change to the ARC-ε law.
5. **F-3, the screen for the read:** unruled; API-only stays. When built it owes a design door and the mark (ruling 147).

---

## §8 The cut

**U1′ — the witnesses** (maker 4702, which made the ten).
- On a branch off r17 `fc7782e3`:
  - **(1)** `git cherry-pick 55a1000c` (the ten; the file is byte-identical at r17);
  - **(2)** one commit: §5.2's apparatus changes, DL-1…DL-5, FC, the model witness in `test_statespec.py`, and journey 3's move (§4.3).
- **Done**, all by run lines on this tip:
  - the ten fail where they failed (re-taken on r17, A6);
  - every new witness FAILs, never ERRORs, at its named first assertion;
  - the six `Deferral` tests are green;
  - journey 3 FAILs at `:349`;
  - `test_stranger` is RED only with the source-differs sentence for journey 3, captured as the refusal recorded first, with its sha and command (A6's baseline);
  - `test_assignment_words` is green;
  - `test_statespec` fails only its new test;
  - `test_suite_integrity`, `test_tenancy_guard` and `test_archmap` are green.
- **Doored by a witness door.**

**U2 — the build** (a builder the orchestrator names, not 4702).
- On U1′'s tip: product and migration commits (§4.1 rows 1–16), then **the `canon:` commit** (§4.2, one line of `ARCHITECTURE.md`, the digest given; the builder re-computes it if the number is not 0129).
- **Done:**
  - U1′ green, journey 3 included;
  - every σ kept as a diff with its red run line;
  - these modules pass whole: `test_send_deferral`, `test_send_worker`, `test_confession`, `test_notify_dispatch`, `test_terminal_organ`, `test_paging`, `test_walked_reach`, `test_restore_reach`, `test_console_escalations`, `test_console_lexicon`, `test_migrations`, `test_schema_immutability`, `test_statespec`, `test_human_act_actor`, `test_assignment_words` (**both legs green**), `test_governed_handoff`, journeys 1–5, `test_living_loop`, `test_tenancy_guard`, `test_console_route_guard`, `test_archmap`, `test_suite_integrity`, `test_verification`;
  - `db/apply_harness.py`;
  - `npm --prefix web test` and `run build`;
  - `tools/archmap.py --check`;
  - `test_stranger` RED only on journey 3's digest;
  - then the root's full oracle.
- **Doored by:**
  - **an ordinary door**, which **also checks the canon cell against rulings 130 and 131 and the store** (ruling 151): the cell parses to exactly `notice.send_ended`; canon equals the store both ways; its gloss is true of D3's code, the payload and the model edge; it enumerates nothing canon does not; it touches no prose;
  - **a bypass door**, charged with §1.3's invariant, D1's waits and no cycle through card → notice → item, and a census of every path to a wire in the organ: `seam.send` (`send.py:1022`, `:1025`), the email seam, and `ride_back._send_one`'s `adapter.send` (`ride_back.py:636`).

**U3 — the hand.**
- the re-binding of journey 3 (§4.3), with its second door;
- `exchange/PROVISIONAL_SETTINGS.md` (created; four rows);
- `exchange/CHECKER_CHANGES.md` entries: `test_migrations`, `apply_harness`, `test_governed_handoff`, the lexicon/DESIGN moves, the re-binding;
- the digest lines: the cell (151), the numbers (72), `outcome_unknown`;
- E\* admission after landing;
- the ledger rows on landing (ruling 125).

Maker ≠ checker throughout.

---

## §9 Could not verify

1. Every first red and σ outcome on r17, including the ten. All are predicted; nothing was run.
2. The generator's counts: 7144 states / 30,328 transitions / 47 actions are predicted from `:55`'s 292 and the argument that no state is new. `explore`'s invariants and diamonds hold by reading.
3. The green time of the class and of shard 4 at r17; whether the admission wait engages.
4. D1's waits and the absence of a cycle, reasoned from statement texts and lock orders.
5. The trigger function's house idiom (a pinned `search_path` or not) against 0127's functions: read in part (`0127:75`, `:253` carry none).
6. That `cutc_watch`'s `before_statement` sees named-placeholder text. Relied on, as the ten do.
7. That the route recipes build DL-5's confession and FC's hook points as sequenced.
8. The reason precedence for a mixed person (unwitnessed).
9. The labels "G-1/D10" (NOT FOUND).
10. CI's Python 3.12 and the suite image's minor version.
11. That the r17 oracle now running is green on `test_assignment_words` at `fc7782e3`. This is the second message's expectation; the canon/mirror equality at 93 is my computation.

## Closure

- **Nothing written in any tree.**
  - Every command was a read of immutable commits (`git show`, `git ls-tree`, `git grep`, `git diff --stat`, `merge-base`, `rev-parse`), or `python3`/`shasum` over their text.
  - One scratch copy of `model.py` was written to `S/4684/model_r17.py` for a computation and removed (`rm`).
- **No worktree, no container, no network, no `gh`.** `git worktree list | grep -c 4684` → 0.
- **Walls:** no walled path opened; no vault path. Fictional data only.
- **Path of this report:** none. This message is the whole plan v4. Its predecessors are `…/scratchpad/4684/PLAN-V3.md` and Amendment 1 (the previous hand-back).
