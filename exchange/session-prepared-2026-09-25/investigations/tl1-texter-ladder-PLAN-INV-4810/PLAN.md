*Saved by the orchestrator from investigator 4810's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# PLAN — TL-1: the texter's emergency ladder. A texted emergency runs the same automatic ladder a web report gets, keyed on the carrier's receipt for the 911 reply, with the human attempt as its first rung (the founder's ruling 182) — INVESTIGATOR 4810

Hand-back time: Thu Oct 1 07:27:19 IST 2026 (01:57:19 UTC), read with `date` on this machine.

**The plan in brief**
- **The founder's question is about the web's "shown to the person" step.** Today a web emergency gets an automatic safety-desk ladder only after the browser confirms the 911 deflection rendered (`app.py:473-485`: "the confirmed render IS the contact attempt"). The investigator who planned EM-1 asked him whether a carrier's delivery receipt for the 911 reply may stand in for that step (EM-1 PLAN-V2, "What goes to the founder" 1). Ruling 182 answers yes.
- **What TL-1 builds.**
  - The 911 reply gets a record whose carrier receipt the store can read: a new table, `spine.texter_replies`.
  - The one receipt writer, `send.record_dlr`, learns that row.
  - On a `delivered` report, the worker records the machine's half: an SMS deflection seal and the machine's contact attempt. This is the web render's analogue.
  - Migration 0127's predecessor functions gain an SMS arm. That arm is bound to the receipt row: a forged stage is never eligible.
  - The texter's episode used to be recorded absorbing-manual. It may now leave `manual_required / no_compatible_predecessor` for `waiting_proof`. From there the incumbent ladder runs exactly as for the web.
- **The human rung stays first and is never delayed.** Discovery still pages at once. The machine's half is staged only after the episode exists. A texter's episode stays owed its page whatever its phase.
- **What it costs.**
  - One `01NN` migration (lane S): the table, plus five `CREATE OR REPLACE FUNCTION` of 0127.
  - Instrument moves: `test_migrations`, `test_tenant_coherence` and `db/apply_harness.py`.
  - One bound file re-bound under ruling 123: journey 1's words.
  - Holds-panel words and a design door.
- **Seven questions go to the founder, with nothing of his decided here.**
  - F-1: how the reply is carried so that a receipt can be read. This is unestablished for Twilio's TwiML reply.
  - F-2: what happens when the reply is reported failed, or never reported.
  - C-3/F-5: what happens during a receipts outage. It is already reserved, and is restated here.
  - F-3: the Ledger word.
  - F-4: the Holds words.
  - F-6: the ledger row.
  - F-7: the canon cells.
- **The build defaults to the letter of ruling 182:** the ladder starts only on a delivered report.

## Basis

**Who ran this.** Investigator 4810 (Claude Opus 5.5). My definition pins extra-high effort; the founder asked for high. I ran as defined. I am report-only and spawned no agents.

**Clock.**
- Start: `Thu Oct 1 04:13:09 IST 2026`.
- The run was cut off by the harness's session limit. I was resumed by the coordinator's message and re-established my state at `Thu Oct 1 07:17:03 IST 2026`: the worktree was clean at `d3c31be4`, and `<S>/4810/` held only it.
- Hand-back: 07:27:19 IST.
- Every time here was read with `date`.

**Tips read**
- r17 = `d3c31be4c45adb9e415cb00cef0437f7988480dd`, in my detached worktree `<S>/4810/wt` (made from W2, since removed).
- `origin/main` = `e1273607aef850f73a6adba3d08d67d7eda3bcd3`. `git diff --stat d3c31be4 e1273607` touches only `exchange/`, `evidence/` and `session/HANDOFF_LOG.md`, so the product tree equals r17's, as the brief says.
- W2's local branch `main` is `cc207fd5`, an ancestor of `e1273607` and stale. Not used.
- Branches, read with `git -C W2 show/diff/grep`:
  - EM-1 `claude/em1-texted-end-build-4788` @ `df4ffa79` (on r17);
  - EM-2 `claude/em2-reserved-word-build-4759` @ `3d383b9d` (on `aec4670b`; `15add227` is its ancestor);
  - SMS-1's witness branch `claude/sms1-accept-rung-witness-4808` @ `536e0788` (the names searched only).
- Records checkout C @ `850ad271b`, read only:
  - `exchange/RULINGS_2026-09-30.md`: rulings 122–132, 150, 161–192 with the hand's readings, and the three corrections;
  - `exchange/QUESTIONS-RESERVED-2026-10-01.md`, whole;
  - `exchange/PROVISIONAL_SETTINGS.md`, whole (PS-1…PS-15);
  - the docket `DOCKET-2026-09-26.md:1100-1139`;
  - `PRESUMED_RULINGS.md` PR-184;
  - `AUDIT-OF-FORKS-2026-10-01.md`: the grep hits for texters (:96, :111, :126, :142, :152) only, not the file whole;
  - the program's EM-1…EM-5 entries (`PROGRAM-PHASE-1.md:326-375`);
  - DM-1's PLAN-ERRATA-1 whole and DECISIONS-AFTER-ERRATA-1;
  - SMS-1's SMS1-PLAN whole and its errata in part;
  - EM-1's PLAN-V2 whole;
  - the adapters' PLAN-V2 in part and its errata's E1;
  - the R-0 record in part.

**Read in part or not whole, said plainly**
- `exchange/THE_HANDOFF.md` §8, read whole (:1932-2110).
- **Not read whole in this run:**
  - `exchange/TESTING_DOCTRINE.md` and `exchange/STANDING_AUTHORITY.md`. I applied the doctrine as my definition states it;
  - `exchange/CHECKER_CHANGES.md` and `ARCHITECTURE_MAP.md`;
  - `exchange/CAPABILITY_LEDGER.md` beyond rows AC-4 (:140), G-A4-a (:165), G-A4-b (:166), G-I-2g (:213) and J-1.distress (:227);
  - `design/console/DESIGN.md` beyond §11's A35/A35-RAT rows.
- I read rulings 126–129 in C's copy; I did not establish that it is byte-equal to `main`'s.

**What I ran**
- `git`, `grep`, `sed`, `awk` and `ls` reads.
- One read-only Python import of `evals/statespec_shards.partition` at r17, from a scratch script, since deleted.
- `docker ps --format` to confirm I had no container.
- No container started, no database, no test, no network, no `gh`, no commit, no push, no stash, no `cd`, no `pkill`.

**What I found wrong or imprecise in the brief, against the bytes**
1. `app.py:238-240` for `SMS_EMERGENCY_REDIRECT`: at r17 the constant is `app.py:239-241`, with its comment at `:237-238`.
2. "`escalation.py`" and "the escalation's retry ladder":
   - `packages/spine/escalation.py` exists, but it is floor 4's clock over waiting. Its header reads "E5.3 FLOOR 4's ENGINE — the clock over waiting".
   - It carries no emergency retry ladder.
   - The web's retry ladder is 0127's contact ladder, driven by `triage/handoff.py`'s pass 4.
   - "The escalation's model in `statespec/model.py`" is the overlay axis's four actions (`model.py:413-442`).
3. "The cured tip named in the docket's tail" (EM-2):
   - the docket's last EM-2 lines (`DOCKET-2026-09-26.md:1126`) name `15add227` and "builder 4759 resumes on `15add227`";
   - they do not name `3d383b9d`. I read `3d383b9d`, verified to descend from `15add227`.
4. The brief's "EM-4": not used here. The docket (:1116) renamed the unit TL-1.
5. U5 carrying the status route is the adapters' errata E1's first recommendation (D-17). I did not find the orchestrator's decision on D-17 recorded. DM-1's decisions (:18) sequence "SMS-1 → U5 → TH-1". I plan on U5 carrying `POST /webhooks/sms/twilio-status` and name that in §9.
6. Whether the redirect is seated:
   - `exchange/SEATED_SENTENCES_2026-09-24.md` at r17 carries "If this is an emergency, call 911 or campus safety now." only inside the ride-back texts (:12, :40). It does not carry `SMS_EMERGENCY_REDIRECT`'s sentence.
   - Its seating is **not established** from permitted records; the adapters' plan says the same (PLAN-V2:366, "seated status not established, F-8").
   - TL-1 does not change it.

## §0 What exists (r17 unless stated)

