*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the investigator's hand-back message: the harness's standing instruction to sub-agents refuses a report file, and the investigator did not route around that. The harness indents every line of a hand-back by two spaces; that indentation is removed here and nothing else is changed.*

# PLAN, INVESTIGATOR 4683: a person who texts a danger word is seen by the human on call
PR-126 (4); ledger rows G-A4-a (SMS half), J-1.distress, AC-4. Report-only. Nothing was edited, no container was started, no database test was run.

## Basis
- **W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`)
- `git rev-parse HEAD` = `9887e5b5f7db25fbf9efd8c1d5be397813971d72`. That is the expected tip; it has not moved.
- `git rev-list --count origin/main..HEAD` = **137**, the brief's figure.
- The local `main` ref is stale at `cc207fd5`. The same count against it prints 302, so `origin/main` (`ac26388c`) is the right frame.
- **Cut C** was read only as `git show 2360c01182caf70b08b7f98855fc0b6a2a4f0f72:<path>`.
- It is not an ancestor of W2 HEAD (`merge-base --is-ancestor` exit 1).
- `git log --oneline HEAD..2360c011` lists 6 commits: 56e24dfe, 95cbe78f, 56bd1484, 419912b4, d683da3f, 2360c011.
- `git diff --stat HEAD 2360c011` touches six files: ARCHITECTURE_MAP.md, design/console/DESIGN.md, test_governed_handoff_races.py, test_living_loop.py, triage/handoff.py, worker.py.
- `diff -q` against W2 is silent for `paging.py` and for `test_governed_handoff.py`, so both are byte-identical at Cut C.
- The map commit 276fde73 (checkpoint 2) was not read.
- **The cure is unjudged. Every Cut C anchor below is at 2360c011.** If the re-judgment changes `sweep`, re-anchor §1 and §4.
- **Records checkout C** at `7edaf192377837d1bfe63608a97ef3d81270d344`. Read:
- PRESUMED_RULINGS PR-125 and PR-126, whole.
- HANDOFF-2026-09-29-cut-c-performer.md, whole.
- Contract 4650, whole.
- INV-4681 REPORT: Parts 3 and 4, and D13, which is what I lean on.
- Plan v2: `scratchpad/4656/C-PLAN-v2.md:215-232`.
- **Read in W2**:
- THE_HANDOFF §8 with its 8.8 index, and §3.11–3.12.
- TESTING_DOCTRINE, whole.
- STANDING_AUTHORITY: headings and ruling 20.
- ARCHITECTURE: §5.8 (:1345-1400), :200-218, §8.1.
- CAPABILITY_LEDGER rows :140, :165, :166, :227.
- SEATED_SENTENCES, whole.
- `tools/archmap.py:131-162`, for what the map records.
- **Effort**: run as my agent definition sets it. The brief says that is extra-high; the founder asked for high. I cannot observe the setting myself.
- **Walls**: no walled path was opened. `sheets/HOLDS_LANE_SENTENCES_FOR_RATIFICATION.md` is cited by path only (from `web/src/console/Holds.tsx:88`); I did not open it.

## §0 What exists

### 0.1 What happens today when a fictional person texts a danger word (Q1)
Everything here is in W2 and unchanged by Cut C.
1. **The webhook: `api/app.py::sms_inbound:706`.** "A member texts the campus number; the message walks THE SAME damped intake path as the web form" (:707-709).
 - `SmsInboundIn` (:272) carries exactly `from_number` and `body` (:284-285). **There is no carrier timestamp.**
 - It submits with `source_channel=SMS_CHANNEL`, which is `"member_sms"` (:228, :789).
 - `reporter_ref` is the From number (:790).
 - The tier is `_witnessed_tier()` = `"unverified"` (:130-142).
2. **Intake: `intake/damper.py::submit_report:739`.** "The damped intake door. Returns a disposition — NEVER a refusal." (:743)
 - `ADMISSION = {"unverified_per_window": 20, "window_seconds": 60}` (:84-87).
 - It counts per tenant × channel (`_ADMISSION_COUNT_SQL` :484-488).
3. **The card: `intake/intake.py::intake_report:36`.** `overlay = "engaged" if hit else "none"` (:113).
 - The card, the report and `report.received` are written in one transaction (:145-176).
 - Every report gets a new card. Outside tests and `db/apply_harness.py`, the only product writer of `spine.reports` is intake.py:163 (`git grep "INSERT INTO spine.reports"`).
 - No product code moves a report to another card.
4. **The reply.** When the tripwire fires it is `SMS_EMERGENCY_REDIRECT + " " + received` (:823-824). "Nothing here SENDS: the reply is returned text; the outbound seam carries it at the wire gate." (:729-730)
5. **The render route refuses every non-web report.** `deflection_rendered:413`: "Only reports created by member_web intake are compatible with this incumbent callback." (:420-421)
 - The refusal is `if source_channel != MEMBER_WEB_CHANNEL: raise HTTPException(409, …)` (:443-446).
 - It is the only product writer of a `redirect.contact_attempted` stage with `surface: member_web` (:506-514; `git grep` finds no other).
 - It is also the only product path that moves an overlay off `engaged` (:500-504). `release.py:52-56` only moves cards already at `contact_attempted`. No `commit_action` caller passes an overlay action (callers listed by grep).
6. **The hold.** 0003's `overlay_blocks_terminals` (:69-71) forbids every terminal while the overlay is `engaged` or `contact_attempted`. An SMS tripwire card is therefore `engaged` forever and can never terminate.
7. **Reserved words are out of this unit's reach.** `SMS_EMERGENCY_KEYWORDS = ("EMERGENCY", "911", "URGENT", "SOS")` (:269) only sets `forced_redirect` (:766), which shapes the reply. `tripwire.py` contains none of the four (grep, case-insensitive). So a bare "SOS" produces an `overlay='none'` card. See §7-S3.

### 0.2 Every operator surface today, and whether any human is told (Q1)
| surface | what it says about the SMS card |
|---|---|
| `GET /api/console/queue` (app.py:566; session-less by declared posture) | A row with `overlay: engaged`, `source_channel: member_sms`, `intake_priority: tripwire_lexicon`, ranked first. Journey 1 asserts this: test_journey_1_member_reports.py:537-538. |
| `GET /api/console/cards/{id}/holds` (console_api.py:1387) and `web/src/console/Holds.tsx` | "emergency overlay · the hold is live", then: "the deflection has not been rendered to the person yet. Nothing here can confirm a handoff that has not been attempted; this row will offer its act once the member surface records the attempt." (Holds.tsx:365-368). **The last clause is false for an SMS card: the member surface never records it.** See §7-S2. |
| `GET /api/console/cards/{id}/emergency-handoff` (W2 handoff.py:704-723) | `overlay: engaged`, `episode: null`, `eligibility: no_compatible_predecessor`. The `else` branch at :720-721 answers this for every non-`contact_attempted` overlay. |
| `GET /api/console/emergency-handoffs` (:3537) | No item for the card. |
| `GET /api/console/stale` (:1310) | After 240 minutes in a pre-track base, a `card_waiting_<base>` task. The bases are `escalation.py:114-115`; the 240 is 0115:152, ratified at 0118:30-37. |
| `GET /api/console/escalations` (:622) | Restore-reach tasks only, so nothing for this card. |
| pages | No emergency page, because there is no episode. The incumbent page organ pages open escalation tasks **only after hours** (paging.py, window gate before arms 1–2). |

**No human is told by push that a person in danger texted.** The only push that can ever reach this card is the generic waiting-card page: at least 240 minutes late, after hours only, and only while the card sits in a pre-track base.

Where understanding is configured, the card may also be routed and drafted as ordinary work beneath the overlay. Journey 1's BEAT 1 routes ③'s SMS card to DESK and drafts for it (test_journey_1:474-483). That is ordinary routing, not the emergency handoff.

### 0.3 The store: the SMS card's source status and the episode the guard derives (Q2)
**The source status is `no_compatible_predecessor`.**
- `spine.eh_predecessor` (0127:370) builds `first_source` with `'status','no_compatible_predecessor'` and `origin_at` NULL (:377-378).
- It counts `redirect.contact_attempted` stages with `surface='member_web'` (:376-377), then `IF count_stage=0 THEN RETURN first_source; END IF;` (:380).
- An SMS card has no such stage (0.1 item 5).
- One exception, historical and fixture-only: a card that carries a legacy false member_web stage for an SMS report yields `source_incompatible`, because `eh_predecessor_stage` requires `r.source_channel='member_web'` (:333-337).

**The episode the guard derives on INSERT.** `eh_episode_guard` (:759), INSERT branch from `IF TG_OP='INSERT' THEN` (:768):
- `NEW.origin_at:=coalesce((src->>'origin_at')::timestamptz,moment);` (:776), where `moment:=clock_timestamp()` (:762).
- `NEW.origin_basis:=CASE WHEN src->>'origin_at' IS NULL THEN 'discovery_only' ELSE 'callback_stage' END;` (:777)
- `NEW.first_due_at:=CASE WHEN NEW.origin_basis='callback_stage' THEN NEW.origin_at+interval '60 seconds' END;` (:778)
- `NEW.phase:='manual_required';NEW.manual_reason:=src->>'status';` (:780)
- An artifact and owner are bound only inside `IF src->>'status'='eligible'` (:782-798).
- `next_due_at` is NULL (:799). `page_status='not_due'` and `revision=1` (:801-802). The operation is `discovered` with `{origin_basis}` (:803).

So for an SMS card the episode is:

| field | value |
|---|---|
| phase | `manual_required` |
| reason | `no_compatible_predecessor` |
| origin_at | the INSERT's `clock_timestamp()` |
| origin_basis | `discovery_only` |
| first_due_at | NULL |
| owner | NULL, read as `owner_status: unassigned` (handoff.py `_episode`) |
| artifact | NULL |
| predecessor | NULL |

The constraints admit this row:
- `eh_episode_shape` (:173-178): `discovery_only` with `first_due_at IS NULL`, and the reason is in the list.
- `eh_progress_shape` (:1542) admits a null predecessor (:1562-1566), this reason code, and `discovered` with data `{origin_basis}` (:1570).

The episode is **absorbing**:
- manual→manual is refused unless the old reason is `adapter_missing` or `backend_unavailable` (:900-903).
- manual→queued or awaiting is allowed only from those two reasons (:921-924).
- An origin correction needs an `eh_predecessor` origin (:845), which a card with no web report never has.
- `deadline_missed` needs `first_due_at` (:956).

**Established: no migration is needed.** I established this by reading. The same `count_stage=0` INSERT path is exercised today by `GovernedHandoffCutBOrigin::test_later_visible_earlier_transaction_stage_corrects_origin_once` (test_governed_handoff.py:1769). It inserts an episode on an engaged web card before its render and asserts `discovery_only` and `first_due_at` None (:1780-1781). I read that test; I did not run it.

**Is the reason truthful?** Yes, but it does not distinguish. It says, truly, that no compatible predecessor exists. It does not say "a person texted; no page was ever shown." The same code is what the card read gives an unrendered web card. The distinguishing fact is the report's `source_channel`, which the queue row shows. Contract 4650 names this case "`engaged`-only" (§1 :13, :43), and its word for it is this reason.

A more specific word would change the CHECK list (0127:177), `eh_progress_shape` (:1567-1570) and the contract vocabulary. That is 0091's "minting vocabulary is a founder act" caution, which PR-81 preserved, so it belongs inside FF-8 (§7). **What is built meanwhile:** `no_compatible_predecessor`.

### 0.4 The performer at 2360c011
- **`_UNDISCOVERED`** (handoff.py:837-842) nominates only `c.overlay='contact_attempted'`. The comment above it reads "`engaged`-only cards are Contract §1's visible exclusions" (:835-836).
- **The reason, plan v2:224, verified:** "a discovered `engaged` card would be absorbed as `no_compatible_predecessor` before its deflection renders."
- **`_discover`** (:985): "one card per transaction; the guard derives origin, basis, slots, phase, artifact and owner … No lookup, no accept." It inserts `ON CONFLICT (tenant_id,card_id) DO NOTHING` under `_pre`.
- **Pass 1 loop:** :1493-1494. It is `_isolated(…, label="card_id", classify=False)`.
- **`sweep`** refuses a non-synthetic tenant before any nomination (`_fictional` :1487).
- **Pass 5 pages, window-blind.**
- `_PAGE_OWED` (:904-905): `h.page_id IS NULL AND h.phase<>'human_confirmed' AND (h.phase='manual_required' OR h.first_due_at<clock_timestamp())`.
- `_UNPAGED` (:910-911) is unbounded, per its ponytail comment.
- `_page_owed` (:1326) calls paging's `_page` under `_pre` and `_rows`. Without an on-call contact it sets `unconfigured_contact`.
- **Pass 2a/2b/3/4 never nominate an SMS episode:**
- `_INVALID` (:822-825) takes live phases or the two recoverable reasons.
- `_BINDABLE` needs `waiting_proof`.
- `_LATE` needs `first_due_at`.
- `_EARLIER` is NULL.
- `_DUE` (:894-902) takes `queued` or `awaiting_human` only.
- **Worker** (2360c011): `organ("emergency_handoff", …)` runs first and ungated (worker.py:1714-1716). A window-gated organ with no seam returns `{"unconfigured": …}`, not an error (:1685-1687).

### 0.5 The human acts (the facts behind Q6)
- **Claim.** `claim_handoff` (Cut C handoff.py:743) takes unassigned or disabled-owner episodes; the phase need not be confirmed. The guard's `owner_claimed` branch (0127:853-868) needs the old owner inactive and the new owner equal to the session actor. **An SMS episode can be claimed.**
- **Page acknowledgement.** `paging.acknowledge_page` (:297) sets `acked_at` and `acked_by` by CAS and stages `page.acknowledged` as a human act. The mirror (0127:1471ff) sets the episode's `page_status` to `acknowledged_seam`.
- **Confirmation.**
- `POST /cards/{id}/handoff-confirmed` (console_api.py:1081) calls `release.confirm_handoff` (:34). Its CAS is `…SET overlay = 'handoff_confirmed' … AND overlay = 'contact_attempted'` (:52-56).
- The refusal: "the overlay is {state!r}, not 'contact_attempted' — a handoff can be confirmed only after the deflection was actually rendered to the person (§5.8's order: engaged → contact_attempted → handoff_confirmed)" (:63-67). The route answers 409 (:1104-1108).
- The guard's `human_confirmed` branch (0127:939-951) requires `overlay='handoff_confirmed'` and a human `redirect.handoff_confirmed` fact.
- Contract 4650:27 keeps "the `contact_attempted` CAS".
- **A named human cannot lawfully confirm an SMS card today. That is FF-8.**

### 0.6 What is witnessed today
- `test_sms_inbound::SmsInbound::test_a_TRIPWIRE_body_gets_the_emergency_redirect_in_the_reply` (:207).
- `test_deflection_channel::DeflectionChannel::test_real_sms_report_refuses_without_changing_state` (:170), and the mixed-card fixtures `test_mixed_card_checks_requested_report_before_and_after_web_seal` (:211).
- `test_overlay_release::OverlayRelease::test_the_handoff_refuses_every_WRONG_state_with_the_state_NAMED` (:99).
- C-W3 (test_governed_handoff.py:3479). Its leg (d) builds a **web** card (`POST /api/reports`, never rendered; :3496-3499) and asserts that only the rendered card has an episode (:3502).
- `GovernedHandoffCutBOrigin::test_legacy_false_sms_stage_cannot_become_web_predecessor` (:1817), which inserts directly at `contact_attempted` and gets `source_incompatible`.
- C-W15 (:3765): emergency pages without a window.
- `GovernedHandoffCutBFinalCases`/`CutBStore::test_page_link_and_ack_use_existing_real_page_writes_without_confirmation` (:1427): an ack is not a confirmation, driven by function.
- Journey 1 ③ (test_journey_1:423-430): the SMS distress reply, and the card engaged.
- **Nothing drives an SMS card into an episode or a page.**

## §1 The design
**The smallest mechanism: one more nomination arm in `sweep`, reusing `_discover`, the guard and pass 5 unchanged.**

### 1.1 The predicate (Q3)
An engaged card that can **never** produce a compatible predecessor, from stored facts only: **at least one report, and every report `member_sms`.**
- `eh_predecessor` makes a card eligible only through a stage whose report is `member_web` on the same card (0127:333-337).
- The only producer of such a stage refuses non-web reports (app.py:443-446).
- So an SMS-only card can never become eligible by any product path. A forged or legacy stage yields `source_incompatible`, which the guard records truthfully.
- **A web card that has not rendered is left out:** it carries a `member_web` report, so `NOT EXISTS(r.source_channel<>'member_sms')` excludes it.
- This is the same clause that leaves out the queued-web half of G-A4-a. A drained queued web report lands as an engaged card carrying a `member_web` report, and that half stays behind its hold.
- **Several reports:** in product every card has exactly one (0.1 item 3). A mixed card, which exists only as a direct fixture (test_deflection_channel.py:59-72), is left out. Its web report may still render.
- **Reports of other channels:** out, because every report must be `member_sms`.
- **A card with no report:** out, because at least one `member_sms` report is required. This matters: `test_terminal_organ` (:166-183, :403, :440-443, :1074-1077) and `test_triage_exits` (:76-86, :677) create bare `engaged` cards on beat-run campuses.

### 1.2 The change (Cut C `packages/spine/triage/handoff.py`)
Add this after `_UNDISCOVERED` (:837-842):
```python
_SMS_ONLY_ENGAGED = (
  "SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=%s AND c.overlay='engaged'"
  " AND EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id"
  " AND r.card_id=c.card_id AND r.source_channel='member_sms')"
  " AND NOT EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id"
  " AND r.card_id=c.card_id AND r.source_channel<>'member_sms')"
  " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoffs h"
  " WHERE h.tenant_id=c.tenant_id AND h.card_id=c.card_id)"
  " ORDER BY c.created_at,c.card_id LIMIT %s")
