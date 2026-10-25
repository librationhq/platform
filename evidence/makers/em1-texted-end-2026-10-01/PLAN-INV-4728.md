*Saved by the orchestrator from investigator 4728 (the plan for EM-1, the texted emergency's lawful end)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# THE PLAN — EM-1: a texted emergency reaches its lawful end by a named human's own recorded contact attempt, then the incumbent confirmation (the founder's ruling 126) — Investigator 4728

## Basis

**Who and what ran**
- I am Investigator 4728 (Claude Opus 5.5). My definition pins extra-high effort; the founder asked for high. I ran as defined and cannot observe the setting.
- I was report-only. I made nothing, landed nothing and spawned no agents.
- I wrote only under `<S>/4728/`: `drive.py` and `drive.log`, where `<S>` is the session scratchpad.

**The tips I read**
- **r17** at `8255e63d9639cc98abae8853d6a7fb926fc97ed4`, in a detached scratch worktree added through W2's store at `<S>/4728/wt`. It is now removed.
- **main** at `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, through `git show` / `git grep <sha>` only.
- **C** (the records checkout), read-only:
  - `exchange/PRESUMED_RULINGS.md` PR-140 (:1525-1531) and PR-180 (:1848-1854);
  - `…/roadmap-after-cut-c-INV-4681/PROGRAM-PHASE-1.md`: EM-1 (:329-338), EM-3 (:348-357), Part E (:908, :949);
  - `…/doors/sms-distress-DOOR-4695/REPORT.md`, A1-A7 (:279-303);
  - `…/investigations/sms-distress-PLAN-INV-4683/PLAN.md`: FF-8 (:453-477) and S2 (:489-493);
  - `PLAN-AMENDMENT-1.md:39` (option E);
  - door 4687's REPORT A6 (:173).

**What I read whole or in the named range**
- `exchange/RULINGS_2026-09-30.md`, whole, including its three corrections.
- `exchange/THE_HANDOFF.md` §8, with 8.8.
- `exchange/TESTING_DOCTRINE.md`, whole.
- `exchange/GOVERNED_HANDOFF_CONTRACT_4650.md`, whole.
- `ARCHITECTURE.md` §5.8 (:1345-1389) and §5.6a (:831-864).
- Every code path cited below.

**Main and r17 differ, for this unit, only as follows**
- `git diff --stat aec4670b 8255e63d` is empty for `triage/handoff.py`, `0127_governed_emergency_handoff.sql` and `triage/release.py`.
- The ride-back pair changed four files this unit touches: `api/console_api.py` (the region here is shifted +10 lines), `console/holds.py`, `web/src/console/Holds.tsx` and `tests/test_human_act_actor.py`.
- The anchors below are r17's. Main's anchors for those four files are given in D-2.

**The measurement (allowed by the unit brief)**
- One drive on my own container, `spine-intake-test-pg-4728` (worker 4728, port 10229), on the fictional seed campus. Run: `env SPINE_TEST_WORKER=4728 python3 -B <S>/4728/drive.py <wt>`, exit 0.
- The route does not exist yet, so the planned human attempt was simulated by SQL: the overlay compare-and-swap plus one staged `redirect.contact_attempted` with a human actor.
- It then drove the incumbent `handoff.sweep`, `fold_staging`, `read_card_handoff` and `release.confirm_handoff`.
- The container was removed by `db_util.stop_db()`. `docker ps -a --filter name=spine-intake-test-pg-4728 -q | wc -l` printed 0.
- The results are quoted in §0.3 and §1.5 as "measured (drive.log:N)".

**Where the brief is wrong against the bytes**
1. **"This unit likely carries a migration, so it is built in the migration queue on r17."**
   - Nothing in the store refuses the act. By reading, 0127's staging guard covers only the governed contact shapes (0127:1680-1682, then the early return at :1690). No trigger guards `spine.cards.overlay`: the only row trigger on cards is 0126's `card_hold_consistency` (0126:174-176), which checks audiences and notices.
   - Measured: the human-actored stage was admitted and sealed as `('redirect.contact_attempted','human','dean-rivera')` with 0 quarantined (drive.log:4-7).
   - The plan carries **no migration**. By PR-180 (1)'s own rule ("every unit that carries no migration and depends on no unlanded unit … lands by itself"), it is lane-M-eligible. See D-2.
2. **The console_api citations.** `console_api.py :1005–:1010 / :1091–:1093` are main's lines; on r17 they are :1015-1020 and :1101-1103. Also, :1005-1010 (r17 :1016-1023) is `_OVERLAY_REFUSAL`, the sentence every *terminal* act refused by a live overlay reads (through `_a_refusal`, r17 :1026-1034). It is not the confirmation route's own sentence.
3. **"`handoff.py:642–:690` reads … with `surface='member_web'`."** :642-643 read the quarantine by `report_ref`, not by surface. The surface-filtered reads are :653, :682-683 and :689-690.
4. **The program's "Touches" list for EM-1** (PROGRAM-PHASE-1.md:332):
   - It omits `console/holds.py`, `web/src/console/Holds.tsx`, `web/src/console/Holds.test.tsx`, `tests/test_human_act_actor.py`, `ARCHITECTURE_MAP.md` and `verifier/EXPORT_FORMAT.md`, all of which this design needs.
   - It lists `store/fold.py`, which this design changes only in one comment.
5. **The program's "Depends on: IF-1, IF-5".** Both landed on main: `0737d6cd` (IF-1) and `0f6260c6` (the E-27 cure, IF-5). Nothing in this unit waits on them.
6. **The hand's reading of 126, "a human-act route and its store admission."** The store already admits the act (1 above; door 4695 A5 drove the same admission). "Admission" therefore needs no store change. What this unit owes the store is the human-act census (§4) and the witnesses.
7. **Ledger row G-A4-a** (`exchange/CAPABILITY_LEDGER.md:165`) reads "The SMS deflection seal". Ruling 126 chose a different lawful end: no deflection seal. The row's words are the hand's to correct when it moves the row (ruling 125). This unit does not touch the ledger.

## §0 What exists

### 0.1 The hold and its two incumbent acts

**The overlay domain.** 0003's CHECK is `none, engaged, contact_attempted, handoff_confirmed` (0003_cards_and_tuple.sql:59). The I2 CHECK blocks terminals while the overlay is `engaged` or `contact_attempted` (:71).

**The machine's half** — `api/app.py::deflection_rendered` (:412-519).
- It refuses any report whose channel is not web: `if source_channel != MEMBER_WEB_CHANNEL: raise HTTPException(409, "This endpoint cannot confirm a web deflection for this report.")` (:444-447).
- Otherwise it compare-and-swaps `UPDATE spine.cards SET overlay = 'contact_attempted' … AND overlay = 'engaged'`, and on rowcount 1 stages `redirect.contact_attempted` with `{surface: member_web, report_ref, _actor: {system_job, member_web_surface}}` (:501-515).

**The human's half** — `triage/release.py::confirm_handoff` (:34-84).
- The CAS: `UPDATE spine.cards SET overlay = 'handoff_confirmed' … AND overlay = 'contact_attempted'` (:52-56).
- On a miss it raises ``f"the overlay is {state!r}, not 'contact_attempted' — a handoff can be confirmed only after the deflection was actually rendered to the person (§5.8's order: …)"`` (:57-67).
- It stages `redirect.handoff_confirmed` with `{by, reason, _actor: {type: human, ref}}` (:68-84).
- The route is `POST /api/console/cards/{card_id}/handoff-confirmed` (console_api.py:1091-1119, r17). It turns `ValueError` into 409.

**So today a texted card sits at `engaged` with no lawful end.** The render route refuses it (:444-447), and the confirmation's CAS refuses `engaged`. Door 4695 §6 drove the 409.

### 0.2 The SMS arm and the performer (IF-1 and Cut C, on main)

**Pass 1b** — `triage/handoff.py::_SMS_ONLY_ENGAGED` (:858-866).
- It nominates an `engaged` card with at least one report, where every report is `member_sms` and the card has no episode, `ORDER BY c.created_at,c.card_id LIMIT %s`.
- Its doc (:846-850) says pass 5 "pages the on-call human" (door 4695 A2).
- Its `ponytail:` (:851-855) says the missing re-read under the card lock is safe "because no product path changes a card's reports or moves an SMS-only card's overlay".

**Pass 1** — `_UNDISCOVERED` (:841-845) takes `contact_attempted` cards with no episode.

**`sweep`** (:1432-1553) runs the passes in order (docstring :1445-1451). Its loops are at :1523-1526.

**What the performer can move, and what it leaves alone**
- `_INVALID` (:823-826) and `_state` (:1020-1039) move only live or seam-manual episodes.
- `_OWED` needs `first_due_at` or a member-web origin (:872-875).
- `_DUE` needs `queued`/`awaiting_human` (:912-919).
- `_PAGE_OWED` needs `page_id IS NULL`, not `human_confirmed`, and either `manual_required` or a passed `first_due_at` (:922-923).
- `_STALE` seals any unacknowledged emergency page past its deadline, with no phase filter (:931-933).

**The card read** — `read_card_handoff` (:721-740). At `contact_attempted` it reads `_source_read`, which classifies only `surface='member_web'` stages (:681-683).

### 0.3 The store: what admits and what refuses

**The episode guard's INSERT** (0127:768-805).
- It derives `phase='manual_required'`, `manual_reason := eh_predecessor(...)->>'status'`, `origin_basis := 'discovery_only'` when no stage origin exists, and `first_due_at := NULL`.
- `eh_predecessor` counts only `literal='redirect.contact_attempted' AND payload->>'surface'='member_web'` (0127:376-377, :382-385).
- It requires the report's `source_channel='member_web'` (0127:334-336, in `eh_predecessor_stage`).

**Such an episode is absorbing for the machine.**
- manual→manual is refused unless the old reason is seam-recoverable (0127:905-906).
- manual→queued/awaiting likewise (0127:926-928).
- `deadline_missed` needs `first_due_at` (0127:959).

**The confirmation branch** (0127:942-956) admits `human_confirmed` from any other phase when three conditions hold:
- the card is `overlay='handoff_confirmed'`;
- the newest `redirect.handoff_confirmed` fact has a human `_actor` whose ref equals `by`;
- a visible reason.

It is reached through `eh_existing_fact_mirror` (0127:1490-1500), fired `AFTER INSERT ON spine.event_staging` (0127:1956).

**The staging guard** (0127:1668-1721).
- It guards `redirect.contact_attempted` only when `payload->>'schema'='emergency-handoff/v1' OR payload->>'variant'='governed_staff_fake'` (:1680-1682).
- Otherwise `IF NOT coalesce(guarded_new,false) THEN RETURN NEW` (:1690).
- `eh_event_shape_guard` has the same restriction (0127:1801-1818).
- `card_scope` admits a carded `redirect.*` (0127:1877-1894).

**Measured (drive.log)**
- An SMS-only `engaged` card was discovered as `manual_required / no_compatible_predecessor / discovery_only`, revision 1 (:2-3).
- The SQL stand-in for the act moved 1 row to `contact_attempted` (:4).
- The fold sealed it `{'by':'dean-rivera','reason':…,'variant':'human_recorded'}` as `('human','dean-rivera')`, with 0 quarantined (:5-7).
- **So by reading and by measurement, nothing in the store refuses a human-actored contact attempt on a texted card today.** The only barriers are the two routes' refusals in 0.1.

### 0.4 The fold and the human-act census

**The fold** — `store/fold.py`.
- `HUMAN_ACT_LITERALS` (:82-191) does not contain `redirect.contact_attempted`. Its comment at :128-133 says the sibling literals "record what the SURFACE did and stay in the default lane".
- The refusal is `literal in HUMAN_ACT_LITERALS and (not declared or blank human ref)` (:426-441).
- Every literal must have `_actor` exactly `{type, ref}` (:457-459).

**The census** — `tests/test_human_act_actor.py`.
- `HUMAN_ACTOR_SITES["triage/release.py"] = (1, ("redirect.handoff_confirmed",))` (:271).
- Tooth two (:755-825) counts AST string constants equal to `"human"` per production module and pins the count. It requires each declared literal to be in `HUMAN_ACT_LITERALS | MIXED_ACTOR_LITERALS` (:809-816).
- `MIXED_ACTOR_LITERALS` is at :163-209.

**Journey 2 (a bound file) reads `MIXED_ACTOR_LITERALS`** as part of its sealed-human-act vocabulary (`test_journey_2_operator_accepts.py:763`).

### 0.5 The statespec
- `overlay_contact_attempted` is "engaged → contact_attempted(n)", with guard `s.overlay is Overlay.ENGAGED` (statespec/model.py:420-427).
- Its refinement is `("redirect.contact_attempted",)` (:840). The model does not record who acts, so the human's first attempt *is* this transition.
- The model has no self-loop at `contact_attempted`. The governed ladder's later contacts are not model actions either.
- `test_statespec` does not compare runtime seals with actions.
- **No model or generated-table change is owed.**

### 0.6 The console surfaces

**The holds read** — `console/holds.py::read_holds` (:262-318).
- It returns the overlay and `live_overlays`.
- The field comment at :237-240 says "only `contact_attempted` has a human act".

**The Holds panel** — `web/src/console/Holds.tsx`, `OverlayRow` (:351-403).
- At `engaged` it renders: "the deflection has not been rendered to the person yet. Nothing here can confirm a handoff that has not been attempted; this row will offer its act once the member surface records the attempt." (:380-383). For a texter this is false: door 4687's S2, and door 4695 §10's last bullet.
- At `contact_attempted` it renders "the deflection was rendered — …" (:378-379) and the confirmation act (:385-400).
- Holds.tsx is in `UNRULED_SURFACES` (`test_console_panel_sentences.py:200-203`). It carries no "DRAFT, not locked" mark today; the only mark in `web/src` is `Ledger.tsx:363`.

**The page.** The dispatcher lane lists every unacknowledged page of every subject (`console/dispatch_read.py:49-55`).

**The reporter shield.**
- No console role can read a reporter's number: `console/queue.py:13-27`.
- The one exception is the Ledger. It renders each event's `actor_ref` (`console/ledger.py:124`, `:250`; `Ledger.tsx:198`), and `report.received`'s `actor_ref` *is* the texter's number (door 4695 A6; PR-140 (6) recorded it for G-A16-c). The Ledger shows payload keys, never values (`ledger.py:57-62`).

**The confirmation's sentences an operator can read**
- release.py:63-67 (the 409 detail).
- `_OVERLAY_REFUSAL` (console_api.py:1016-1023). Its prefix "this card's emergency overlay is still live" is asserted by journey 1, a bound file (`test_journey_1_member_reports.py:662`).

### 0.7 What is witnessed today
- **`test_overlay_release.py`:**
  - `OverlayRelease` (:29-224): the CAS, its refusals by state, the seal through the fold, the first termination;
  - W1 (:319-481), whose leg 9 pins today's 409 (:417-431);
  - W2 (:483-523);
  - W3 (:525-556).
- **`test_governed_handoff.py`:**
  - `test_legacy_false_sms_stage_cannot_become_web_predecessor` (:1818-1840) — a forged web seal and contact on an SMS report read `source_incompatible` with 0 attempts. This is A5's "widens nothing".
  - `test_literal_version_and_legacy_web_shape_remain_disjoint` (:1842-1853).
  - C-W3 (:3480).
- **`Holds.test.tsx`:** "an ENGAGED overlay says why there is no act, and offers none" (:239-246), and :317-329.
- **Journey 1's ③:** the Spanish SMS distress, reply only (`test_journey_1_member_reports.py:29`).
- **Unwitnessed:** the arm's oldest-first order (E-28; door 4695's σ d4 left everything green).

## §1 The design

**The smallest mechanism: one human act, one function, one route, one read field and one screen branch. No migration.**

### 1.1 The act — `triage/release.py::record_contact_attempt(conn, *, tenant_id, card_id, actor_ref, reason) -> None` (new)

**Validation, before any connection work**
- `has_visible_character(actor_ref)`, else `ValueError` in the confirmation's register: a HUMAN act carries the human's name.
- `has_visible_character(reason)`, else `ValueError`.

**Then one `conn.transaction()`**
1. `assert_session_tenant(cur, tenant_id)`.
2. `SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE`.
   - No row → `LookupError(card_id)` (the route answers a flat 404).
   - The lock strength is `deflection_rendered`'s (`FOR UPDATE OF c`, app.py:438) and 0127's card lock (0127:770). It conflicts with the R-1 engine's `FOR NO KEY UPDATE` (route/apply.py:93-95), so the two serialize.
3. `sms_only(cur, tenant_id, card_id)` must be true, else `ValueError`: this card holds a report that did not arrive by text (draft W-9, §3).
   - `sms_only` is a new function: `EXISTS(report on the card) AND NOT EXISTS(report on the card with source_channel <> 'member_sms')`. These are the same two clauses as `_SMS_ONLY_ENGAGED` (handoff.py:860-863).
   - A `ponytail:` comment names that twin; W-I1's cards (b) and (c) pin their agreement.
4. The overlay must be `engaged` or `contact_attempted`, else `ValueError` naming the actual state (draft W-10).
5. If it is `engaged`: `UPDATE spine.cards SET overlay='contact_attempted' WHERE tenant_id=%s AND card_id=%s AND overlay='engaged'`, requiring rowcount 1, as the siblings check theirs.
   - This is the statespec's `overlay_contact_attempted`, performed by a human.
   - If it is already `contact_attempted` (a repeat), nothing moves.
6. `INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (…, 'redirect.contact_attempted', payload)`, with the payload of 1.2.

**The function spells its own `{"type": "human", "ref": actor_ref}`.**
- Do not factor a builder shared with `confirm_handoff`. A shared builder would keep release.py's census count at 1 while the module seals a second human literal: exactly the blind spot the count pin exists to close (test_human_act_actor.py:223-236, :803-807).
- The incumbent `confirm_handoff` bytes stay unchanged, except for the dated words in 1.8.

**No synthetic-campus gate.** This matches the incumbent confirmation, and the act sends nothing (D-6).

### 1.2 The payload (the "diligence actually done")

```
{"variant": "human_recorded", "by": <session handle>, "reason": <the human's own words, 1–512, visible>,
 "_actor": {"type": "human", "ref": <session handle>}}
```

**What each part does**
- **`variant` is required by the contract.** Contract 4650 §3: "No newly emitted generic shape lacking a variant".
- **The shape is disjoint from both incumbents.**
  - It has no `surface` and no `report_ref`, so no reader keyed on `surface='member_web'` counts it (0127:376-377; handoff.py:653, :683, :690).
  - It has no `schema`, so the governed guards skip it (0127:1680-1682).
- **`by` + `reason` mirror the sibling `redirect.handoff_confirmed`** (release.py:72-84).

**What is recorded**
- What was tried and what the human observed: their own words.
- By whom: the witnessed session's handle, never a body field (the model forbids extras).
- When: the database's clock only. The staging row's `created_at` (transaction start) and the sealed `recorded_at`. The payload carries no time and accepts none (ruling 132; contract §2).

**What it never claims**
- That the machine attempted anything: the actor is the human.
- That anyone was reached: only the incumbent confirmation says that.
- No artifact reference, because no governed send happened.

**The variant word `human_recorded` is an engineering representation (ruling 100).** No operator reads it: the Ledger shows payload keys, not values (ledger.py:57-62). He may strike it.

### 1.3 The route — `POST /api/console/cards/{card_id}/contact-attempted` in `api/console_api.py`

**Beside `handoff-confirmed`, on the discharge route's pattern** (console_api.py:1434-1503):
- **Body.** `HandoffIn` reused (:1049-1057: `reason` 1–512, `storable_text`, `extra="forbid"`). Add one docstring line saying it is also the attempt's body.
- **Session.** `operator: WitnessedOperator = Depends(require_operator)`.
- **Belt.** `if not has_visible_character(body.reason)` → 422, before any connection opens (draft W-11).
- **Call.** `with _conn() as conn:` → `record_contact_attempt(conn, tenant_id=os.environ["SPINE_TENANT_ID"], card_id=str(card_id), actor_ref=operator.handle, reason=body.reason)`.
  - `LookupError` → 404 with `_FLAT_MISS` (:267).
  - `ValueError` → 409 carrying its sentence.
- **Returns** `{"card_id", "overlay": "contact_attempted", "by": operator.handle}`.

**Why this path segment**
- `contact-attempted` mirrors `handoff-confirmed`.
- It must not contain `/ratify, /route, /not-campus, /attest-verification, /corrections, /confessions, /reopen, /close, /withdraw, /instruction, /assign, /acknowledge, /reassign, /dispatch` at a word boundary. Journey 2 (bound) scans `web/src` with `rf"/{seg}\b"` (test_journey_2_operator_accepts.py:191-196, :709-717). `/contact-attempted` matches none of them.

**Why no census moves for the route**
- It is gated, so neither `test_console_route_guard`'s totality nor journey 1's `SESSIONLESS` set (:182-208) changes.
- It has a screen (1.7), so J-2's "ten acts with no screen" stays true.

### 1.4 Repeated attempts, and what bounds them
- **Each call seals one `redirect.contact_attempted`.** Only the first moves the overlay. Measured: the second attempt moved 0 rows and folded (drive.log:13-14).
- **Nothing bounds them except the human acts themselves.** Each is named, reasoned and visible in the Ledger under its human. A rate bound would be speculative; there is no provisional number under ruling 72.
- **After the confirmation, the act refuses** (`handoff_confirmed` is not a live hold).
- **Idempotency: none.** A retry after a lost acknowledgment records a second attempt with the same words (D-4).

### 1.5 What touches the card afterwards (measured, then read)

**Measured**
- **The performer after an attempt:** `discovered 0, manual {}, pages sent 0`. The episode was unchanged at revision 1, and `eh_predecessor` still read `no_compatible_predecessor` (drive.log:8-10).
- **The card read's eligibility:** `no_compatible_predecessor`; 0 attempts (drive.log:11-12). **No widened eligibility.**
- **An attempt before discovery:** the card reached `contact_attempted` with no episode. Pass 1 then discovered it as `manual_required / no_compatible_predecessor / discovery_only`, the same record pass 1b would have made (drive.log:19-21).
  - The ponytail's safety argument still holds: "the guard derives every recorded value under the card lock" (handoff.py:854; 0127:769-782).
  - Its premise sentence becomes false and must be cured (1.8).
- **The confirmation applies unchanged.**
  - `confirm_handoff` after the attempt left the overlay `handoff_confirmed` and the episode `human_confirmed` at revision 2, `recovery_pending` false.
  - The progress operations were `['discovered','human_confirmed']`, with 0 quarantined at the fold.
  - The sealed order was `handoff_progress(system_job) · contact_attempted(human) · contact_attempted(human) · handoff_confirmed(human) · handoff_progress(human)` (drive.log:15-18).
- **A5 on an attempted card:** a forged `redirect.deflection_sealed` (web shape) was admitted, `eh_predecessor` stayed `no_compatible_predecessor`, and the card was discovered as manual (drive.log:22-24).

**By reading**
- **The page lane.** The attempt neither pages nor acknowledges.
  - A texted episode already paged stays paged: one page per subject, 0120's `page_one_per_subject`.
  - One never paged (no on-call contact at discovery) is still owed a page later (`_PAGE_OWED`, :922-923). That is truthful: the hold is still live.
  - `_STALE` can still seal an unacknowledged page stale after the confirmation (:931-933). That is incumbent; noted for EM-3.
- **The ride-back pair.** `askable` refuses while the overlay is live (ride_back.py:242-248). The attempt keeps it live, so no ask can be made until the confirmation.
- **The open list.** A confirmed texted episode leaves `scope=open` (`phase <> 'human_confirmed' OR recovery_pending`, handoff.py:586-587). This partly relieves E-25: these episodes no longer stay in the list for ever.

### 1.6 Failure cases

| Case | Result |
|---|---|
| The worker or the API process dies mid-act | One transaction: the CAS and the stage commit together, or neither does. |
| The database refuses | The CHECKs cannot refuse `contact_attempted`. Any other refusal propagates, as it does on the confirmation route. `_conn`'s translation of CheckViolation applies (console_api.py:375-386). |
| The seam is absent | The act uses no seam. |
| The clock moved | No decision reads a clock. |
| Two humans act at once | They serialize on the card-row lock. The first moves the overlay; the second records a repeat. Both are sealed. With no lock, the second would read `engaged`, meet rowcount 0 and wrongly refuse a real attempt; the lock prevents that (D-5 decides whether a race witness is owed). |
| The performer runs at the same moment | The act takes one row lock and no table lock. `_discover` holds only SHARE table locks on tables the act does not write (handoff.py:215-217), then the card lock (0127:770). There is no cycle. |
| The confirmation or the engine races the act | Both serialize on the card row; the order decides, and every outcome is lawful. |
| The session is interrupted | The act either committed or did not; the Holds re-read and the Ledger show which. |
| The approval is stale | Not applicable: no approval is involved. |
| A lost acknowledgment, then a retry | A second attempt is recorded (D-4). |

### 1.7 The holds read and the screen
- **`console/holds.py`:** `CardHolds` gains `sms_only: bool = False`, read by `release.sms_only(cur, …)` inside `read_holds`'s cursor block. The overlay field's comment is cured (1.8).
- **`web/src/console/Holds.tsx`**
  - `CardHolds` gains `sms_only?: boolean`, optional on the ride-back precedent (:147-152).
  - `OverlayRow` takes `smsOnly`.
  - **When `smsOnly`:** the meta sentence is W-1 at `engaged` and W-2 at `contact_attempted`. A `ReleaseAct` for the attempt is offered in both states: URL `/api/console/cards/${cardId}/contact-attempted`, words W-3 to W-7, reusing :293-349 with no new visual language. At `contact_attempted` the existing confirmation act is offered beside it.
  - **With no seat:** `<Unsigned act="record a contact attempt" />` (W-8).
  - **The mark "DRAFT, not locked"** is rendered once beside the new control (ruling 147; the precedent is `Ledger.tsx:355-363`). It adds no new CSS rule; the design door judges which existing class it wears.
  - **Web cards keep every incumbent sentence and act unchanged.** The default fixtures in `Holds.test.tsx` carry no `sms_only`, so :239-246, :317-329, :333-346 and :350-376 stay true.

### 1.8 Word cures (PR-140 (3), and the words this unit makes false)

**`triage/handoff.py`: comments only, no code**
- **The arm's doc (:846-850), A2.** "pass 5 pages the on-call human" becomes "pages the on-call human where a contact is configured, and marks it `unconfigured_contact` otherwise".
- **The `ponytail:` (:851-855), A2 plus this unit.**
  - "no product path changes a card's reports" becomes "no product path changes a report's channel or card". The content shredder changes a report's text: store/envelope.py:64.
  - "or moves an SMS-only card's overlay" becomes a dated line: since EM-1 a named human's recorded attempt moves it `engaged → contact_attempted`; pass 1 then takes the card, and the guard records the same manual reason under the card lock.
- **Pass 1's comment (:836-840).** Add one clause: a texted card a human attempted arrives here too.

**`triage/release.py`**
- **Module docstring.** A dated line: for a texted report, the first half is a named human's recorded attempt (`record_contact_attempt`).
- **The confirmation's refusal (:63-67), D-3.** Keep the prefix `the overlay is {state!r}, not 'contact_attempted' —` byte-identical; W1 leg 9 asserts it (test_overlay_release.py:421). Draft for the tail (W-12): "a handoff can be confirmed only after a contact attempt is recorded — the deflection rendered to the person, or, for a texted report, a named human's own recorded attempt (§5.8's order: engaged → contact_attempted → handoff_confirmed)".

**`api/console_api.py`**
- **`_OVERLAY_REFUSAL` (:1016-1023), D-3.** Keep "this card's emergency overlay is still live …" byte-identical through "`overlay_blocks_terminals` check)."; journey 1 asserts its prefix (:662). Change only the "The release is …" sentence (W-13).
- **The confirmation route's docstring (:1096-1109).** One dated line.
- **`HandoffIn`'s docstring.** One line.

**`console/holds.py`.** The overlay field's comment (:237-240). **`web/src/console/Holds.tsx`.** The header (:79-83) and `OverlayRow`'s doc (:351-356): a dated correction for texted cards.

**`store/fold.py` (:128-133).** A dated comment line: `contact_attempted` now also records a named human's own attempt, and is classed MIXED in the census. No code changes.

**`tests/test_overlay_release.py`: words only**
- **The section header (:232-240).** A2's "pages the on-call human" as above. "the card stays unclosable until the founder rules (FF-8)" becomes "until a named human records an attempt and a named human confirms (ruling 126)".
- **W1 leg 9's comment (:417).** "REFUSED until the founder rules (FF-8)" becomes "REFUSED until a named human records an attempt (ruling 126)".
- **W2's failure-mode sentence (:486-489), A3.** Drop "a web card that may still render" (W2 builds none) and point to W1 leg 5's web control and C-W3(d).

**`Holds.test.tsx`'s header (:18-20).** A dated line: `engaged` has a human act for a texted card.

**A7 is not a file of this unit.** It concerns commit bodies. The tree cites commit A only in `evidence/` (for example `evidence/doors/governed-0127-amendment-2-2026-09-30/PLAN-DOOR-4699-recheck.md:11`), which is history. Its cure is the records' dated line citing C (`7b44f85c` on the maker branch, `230abeb5` on main) beside A (`8f72e59d`; `8fc8167d` on main).

### 1.9 The store's admission, and A5
- **Admission.** None is owed. No 0127 guard covers this shape, and the fold records its declared human (0.3, measured).
- **A5.** This unit leaves it exactly as it is.
  - A forged staged deflection seal is still admitted and still widens nothing. The incumbent `test_legacy_false_sms_stage_cannot_become_web_predecessor` (test_governed_handoff.py:1818-1840) already witnesses that a forged web seal plus web contact on an SMS report reads `source_incompatible` with 0 attempts.
  - The measurement above repeats it on an attempted card.
  - Closing A5 with a store guard is a migration and a scope of its own (D-1, second recommendation).

### 1.10 Where EM-3's page facts attach
- **They attach to the episode and the page, which this unit never writes:**
  - the episode's `manual_required` INSERT and transition (0127:782, :903-923) and `seam_restored` (0127:924-941), the transfers of responsibility;
  - pass 5 (`_UNPAGED` / `_page_owed`, handoff.py:928-929, :1348-1374);
  - `spine.pages` with 0120's one-page-per-subject UNIQUE, which ruling 129 amends;
  - the page mirrors (0127:1501-1510, :1826-1843).
- **An attempt is not a transfer of responsibility** (ruling 129's are machine↔human). It must not page or resolve a page.
- **EM-3's count** of waiting emergencies keys on an unconfirmed episode or a live overlay, and the attempt leaves both. If EM-3 ever needs "a human has attempted", it reads the card's sealed `redirect.contact_attempted` rows with `variant='human_recorded'`. No column is owed from this unit.
- **One incumbent fact for EM-3's plan:** `_STALE` seals an emergency page stale even after the episode is confirmed (:931-933).

## §2 What the machine may not do
- **It never sends.**
  - No text to the person, no call and no page.
  - No governed ladder: the episode stays absorbing-manual, and 0 attempts and 0 receipts are measured.
  - The act writes one card row and one staging row. Nothing else.
- **It never seals.**
  - No `redirect.deflection_sealed`: nothing was shown to a texter (app.py:415-417's law).
  - No `redirect.handoff_confirmed`: the confirmation stays the only release.
  - No progress fact and no page fact.
- **It never decides.**
  - It does not manualize, bind, claim or restore an episode.
  - It does not acknowledge a page or choose a recipient.
  - It does not act on a web or mixed card.
- **It never claims.**
  - That the machine attempted anything: the actor is the named human.
  - That anyone was reached.
  - A time that is not the database's.
  - A result beyond the human's own words.
- **It refuses** (by class):
  - a card that is not texted-only;
  - a card whose hold is not live;
  - an invisible reason;
  - no session;
  - extra body keys;
  - a card this seat cannot see (flat 404).
- **What stays a named human's act:** the attempt itself, the confirmation, the page acknowledgment, the claim, and reaching the person (F-2).

## §3 What a person sees

**The texter (member or not)**
- **What happened.** They texted a danger word. They got the returned reply: `SMS_EMERGENCY_REDIRECT` + "Your report was received." (app.py:239-241). With no real wire, whether it was delivered is not known (app.py:276-281).
- **What this unit adds for them.** Nothing reaches them from the platform. If a human reaches them, it is by the human's own means (F-2).
- **Uncertain.** Whether anyone reached them, and whether they reached help.
- **Responsible.** The campus's named humans: the paged on-call human, the claimed owner if any, and the human who records.
- **Next.** Call 911 or campus safety, as the reply says, or text again, which makes a new card. There is no status door for a texter (J-1.interrupted RED; ruling 144's doors are MB-1 and MB-2).

**The operator and the on-call human**
- **The page** appears in the dispatcher lane (dispatch_read.py:49-55). It is unchanged; its words are EM-3's.
- **On the card's Holds panel** (ConsoleShell.tsx:939):
  - at `engaged`, W-1 and the attempt act;
  - after an attempt, W-2, the attempt act again, and the incumbent confirmation.
- **In the Ledger,** each attempt shows as raw `redirect.contact_attempted` with the human's handle (`event:redirect.contact_attempted` is `null`, lexicon.ts:263).
- **Uncertain.** Whether the person was reached. The attempt claims nothing.
- **Responsible.** The human who signs.
- **Next.** Attempt again, or confirm with how they know.

**The maintainer.** No new organ, count or seam. The performer's beat report is unchanged (drive.log:8: all counts 0).

**The verifier.** The route's export carries, in seal order, for the texted card:
- `report.received`, `handoff_progress(discovered)`, `page.sent`;
- each `redirect.contact_attempted` under `('human', <handle>)` with `{variant: human_recorded, by, reason}`;
- `redirect.handoff_confirmed` under the human, then `handoff_progress(human_confirmed)`;
- and no `redirect.deflection_sealed` for it.

The verifier cannot establish from these that the attempt happened as described, or when (only when it was recorded), or that anyone was reached. `verifier/EXPORT_FORMAT.md`'s governed paragraph (:568-588) gains one additive sentence naming the third shape (W-14).

**Every word, with its status.** None is seated; every draft is marked in source as "DRAFT — not seated" (SR-5, ruling 69) and goes to his weekly batch.

| id | Where | Draft |
|---|---|---|
| W-1 | Holds, `engaged`, texted | "This person reported by text. Nothing here can show them a page or reach them. A named human reaches them, then records the attempt below; the handoff can be confirmed after that." |
| W-2 | Holds, `contact_attempted`, texted | "A named human recorded an attempt to reach this person. A named human confirms the person reached the emergency channel — or records another attempt." |
| W-3 | the well | "What you did to reach the person, and what you found, in your words — not their number or name" |
| W-4 | the button | "Hold to record your attempt" |
| W-5 | small | "recorded" (rendered "recorded by {name} · reason required · sealed" by the incumbent chrome, :331) |
| W-6 | lead | "Your attempt is sealed in your name." |
| W-7 | meta | "your record of what you did — never a claim that anyone was reached; the emergency hold stays until a named human confirms the handoff" |
| W-8 | unsigned act | "record a contact attempt" |
| W-9 | 409, not texted | "this card holds a report that did not arrive by text; its contact attempt is the member surface's rendered deflection, not a recorded one" |
| W-10 | 409, state | "the overlay is {state!r}; a contact attempt can be recorded only while the emergency hold is live (engaged or contact_attempted)" |
| W-11 | 422 | "a contact attempt carries its reason — what you did to reach the person is the whole of what this records" |
| W-12 | release.py tail | see 1.8 |
| W-13 | `_OVERLAY_REFUSAL` tail | "The release is §5.8's order: the member surface's confirmed deflection — or, for a texted report, a named human's recorded attempt (POST /cards/{id}/contact-attempted) — advances it to contact_attempted, and a named human's POST /cards/{id}/handoff-confirmed — recording who confirmed the person reached the emergency channel, and why — releases the hold. Only then can the card close." |
| W-14 | EXPORT_FORMAT.md | "A human-recorded contact (`variant: human_recorded`, the founder's ruling 126) carries a card, a human actor, `by` and `reason`, no schema and no artifact reference; it records a named human's statement of their own attempt, never a delivery." |
| E-word | `event:redirect.contact_attempted` | "Contact attempted" — **not built**, stays `null` and raw. The Ledger's actor column says machine or human. Seating it moves design/console/DESIGN.md §11 A35 and `test_console_lexicon`'s row; that is his act. |
| mark | "DRAFT, not locked" | his phrase, verbatim (ruling 147) |

**Words W-9 to W-13 are operator refusal copy** (ruling 70's classes); the classifier's doors judge their class. **W-1 to W-8** are the operator words the program lists as his to seat (PROGRAM-PHASE-1.md:908, "The SMS distress operator word and the Holds sentence (S2) → EM-1").

**A failure mode no code closes.** An operator can type the texter's number or name into a reason, and it is then sealed and exported for ever. W-3 asks them not to. A machine filter would be a guess. This is inert on the fictional campus, and it goes to him through F-2.

## §4 The paths

**Files a maker may change (11)**

1. `packages/spine/triage/release.py` — `sms_only` and `record_contact_attempt` (new); the dated docstring line; W-12's tail.
2. `packages/spine/api/console_api.py`:
   - the import at :240;
   - the route after :1119;
   - one `HandoffIn` docstring line;
   - W-13;
   - the confirmation route's dated docstring line.
3. `packages/spine/console/holds.py` — `CardHolds.sms_only` and its read; the comment cure.
4. `web/src/console/Holds.tsx` — the type field, `OverlayRow`'s texted branch, the act, W-1 to W-8, the mark, and the comment cures. **A changed operator screen:** ruling 147's design door and mark apply.
5. `web/src/console/Holds.test.tsx` — H-1, H-2 and the header words (witness maker).
6. `packages/spine/triage/handoff.py` — comments only (1.8).
7. `packages/spine/store/fold.py` — one comment line.
8. `packages/spine/tests/test_overlay_release.py` — witness maker:
   - the new class (W-E1, W-I1);
   - W-E28 in `SmsDistressCardIsSeenByTheHumanOnCall`;
   - A4's control in W1 leg 12;
   - the words in 1.8.
9. `packages/spine/tests/test_human_act_actor.py` — the census. **An instrument change under ruling 64:** a register entry, an ordinary door, a bypass door and a revert path.
   - `HUMAN_ACTOR_SITES["triage/release.py"]` becomes `(2, ("redirect.handoff_confirmed", "redirect.contact_attempted"))`. The count is whatever the AST sweep measures, 2 as designed.
   - `MIXED_ACTOR_LITERALS` gains `"redirect.contact_attempted"`, with its argument: the machine halves are `app.py::deflection_rendered` (`system_job/member_web_surface`, ruling ④) and 0127's `eh_attempt_mirrors` (`system_job/emergency_handoff_worker`, contract 4650 §3); the human half is ruling 126.
   - It is not seated in `HUMAN_ACT_LITERALS`, because not every writer declares a human (fold.py:27-37's definition).
10. `ARCHITECTURE_MAP.md` — regenerated with `python3 tools/archmap.py > ARCHITECTURE_MAP.md` (tools/archmap.py:9).
11. `verifier/EXPORT_FORMAT.md` — one additive sentence (W-14). It is not bound and not sealed; `test_workorder.py:2344` reads it, and the sentence goes nowhere near its section.

**Migration: none.** No anchor moves.

**Instruments, and the lawful move for each**

| Instrument | Effect of this unit | Lawful move |
|---|---|---|
| `test_migrations` (ALWAYS 106 and RLS 64 at r17, :1730-1740; `ALLOWED_WEAKENINGS`, `KNOWN_WIDENINGS`, `GLOBAL_TABLES`) | untouched | none |
| `test_tenant_coherence` (governed FKs 53, internal RI 456) | untouched | none |
| `test_rls_probe` | untouched (no table) | none |
| `test_access_matrix` (surfaces 85) | untouched | none |
| `test_assignment_words` (canon's literal table) | untouched: no literal. Its canon leg is red on r17 by design and stays so, not this unit's | none |
| `test_console_lexicon` / DESIGN.md §11 | untouched: no new event word; `redirect.contact_attempted` stays `null` | none |
| `test_human_act_actor` | must move (tooth two reddens on release.py's second `"human"`) | ruling 64: register, bypass door, revert |
| `test_notice_templates` | untouched | none |
| `test_statespec` / `TRANSITIONS.generated.md` | untouched (0.5) | none |
| `test_living_loop` (bound; organ list) | untouched: no organ. Its helpers are only borrowed | none |
| `test_archmap` | the map regenerates | derived file, not an instrument change |
| `test_suite_integrity` | a new class and methods | none |
| `db/apply_harness.py` | untouched (no migration) | none |
| `test_capability_ledger` | untouched: rows move at landing by the hand (ruling 125) | none |
| `test_console_route_guard` | the new route is gated | none |
| `test_console_panel_sentences` | Holds.tsx is in `UNRULED_SURFACES` | none |
| `test_console_design` / `test_reason_visible` | the act reuses `ReleaseAct` and `hasVisibleCharacter`; no inline style; no new timer | none |
| Journey 1 (bound) | the prefix at :662 and `SESSIONLESS` stay true | must be run |
| Journey 2 (bound) | its vocabulary gains one word its campus never seals (no `redirect.*` on its cards) | run it; the bypass door confirms |

**No bound file changes.** No sealed path is listed. No canon file is listed; the canon cell is in §7.

## §5 The witnesses, red-first

The seconds use PROGRAM-PHASE-1.md:248's formula: 18 s per new DB class, 1 s per API test, 6 s per beat test, 30 s per process-CLI test. They are estimates, to be measured.

**The partition**
- `evals/statespec_shards.py::partition` (:268-282), imported read-only on r17, gave 153 modules with sizes `[26,26,26,25,25,25]`.
- `test_overlay_release` is in shard 5. No new module is proposed, so no module moves.

**1. W-E1 — the end-to-end witness**
- **Class:** new, `TextedEmergencyEndsByANamedHumansOwnAttempt`, in `test_overlay_release.py`, with its own DB (setUpClass as :275-279). It borrows `_sign_in`, `_authority` and `_skeptic` from `living.LivingLoop` (test_living_loop.py:696, :2491, :2597), and `_text` and `_engaged_card` from `SmsDistressCardIsSeenByTheHumanOnCall` (:281, :294).
- **Method:** `test_a_TEXTED_EMERGENCY_reaches_its_LAWFUL_END_by_a_HUMANS_OWN_ATTEMPT_then_the_CONFIRMATION_and_a_STRANGER_VERIFIES_IT`.
- **Failure mode:** a person who texts a danger word can never lawfully end, or ends by a record that claims more than happened: the machine named as the one who attempted, a deflection sealed that was never shown, the governed ladder sending on her card, or a confirmation without an attempt. Or the stranger's verifier cannot see who did what.
- **Construction:**
  - `gh.handoff_fixture(self)` (test_governed_handoff.py:130), on the seed campus;
  - `self.sign, _, ca_path = self._authority()`;
  - an on-call row as W1 writes it (:352-353);
  - `gh.cutc_ratify(self)` (:3252);
  - `path, fake = gh.cutc_fake(self)` (:3283);
  - a web control `_, web = gh.cutc_card(self)` (:3275);
  - `reply, sms = self._text("+15550151", "There is smoke in the fictional boathouse " + _label())`, with FIXTURE checks that `emergency_redirect` is True and the overlay is `engaged`.
- **Legs:**
  1. `gh.cutc_beat(self, fake, "fictional-em1", sign=self.sign)` (:3384) → `errors == {}`. The texted episode (`gh.cutc_episode`, :3304) is `manual_required/no_compatible_predecessor/discovery_only`. **Positive control:** the web control's `gh.cutc_attempts` (:3315) holds exactly one attempt, observed and accepted.
  2. `gh.handoff_login(self)` (:149). `handoff-confirmed` on `sms` → 409, and the detail contains "the overlay is 'engaged'".
  3. **The attempt:** POST `/api/console/cards/{sms}/contact-attempted` with `{"reason": R1}` → **200**.
  4. GET holds → `overlay == "contact_attempted"`, `sms_only is True`.
  5. Beat 2, same kwargs. Then:
     - the texted episode's `(phase, manual_reason, revision)` equals leg 1's;
     - `GET …/emergency-handoff` → eligibility `no_compatible_predecessor`;
     - `gh.cutc_attempts(self, sms) == []`;
     - `[r["request"]["attempt_id"] for r in gh.cutc_store(path, T)[0]]` equals the web control's one attempt id and contains none of the texted episode's `attempt_ids` (receipt shape: handoff_fake.py:273, :332);
     - no `redirect.deflection_sealed` is staged for `sms`.
  6. A second attempt `{"reason": R2}` → 200; the overlay is still `contact_attempted`.
  7. `handoff-confirmed` with `gh.CUTC_CONFIRM` (:3229) → 200.
  8. Beat 3 → the texted episode is `human_confirmed`; `gh.cutc_operations(self, sms) == ["discovered","human_confirmed"]` (:3332).
  9. `events = self._skeptic(sms, ca_path)` (GREEN, head pinned). The chain for `sms` is `["report.received","redirect.handoff_progress","page.sent","redirect.contact_attempted","redirect.contact_attempted","redirect.handoff_confirmed","redirect.handoff_progress"]`. Each attempt is `("human","dean-rivera")` with payload `== {"variant":"human_recorded","by":"dean-rivera","reason":R1|R2}`. The confirmation is `("human","dean-rivera")`.
- **The surfaces its assertions read:** the webhook reply, the console routes, the store rows, the fake's store, and the published verifier's verdict on the route-served export in its own process.
- **First assertion expected to fail before the build:** leg 3's `assertEqual(status_code, 200)`.
  - Without the route, it answers 404 where `web/dist` is absent. It answers 405 where `web/dist` exists, because `mount_console` (app.py:1625, mounted only when the build exists, :1660-1661) registers a GET-only catch-all that matches the path.
  - Legs 1-2 are W1's legs 5 and 9 and A4's control, all green at the base: door 4695 drove the same construction.
  - The texts R1 and R2 must be fictional and contain no digits or number.
- **σ (primary):** delete `record_contact_attempt`'s `UPDATE spine.cards SET overlay='contact_attempted' … AND overlay='engaged'`. Leg 4 goes red (`'engaged' != 'contact_attempted'`).
- **σ2 (mandatory):** drop `"_actor"` from the payload. The fold seals `('system_job','unattributed')` and leg 9 goes red.
- **What makes it finite:** no sleep, no clock override, no trigger disablement, no `session_replication_role`, no skip. The one wait is the verifier subprocess's `timeout=600` (test_living_loop.py:2627).
- **Seconds:** about 18 (the class DB) + 30 (the CLI) + 18 (three beats) ≈ **+66 s**, to be measured.

**2. W-I1 — the act's predicate and edges** (same class)
- **Method:** `test_ONLY_a_TEXTED_card_whose_hold_is_LIVE_takes_a_HUMANS_ATTEMPT`.
- **Failure mode:** the act records a contact attempt where ruling 126 does not reach — a web card (the queued-web half is behind a hold), a mixed card, a report-less card, a card with no live hold, or a released hold. Or it seals an invisible reason. Or it answers a card this seat cannot see.
- **Construction:** `gh.handoff_isolated_store_fixture(self)` (:796), with these cards:
  - (a) a texted danger word through the webhook;
  - (b) `_engaged_card("member_sms","member_web")`;
  - (c) `_engaged_card()`;
  - (d) a web danger report, never rendered;
  - (e) an ordinary text, with a FIXTURE check that its overlay is `none`.
  - Then `gh.handoff_login`.
- **Legs:**
  1. (a) → 200 and `contact_attempted`.
  2. (b), (c), (d) → 409; (e) → 409 with `'none'` in the detail.
  3. (a) with `"​"` → 422.
  4. A random UUID → 404, detail `== _FLAT_MISS`.
  5. Confirm (a) → 200; then an attempt on (a) → 409 naming `'handoff_confirmed'`.
  - After every refusal, that card's overlay and its count of staged `redirect.contact_attempted` are unchanged.
- **First failure before the build:** leg 1's status (404 or 405).
- **σ:**
  - σ1: drop `sms_only`'s `NOT EXISTS(… <> 'member_sms')` → (b) answers 200.
  - σ2: drop its `EXISTS(…)` → (c) answers 200.
  - σ3: drop the overlay-state check → (e) answers 200.
  - σ4: drop the route's visible-reason belt → leg 3 answers 409.
- **Seconds:** about +5 s.

**3. W-E28 — the arm's oldest-first order** (residual E-28; PR-140 (2)). Green at birth, with its mandatory σ.
- **Where:** `SmsDistressCardIsSeenByTheHumanOnCall`.
- **Method:** `test_the_OLDEST_texted_danger_is_TAKEN_FIRST_when_more_than_a_batch_wait`.
- **Failure mode:** in a backlog of more than 20 (a deploy, a worker outage), pass 1b pages the newest texters first, and the person who waited longest waits one or more beats more.
- **Construction:** an isolated campus; 21 `_engaged_card("member_sms")`, one autocommit INSERT each; a FIXTURE check that `created_at` is strictly increasing in insertion order; `gh.cutc_beat(self, None, "fictional-sms-e28")`.
- **Assertion:** `self._taken() == set(cards[:20])`.
- **σ d4:** `ORDER BY c.created_at,c.card_id` → `ORDER BY c.created_at DESC,c.card_id` at handoff.py:866 → red.
- **S2, measured by the maker:** d4 run against `test_journey_1_member_reports`, `test_living_loop`, `test_terminal_organ` and `test_governed_handoff.GovernedHandoffCutCDiscoveryAndLadder`. All four are expected to stay green. That is a prediction, not a measurement.
- **Seconds:** about +6 s.

**4. W1 leg 12 — A4's positive control** (PR-140 (4))
- Inside `with gh.cutc_on(self, other):`, after `gh.cutc_fake`, add `_, web = gh.cutc_card(self)`.
- After the beat:
  - `gh.cutc_attempts(self, web)` holds one attempt, observed and accepted;
  - replace `self.assertEqual(gh.cutc_store(path, other), ([], {}))` with: the receipts are exactly the web control's attempt id, and none of the texted episode's `attempt_ids`.
- Green at birth: door 4695 §6 drove this construction.
- **Seconds:** about +2 s.

**5. H-1 and H-2** (`Holds.test.tsx`, vitest; outside the oracle's shards)
- **H-1 failure mode:** at a texted card's live hold the screen offers no act and says the member surface will record the attempt (S2), or it offers the confirmation the store would refuse.
- **H-1 construction and assertions:**
  - `withActs(SEAT, [{}, 200], {...holds({...CLEAR, overlay: 'engaged'}), sms_only: true} as CardHolds)`.
  - The type assertion keeps commit A type-clean under `tsc -b`, which includes `src/**` (web/tsconfig.json; `build` is `tsc -b && vite build`).
  - `holdFor(container, 'record your attempt')`.
  - A full hold POSTs to `/api/console/cards/${CARD}/contact-attempted` with the body exactly `{reason}` and no handle.
  - No `.signhold` includes "confirm the handoff".
  - The text does not contain "member surface records the attempt".
  - `queryAllByText('DRAFT, not locked').length === 1`.
- **H-2:** the same at `contact_attempted`. Both acts are present, and the text does not contain "the deflection was rendered".
- **First failure before the build:** `holdFor`'s `expect(btn).toBeTruthy()` (Holds.test.tsx:120).
- **σ:** remove `OverlayRow`'s texted branch → both red.

**6. The census commit's own σ** (the bypass door drives it). Remove `"redirect.contact_attempted"` from `MIXED_ACTOR_LITERALS`, or revert the release.py count. Tooth two reddens, naming `triage/release.py`.

**Total estimate for shard 5:** about +79 s on `test_overlay_release`, which door 4695 measured at 34.2 s (≈ 66 + 5 + 6 + 2).

## §6 Decisions for the orchestrator

**D-1. A store guard?**
- *Evidence:* nothing refuses today (0.3, measured). The release it would guard is the confirmation, which 0127 already guards (:942-956). A forged attempt only makes the confirmation available, and the confirmation stays a named human's act.
- **First:** no migration.
- **Second:** a new trigger function plus one `ENABLE ALWAYS` trigger on `spine.event_staging`, refusing a `human_recorded` stage whose `_actor` is not a human with a visible ref equal to `by`, or whose card is not texted-only, or whose card is not at `contact_attempted`. It closes A5 as well only if widened to `redirect.deflection_sealed`. Cost: `01NN`; the ALWAYS anchor 106→107 at r17 (re-measure at its queue position); a register entry and a bypass door; a slot in the queue.

**D-2. Lane M or lane S.**
- **First: lane M on main, per PR-180 (1).** There is no migration and no unlanded dependency, so the texter's lawful end does not wait on his ratification of the pair's canon texts.
  - Main's anchors: console_api.py `_OVERLAY_REFUSAL` :1000, `HandoffIn` :1039, the confirmation route :1081, the discharge route :1424; holds.py `CardHolds` :202 (overlay :215), `read_holds` :234, the return :285; Holds.tsx `CardHolds` :126, `RELEASABLE_OVERLAY` :164, `Unsigned` :264, `ReleaseAct` :278, `OverlayRow` :342, the call :660; test_human_act_actor.py :163 and :271 (the same as r17).
  - Cost: the pair, on r17, rebases over two small textual conflicts: holds.py's field list and return (the pair's :255-260, :315-318) and Holds.tsx's `CardHolds` type (the pair's :126-152). Its landing door reads those two commits again.
- **Second: r17, as briefed, landing with the pair.** No rebase of doored work, but EM-1 waits on his ratification.
- **Either way,** it can be built beside the queue's migration unit (IF-2 and IF-6 share no file with it) and beside EM-2.

**D-3. The word cures to the incumbent confirmation's sentences** (W-12, W-13, the docstrings).
- **First:** make them in this unit, keeping the two asserted prefixes byte-identical. They become false or misleading for a texted card.
- **Second:** leave them and disclose them.

**D-4. Idempotency.**
- **First:** none, on the siblings' precedent (`handoff-confirmed`, the discharge). The hold-to-sign ceremony and the `sending` guard (Holds.tsx:302) prevent double commits. A lost-acknowledgment retry records a duplicate the Ledger shows under the same name.
- **Second:** a `request_id` in the body, checked under the card lock. No migration.

**D-5. A race witness for two humans at once.**
- **First:** none. The card lock is `deflection_rendered`'s pattern.
- **Second:** a two-thread witness with the races module's hold apparatus. σ: drop `FOR UPDATE` → a real attempt is refused. About +20 s.

**D-6. A synthetic-campus gate.**
- **First:** none, matching the incumbent confirmation. The act sends nothing.
- **Second:** refuse on `spine.tenants.synthetic IS NOT TRUE`, like the enclosure.

**D-7. Where E-28's witness goes.**
- **First:** a new method (it does not edit W3).
- **Second:** one assertion added to W3 after beat 1.

**D-8. The holds field.**
- **First:** `sms_only: bool`.
- **Second:** `human_attempts: [{by, recorded_at}]`, for shift handover. The Ledger already shows each attempt.

**D-9. Where the end-to-end witness goes.**
- **First:** a new class with its own DB, for isolation from W1's seed-campus assertions (W1 :376 "names EXACTLY the SMS card"; the on-call row W1 inserts).
- **Second:** extend W1 after leg 9. This saves about 18 s, but W1's name then claims half the story.

## §7 Forks for the founder

**F-1. Equal protection** (told to him with 126, not ruled)
- **The ruling:** "for a texter the human makes the attempt, because the machine cannot lawfully claim one" (RULINGS_2026-09-30.md:39). The hand's reading: "the destination is equal protection … on the evidence of a carrier's delivery receipt" (:41).
- **What a carrier's delivery receipt establishes.** Canon §5.6a, SMS row: gateway-accepted = "carrier DLR `delivered` (carrier-asserted; handset-level only where available)"; confirmed-read = "**never**"; "DLR fidelity varies by carrier — measured empirically at pilot" (ARCHITECTURE.md:843). So at most it establishes that the carrier asserts the redirect reply reached the destination network, and sometimes the handset.
- **What it does not establish:**
  - that anyone read it;
  - that the number is the person in danger (in the sandbox "anything that can reach this port can claim any From number", app.py:276-281);
  - timeliness.
- **Its weight.** That is about the evidentiary weight of the web's own trigger: "Source compatibility does not authenticate its caller or prove that a person viewed guidance" (app.py:421-423).
- **What it would take:**
  - a real SMS wire with delivery-receipt ingestion (AD-1/AD-2, his activation under ruling 138);
  - the reply sent through the seam and correlated to the card;
  - a new machine contact variant (his vocabulary);
  - widening 0127's source-bound eligibility (`eh_predecessor`, a CREATE OR REPLACE of its functions) and amending contract §1, "`engaged`-only cards … never newly eligible sends" (contract :15);
  - SEC-5's issuance limit (EM-4), because an open inbound door would trigger governed sends.
- **Alternatives:**
  - (a) Equal protection on a DLR, as above.
  - (b) Start the safety-desk ladder from the texted hold itself, with no person-facing claim. 0127's epoch requires `overlay='contact_attempted'` (0127:456), so it needs an amendment and changes the order ruling 126 kept.
  - (c) Keep the human path for texters permanently.
- **First recommendation: (a), as the destination, sequenced after AD-1/AD-2 and EM-4,** as its own planned unit with a migration and a contract amendment. The human path stays beside it, both leading to the same confirmation.
- **Second recommendation: (c).** The texter's protection is then the page (EM-3) and the reserved-word hold (EM-2).
- **Built without waiting:** all of EM-1; AD-1/AD-2 to their seams. Nothing of (a).

**F-2. How a named human reaches the texter**
- *Evidence:*
  - The reporter shield keeps the number from every console role (queue.py:13-27).
  - The one console surface that shows it is the Ledger's `report.received` `actor_ref` (ledger.py:124/250, Ledger.tsx:198). That is a recorded gap (A6 → G-A16-c, PR-140 (6)), not a lawful reveal.
  - The ruling's example, "(a call-back, say)", therefore has no lawful channel in the platform today.
- **Options:**
  - (i) Record-only. The human reaches the person by the campus's own means (W-1 says so without promising a channel).
  - (ii) A named, reasoned, sealed reveal of the texter's number to an operator, only for a live texted hold. That is a person-data widening under AC-16, with a new access fact, which is vocabulary.
  - (iii) A masked call bridge through the provider: a real wire, his activation.
- **First:** (ii), as its own unit after his word, because a call-back is the ruling's own example.
- **Second:** (i), permanently.
- **Built without waiting:** EM-1 as (i). Nothing relies on the Ledger gap.

**The canon cell (draft, for ratification by digest; ruling 95).** In §5.8, after "`engaged → contact_attempted(n)` ⟲ retry on a Registry-seeded cadence" (ARCHITECTURE.md:1379), add: *"— for a report that arrived by text, which no surface can show a deflection, the first `contact_attempted` is a named human's own recorded attempt (`redirect.contact_attempted{variant: human_recorded, by, reason}`, sealed with that human as actor and carrying no artifact reference, because no governed send occurred), and each repeated attempt is sealed the same way (the founder's ruling 126)"*.
- It also reads :1357's "every `redirect.contact_attempted` seals its reference" as the governed class's sends. The web render's incumbent fact already carries none.
- The build does not wait on it: no literal is added, and ruling 126 is his word.

**Words to seat:** W-1 to W-8 and the E-word (§3).
**Provisional numbers:** none.
**Holds (ruling 124):** none needed. The queued-web half of G-A4-a stays behind "queued render/drain".

## §8 The cut

**Order:** 0 → 1 → 2 → 3. Unit 1's files belong to the witness maker; unit 2's files belong to the builder.

**0. A plan door** reads this plan.

**1. U-W, a witness maker who is not the builder: commit A on the chosen base**
- **Files:** `test_overlay_release.py` (W-E1, W-I1, W-E28, A4's leg, the words) and `Holds.test.tsx` (H-1, H-2, the header).
- **Done, as evidence:**
  - `env SPINE_TEST_WORKER=<id> python3 -B -m unittest -v packages.spine.tests.test_overlay_release.TextedEmergencyEndsByANamedHumansOwnAttempt` prints `FAILED (failures=2)`: W-E1 at leg 3 (`404 != 200` or `405 != 200`), W-I1 at leg 1.
  - `…SmsDistressCardIsSeenByTheHumanOnCall` prints `OK` (4 tests), with W-E28 and A4 green.
  - W-E28 under σ d4: red, then reverted. d4's S2 runs are logged.
  - `npm --prefix web test` → exactly H-1 and H-2 failed, at `holdFor`.
  - `npm --prefix web run build` → exit 0.

**2. U-B, the builder**
- **Commit B:** release.py, console_api.py, holds.py, Holds.tsx, handoff.py, fold.py and EXPORT_FORMAT.md, carrying the draft marks.
- **Commit C:** the census (test_human_act_actor.py).
- **Commit D:** `ARCHITECTURE_MAP.md` regenerated.
- **Done, as evidence** (each `OK`, with its `Ran N tests in S` line):
  - the new class; `test_overlay_release` whole;
  - `test_human_act_actor`; `test_journey_1_member_reports`; `test_journey_2_operator_accepts`; `test_living_loop`;
  - `test_governed_handoff`; `test_governed_handoff_races`;
  - `test_console_holds`; `test_console_route_guard`; `test_console_design`; `test_console_panel_sentences`; `test_console_lexicon`; `test_reason_visible`;
  - `test_statespec`; `test_suite_integrity`; `test_triage_exits`; `test_deflection_channel`; `test_sms_inbound`; `test_sms_help`; `test_terminal_organ`; `test_fictional_register`; `test_workorder`.
  - `python3 -B tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
  - `npm --prefix web test` and `npm --prefix web run build` pass.
  - σ, σ2, σ1-σ4 and H's σ are each red, then reverted, with the diffs kept.
  - On r17, `test_assignment_words`' canon leg is named as red by design.

**3. The doors**
- An ordinary door over A-D.
- A bypass door over C only, charged with "does this bind unreviewed bytes or weaken the instrument?". It runs journey 2 and C's σ.
- A design door over Holds.tsx's changed control (ruling 147), checking that it is derived from `design/console/DESIGN.md`, invents no visual language and carries the mark.

**The hand's part:** the register entry for C; the digest items (W-words, the canon cell, F-1, F-2); moving G-A4-a (SMS half) and J-1.distress on landing (ruling 125); E\*'s dated append for W-E1.

**Beside and after**
- It runs beside the queue's migration unit and EM-2.
- It runs before EM-3 (the handoff.py comment region, :836-866).
- It runs with no other unit that owns Holds.tsx or holds.py.

## §9 What I could not establish
- **The export with a governed web control beside the texted card.** Whether the published verifier is GREEN over a seed-campus export carrying both is not measured. If it is not, move W-E1's web control to a second campus through `gh.cutc_on`, as W1 leg 12 does.
- **`beat(adapter=fake, sign=…)` together.** The signature allows it (worker.py:1694-1698), but no incumbent test I read passes both in one beat.
- **The seconds** in §5 are formula estimates. The CI factor is unknown (PROGRAM-PHASE-1.md:854).
- **d4 against the whole E\* set** (200 tests, TESTING_DOCTRINE §8.9) was not run. The maker runs the subset named in §5.
- **The exact 404-or-405** before the build depends on whether `web/dist` exists in the run.
- **Whether `Dispatch.tsx` links a page to its card's Holds panel** was not read.
- **Ruling 70's classifier doors** for operator copy: their mechanics were read in the ruling's words only.
- **The Holds sentence sheet** (`sheets/HOLDS_LANE_SENTENCES_FOR_RATIFICATION.md`) is walled and was not opened.
- **The race interleavings** of D-5 were argued from the locks, not driven.

## Closure
- The scratch worktree `<S>/4728/wt` was removed with `git -C "<W2>" worktree remove --force`, exit 0. `worktree list` shows 0 entries under `scratchpad/4728`.
- The container `spine-intake-test-pg-4728` is gone: `docker ps -a --filter name=spine-intake-test-pg-4728 -q | wc -l` printed 0.
- I touched no other agent's container, W2's worktree or C.
- What I wrote: `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4728/drive.py` and `…/4728/drive.log`. Nothing else.
- No walled path was opened.