### 0.1 The web's ladder today, rung by rung
1. **Intake holds it.** `intake/intake.py:112-113`: `hit = tripwire_hit(content_text)`, then `overlay = "engaged" if hit else "none"`. After EM-2 (`3d383b9d` `intake.py:146-147`) the hold is `held = hit or rw`, and on a text a reserved word holds too.
2. **The machine's attempt is the confirmed render.** `api/app.py::deflection_rendered:412-519`:
   - it refuses non-web reports, 409 (:444-447);
   - it stages `redirect.deflection_sealed{surface: member_web, report_ref, _actor system_job/member_web_surface}` (:463-472);
   - then it does a compare-and-swap `engaged → contact_attempted` and stages `redirect.contact_attempted{surface: member_web, …}` (:501-515);
   - its own words (:473-475): "the confirmed render IS the contact attempt — the surface genuinely showed the person the 911 guidance". And (:422-423): it "does not authenticate its caller or prove that a person viewed guidance".
3. **Discovery and binding.** `triage/handoff.py::sweep:1432-1553`, the worker's `emergency_handoff` organ. It runs first in every beat (`worker.py:1756-1764`).
   - Pass 1 (`_UNDISCOVERED:841-845`) takes only `overlay='contact_attempted'` cards.
   - The guard's discovery INSERT (`0127:768-805`) reads `spine.eh_predecessor` (`0127:370-415`).
   - With an eligible `member_web` predecessor, the INSERT records `callback_stage`, `first_due_at = origin + 60 s` (`0127:778-780`), and `queued` (artifact sealed) or `waiting_proof`.
4. **The automatic ladder.** Pass 4 (`_DUE:912-919` → `_dispatch:1338-1345`):
   - `_intent:1174-1245`: B, the attempt, the outbox claim and the permit;
   - `_enter:1248-1335`: C, the fence and the fake's one `accept` call;
   - `awaiting_human` → `contact_advanced` after `entry_at + 60 s` (`handoff.py:1207-1211`; `0127:897-901`, the interval hard-coded);
   - at the last contact, `ladder_exhausted` → `manual_required` (`handoff.py:1212`; `0127:913-916`);
   - every accepted attempt stages a governed `redirect.contact_attempted{schema emergency-handoff/v1, variant governed_staff_fake…}` (`0127:1420-1424`, `:1397-1408`).
5. **The page.** Pass 5 (`_PAGE_OWED:922-923`): `h.page_id IS NULL AND h.phase<>'human_confirmed' AND (h.phase='manual_required' OR h.first_due_at<clock_timestamp())`.
   - It is written by paging's own `_page` (`paging.py:249-294`), one page per subject ever (`paging.py:51-53`, `page_one_per_subject`).
   - The guard's twin is `eh_page_guard:1460-1463`.
6. **The terminal.** A named human's `confirm_handoff` (`triage/release.py`, route `console_api.py:1091`). `eh_existing_fact_mirror:1490-1500` then moves the episode to `human_confirmed` and cancels the pending outbox rows.
7. **The clocks are provisional.**
   - The settings row: `0127:80-90`, `CHECK (provisional)`, with `first_deadline_seconds 60`, `next_contact_seconds 60` and `max_starts 10`.
   - The start cap is `eh_budget:1178-1184`: 10 starts per 70 s per campus.
   - PS-3 records them (C `PROVISIONAL_SETTINGS.md:9`).
   - Ruling 189 (C `RULINGS_2026-09-30.md:426`; PS-12 :21) orders an amendment 3 of 0127 writing Registry row 15, "2 min per contact, 3 attempts before next rung" (`GROUNDWORK.md:792`). TL-1 inherits whatever lands. It sets no clock.

### 0.2 The texter today, at r17 and after EM-2 and EM-1
1. **The reply is returned text, not a sent message.**
   - `SmsInboundIn`'s docstring (`app.py:276-282`): "why nothing here sends — the reply is RETURNED text the outbound seam carries later".
   - `sms_inbound` (`app.py:705-829`) composes `SMS_EMERGENCY_REDIRECT + " " + received` when the text named an emergency (:823-826). After EM-2 that test is `engages(body.body, SMS_CHANNEL)` (`3d383b9d` app.py diff).
   - **No row records the reply, and no provider id exists for it.**
2. **The texter's emergency is paged at once.** Pass 1b (`_SMS_ONLY_ENGAGED:858-866`) takes engaged cards whose every report is `member_sms`.
   - The discovery INSERT then records `phase:='manual_required'; manual_reason:=src->>'status'` (`0127:782`). Since `eh_predecessor_stage` counts only `payload->>'surface'='member_web'` stages (`0127:324-325`) and requires a `member_web` report (`:331-336`), that status is `no_compatible_predecessor`, basis `discovery_only`.
   - Pass 5 pages it in the same beat (manual ⇒ owed).
3. **That episode is absorbing.**
   - `manual_required → queued|awaiting_human` is admitted only from `adapter_missing`/`backend_unavailable` (`0127:924-928`).
   - No branch admits `manual_required → waiting_proof`: the chain ends in `ELSE PERFORM spine.eh_refuse('eh_episode_transition')` at `:963`.
   - `UNIQUE(tenant_id,card_id)` (`0127:169`) allows one episode per card.
   - The epoch requires `overlay='contact_attempted'` (`0127:456`).
4. **EM-1 adds the human rung.** `release.py::record_contact_attempt` (`df4ffa79` `release.py:131-185`):
   - its one lock is the card `FOR UPDATE` (:151-153);
   - it is for SMS-only cards (`sms_only:113-128`);
   - the first attempt moves `engaged → contact_attempted`;
   - every attempt stages `redirect.contact_attempted{variant: human_recorded, by, reason, _actor human}`.
   - EM-1's plan measured that the episode stays `manual/no_compatible_predecessor` and that nothing is sent (PLAN-V2 §1.5).
5. **The contract.** 4650 §1 (`exchange/GOVERNED_HANDOFF_CONTRACT_4650.md`, §1): "`engaged`-only cards and source-incompatible historical false SMS callbacks are visible exclusions, never newly eligible sends". Ruling 182 is the authority TL-1 needs to narrow that exclusion for texters with a carrier receipt.

### 0.3 The receipt machinery TL-1 joins
- **`record_dlr` today.**
  - Signature at r17: `send.py:1548-1549`.
  - `_dlr_row:1516-1545` finds only `spine.delivery_projections` rows joined to notices, and refuses an unknown ref with "a DLR for a send this record does not know is refused, never absorbed" (:1532-1536).
  - Retries are bounded by `_DLR_ATTEMPTS = 3` (:1513).
- **After SMS-1 (planned).**
  - `record_dlr(conn, *, tenant_id, provider_ref, status, door=None, wire=None)` (SMS-1 errata :78).
  - An SMS accept is `dispatched`; only the carrier's `delivered` report earns `gateway_accepted`.
  - The receipt seals `{wire, channel}`.
- **U5 (planned), adapters' errata E1, "The route (U5)":** `POST /webhooks/sms/twilio-status`:
  - signed;
  - maps `delivered` → `record_dlr(status="delivered")`, and `undelivered`/`failed` → `failed`;
  - acknowledges `ValueError` (the anti-oracle);
  - answers 204.
- **The adapter (U1)** sends `StatusCallback` with every REST create (errata E1, "The adapter side").
- **The inbound route (AD-2)** answers TwiML `<Response><Message>{reply}</Message></Response>` (adapters PLAN-V2:231). That plan's F-3 lawful default reads "Replies ride Twilio's answer to our webhook (TwiML)" (:680).
- **Precedent for a reply row.** `delivery_projections` requires a notice (`0006:110`, `notice_id uuid NOT NULL`, and an FK to notices at :119-120). The precedent for a texter-facing outbound row with its own `provider_ref` is r17's `spine.ride_back_asks` (`0128:49-96`; `ride_back.py::_send_one:594-662`).
- **DM-1's channel-darkness signal (planned, DM-1a):** `spine.receipt_incidents` and `receipts_dark.py`, E-2's SQL over `delivery_projections` `detail LIKE 'dlr:%'` (errata :70-86).