```
Add this in `sweep`, directly after the pass-1 loop (:1493-1494):
```python
  for (card,) in _nominate(conn, t, _SMS_ONLY_ENGAGED, (t, n)):
      _isolated(conn, t, card, out, lambda: _discover(conn, t, card, out), label="card_id", classify=False)
```
Words to amend:
- The comment at :835-836: a web `engaged` card stays out because it may still render; pass 1b takes SMS-only ones as manual obligations (contract :43).
- `sweep`'s pass list (:1423): "1. discovery (A), then 1b. SMS-only `engaged` cards as manual obligations".
- The `discovered` definition (:1442-1443): "pass-1 and pass-1b episodes …".
- `sweep`'s first docstring line is unchanged, so the map does not move.

`_discover`, `_isolated`, the guard, pass 5, `paging.py`, `release.py`, `app.py`, `worker.py` and 0127 stay byte-identical. `reports_by_card (tenant_id, card_id)` (0014:52) serves both subqueries.

The cards scan by overlay is pass 1's own shape. Mark its ceiling: `ponytail: a tenant scan by overlay, as pass 1; an index on (tenant_id, overlay) if a campus ever carries many.`

### 1.3 States and transitions of an SMS episode (all derived by 0127; nothing new)
1. **Discovery** (pass 1b). The progress fact is `discovered`.
2. **Pass 5, same beat.**
 - With an on-call contact: a `pages` row with `subject_kind='emergency_handoff'` and `subject_id=episode`, plus `page.sent` staged. The mirror sets `page_id` and `page_status` to `recorded_seam`.
 - Without one: `page_status` becomes `unconfigured_contact`. A later contact pages it.
3. **Page acknowledged** (human route): `acknowledged_seam`.
4. **Page unacknowledged for 30 minutes** (`oncall_page_ack`, 0120:223): `page.stale_escalated` with `cascade: none_configured` (`_page_stale`).
5. **Claim** (human route): owner set; progress fact `owner_claimed` with a human actor.
6. **Confirmation**: refused 409 at the CAS. No fact, no transition.
7. **No automatic transition ever.** The episode stays `manual_required` and in the open list: `read_handoffs` scope=open keeps `phase <> 'human_confirmed' OR recovery_pending`.

### 1.4 Transactions, locks, timeouts, idempotence
**Transactions and locks.** Nomination is a plain SELECT outside any transaction, after `assert_session_tenant` (`_nominate` :1403). Each discovery is one top-level transaction, `_discover` under PRE(t) (`_start` :209-229). Locks are taken in this order:
1. The seven tables in SHARE: settings, send_policy, tenant_send_freeze, releases, graph_releases, operators, tenants.
2. heads and revocations in SHARE.
3. The guard's own `eh_lock_authority` (the same tables, re-entrant).
4. The card row `FOR UPDATE`.
5. The tenant's head row `FOR UPDATE`.

This is exactly pass 1's order.

**Timeouts:** `lock_timeout` 250 ms and `statement_timeout` 2000 ms (`_start` :211-213). The page is its own top-level transaction under `_pre` plus `_rows`, with `_page` nested inside it.

**Idempotence:**

| what | why it cannot repeat |
|---|---|
| nomination | `NOT EXISTS` episode |
| INSERT | `ON CONFLICT` on `UNIQUE(tenant_id, card_id)` (0127:169) |
| page | `page_one_per_subject` (0120:121) and `_PAGE_OWED`'s `page_id IS NULL` |
| claim | keyed by `request_id` in `claim_requests` (0127:866-868) |
| page ack | `acked_at IS NULL` CAS (paging.py:313-316) |
| confirmation | writes nothing |

### 1.5 Failures
- **The worker dies**:
- before the discovery commit: nothing is written, and the card is nominated again next beat;
- after discovery, before pass 5: the page is still owed (`page_id IS NULL`) and fires next beat;
- inside the page transaction: it rolls back, and the page fires next beat.
- **An uncertain COMMIT acknowledgement:** the next nomination sees the episode or not. `ON CONFLICT` covers a replay.
- **The database refuses the INSERT** (for example `eh_tenant_context`): `_isolated` records `{card_id, error}` in `failures`. The card stays unpaged and is retried every beat. This is visible only in the beat's report, the same as pass 1 today. See §9.
- **Contention** (55P03, 57014, 40P01, 40001): counted as `contention`; the card is taken next beat.
- **Two workers race:** the unique index serialises them and exactly one discovers. The web-card version of this race is witnessed in the races module (`gh.cutc_operations(...).count('discovered') == 1`, test_governed_handoff_races.py at 2360c011 :792); it is the same function.
- **The seam or the window is absent:** the organ is ungated.
- **No on-call contact:** `unconfigured_contact`, and nothing is fabricated.
- **The clock moves:** a discovery-only manual episode has no deadlines. `_clock` touches only live or recoverable episodes. A forward jump only makes the 30-minute page ack stale sooner, which is incumbent behaviour.
- **A human acts at the same moment:** a claim needs a committed episode. A confirmation is refused whatever the timing. A page ack and a stale seal are serialised by incumbent CASes.
- **A non-synthetic campus:** `sweep` raises `not_fictional` at entry, loud in the beat. **A real campus's SMS card is not discovered. That is the enclosure (contract §1 :9), not this unit.**
- **The U8 question:** `_discover` does not re-read the predicate under the card lock. Pass 1 does not either. This is safe because the predicate's inputs cannot change for a nominated card by any product path (0.1 items 3 and 5), and the guard derives every recorded value under the card lock. See §6-D3.

### 1.6 Honest time (Q4)
- **When the person actually texted: not recorded.** `SmsInboundIn` has no carrier time (app.py:284-285).
- **The earliest moment the platform knows:**
- `spine.reports.received_at`, which is `DEFAULT now()` of the intake transaction (0004:78);
- the sealed `provenance.time`, filled at intake (intake.py:109-110), or the queue's enqueue moment for a drained report (damper.py:957-962).
- The card's `created_at` is the intake moment, or the drain moment for a queued text.
- **The episode** records `origin_at` = the discovery INSERT's `clock_timestamp()`, `origin_basis: discovery_only`, `first_due_at: null`, and no `first_deadline_missed_at` ever.
- **The page** records `sent_at := transaction_timestamp()` (0127:1437-1438).
- **Where each is visible:**
- the queue row's `received_at` (console/queue.py QueueRow);
- the ledger's `report.received`;
- the episode read's `origin_at` and `origin_basis`;
- the page row and `page.sent`.
- **Nothing reads as faster than it was.** The unit computes no latency and no compliance. The basis field says the origin is first-observed. The origin trails arrival by up to one beat (`BEAT_SECONDS = 30`, worker.py:341) plus any worker downtime. W1 asserts `received_at ≤ origin_at ≤ page sent_at` and `first_due_at` null.
- **Stated plainly:** even the report's `received_at` is later than the person's send by an unknowable carrier delay.

### 1.7 The page and what bounds it (Q5)
- **Contract §4** (:81): "Immediate manual state … creates a page … without calendar_window/business-hour predicates." Pass 5 pages the SMS episode in the same beat as its discovery.
- **The page carries identifiers only:** `page_id, subject_kind, subject_id, contact, channel, ack_deadline, _actor` (paging.py:271-279), and `channel='seam'` (0120:89). **It is a row and a fact; nothing physical is sent.**
- **The bound today:**
- intake admits at most 20 unverified `member_sms` reports per rolling 60 s per tenant (damper.py:84-87, :484-488); overflow queues and drains under the same cap (intake/worker.py headroom);
- each admitted report is one card, each card one episode (0127:169), each episode one page (0120:121);
- the tripwire carve-out removes only the burst term, never the cap (damper.py:845-850);
- **so at most 20 SMS-distress pages per rolling 60 s per tenant.**
- **What does not bound it:**
- The start cap does not. `eh_budget` (0127:1172-1177) counts permits, and an SMS episode never reserves one.
- The per-arm `LIMIT 20` per sweep sits above the intake rate.
- Nothing bounds per person, by law (ARCHITECTURE.md:204-208; damper.py:9-14). A frightened person who texts five times gets five cards and five pages.
- **SEC-5 remains open** (`damper.py:34`, "SEC-5 REMAINS OPEN"). ARCHITECTURE.md:208-211 owes "a structural, non-person rate limit on `unverified` intake and on safety-desk handoff issuance". Under a flood this path can page the on-call about 1,200 times an hour (20 × 60), which is the desk DoS SEC-5 names. The smallest bound and its cure are §7-S1. **Nothing in this unit adds a bound.**

### 1.8 What the record says until the founder rules (Q6)
- **Seen:** the episode is in the open list, and the card read shows it.
- **Paged:** a page row and `page.sent`.
- **Owned by a named human:** once claimed, `owner_handle`, with the claim sealed as a human act.
- **Not closable:** the confirm route answers 409 with the CAS sentence. The overlay stays `engaged`. No `redirect.handoff_confirmed` exists. The episode stays `manual_required`.
- W1's confirm leg pins this, so the founder's ruling lands later as a visible expectation change.

## §2 What the machine may not do
- **It never sends to the person:** no notice, no second reply, no SMS. The ordinary dispatch organ is untouched.
- **It never acquires a send identity:** no attempt, outbox row, permit, lookup or accept for an SMS episode. The guard makes it manual (0127:780), and pass 4 takes only queued or awaiting episodes (:894-902). **No eligibility is widened.** `eh_predecessor` is unchanged; `predecessor` and `predecessor_seq` stay NULL.
- **It never seals** `redirect.deflection_sealed`, `redirect.contact_attempted` (either variant), `redirect.handoff_confirmed`, or a `human_confirmed` progress fact.
- **It never decides:**
- an owner (NULL until a human claims; contract :35 "no implicit owner from oncall contact");
- a reason (the guard derives it);
- a deadline, an artifact binding, an overlay move or a base move.
- **It never claims:**
- that the person saw anything, was reached or was handed off;
- that a page was delivered (`page_status` has no "delivered", contract :35);
- that SEC-5 is closed;
- that the card can close.
- **It never runs on a non-synthetic tenant** (`sweep` :1487).
- **It never puts the person's number or words into a page or progress payload.**

## §3 What a person sees
- **Reporter.**
- **What happened:** the unchanged reply, with the 911 redirect first (app.py:238-240, :824).
- **What is uncertain:** whether the reply reached the handset. No provider exists and nothing sends.
- **Who is responsible:** 911 or campus safety, per the reply. Inside the platform, the paged on-call and then the claimant.
- **What they can do next:** call 911 or campus safety, or text again (a new card, episode and page). **They are not told they were seen or paged. No sentence is seated for that, and this unit adds none (a promise is his).**
- Incumbent, P3, not this unit: the reply reads "…Your report was still received. Your report was received." (:239-240 plus :813). test_deflection_channel.py:80-81 pins it.
- **Operator / on-call.**
- **What happened:** a page row and fact on the seam. `GET /emergency-handoffs` lists `manual_required` / `no_compatible_predecessor` / `discovery_only` / `owner_status: unassigned` as raw codes, because there is no screen (FF-6). The card ledger renders `redirect.handoff_progress`, `page.sent` and `page.acknowledged` raw, because their lexicon entries are `null` (lexicon.ts:272, :245, :244). The queue row shows `member_sms` and `engaged`.
- **What they can do:** acknowledge the page, claim the episode, and handle the emergency outside the system.
- **What they cannot do:** confirm. The 409 sentence says why, not what to do instead.
- **The Holds screen says an act will come that never comes (Holds.tsx:365-368).** That sentence is machine-authored and unratified (Holds.tsx:84-96), and it is his (§7-S2).
- **Recipient.** None. The unit writes no notice; ordinary drafts on a routed card are unchanged.
- **Maintainer.**
- The beat's `emergency_handoff` report: `discovered` now includes pass 1b; `pages.sent` and `failures` carry `{card_id, error}`.
- `not_fictional` shows on a real campus.
- A second, generic waiting-card page may still fire after 240 minutes after hours (incumbent).
- The map is unchanged.
- **Verifier.**
- The route export carries `report.received` (actor = the fictional From number, incumbent and session-gated), `redirect.handoff_progress` (`discovered`, then `owner_claimed`), `page.sent` and `page.acknowledged`. It carries **no** deflection, contact or confirmation fact.
- The published verifier proves integrity and anchoring only. That the card was never confirmed is readable only from the absence of `redirect.handoff_confirmed`.
- **Words the unit needs: none new.** It is honest with the words that exist: raw codes and null event words. The seated `'event:redirect.deflection_sealed': 'Shown a better door'` (lexicon.ts:258) is never produced by this unit.

## §4 The paths
**What the maker may change:**
1. `packages/spine/triage/handoff.py`, as integrated from 2360c011: the constant, the loop, and the three docstring or comment lines of §1.2.
2. The test module that §6-D5 selects. First recommendation: append one class at the END of `packages/spine/tests/test_overlay_release.py`.
3. Only if §6-D6 first is chosen: two lines of C-W3's docstring in `packages/spine/tests/test_governed_handoff.py` (:3485, :3489). No assertion changes.

**No migration.** 0127 is unchanged and no anchor moves. **No sealed path** (the brief's list, and `tools/session.py` SEALED) is touched.

**Incumbent instruments it will meet:**

| instrument | moved? | why, and the lawful move |
|---|---|---|
| `test_migrations`, `test_tenant_coherence`, `test_rls_probe` | no | no migration, table or foreign key |
| `test_access_matrix` | no | no route |
| `test_assignment_words` | no | no literal |
| `test_console_lexicon`, `design/console/DESIGN.md` §11 | no | no event word |
| `test_human_act_actor` | no | no human-act writer is added (claim and ack are incumbent) |
| `test_notice_templates` | no | it scans production sources for `spine.notice_templates`, `t.body` and `SELECT body` (:1778-1796); the new SQL must contain none of them, and the sketch does not |
| `test_living_loop` | no | organ list unchanged; its only SMS is a STOP (:494) |
| `test_archmap` | no | the map records public symbols' first docstring lines and test file names (tools/archmap.py:131-162); no public symbol, no new test file, `sweep`'s first line kept. The maker regenerates and shows an empty diff. |
| `test_suite_integrity` | no | the new class must call `start_db()` itself (:282-351), with no skip and no duplicate method name |
| `test_fictional_register` | no | numbers must be in 555-01xx (:886-895) |
| journey 1 (E\*) | met | ③'s SMS card now gains an episode and a `discovered` fact. Its campus has no on-call contact (no `oncall_contacts` insert in journey 1 or the living loop, by grep), so no page. Its comparisons, as read, check only that ③'s first chain event is `report.received` (:731-733) and that the export is GREEN. The maker must run it. |
| `test_terminal_organ` (E\*), `test_triage_exits` | no | bare `engaged` cards have no report and are outside the predicate |
| C-W3 | assertion unchanged | its (d) card is web and stays out; docstring per D6 |
| C-W15, C-W29, the races module | no | none creates an SMS report (grep: the only `member_sms` in the governed module is Cut B's direct legacy fixture at :1822, which runs no beat) |
| `test_sms_help`, `test_deflection_channel`, `test_sms_inbound` | no | none runs a beat (grep) |
| `evals/statespec_shards.py` partition | unchanged | only if no module is added: a new name re-deals every later module alphabetically (my recomputation of `partition` :268-282, 153 modules at W2) |

## §5 The witnesses, red first
Every witness is red on the **integrated Cut C tip** before the product hunk. Before the build, `_SMS_ONLY_ENGAGED` does not exist, so no SMS card is discovered.

**W1 (end-to-end): `test_A_PERSON_WHO_TEXTS_A_DANGER_WORD_is_PAGED_and_OWNED_and_the_RECORD_says_she_CANNOT_yet_be_CLOSED`.**

*Failure mode:* a person who texts a danger word is answered by a machine and seen by no one on call; or, once seen, the record claims more than happened.

*Construction.* The class does `start_db` in `setUpClass`. The method runs on the seed tenant through `gh.handoff_fixture(self)` (test_governed_handoff.py:130). It borrows `_sign_in`, `_authority` and `_skeptic` from `living.LivingLoop` (test_living_loop.py:696, :2491, :2597), as journey 1 does (test_journey_1:202-204). The seed campus is where living's `T1` points.

*The legs.*
1. **On-call row** inserted as C-W15's `_oncall` does (test_governed_handoff.py:3753-3754). No route configures on-call; it is an owner-labelled fixture row.
2. **The person texts.** `POST /webhooks/sms/inbound {"from_number": "+15550147", "body": "There is smoke in the fictional stairwell "+label}`. The reply equals `SMS_EMERGENCY_REDIRECT + " Your report was received."`, admitted, `emergency_redirect` true (the `DeflectionChannel._sms` pattern, test_deflection_channel.py:76-88). The report is `member_sms`.
3. **A never-rendered web control:** `POST /api/reports`, as in C-W3 :3496-3499.
4. **BEAT 1:** `gh.cutc_beat(self, None, 'fictional-sms-w1', sign=self.sign)`, then `errors == {}`.
5. **The operator's list:** `GET /api/console/emergency-handoffs` with a session names **exactly** the SMS card. The item reads `manual_required`, `no_compatible_predecessor`, `discovery_only`, `first_due_at` None, `predecessor` None, `artifact_id` None, `owner_status: unassigned`, `attempts: []`, `page_status: recorded_seam`. The web card has no item. `GET /cards/{sms}/emergency-handoff` shows the episode and `eligibility: no_compatible_predecessor`.
6. **The page:** `gh.cutc_pages` holds exactly one page, whose `subject_id` is the episode, `card_id` the SMS card and channel `seam`. Neither the From number nor the label appears in the page row, the `page.sent` payload or any progress payload (a privacy boundary).
7. **The on-call answers:** `POST /api/console/pages/{page_id}/acknowledge {}` → 200, `acknowledged_by: dean-rivera`. The episode reads `acknowledged_seam`.
8. **A human claims:** `POST …/emergency-handoffs/{ep}/claim {request_id, reason}` → 200, owner `dean-rivera`, active.
9. **A human tries to close it:** `POST …/cards/{sms}/handoff-confirmed` with `gh.CUTC_CONFIRM` → **409**, and the detail contains `"the overlay is 'engaged'"`. `GET …/holds` still reads `engaged`. The episode is still `manual_required` and owned. No `redirect.handoff_confirmed`, `redirect.deflection_sealed` or `redirect.contact_attempted` is staged for the card.
10. **Honest time,** read from the rows: `reports.received_at ≤ episode.origin_at ≤ pages.sent_at`.
11. **Nothing was sent:** `gh.cutc_attempts == []`; no `emergency_handoff_permits` row and no `spine.deliveries` row for the tenant.
12. **A second campus** (`GovernedHandoffCutBRemaining._second_tenant` :2583, entered through `gh.cutc_on`) with a ratified `fake_auto` artifact (`gh.cutc_ratify`) and the concrete fake in the seam (`gh.cutc_fake`). An SMS text, then a beat. The card is `manual_required` / `no_compatible_predecessor`, `artifact_id` None, owner None, no attempts, and `gh.cutc_store(path, other) == ([], {})`. **Authority and a live seam present, and still no send.**
13. **BEAT 2** (signed): `discovered == 0` and `pages.sent == 0`. `gh.cutc_episodes == 1` on the seed campus. The SMS card's `discovered` count is 1. There is still one page.
14. **The stranger:** `events = self._skeptic(sms, ca_path)`, GREEN and head-pinned, asserted inside `_skeptic`. The SMS card's chain contains, in order, `report.received` → `redirect.handoff_progress` (`discovered`, `to_phase` `manual_required`, `reason_code` `no_compatible_predecessor`, predecessor null) → `page.sent` → `page.acknowledged` → `redirect.handoff_progress` (`owner_claimed`, human `dean-rivera`). None of the three redirect sealing literals appears.

*Surfaces read:* the webhook reply, the console routes (list, card read, holds, ack, claim, confirm), the store rows for time and pages, and the published verifier's verdict in its own process.

*First assertion expected to fail before the build: leg 5, the list naming the SMS card* (`[] != [card]`). It is the first observable consequence of discovery. Every earlier assertion exercises incumbent code (the reply, the web control, `errors == {}`, since the organ gates return `unconfigured`, worker.py:1685-1687). A red earlier than leg 5 is a fixture failure, and the maker must say so.

*σ:* delete the two-line pass-1b loop.

*Finite:* no sleeps, no clock override, no trigger disablement, no skip. The verifier subprocess is bounded at `timeout=600` s inside `_skeptic`. HTTP and beats are bounded by statement timeouts.

*Runtime:* UNMEASURED. It is one DB build, one local TSA generation (openssl), four beats, about eight route calls and one verifier process.

*E\*:* it qualifies by doctrine §2's letter. Admission is the hand's dated append, not the maker's.

**W2 (isolated): `test_ONLY_an_engaged_card_whose_EVERY_report_is_SMS_is_TAKEN`.**

*Failure mode:* the arm takes a web card that may still render (absorbed forever before its deflection), or a report-less or foreign engaged card.

*Construction.* An isolated campus via `gh.handoff_isolated_store_fixture` (:796), with three cards:
- (a) a real SMS text, which is engaged;
- (b) a direct fixture: `INSERT spine.cards (overlay 'engaged')` plus one `member_sms` report and one `member_web` report, in the `DeflectionChannel._fixture` column shape (test_deflection_channel.py:59-72), the precedent for mixed cards;
- (c) a report-less engaged card (the test_triage_exits.py:76-86 shape).

Then one beat, `gh.cutc_beat(self, None, …)`.

*Assertion:* the set of card ids in `spine.emergency_handoffs` for the tenant equals `{a}`. **First red before the build:** `set() != {a}`.

*σ:* σ1 drops the `NOT EXISTS(<>'member_sms')` clause, so (b) is taken → red. σ2 drops the `EXISTS(='member_sms')` clause, so (c) is taken → red.

*Finite:* no waits. *Runtime:* a few seconds, UNMEASURED.

**W3 (isolated): `test_the_TWENTY_FIRST_sms_distress_card_is_TAKEN_on_the_NEXT_beat`.**

*Failure mode:* the arm's `LIMIT` fills with already-discovered cards, and a new person is never paged (batch starvation, the class C-W29 witnesses for other passes).

*Construction.* An isolated campus. Twenty-one direct-fixture engaged cards, each with one `member_sms` report; direct fixtures avoid the damper's 60-s window. BEAT 1, then assert 20 episodes. BEAT 2, then assert 21 episodes and one `discovered` operation per card.

*First red before the build:* `0 != 20` after BEAT 1. *σ:* drop the arm's `NOT EXISTS emergency_handoffs` clause. The same oldest 20 are renominated, `ON CONFLICT` creates nothing, and the 21st is never taken → red at the second count.

*Finite:* no waits. *Runtime:* UNMEASURED.

**S2 measurement, owed by the maker.** For each σ, run W1, W2, W3 and the E\* tests that can meet it: journey 1 (the only E\* test with an SMS tripwire card and a beat, by grep), `test_terminal_organ` (the only E\* module with bare `engaged` cards and beats, by grep) and the living loop. Report it as that subset, not as E\*.

Not witnessed, with reasons:
- **An SMS flood delaying a web card's discovery.** Separate arms with separate `LIMIT`s prevent it by structure. Its only σ is a redesign (§6-D7).
- **The discovery race.** It uses the same `_discover` as the races module's witness.

## §6 Decisions for the orchestrator
- **D1. Predicate form.**
- First: every report `member_sms`, at least one (the narrowest; it names the unit).
- Second: "no `member_web` report, at least one `member_sms`" (exactly "can never render"; takes future other-channel mixes).
- Evidence: the only product channels are `member_web` (app.py:632) and `member_sms` (:789), and product cards carry one report each.
- **D2. A separate pass 1b after pass 1, each with its own `LIMIT` (first), or `_UNDISCOVERED` widened with `OR` under one `LIMIT` (second).**
- First, because an SMS flood (20 per minute, admitted per channel) cannot then push a web card, which carries a 60-s first deadline, out of its beat.
- First also keeps `_UNDISCOVERED` byte-identical.
- **D3. Re-read the predicate under the card lock** (U8's letter)?
- First: no. Reuse `_discover` as pass 1 does; the inputs cannot change by any product path.
- Second: a small `_discover_sms` that takes the card `FOR UPDATE` with the predicate before the INSERT. `FOR UPDATE` blocks a concurrent report INSERT's foreign-key `KEY SHARE`, so the re-read is airtight. Its ceiling: no product path can exercise it, so it has no witness.
- **D4. The `discovered` count.**
- First: one count, definition amended to name both passes (no key change; tests read it with `.get`).
- Second: a separate `discovered_sms` key, giving the split in the beat log.
- **D5. Where the witnesses live.** I did not measure shard runtimes. My recomputation of `partition` places `test_governed_handoff` in shard 6 and `test_overlay_release` in shard 5.
- First: a new class at the END of `test_overlay_release.py`. It is the module of the overlay's release, it is in a shard without either governed module, and it avoids an E-7 collision with the Cut C second witness unit, which appends to the end of `test_governed_handoff.py`. It imports `test_governed_handoff as gh` (the races module's precedent, test_governed_handoff_races.py:280) and `test_living_loop as living`.
- Second: the END of `test_governed_handoff.py`, only if the last ten CI shard-6 "Run the oracle" step times (doctrine §8.1's definition) leave room under the sealed 1,800 s. It must not run beside the second witness unit.
- Not recommended: a new module, which re-deals about 40 later modules across shards and adds a line to the map's test list.
- **D6. C-W3's docstring.**
- First: amend two lines to say "web" (:3485 "an `engaged`-only card discovered"; :3489 "(d) an engaged-only card → no episode"). No assertion changes.
- Second: leave it byte-identical, with W2's docstring saying C-W3(d) is the web half.
- If the orchestrator counts a docstring edit as a checker change (ruling 64, PR-115), it takes a second door.
- **D7. A W4 for web-versus-SMS starvation.** First: omit it (structure, D2). Second: add it with σ = "merge the arms under one `LIMIT`" (20 SMS texts plus 1 rendered web card, one beat, no waits).
- **D8. Fold the authority-present, no-send leg into W1 on a second campus (first), or make it a separate isolated W (second).** First is cheaper: one DB build, and the precedent is C-W2 folding C-W23(e).

## §7 Forks for the founder (I resolve none of them)

### FF-8: how an SMS distress card reaches a lawful terminal
**Rulings and canon it touches:**
- Ruling ④, the 13th council, 2026-08-27: "Auto-attempt, human handoff" (release.py:2).
- ARCHITECTURE.md §5.8 (:1350-1352): "the deflection is sealed: timestamp, classification, *exactly what the reporter was told* (`redirect.deflection_sealed`)". And the enumerated order "`engaged → contact_attempted(n)` ⟲ … → `acknowledged` (seals `redirect.handoff_confirmed{by}`)" (:1379-1380).
- app.py:9-11: "`redirect.deflection_sealed` is staged only when the surface CONFIRMS the deflection rendered (a seal for an unshown surface would be a false event)".
- PR-79 at app.py:420-422: "Only reports created by member_web intake are compatible with this incumbent callback. Source compatibility does not authenticate its caller or prove that a person viewed guidance."
- Contract 4650:27, which keeps the confirm route's "`contact_attempted` CAS".
- The seated word 'Shown a better door' (lexicon.ts:258).
- The ledger's G-A4-a: "The SMS deflection seal, and the writer for the queued web `contact_attempted`" (CAPABILITY_LEDGER.md:165).

**The options:**
- **A. A named human's confirmation that needs no deflection seal, recorded as what it is.**
- What changes: `confirm_handoff`'s CAS admits `engaged` for an SMS-only card; the statespec's `overlay_handoff_confirmed` guard (model.py:429-434) or a new action; §5.8 is amended.
- It uses the same `redirect.handoff_confirmed{by, reason}`. The chain shows by structure that nothing was rendered: no seal and no contact precede it.
- The episode's `human_confirmed` branch (0127:939-951) admits it with no migration.
- It claims only that a named human attests the person reached the emergency channel.
- **B. An SMS deflection seal**, for example `surface: member_sms` at the reply, advancing to `contact_attempted`, then the incumbent route.
- It claims a showing the platform cannot observe ("the reply is RETURNED text", app.py:268-270), and 'Shown a better door' would say so on the console.
- An honest version needs a provider delivery receipt, which is the wire gate and ruling 20. It still grants no governed ladder, because `eh_predecessor` stays web-only and contract §1 says "never newly eligible sends".
- **C. A named manual closure with its own word** (a new literal and action, a migration, a console word). It is the most explicit and the most costly, and it touches 0091's minting caution (PR-81).
- **D. Status quo, ruled.** SMS distress cards are never closable. They stay owned and open, in the queue and the list, forever.

**Recommendations:** first **A**, because it is truthful and cheapest: the absence of a seal is the statement. Second **C**, if he wants the closure named by its own word rather than by absence. B is not recommended before a real provider receipt exists.

**Built without him:** this whole unit. W1's leg 9 pins today's refusal.

### S1: SEC-5's handoff-issuance limit
- **Canon:** ARCHITECTURE.md:208-211, quoted in §1.7. damper.py:34-42 ("Closing it is the §5.8 slice's obligation"). Contract §6:112: "No silent drop, person/IP/endpoint keyed quota or intake rejection."
- **Evidence:** at most 20 SMS-distress pages per rolling 60 s per tenant (§1.7). Nothing else bounds it.
- **The options:**
- (a) No further bound; SEC-5 recorded open.
- (b) **Provisional under ruling 72: at most 5 pass-1b discoveries per sweep**, about 10 per minute at the 30-s beat. It delays a real reporter's page behind a flood; the waiting cards stay visible in the queue's tripwire lane. It changes contract §4's "at once".
- (c) Page coalescing: one emergency page per tenant per window naming the count. It needs a new `pages.subject_kind`, a migration and words. It is the only option that bounds the pager without delaying anyone's discovery.
- **Recommendations:** first, (a) now and (c) planned as SEC-5's cure. Second, (b).
- **Built meanwhile:** (a).

### S2: the Holds sentence for an `engaged` overlay promises an act that never comes for SMS
- **Where:** Holds.tsx:365-368. The words are his, listed at `sheets/HOLDS_LANE_SENTENCES_FOR_RATIFICATION.md` (cited by path only).
- **The options:** seat a sentence for an SMS engaged overlay, or rule that the row renders raw for it.
- **Recommendation:** seat a sentence, for example one saying the platform cannot record a showing for a texted report and that a human confirms outside it. The wording is his.
- **Built meanwhile:** nothing in `web/`; disclose it in the digest.

### S3: the reserved words (EMERGENCY, 911, URGENT, SOS)
- They get the redirect reply but no hold (app.py:766; tripwire.py has none of them). Journey 1 names this path "reply-only" (test_journey_1:105-108), so this unit never sees such a card.
- **Recommendation:** first, engage the overlay for a texted reserved word, so it is held and paged by this same arm. Second, keep it reply-only and seat words saying so.
- It changes what the system does with a person's message, so it is his.

**Not a new fork.** PR-126 (4) presumes that contract :43 permits this manual record against §1's "visible exclusions". PR-126's undo path already gives that reading to him.

## §8 The cut
0. **A plan door** reads this plan before any maker is briefed.
1. **Unit U1:** one maker, one branch off the **integrated Cut C tip, after its full oracle is green**. It waits for both cure doors SAFE and integration (PR-126 (6)).
 - **Commit A** holds W1, W2, W3 (and D6's docstring lines if chosen). Each is run on the base tip and is red at its named first assertion; the logs are kept.
 - **Commit B** holds the §1.2 hunk. W1, W2 and W3 turn green.
 - σ1, σ2, σ3 and W1's σ are each applied, red, then reverted, with diffs and run lines kept. S2 subset runs per §5.
 - Whole runs: `test_governed_handoff`, `test_governed_handoff_races`, the chosen module, journey 1, the living loop, `test_terminal_organ`, `test_deflection_channel`, `test_sms_help`, `test_sms_inbound`, `test_archmap` (empty map diff), `test_suite_integrity`, `test_notice_templates`.
 - It reports `Ran N tests in S` for the new class and names its shard.
 - `git diff --stat` against the base lists only the §4 paths, and the sealed set is byte-identical.
 - **One ordinary door** re-drives the σs and reads the diff against this plan. A second door is needed only under D6's checker-change reading.
 - **Runs beside:** the ride-back unit, if its doored plan shares no path. **Not beside:** send-crash recovery (PR-126 (6)), or the Cut C second witness unit if D5's second option is chosen (E-7).
 - **Done:** the logs, run lines and diffs above, and the door's SAFE.
2. **After his FF-8 ruling:** a terminal unit, with its own plan. W1's leg 9 becomes a red-first expectation change.
3. **After his S1 ruling:** a SEC-5 unit (with (c) it carries a migration: one migration-bearing unit at a time).
4. **Not units until he rules:** S2's words, S3's lexicon, and FF-6's screen.

## §9 What I could not establish
- **Runtimes.** W1–W3 and every shard's load are unmeasured; I had no database and no CI access. The claim that `test_governed_handoff` sits in the fullest shard is the brief's; I only recomputed shard membership.
- **Journey 1 staying green.** I read its comparisons; I did not run it.
- **Whether the published verifier returns GREEN on a tenant export holding `owner_claimed` with a human actor plus emergency `page.sent` and `page.acknowledged`.** I did not run it. Journey 1 on Cut C (door 4678 A6, a claim I did not re-run) had progress facts but no on-call contact and no page. If the fold quarantines one of these facts, W1 goes honestly red at leg 14.
- **Whether any E\* test refuses σ2** (bare engaged cards in `test_terminal_organ`). I did not measure it.
- **The Cut C cure's survival.** It is unjudged; if the doors change `sweep`, `_discover`, `_UNPAGED` or `_page_owed`, re-anchor.
- **The person's actual send time.** The platform does not record it.
- **A persistently refused SMS discovery surfaces only in the beat's `failures`.** The same is true of pass 1. I did not find an operator surface for it.
- **`test_capability_ledger`'s checks.** Not read in depth.
- **The Holds sentences file.** Walled; not read.
- **ARCHITECTURE_MAP.md unchanged.** Established by reading the generator, not by running it.
- **One mismatch on a fixture-only card.** For a card carrying a legacy false stage, the card read's `eligibility` says `no_compatible_predecessor` (W2 handoff.py:720-721) while its episode reason would be `source_incompatible`. This is incumbent, P3, and outside this unit.