### 0.4 Canon, the literals, the words
- **§5.8** (`ARCHITECTURE.md:1355-1395`) orders `engaged → contact_attempted(n) ⟲ … → acknowledged … | no-ack → the NEXT contact … ladder exhaustion → the campus manual path + operator page`. The deflection is sealed with "exactly what the reporter was told" (:1358-1360).
- **§5.9's overlay row** (:1480) has no texter cell.
- **§5.6a's SMS row** (:843): gateway-accepted = "carrier DLR `delivered` (carrier-asserted; handset-level only where available)". And :873-875: "The per-channel evidence grounding for every state transition is recorded in the proof log with the raw callback/receipt reference".
- **The literals** `redirect.deflection_sealed` and `redirect.contact_attempted` are registered in `0002:71-72` with a NULL payload band.
- **The statespec** maps `overlay_engage`/`overlay_contact_attempted` to them (`model.py:839-842`). There is no actor or channel dimension.
- **TL-1 needs no new literal, no new overlay state and no statespec change.**
- **The Ledger's word.** `lexicon.ts:266` `'event:redirect.deflection_sealed': 'Shown a better door', // A35-RAT 2026-08-14`, which is seated. The Ledger's headline is keyed by literal only (`Ledger.tsx:209-212`). `event:redirect.contact_attempted` is `null` (:263).

### 0.5 What is witnessed today
- The texter's page at discovery: `test_overlay_release.py::SmsDistressCardIsSeenByTheHumanOnCall` (:261; `_text` :281).
- The web ladder: `test_governed_handoff.py` (fixtures `handoff_fixture:130`, `_second_tenant:2583`, `cutc_on:3239`, `cutc_ratify:3252`, `cutc_card:3275`, `cutc_fake:3283`) and `test_governed_handoff_races.py`.
- EM-1's witnesses (`df4ffa79`, `test_overlay_release.py`).
- **Nothing witnesses an SMS carrier receipt for a reply.** `record_accept`, `texter_replies`, `sms_carrier_receipt`, `predecessor_arrived`, `receipt_incidents` and `surface.*member_sms` each count 0 hits in `packages db verifier web/src tools` at r17 (git grep). `record_accept`/`texter_replies` count 0 on `df4ffa79`, `3d383b9d` and `536e0788`.

## §1 The design

### 1.1 The ladder, exactly (the reading this design takes; see D-1)

| Rung | Web today | Texter under TL-1 |
|---|---|---|
| 0 | tripwire → `engaged`; the deflection renders in the page | tripwire or reserved word → `engaged`; the reply leads with `SMS_EMERGENCY_REDIRECT`, unchanged words |
| **1 — the human** | page owed at `first_due_at` (origin + 60 s) or when manual | **paged at the first beat after intake**, as today (pass 1b; manual ⇒ owed); a named human may record their own attempt (EM-1) at any time while the hold is live |
| 2 — the machine's attempt | the browser confirms the render (`deflection_rendered`) | **the carrier reports the 911 reply `delivered`**: the reply row reads `gateway_accepted`, `dlr:delivered`. At the next beat, pass 1c seals the SMS deflection and the machine's contact attempt, and moves the overlay if it is still `engaged` |
| 3+ — the automatic ladder | bind the standing authority → contact #1 via the fake → `contact_advanced` every step → `ladder_exhausted` → manual | identical: pass 1d moves the episode `manual_required(no_compatible_predecessor) → waiting_proof`; after the fold the incumbent pass 2a binds it; pass 4 runs the same B/C fence and ladder on the same clocks |
| end | a named human's `handoff-confirmed` | the same |
| no receipt / `failed` | (a render that never confirms: no episode, see §9) | **default: rung 1 only.** No deflection is sealed and no ladder runs. The human was already paged. F-2 and C-3 are his |

**Which receipt.** The carrier's status report for the 911 reply itself. No follow-up text is sent in the default (F-1 (3) offers one). The `dlr:` evidence lives on the `spine.texter_replies` row: `state` = `gateway_accepted`, stamped `receipt_at`. It is sealed as `delivery.state_changed{reply_id, from: 'dispatched', to: 'gateway_accepted', detail: 'dlr:delivered', wire, channel: 'sms'}` (D-4).

### 1.2 The store — migration `01NN_the_texter_ladder.sql` (lane S; numbered at integration)

**A. `spine.texter_replies`** — one row per held texted report whose 911 reply a carriage handed to a provider. Shape on 0128's precedent (`0128:49-96`, `:155-162`).
- **Columns:**
  - `reply_id uuid PRIMARY KEY DEFAULT gen_random_uuid()`;
  - `tenant_id uuid NOT NULL REFERENCES spine.tenants`;
  - `card_id uuid NOT NULL`, `report_id uuid NOT NULL`;
  - `channel text NOT NULL CHECK (channel IN ('sms'))`;
  - `state text NOT NULL CHECK (state IN ('dispatched','gateway_accepted','failed'))`;
  - `provider_ref text NOT NULL`, `wire text NOT NULL`, `reply_sha256 text NOT NULL CHECK (reply_sha256 ~ '^[0-9a-f]{64}$')`;
  - `accepted_at timestamptz NOT NULL`, `receipt_at timestamptz`, `created_at timestamptz NOT NULL DEFAULT now()`.
- **Keys:**
  - `FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id)`;
  - `FOREIGN KEY (tenant_id, report_id) REFERENCES spine.reports (tenant_id, report_id)` (`reports_tenant_report_unique`, `0004:89-90`);
  - `UNIQUE (tenant_id, report_id)`, `UNIQUE (tenant_id, provider_ref)`;
  - `CHECK ((state = 'dispatched') = (receipt_at IS NULL))`.
- **No phone number is stored.** The number stays on `spine.reports.reporter_ref`, as `ride_back.py` reads it (:628-631).
- **RLS:** `ENABLE` + `FORCE ROW LEVEL SECURITY`, and the `tenant_isolation` policy (0006's form).
- **Its own function `spine.texter_reply_moves()`:**
  - it fires on `texter_reply_moves` (BEFORE INSERT OR UPDATE OR DELETE, row) and `texter_replies_no_truncate` (BEFORE TRUNCATE, statement), both `ENABLE ALWAYS`;
  - DELETE/TRUNCATE → raise ("a texter's reply is never deleted");
  - INSERT → `state` must be `dispatched`, and `accepted_at := transaction_timestamp()` overrides any supplied value; `receipt_at` must be NULL;
  - UPDATE → `reply_id, tenant_id, card_id, report_id, channel, provider_ref, wire, reply_sha256, accepted_at, created_at` are frozen;
  - the only state edges are `dispatched → gateway_accepted | failed`, plus the identity;
  - on the move, `receipt_at := clock_timestamp()`; frozen after.
- **Anchors:** +2 ALWAYS, +1 RLS. At r17 these read 106 and 64 (`test_migrations.py:1724-1737`), re-measured at the base. Governed FKs +2 (r17 53, `test_tenant_coherence.py:285`) and RI triggers +8 (r17 456, :387, "×4 each"), both re-measured at the base.

**B. Five `CREATE OR REPLACE FUNCTION`s of 0127.** Each restates the **latest** body at integration: ruling 189's amendment 3 and EM-3 also restate some of them (§6 D-11). Each is an `ALLOWED_WEAKENINGS` entry with an authorising comment and a named `db/apply_harness.py` probe (§4).

1. **`spine.eh_predecessor_stage(t,c,stage_id)`** — the SMS arm.
   - Stages are selected with `payload->>'surface' IN ('member_web','member_sms')`.
   - For `member_sms`:
     - the stage payload is exactly `{"surface":"member_sms","report_ref":R,"_actor":{"type":"system_job","ref":"sms_carrier_receipt"}}`;
     - the report is `source_channel='member_sms'`;
     - **a `spine.texter_replies` row for (t, R) exists with `state='gateway_accepted'`**;
     - the prior `redirect.deflection_sealed` stage's payload is exactly `{"surface":"member_sms","report_ref":R,"reply_id":<row>,"reply_sha256":<row>,"wire":<row>,"_actor":{system_job, sms_carrier_receipt}}`;
     - the event checks mirror the web arm (`0127:347-367`) with that actor.
   - The `member_web` arm is byte-equivalent in behaviour.
2. **`spine.eh_predecessor(t,c)`** — counts stages of both surfaces (`0127:376-385`). Otherwise unchanged.
3. **`spine.eh_episode_guard()`**
   - (i) **The revive branch,** inserted before the final `ELSE`:
     - `OLD.phase='manual_required' AND OLD.manual_reason='no_compatible_predecessor' AND OLD.origin_basis='discovery_only' AND OLD.artifact_id IS NULL AND NOT OLD.recovery_pending AND NEW.phase='waiting_proof' AND NEW.manual_reason IS NULL`;
     - the card is SMS-only (`EXISTS` a report, and `NOT EXISTS` one with `source_channel<>'member_sms'`);
     - `src->>'status' IN ('awaiting_fold','eligible')`;
     - `permitted_columns := ARRAY['phase','manual_reason']`;
     - `op := 'predecessor_arrived'`, `details := {from_reason:'no_compatible_predecessor', surface:'member_sms'}`.
   - (ii) **The unconfigured-contact branch** (`0127:826-829`): `(OLD.phase='manual_required' OR OLD.first_due_at<moment)` gains `OR OLD.origin_basis='discovery_only'`.
4. **`spine.eh_page_guard()`** (`0127:1460-1463`): `NOT (e.phase='manual_required' OR e.first_due_at<clock_timestamp())` gains `OR e.origin_basis='discovery_only'`.
   - Today every `discovery_only` episode is born manual and owed.
   - After TL-1 the clause adds exactly the revived texters. They stay owed their page until confirmed, as a web episode is owed after `first_due_at`.
5. **`spine.eh_progress_shape(j)`** (`:1585-1601`): `WHEN 'predecessor_arrived' THEN ARRAY['from_reason','surface']`, validated as `data->>'from_reason'='no_compatible_predecessor' AND data->>'surface'='member_sms'`.

**No literal is added, and no CHECK vocabulary is widened.** The new table's state vocabulary is born with it. `KNOWN_WIDENINGS` (`test_migrations.py:1434`) is unchanged. Its `_COLUMN_VOCABULARY` reads `CHECK (<col> IN (…))` (:1397-1399); whether `_DERIVED_VOCABULARY` reads anything here is measured by the builder.

### 1.3 The code

**`packages/spine/notify/send.py`** (after SMS-1)
- **`record_accept(conn, *, tenant_id, report_id, provider_ref, wire, body) -> str`** — the carriage's half, one transaction:
  - `assert_session_tenant`;
  - refuse a `body` without visible text, a `provider_ref`/`wire` without visible text, and a report that is absent or not `member_sms`;
  - `INSERT … (card from the report, reply_sha256 = sha256(body)) ON CONFLICT (tenant_id, report_id) DO NOTHING RETURNING reply_id`;
  - on conflict, read the row: the same `provider_ref` → return its id (idempotent); a different one → `ValueError` ("one reply per held text");
  - only on insert, stage `delivery.state_changed{reply_id, from: null, to: 'dispatched', detail: 'accept', wire, channel: 'sms', _actor system_job/notify.reply}` on the card.
  - **It has no production caller until F-1's carriage lands (TL-1c).** In Phase 1 tests play it, disclosed in each file, on SMS-1's precedent of the fake carrier's half "played through the library until U5" (SMS1-PLAN §3). A `ponytail:` comment names this ceiling.
- **`_REPLY_MOVE`:**
  - `("delivered","dispatched")→"gateway_accepted"`;
  - `("failed","dispatched")→"failed"`;
  - identities at `gateway_accepted`/`delivered` and `failed`/`failed`;
  - nothing else: `failed` after `delivered` refuses loudly (SMS-1's D-1 (a) parity), and `complaint` refuses.
- **`_reply_dlr(conn, *, tenant_id, provider_ref, status, wire)`:**
  - up to `_DLR_ATTEMPTS`;
  - each attempt is one transaction: read the row by `(tenant_id, provider_ref)`, take the move, return on identity, else a CAS `UPDATE … SET state=%s WHERE … AND state=%s`;
  - stage `delivery.state_changed{reply_id, from, to, detail: 'dlr:<status>', wire (the argument, else the row's), channel: 'sms'}`;
  - **no sibling cancel**: replies have none.
- **`record_dlr`:** when no delivery carries the ref and `door in (None, "sms")`, it calls `_reply_dlr`. If neither table knows the ref, the incumbent refusal sentence is unchanged. The ESP door (`door="email"`) never reaches replies.

**`packages/spine/triage/handoff.py`**
- **Pass 1c, `_RECEIPTED`** (nominate, LIMIT `batch_limit`, ordered `r.receipt_at, c.card_id`). It selects cards where:
  - the overlay is in (`engaged`, `contact_attempted`);
  - a reply exists at `gateway_accepted`;
  - **an episode exists for the card** (discovered, so its page is owed or already written);
  - the card is SMS-only, by the twin clauses of `_SMS_ONLY_ENGAGED`;
  - no `redirect.deflection_sealed` stage with `surface member_sms` exists.
- **`_receipted(conn,t,card,out)`**, one transaction:
  - `_pre(cur,t)`, then `_rows(cur,t,ep)` (the card FOR UPDATE, the head, the episode, then the outbox/attempts: the performer's own lock order, `handoff.py:947-959`);
  - re-read every nomination clause under the locks; if any fails, write nothing;
  - stage the SMS deflection;
  - `UPDATE spine.cards SET overlay='contact_attempted' WHERE … AND overlay='engaged'` (rowcount 0 or 1, both lawful);
  - **if no `member_sms` contact stage exists, stage it — whether or not the swap moved the overlay** (W-3);
  - `out["receipted"] += 1`.
- **Pass 1d, `_REVIVABLE`.** It selects episodes with `phase='manual_required' AND manual_reason='no_compatible_predecessor' AND origin_basis='discovery_only'` on an SMS-only card where `spine.eh_predecessor(…)->>'status' IN ('awaiting_fold','eligible')`.
- **`_revive(conn,t,ep,out)`**, one transaction: `_pre`, `_rows`; `UPDATE spine.emergency_handoffs SET phase='waiting_proof', manual_reason=NULL`. The guard decides; `out["revived"] += 1`.
- **Order in `sweep`:** passes 1, 1b, **1c, 1d**, 2a… 5. Each move runs under `_isolated` (contention counted; other refusals named in `failures`).
- **`_PAGE_OWED`** gains `OR h.origin_basis='discovery_only'`, the twin of the guard's clause.
- **`_source_stage`/`_source_read`** (`:625-718`, read by `read_card_handoff:721-740`) mirror the SQL's SMS arm exactly, so the console's eligibility equals the store's.
- **Words:**
  - the `sweep` docstring's pass list and "WHAT EACH COUNT COUNTS" gain 1c, 1d, `receipted` and `revived`;
  - dated lines under the comments at `:836-866`;
  - "can never gain a compatible predecessor" (:847-848) and EM-1's dated premise lines become false for receipted texters and are struck in the file's own style.

**`packages/spine/console/holds.py`** — `CardHolds` gains three fields:
- `texted_reply: Literal['dispatched','gateway_accepted','failed'] | None`;
- `texted_reply_at: datetime | None` (`receipt_at`);
- `human_attempted: bool` (a `variant: human_recorded` stage exists on the card).

They are read only for SMS-only cards (EM-1's `sms_only`).

**`web/src/console/Holds.tsx`** — EM-1's texted branch:
- renders R-1…R-4 (§3) by `texted_reply`;
- renders EM-1's W-2 only when `human_attempted`;
- EM-1's ⚑ lines and the incumbent ternary stay byte-identical;
- carries "DRAFT, not locked" once (ruling 147).

### 1.4 Transactions, idempotency, locks, clocks
- **Five transaction kinds:**
  - T-accept: `record_accept`, one transaction;
  - T-receipt: each `_reply_dlr` attempt;
  - T-1c: one per card;
  - T-1d: one per episode;
  - the incumbent's own transactions after that.
- **Idempotency:**
  - `record_accept` is unique on the report and idempotent on the same ref;
  - the receipt is an identity on a replay, so no second seal;
  - 1c deduplicates by stage existence under the card lock;
  - 1d's nomination is re-derived every beat.
- **Locks:**
  - 1c and 1d take the performer's order: card → head → episode → outbox/attempts;
  - EM-1's `record_contact_attempt` and `confirm_handoff` take the card only;
  - T-receipt takes only its reply row;
  - **no lock cycle is possible.** 1c reads the reply row without a lock; its state is monotone (dispatched → terminal).
  - Timeouts are 0127's `_start` settings (`lock_timeout_ms 250`, `statement_timeout_ms 2000`, `0127:84`). Contention is retried next beat.
- **Clocks are the database's only:** `accepted_at := transaction_timestamp()`, `receipt_at := clock_timestamp()`, staging `created_at`, and 0127's own `clock_timestamp()` reads. No Python clock decides anything.

### 1.5 Every failure
| What happens | What the machine does |
|---|---|
| The worker dies inside T-1c or T-1d | It rolls back. The next beat re-nominates and redoes it. |
| The worker dies between T-1c and T-1d | The stage exists and the overlay has moved. 1d revives at the next beat (its nomination reads the predecessor). |
| The receipt arrives before the first beat | 1c waits for the episode (`EXISTS`). In one beat 1b discovers, 1c stages, 1d revives, and pass 5 still pages: the `discovery_only` clause (W-1). |
| 1b is refused for that card in a beat | 1c does not stage. The next beat discovers first (W-1b). |
| A named human records an attempt first (EM-1) | 1c still stages the machine's contact. The ladder runs (W-3). |
| A named human confirms during 1c | The card lock serializes the two. If confirmation is first, 1c's re-read sees `handoff_confirmed` and writes nothing. If 1c is first, confirmation proceeds and the mirror ends the episode from `waiting_proof` (`0127:942-956` admits any phase). |
| The receipt webhook dies mid-transaction | It rolls back. Whether Twilio retries a status callback is **not established** (R-0 row 92 names 11200 only). The reply stays `dispatched`; Holds R-1; the human rung runs. |
| Two receipts race | The CAS loser re-reads: an identity, or a loud refusal (`failed` after `delivered`). |
| The carrier reports `failed`/`undelivered` | The row reads `failed`. Nothing is staged and no ladder runs (default; F-2). Holds R-3. |
| The standing authority is missing, expired or revoked, or the owner is unavailable | After the fold, pass 2a manualizes with the guard's own reason (`eh_invalid_reason:1185-1217`). The page was already written or is owed. |
| No seam is configured (no handoff fake) | `_intent` manualizes `adapter_missing` (seam-manual, restorable), as today. |
| The start cap is reached | `eh_budget` → `held.cap`, visible. Texter ladders share the campus's 10 per 70 s (EM-4's measurement must include them). |
| The clock regresses | 0127's `clock_uncertain` path, unchanged. |
| A forged SMS stage is written by application SQL, with no receipt row at `gateway_accepted` | The predecessor is `source_incompatible`. It never binds (W-4). |
| An SMS reply ref arrives through the ESP door | `door="email"` never reaches replies. It is refused (W-5). |
| The receipt comes for a card already confirmed | The row moves. 1c's overlay filter excludes the card. Nothing is staged. |
| A receipts outage (DM-1's incident) | Default: the reply waits; the human rung runs. C-3 is his. |
| A held text that **overflowed** (queued, no card yet) | `record_accept` has no report to name, so no row is written and no ladder runs; the human rung runs after the drain. This is a **Phase-1 ceiling**, D-7 (TL-1b after OV-1/OV-2). |
| A reply-row write is refused by its guard | The carriage's transaction rolls back. The reply was already handed to the provider. The Holds read shows R-4. |

## §2 What the machine may not do
- **Claim** that the 911 reply reached a person on anything weaker than the carrier's `delivered` report recorded on the reply row. The SMS arm of the store's own predecessor function requires that row.
- **Stage** the machine's half before the episode exists. **Delay, hold or suppress** a texter's page: it stays owed from discovery, whatever the receipt does and whatever phase the episode reaches. **Hold** the ladder on DM-1's damper (DM-1's errata E-10, :296: "The machine may never hold, delay or suppress an emergency episode, its ladder or its page").
- **Start** a ladder on a mixed or web card through the SMS arm, or on a reply reported `failed` or never reported (default).
- **Seal** a deflection for a reply that was not reported delivered.
- **Send** anything to the texter beyond the unchanged reply (the default).
- **Cancel** any sibling on a reply's receipt.
- **Delete** or rewrite a reply row.
- **Write** the texter's number into any new row or seal.
- **Decide** a confirmation, an owner, a page acknowledgment or a recipient.
- **Claim** read, ever.
- **What stays a named human's act:** the recorded attempt (EM-1), the handoff confirmation, and the page acknowledgment.

## §3 What a person sees

**The texter.** Nothing changes: the same reply, at once, in the same words (`app.py:239-241` + the received sentence). Under F-1 (3) only, a second text (draft below).

**The on-call.**
- One page when the texted emergency is discovered, as today. It is content-minimal (`paging.py:272-280`).
- No second page in Phase 1: one per episode ever (`paging.py:51-53`).
- Under EM-3 (ruling 128) pages coalesce per campus per beat. See D-9 on ruling 129.

**The operator — the Holds panel's texted row.** Every word below is DRAFT, not seated (SR-5); the panel carries "DRAFT, not locked" (ruling 147); a design door is owed.
- **R-1** (reply `dispatched`): "The 911 reply to this text was accepted by the text provider; the carrier has not reported it delivered yet. The automatic handoff to the safety desk starts only when the carrier reports it delivered."
- **R-2** (`gateway_accepted`): "The carrier reports the 911 reply was delivered at {HH:MM}. The machine recorded that as its contact attempt; the handoff record shows whether the safety desk was reached."
- **R-3** (`failed`): "The carrier reports the 911 reply was NOT delivered. This person may not have the instruction to call 911. Nothing automatic follows; reaching them is a human's to do."
- **R-4** (no reply row): "There is no record that a text provider accepted the 911 reply."
- **EM-1's W-2** ("A named human recorded an attempt …") becomes conditional on `human_attempted`. Today it would be false at a `contact_attempted` that only the machine's receipt caused.
- **The Ledger.** It shows the new SMS deflection under his seated "Shown a better door" (`lexicon.ts:266`) unless F-3 rules otherwise. The machine's contact and `delivery.state_changed` show raw.
- The escalations block is unchanged: TL-1 adds no task.

**The verifier** (the chain of a receipted texter, in order). The export format is opaque to payloads, and the verifier file, a bound file, is unchanged.
1. `report.received`
2. `redirect.handoff_progress{discovered}`
3. `page.sent`
4. `delivery.state_changed{reply_id, to: dispatched, wire}`
5. `delivery.state_changed{…, dlr:delivered}`
6. `redirect.deflection_sealed{surface: member_sms, report_ref, reply_id, reply_sha256, wire}`
7. `redirect.contact_attempted{surface: member_sms}`, as `system_job/sms_carrier_receipt`
8. `handoff_progress{predecessor_arrived}`
9. `handoff_progress{authority_bound}` and the ladder's progress facts
10. `redirect.contact_attempted{schema emergency-handoff/v1, variant governed_staff_fake…}` per accepted attempt
11. `redirect.handoff_confirmed` (human)
12. `handoff_progress{human_confirmed}`

`verifier/EXPORT_FORMAT.md` gains a prose section saying what `surface: member_sms` and `reply_id` mean.

**The maintainer.**
- The handoff organ's report gains `receipted` and `revived`.
- U5's route logs and acknowledges an unknown or refused receipt (the anti-oracle).
- The reply table is append-only.

## §4 The paths

**Product (the builder)**
1. `db/migrations/01NN_the_texter_ladder.sql` — §1.2.
2. `packages/spine/notify/send.py` — `record_accept`, `_REPLY_MOVE`, `_reply_dlr`, `record_dlr`'s reply branch, and words.
3. `packages/spine/triage/handoff.py` — passes 1c and 1d, `_PAGE_OWED`, the `_source_*` SMS arm, the docstring and dated comments.
4. `packages/spine/console/holds.py` — three fields.
5. `web/src/console/Holds.tsx` — R-1…R-4, W-2's condition, the mark. **A design door is owed (ruling 147).**
6. `verifier/EXPORT_FORMAT.md` — a new `##` section, prose only. No line starts `` | ` `` (EM-1's finding about `test_workorder.py:2345-2352`).
7. `ARCHITECTURE_MAP.md` — `python3 -B tools/archmap.py`, then `--check` must print "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (`tools/archmap.py:640`).

**Instruments.** Each is an instrument change under ruling 64: a register entry and a bypass door.

8. `packages/spine/tests/test_migrations.py`:
   - `ALLOWED_WEAKENINGS["01NN"] = ["CREATE OR REPLACE FUNCTION"] * 5`, with the authorising comment naming each probe (`_WEAKENING` includes `CREATE\s+OR\s+REPLACE\s+FUNCTION`, :1321-1325; there is ample precedent, e.g. `"0089"`);
   - the ALWAYS anchor +2 and RLS +1 in the assertion (:1724-1737) and in the docstring's dated lines (:1700-1716, :1344-1357).
9. `packages/spine/tests/test_tenant_coherence.py` — the governed-FK pin +2 (:285) and the RI pin +8 (:387), each with a dated line.
10. `db/apply_harness.py`:
    - a named probe function (e.g. `probe_01NN_texter_ladder`) called beside `probe_0127_governed_handoff` (:2589);
    - its `named=` refusals (:178-199):
      - `eh_episode_transition` (the revive on a web card; on `artifact_missing`; to `queued`);
      - `eh_page_binding` (a page on a `callback_stage` episode not yet due);
      - `eh_progress_binding` (a malformed `predecessor_arrived`);
      - the reply table's own refusals (DELETE, an edge, a frozen column).
    - It uses the shared `spine-scratch-pg` (`:109`), so **only the orchestrator's oracle run executes it**. Makers do not start that container.

**Bound file (ruling 123: the refusal recorded first, an ordinary door, a second door's written NO, one digest, a register entry, a joint revert)**

11. `packages/spine/tests/test_journey_1_member_reports.py` — a words-only, dated correction in commit E. At EM-1's tip (`df4ffa79` :92-112), "ruling 126 chose a named human's own recorded attempt … over an SMS deflection seal, so that seal is no longer a missing half" and "an SMS tripwire card reaches a terminal only through that attempt and then the handoff" become false. Re-read at TL-1's base, after EM-2, EM-1 and U5 have each re-cut the file.
12. `tools/stranger_sources.json` — one digest. Who makes the keystrokes is Q1 of the reserved file (ruling 180).

**The witness maker:** `packages/spine/tests/test_texter_ladder.py` (new) and `web/src/console/Holds.test.tsx` (W-7).

**Incumbents the unit meets, and the move each gets:**
- `test_migrations` and `test_tenant_coherence`: above.
- `test_rls_probe`: enumerates tables at run time (`test_rls_probe.py:10`, :106-108), so it is unchanged and must stay green.
- `test_access_matrix`: no route.
- `test_console_lexicon` and DESIGN §11: no word, unless F-3 (2).
- `test_human_act_actor`: new writers declare `system_job` actors. The census counts `"human"` string constants (`df4ffa79` test_human_act_actor.py:240-246); the builder runs it.
- `test_notice_templates`: none.
- `test_statespec` and `TRANSITIONS.generated.md`: none.
- `test_living_loop`: bound and unchanged; TL-1 adds no organ.
- `test_archmap`, `test_suite_integrity` (the new module's classes), `test_capability_ledger` (bound and unchanged; the row words are the hand's).
- `test_stranger`: refuses until the re-binding.
- **No path of the sealed fifteen. No canon (§7). No lexicon** unless F-3 (2).

## §5 The witnesses, red first

Module `packages/spine/tests/test_texter_ladder.py`, with two database classes.

**Seconds** (estimates, not measured): E-1 and E-2 about 40–55 s (class setup about 20 s, about seven beats, the routes); W-1…W-6 about 25–30 s. About **+70–85 s** in all.

**Partition at r17:**
- r17 has 153 modules dealt `[26,26,26,25,25,25]`.
- The name `test_texter_ladder` lands in **shard 3** and moves 13 modules.
- `test_tl1_texter_ladder` lands in shard 4 and moves 12; `test_sms_ladder` lands in shard 6 and moves 28.
- These were measured by importing `partition` at r17. **Re-deal at TL-1's base**: the queue ahead adds modules.

**E2E construction.**
- The ladder legs run on a second campus inside `gh.cutc_on(self, other)` (`test_governed_handoff.py:3239`), with `cutc_ratify` (:3252) and `cutc_fake` (:3283), and an on-call row (`apply_harness.py:263-264`'s insert).
- The text uses `SmsDistressCardIsSeenByTheHumanOnCall._text` (`test_overlay_release.py:281`).
- Numbers are fixture-built 555-01xx. Provider refs are fixture-built `SM` + 32 hex, the shape U5's route accepts (errata E1).

**E-1 — a texted emergency is paged at once, and on the carrier's delivered receipt it runs the web's governed ladder (end to end).**
- **Failure mode:** a texter's emergency never gets the automatic safety-desk ladder, or gets it without the carrier's word, or loses its immediate page.
- **Steps:**
  1. Text → 200; the reply starts with `SMS_EMERGENCY_REDIRECT`; the card is `engaged`.
  2. A beat (with the fake) → the episode is `manual_required/no_compatible_predecessor/discovery_only`, with exactly one `emergency_handoff` page.
  3. The carriage's half, played and disclosed: `send.record_accept(…)`.
  4. The carrier's half: a signed `delivered` POST to `/webhooks/sms/twilio-status` → 204 if U5 is on the base; else `send.record_dlr(…, status="delivered", door="sms", wire="fake")`.
  5. A beat → `receipted 1`, `revived 1`; both SMS stages exist with exact payloads; the overlay is `contact_attempted`; the phase is `waiting_proof`; the page count is still 1.
  6. A beat → one attempt `(observed, accepted)` and a governed contact stage.
  7. `GET /api/console/cards/{id}/holds` → `texted_reply == "gateway_accepted"`. `GET …/emergency-handoff` → eligibility `eligible`, one attempt.
  8. `POST …/handoff-confirmed` → 200; a beat → `human_confirmed`.
  9. The stranger, `LivingLoop._skeptic` (`test_living_loop.py:2597`), GREEN, with the chain's literals in §3's order. This leg needs TH-1 when the ladder's card-free artifact events share the campus: EM-1 PLAN-V2 change #3 records door 4741 measuring RED at `[coverage]`. See D-8.
- **The first red at the base: an ERROR at step 3** (`AttributeError`: `notify.send` has no `record_accept` — 0 hits at r17 and on the branches). It is an API red, said plainly. Steps 1–2 pass at the base: they are today's truth, kept as the promise.
- **σ:** delete pass 1c's call in `sweep` → red at step 5's overlay assertion.
- **Finite:** no sleep, no clock override, no trigger disablement; the verifier's own `timeout=600`.

**E-2 — a reply the carrier reports undelivered seals nothing and starts no ladder; the human rung stands.**
- **Steps:** the same through step 3; then `undelivered` → row `failed`; two beats → no SMS stage, the overlay `engaged`, the episode unchanged (manual/ncp, same revision), zero attempts, `texted_reply == "failed"`, still one page.
- **First red:** step 3 (API).
- **σ:** `_REPLY_MOVE[("failed","dispatched")] = "gateway_accepted"` → red at "no SMS stage".

**W-1 — the page comes first when the receipt beats the first beat.** Accept and `delivered` are recorded before any beat; ONE beat. Assert the page row exists, both stages exist, and the phase is `waiting_proof`.
- **First red:** API, at `record_accept`.
- **σ:** remove the `discovery_only` clause from `_PAGE_OWED` and `eh_page_guard` → in that beat the episode is `waiting_proof` by pass 5 and unpaged → red at the page.

**W-1b — the machine's half waits for the episode.** As W-1, with 1b made to fail once for that card (patch `handoff._discover` to raise `psycopg.errors.LockNotAvailable` on its first call; `_isolated` counts contention).
- Beat 1: no episode and **no SMS stage**. Beat 2: discovered (manual), paged, staged.
- **σ:** drop `EXISTS(episode)` from `_RECEIPTED` → beat 1 stages; beat 2's pass 1 discovers a `callback_stage` episode whose page is not owed for 60 s → red at "paged at discovery".

**W-3 — a human's attempt never pre-empts the automatic ladder.** EM-1's route first (`POST /api/console/cards/{id}/contact-attempted`), then accept and `delivered`; beats → the SMS contact stage exists, and one governed attempt.
- **σ:** stage the contact only when the swap moved the overlay (the web's rule) → no ladder → red.

**W-4 — the store binds the SMS predecessor to the carrier's receipt.**
- Positive leg: the lawful path → eligible (red at the base: `no_compatible_predecessor`).
- Forged legs, as `spine_app` by SQL:
  - (a) both SMS stages on a card whose reply reads `dispatched` → `source_incompatible`, and it never binds;
  - (b) SMS-surface stages on a web report's card → `source_incompatible`.
- **σ1:** drop the reply `EXISTS` from the SQL arm → (a) binds.
- **σ2:** the same in `_source_stage` → `read_card_handoff` says `eligible` for (a).

**W-5 — the one receipt writer.**
- A replayed `delivered` → no second seal.
- `failed` after `delivered` → `ValueError`.
- A reply ref with `door="email"` → refused.
- A ref in neither table → the incumbent sentence.
- **σ:** remove the identity return → a second seal → red.

**W-6 — the reply table's law** (with probe twins in the harness). DELETE/TRUNCATE refused; a frozen column refused; `dispatched → dispatched`-with-a-new-ref refused; `failed → gateway_accepted` refused; born not `dispatched` refused; an `accepted_at` supplied as past is overridden.
- **σ:** drop the DELETE refusal.

**W-7 (vitest, `Holds.test.tsx`).**
- `{…sms_only: true, overlay: 'contact_attempted', texted_reply: 'gateway_accepted', human_attempted: false}` renders R-2 and not W-2.
- With `'failed'` it renders R-3.
- Fixtures use the type assertion (EM-1's `as CardHolds` precedent).
- **First red:** the R-2 query. **σ:** render W-2 unconditionally.

## §6 Decisions for the orchestrator
- **D-1 — reading "with the human attempt as its first rung".**
  - (R) The human is summoned first (the page at discovery) and stays summoned. The receipt adds the automatic rungs in parallel; a human attempt never pre-empts them.
  - (R′) The automatic ladder starts only after a human's recorded attempt AND the receipt. Cost: an automatic step waits on a human.
  - First R, second R′.
- **D-2 — where the machine's half runs.** In the beat (pass 1c, after discovery), or inside the receipt's own transaction.
  - First the beat. It guarantees the page comes first and takes no card lock in a webhook thread bounded at 10 s. Its latency equals the web's: contact #1 at the beat after the fold.
  - Second the receipt transaction, plus the `discovery_only` clause alone.
- **D-3 — the reply's record.** A new `spine.texter_replies`; or widening `delivery_projections` (its `notice_id NOT NULL`, `0006:110`; every notice reader would meet reply rows).
  - First the new table; second none.
- **D-4 — seal the reply's moves as `delivery.state_changed{reply_id…}`.** The literal has no ruled payload band (`send.py:180`) and no code reader outside the export. Or seal nothing (a failed reply would then be off the record); or mint a literal (the 0002 registry, the statespec, the lexicon, §11).
  - First reuse; second a new literal.
- **D-5 — the module.** New `test_texter_ladder` (shard 3 at r17; it owns no EM-1 or EM-3 file); or classes in `test_overlay_release` (shard 5; shared with EM-1).
  - First new; second the existing.
- **D-6 — do reply receipts feed DM-1's `t_last`?**
  - First no, in TL-1: DM-1's SQL is its own home, named a ceiling for a campus whose only SMS traffic in a silence is emergency replies.
  - Second, a DM-1 errata adds them.
- **D-7 — overflowed held texts.** First a disclosed Phase-1 ceiling plus a follow-on TL-1b after OV-1 (whose 0129 links the queue row to its report) and OV-2's carry-at-drain shape. Second, in TL-1, which then waits on OV-1.
- **D-8 — the stranger leg of E-1.** First base TL-1 on TH-1 if TH-1 lands first. Second split: the ladder on campus O without a stranger; the stranger over a seed-campus texted card whose episode manualizes `artifact_missing` (it proves the SMS seals, not the ladder).
- **D-9 — for EM-3's planner (ruling 129).** First: TL-1's revive is not "the machine resumes". The texter's discovery page stays live, because the human rung is not handed over. Second: treat it as a resume (the discovery page is resolved at revive and re-paged at manual). The second may need his word.
- **D-10 — the actor ref** `sms_carrier_receipt` (names the evidence). Second, `member_sms_surface` (mirrors the web's).
- **D-11 — the restatement order** of 0127's functions with ruling 189's amendment 3 and EM-3. First: whichever integrates later restates every shared function's body whole from the earlier's text, re-runs `test_governed_handoff*`, and its bypass door diffs the bodies. Second: fold all three into one migration (it serializes three units).
- **D-12 — commission an R-0 extension** (documentation only, an investigator with network permission): does Twilio post a delivered or undelivered status for a message created by a TwiML `<Message>` reply, and through which attribute (`action`? `statusCallback`?), carrying which identifiers? R-0's KV-T5 (:164-175) shows no such attribute. F-1 is put only after it.
- **D-13 — the S-1 overlay guard** (EM-1 PLAN-V2 §6, unbuilt). If it is built, its edge list must admit 1c's `engaged → contact_attempted` with the SMS stage in the same transaction. Name it in S-1's plan.

## §7 Forks for the founder (SR-13: every option as offered, the ambitious road named, costs in person terms, first and second recommendation; nothing resolved here)

**F-1 — how the 911 reply is carried so the carrier's receipt can be read** (it collides with the adapters' F-3 default "Replies ride Twilio's answer to our webhook (TwiML)", PLAN-V2:680).
- (1) **TwiML reply, with a status callback naming this reply.**
  - One text, at once, as today.
  - Cost: it rests on a provider behaviour not yet established (D-12), and on a second signed status route that verifies over a per-reply address.
- (2) **The reply sent through the provider's API inside the answer to the text, TwiML only as the fallback.** *The ambitious road.*
  - One text. Every reply the provider accepts has an id, a receipt, and a sealed accept.
  - Cost: the reply waits on our outbound call, a few seconds at most under the adapter's bound; if that call fails, the person gets the TwiML reply and the ladder has no receipt.
- (3) **TwiML reply, plus a second text from the worker that carries the receipt.**
  - Two texts. The second arrives up to a beat (30 s) later.
  - DRAFT — not seated: "If this is an emergency, call 911 or campus safety now. This repeats our reply to your message."
- **Recommendation:** first (1) if D-12 confirms the provider behaviour; otherwise (2). Second (2).
- **Built meanwhile:** all of TL-1, carriage-neutral. `record_accept` is the seam whichever carriage he rules will call (unit TL-1c, after AD-2/U5).

**F-2 — a reply the carrier reports failed, or never reports (outside an outage).**
- (a) **The human rung only.** Ruling 182's letter: the ladder runs "on the carrier's receipt". Cost: the texter least likely to have seen the 911 instruction gets the page and a human, but no automatic safety-desk contact.
- (b) **The automatic ladder anyway**, at once on a failed report, or after a ruled receipt clock, on a predecessor sealed with its true basis ("the 911 reply was not confirmed delivered"). *The ambitious road.*
  - Cost: it widens contract 4650 §1's "never newly eligible" beyond ruling 182's letter, and needs a second SMS predecessor variant with no deflection seal.
  - A provisional `TEXTER_RECEIPT_WAIT_SECONDS = 120` (Registry row 15's ratified per-contact step), entered under ruling 72 if built.
- **Recommendation:** first (b); second (a).
- **Built meanwhile:** (a).

**C-3 (his reserved F-5; `QUESTIONS-RESERVED-2026-10-01.md:75`, not re-decided here).** What each option means in TL-1's code:
- (1) **The ambitious road.** 1c also stages for a texter whose reply is `dispatched` with `accepted_at > dark_since` of an open `receipts_stopped` SMS incident (`spine.receipt_incidents`, DM-1a). The deflection's payload carries `basis: 'receipts_dark', incident_id`, and the SMS arm admits that basis. TL-1 then lands after DM-1a.
- (2) The ladder waits its own receipt clock. If he takes F-2 (b), C-3 (2) is that clock.
- **Built meanwhile:** neither (the reply waits; the human rung runs).

**F-3 — the Ledger's word for an SMS deflection seal.** His seated `event:redirect.deflection_sealed` = "Shown a better door" (A35-RAT 2026-08-14) was seated for the web render. For a text it would rest on a carrier's claim.
- (1) His sentence for both (no code).
- (2) Keyed by surface. *The ambitious road.* DRAFT — not seated: "Texted a better door — the carrier reports it delivered". Raw until he seats it. Cost: a lexicon key, a Ledger change, a design door; it follows SB-1's keyed-by-reason precedent (ruling 171), and the shared lexicon file is serialized with SB-1.
- **Recommendation:** first (2); second (1).
- **Built meanwhile:** (1).

**F-4 — the Holds words.** R-1…R-4 (§3) and W-2's condition. Each is DRAFT, for his seating or striking.

**F-6 — the ledger row** (ruling 175: a new row's metadata is his).
- (1) A new RED row now: "the texter's automatic ladder (ruling 182): the carrier's delivered report for the 911 reply seals the SMS deflection and the machine's contact attempt, and the governed safety-desk ladder runs as for a web report; the human on call is paged at discovery — witnessed end to end by `test_texter_ladder`". *The ambitious road.* The id is the ledger unit's.
- (2) Fold it into G-A4-a's words ("The SMS deflection seal…", `CAPABILITY_LEDGER.md:165`).
- **Recommendation:** first (1); second (2).

**F-7 — canon cells, drafted (ruling 150's shape).**
- **§5.9, `ARCHITECTURE.md:1480`, the On-cell.**
  - Before: "the emergency tripwire (§5.1, model-free) OR U1 fires — overlays the current state; tracks continue; the overlay is a **hold that survives `merged` (via transfer) and blocks every terminal** until `redirect.handoff_confirmed`".
  - After: the same, plus: "— its first move, `engaged → contact_attempted`, is the member surface's confirmed deflection for a web report and, for a texted report, the carrier's delivery report for the 911 reply (sealed `redirect.deflection_sealed{surface: member_sms}`, the founder's ruling 182) or a named human's own recorded attempt (ruling 126); only the carrier's report starts the governed safety-desk ladder for a texter, and the human on call is paged when a texted emergency is discovered, whatever the carrier says".
- **§5.8, after :1387, beside EM-1's pending sentence:** "For a report that arrived by text, the deflection is the 911 reply, sealed only when the carrier reports it delivered (`redirect.deflection_sealed{surface: member_sms}`, carrier-asserted as §5.6a's SMS row grounds it); that report is the machine's contact attempt and starts the same governed ladder a web render starts. A reply the carrier reports failed, or never reports, seals no deflection and starts no ladder; the human on call, paged at discovery, and a named human's recorded attempt (ruling 126) carry that person (the founder's ruling 182)."
  - This sentence states F-2 (a). Under F-2 (b) its last clause changes.
- **Recommendation:** ratify as drafted; second, his own words.

**Provisional numbers:** none in the default build. Only under F-2 (b) or C-3 (2), as above. **Holds of ruling 124:** none needed.

## §8 The cut
| # | Unit | Who | Base | Done when (evidence) |
|---|---|---|---|---|
| 0 | D-12's R-0 extension | an investigator with network permission | — | the documented answer, quoted, with URL and date; feeds F-1 only |
| 1 | TL-1/W | a witness maker, not the builder | the stack's tip carrying SMS-1, EM-2 and EM-1 (U5 and TH-1 if landed; D-8) | `SPINE_TEST_WORKER=<id> python3 -B -m unittest packages.spine.tests.test_texter_ladder` ends `FAILED` with exactly the §5 first reds (API reds named as such); `npm --prefix web test` fails W-7 only; `npm --prefix web run build` exits 0 |
| 2 | TL-1/B | the builder | 1 | A: migration and product. B: instruments (register). C: the map. D: EXPORT_FORMAT. E: journey 1 words, with `check_source`'s refusal recorded first, verbatim. Then: the module `OK`; incumbents each `OK` (the next row); every σ red, then reverted, its diff kept; the archmap check line printed |
| 3 | Doors | four, none of whom built it | 2 | an ordinary door (all of it, and journey 1 at E); a bypass door (ruling 64's question over 8–10, and ruling 123's question over E: "does this bind unreviewed bytes or weaken the instrument?" → NO); a design door on `Holds.tsx` (ruling 147) |
| 4 | The hand | — | 3 | one digest in `tools/stranger_sources.json` (Q1/ruling 180); register entries; ledger words (F-6 is his); a digest line; landed in lane S under ruling 89 |
| later | TL-1c (the carriage, after F-1, AD-2/U5); TL-1b (queued texts, after OV-1/OV-2); the F-2 (b) and C-3 deltas on his answers | | | |

**Incumbents the builder runs:**
- `test_governed_handoff`, `test_governed_handoff_races`, `test_overlay_release`, `test_sms_inbound`;
- `test_cascade_cancel`, `test_delivery_receipt_matrix` (`record_dlr`), `test_wire_twilio` (if U5);
- `test_migrations`, `test_tenant_coherence`, `test_rls_probe`, `test_human_act_actor`;
- `test_console_holds`, `test_console_design`, `test_console_lexicon`, `test_console_route_guard`;
- `test_statespec`, `test_suite_integrity`, `test_archmap`;
- journeys 1 and 2, `test_living_loop`, `test_stranger`.

The db-apply probes are judged by the bypass door's reading and by the orchestrator's oracle run (it uses the shared `spine-scratch-pg`).

**Order.** After SMS-1 (lane M), EM-2 (M), EM-1 (M) and U5. **Lane S, the stack's queue**, serialized with ruling 189's 0127 amendment 3 and EM-3 (D-11).

**File owners:**
- `handoff.py`: EM-1 (comments) → TL-1 → EM-3.
- 0127's functions: the later unit restates.
- `send.py`: SMS-1 → TL-1.
- `holds.py` and `Holds.tsx`: EM-1 → TL-1.
- journey 1 and `stranger_sources.json`: EM-2 → EM-1 → U5 → TL-1, each re-cut.
- `lexicon.ts` and DESIGN §11: only under F-3 (2), serialized with SB-1.
- DM-1: nothing shared by default; C-3 (1) puts TL-1 after DM-1a.
- SB-1: nothing shared by default.

**Beside each other:** W can start as soon as its base exists. TL-1 runs beside DM-1a, RA-1 and OV-1 (disjoint files), though their migrations are queued.

## §9 What I could not establish
- **Twilio and the TwiML reply:** whether it yields delivered or undelivered status callbacks, and with what identifiers (D-12). Also whether Twilio retries a failed status callback.
- **Unlanded bytes:** SMS-1's `record_dlr` as built, U5's route as built (and the orchestrator's D-17 decision), EM-1's and EM-2's landed bytes, ruling 189's amendment 3 and EM-3's design. Every line number on them is from the branches or plans named.
- **TH-1's head checkpoint covering card-free artifact events** (E-1's stranger leg; D-8).
- **Measurements I did not take:**
  - any test's seconds;
  - the anchors and pins at TL-1's base;
  - whether `test_migrations`' `_DERIVED_VOCABULARY` or the human-act census reads anything TL-1 adds;
  - whether any incumbent asserts the handoff organ's whole report dictionary. My greps found none, but a grep is not proof of absence (THE_HANDOFF §8).
- **Production carriage:** whether the inbound route can lawfully hold an SMS adapter (F-1 (2)) — the app process has none today.
- **An adjacent finding, by reading only, not driven, for the hand to classify:**
  - a web `engaged` card whose render callback never arrives is never discovered by the handoff organ, and so never paged by it;
  - pass 1 takes only `contact_attempted` cards (`handoff.py:841-845`), the comment at :836-838 keeps web `engaged` cards out, and `paging.py`'s three arms page none;
  - a texter, by contrast, is paged at discovery.
- **Not read whole:** the documents listed in the Basis. Rulings 126–129 were read in C's copy only.

## Closure
- **Worktree.** `<S>/4810/wt` (detached at `d3c31be4`) was read only. `git status --porcelain --ignored` printed nothing. It was removed with `git worktree remove --force` (rc 0), and `git worktree list | grep -c scratchpad/4810` → 0.
- **Scratch.** My scratch script `<S>/4810/shard.py` (a read-only partition import) was deleted. `<S>/4810/` is empty.
- **Container.** None started. `docker ps` lists none with 4810.
- **Not done:** no database, test, network, `gh`, push, commit, stash, `cd` or `pkill`. I touched no other agent's tree or container.
- **Walls.** No walled path was opened, and the vault was not opened. **Disclosed:** one `git ls-files | grep` listing printed three file *names* under `sheets/`. No content was opened or used. No phone number or provider reference is written here as a literal; the data is fictional.
- **The harness refused nothing.**
- **Written:** nothing but this hand-back.
