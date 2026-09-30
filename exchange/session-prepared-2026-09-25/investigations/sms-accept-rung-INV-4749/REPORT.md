*Saved by the orchestrator from investigator 4749 (the SMS accept rung)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4749: canon's SMS delivery row against the code's accept rung

**The short answer.** This is a real collision, and nothing in the record has settled it. Canon's evidence table has not changed since 2026-07-18. The code's reading began on 2026-08-07 as a rename that nobody argued for. It was justified in writing on 2026-08-11 by a comment that misquotes the table. Ruling 71 asked him which two channels Phase 1 uses. The SMS rung appears only inside the option's own description.

The reading that matters most for people is the last-inch sweep. Under the code's reading, the SMS 30-minute timeout he ratified on 2026-08-11 times nothing (the code says so itself). A text that the provider took but no carrier ever delivered counts as "reached" forever, so nobody is sent to reach that person. No real wire exists today.

## Basis

**The tips I read**
- `main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. I read it in my own detached worktree `<S>/4749/wt` (made from W2, removed at the end).
- r17 = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. I read only `packages/spine/ride_back.py` and `0128`, by `git show`/`git grep` against W2's object store. I made no worktree for it.
- Records checkout C at `6f5db3c31`, read-only.
- DL-1's unpushed branch, read-only at `bd16bd18d` in maker 4733's worktree (see Closure).

**Effort.** Extra-high, as my definition pins it. The founder asked for high; I ran as defined.

**Where the brief is wrong or imprecise against the bytes.** Every observation line was checked. These are the differences:
1. **"A successful create returns status `queued`."** R-0 quotes what `queued` *means*: "The API request to send an outbound message was successful and the message is queued…". It also quotes `accepted` as "[Messaging Service only] Twilio has received your API request…" and "201 Created" (`R0-RECORD.md:77,79`). No quoted sentence says the create response carries `queued`. That is an inference, and a Messaging-Service send documents `accepted` instead.
   - **Every Twilio quotation in R-0 is marked [Q]:** text returned by the fetch tool's summarising model, not byte-verified (`R0-RECORD.md:45`). I carry that hedge everywhere below.
2. **The R-0 record is untracked in C** (`git status` prints `??` for its directory). It is on disk, not committed.
3. **Migration 0088 is the one that matters most and the brief does not list it.** It adds `sending → dispatched` and carries the sentence "a Twilio accept IS the gateway rung on that channel, per the same table" (`0088:34-38`). I have included it.
4. **"The delivery-matrix witnesses now at their doors."**
   - DL-1's maker 4733 has reported: branch `claude/dl1-delivery-matrix-4733` at `bd16bd18d`, not pushed.
   - Door 4746 is briefed (`C: briefs/r17-DL1-delivery-state-matrix-DOOR-4746.md`). Whether it has returned: not established.
   - The adapter plan (INV-4730) was refused by door 4743 (C `PRESUMED_RULINGS.md` PR-187 (6)). AD-1 is not built.
5. **r17's green status** is taken from the brief; I did not measure it.
6. **Everything else in the observation checks out:**
   - canon's row is at `ARCHITECTURE.md:843`;
   - "states never coerce upward, and no aggregate counts a lower state as a higher one" is at `:836-837`;
   - the send-path comment is at `send.py:137` and the mapping at `send.py:153`;
   - `carrier_delivered` is "the DLR's hand-off fact" at `0070:16-17`;
   - ruling 71's words are at `RULINGS_2026-09-24.md:399-401`.

## 1. The history: was this ever decided, doored or put to him?

**The answer is no: it is a live collision.** In date order:

- **2026-07-18, `dd173741c`: canon's table is written, and the SMS row has not changed since.**
  - `git log -S` on "provider API accept", on "carrier DLR \`delivered\`" and on "counts a lower state as a higher one" each returns only `dd173741c`.
  - I extracted the row at `f6fba9d1a`, `dd173741c`, `de32681d6`, `2f01917e1` and `aec4670ba`: it is identical at every one.
  - The research that fed the table has the same ladder: "SMS: submitted → carrier DLR (what "delivered" actually means…) → read = only via link-tap/reply" (`RESEARCH.md:404-406`).
  - B-13 is built on that reading: "Escalation **clustering** damps the DLR-brownout storm" (`DECISIONS.md:1047-1048`). Canon: "a provider-wide DLR brownout that trips many timeouts at once" (`ARCHITECTURE.md:854-855`). That storm can only happen if SMS timeouts wait on carrier receipts.
- **2026-08-07: the D1 spec named its own rung.** "queued → provider_accepted → carrier_delivered / failed" (`fix_plan.md:9711-9714`). Migration 0069's table has `'provider_accepted','carrier_delivered'` (`0069:64-66`).
- **2026-08-07, `b214badee`: the D1 cure moved the send path onto 0006's ratified table.** That table's states are `'dispatched','gateway_accepted','confirmed_read'` (`0006:114-116`).
  - In `send.py` the diff is a rename: `-to="provider_accepted"` / `+to="gateway_accepted"`.
  - 0070 widened the CHECK with `carrier_delivered` "(the DLR's hand-off fact — DISTINCT from confirmed_read…)" (`0070:16-17`).
  - 0070 gave `dispatched` no way in: the only accept edge is `('sending','gateway_accepted')` (`0070:58-67`).
  - The commit message argues the consolidation (F5). No sentence in it compares the SMS rename with §5.6a's SMS cell.
- **The D3 door read the email cell against the table and nothing on SMS.** Its finding: "(c) **Email's `gateway_accepted` sits one rung above §5.6a's table** (ESP-accept recorded as the MX rung…)" (`fix_plan.md:17908-17911`).
- **2026-08-11, `2d05a0eba` (the email ladder):**
  - The commit read the email row column by column: "ESP accept = dispatched; recipient MX SMTP 250 = gateway_accepted". Its message says "_ACCEPT_STATE lands email at dispatched, SMS byte-identical".
  - It wrote `send.py:137`: "SMS — "provider API accept" IS the gateway-accepted cell". That phrase is the SMS row's *dispatched* cell (`ARCHITECTURE.md:843`).
  - The comment's citation, `ARCHITECTURE.md:799` (`send.py:133`), was the **Email** row at that commit: `git show 2d05a0eba:ARCHITECTURE.md` line 799 is "| Email | ESP accept | recipient MX SMTP 250…". The SMS row was then line 797.
  - `0088:34-38` repeats the claim. The door (panel lens A) admitted email pieces 1–4, and its record (`0833812dc`, `fix_plan.md`) says nothing of SMS.
- **2026-08-11, his ruling 4:** "SMS channel-timeout 30 min from dispatch · email 60 min · … unreached HIGH-NEED pages the named human immediately at timeout" (`fix_plan.md:8647-8650`; `restore_reach.py:3-6`).
  - After R6 flag 5 (2026-08-12) the code records: "**the ratified SMS 30-minute window now governs no reachable row.** An SMS's accept rung IS `gateway_accepted` (`_ACCEPT_STATE`), which is AT the bar" (`restore_reach.py:55-61`).
  - Book V's gap V-U06 quotes that sentence beside an unruled item (`crucible/BOOK_V_THE_GAP_LIST.md:1003-1005`). The rung itself was never put to him as a question.
- **2026-08-11 and 2026-08-14: his locked drawing and the lexicon sitting.**
  - The drawing reads: L302 "sent = gateway_accepted"; L400 "**gateway_accepted** is the most this room will claim — never "read""; L433 "gateway_accepted — the ceiling claim" (`design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:302,400,433`; locked per `DESIGN.md:3-6`).
  - At A35-RAT the word `delivery:gateway_accepted` stays raw (`lexicon.ts:79-81,97-99`).
  - These settle a *word*. None says which evidence earns the SMS gateway rung.
- **2026-09-24, D-7 → ruling 71.** It was asked about the channel pair: "Which pair does the floor read?" (`RULINGS_2026-09-24.md:392-397`).
  - The rung sits in option A's description: "an SMS row reaching gateway_accepted, an email row dispatched: honest states of a fake" (`:399-401`; the hand's brief at `DECISION-BRIEF-2026-09-24.md:314`).
  - "Amends or narrows" names AC-1's floor phrase and GROUNDWORK §6's channel sentence. It does not name §5.6a (`:412-420`).
- **2026-09-24: door 4448 held `_ACCEPT_STATE` as built.** "SMS rows reach `gateway_accepted`, email rows exactly `dispatched`… | **Held**" (`DOOR-4448.md:163`). It did not compare the SMS row with canon.
- **Late September: investigator and maker 4650 saw it and deferred to ruling 71.**
  - Investigator 4650: "`ARCHITECTURE.md:840–846` places SMS provider API accept at dispatched and carrier DLR at gateway; `send.py:137–153`… describe provider accept as gateway… Ruling71 later explicitly names the current fake-wire accept states. I therefore **do not declare a fresh founder fork merely from the older table**" (C `makers/delivery-matrix-INVESTIGATE-4650.md:22`).
  - Maker 4650, on `main`: "Shipped code alone was not treated as ratification. This unit keeps the admitted current labels" (`evidence/makers/delivery-receipt-recovery-2026-09-30/MAKER-4650.md:79`).
  - The model on `main` says: "The older ARCHITECTURE SMS label history is not renamed here" (`packages/spine/tests/delivery_receipt_model.py:8`).
  - I found no rung remark in door 4645's report.
- **2026-09-30:** investigator 4744 raised it as G-2 (`R0-RECORD.md:644-648`). PR-187 lists among "What stays the founder's": "the SMS rung if it proves a collision" (C `PRESUMED_RULINGS.md:1910`).

**Searches that found nothing further** (walls excluded throughout):
- `DECISIONS.md`, `FORKS.md`, `GROUNDWORK*.md`, `RESEARCH.md`, every `exchange/RULINGS_*.md`, `exchange/DOCKET-*.md`, `STANDING_AUTHORITY.md` and `CHECKER_CHANGES.md` for gateway accept, DLR or provider accept: only the lines cited above.
- `evals/records/` (md files): one unrelated anchor note.
- C's `PRESUMED_RULINGS.md` for rung, DLR or 5.6a: only PR-187.
- `exchange/SEATED_SENTENCES_2026-09-24.md`: no delivery-state word at all.

**Was the five-state ladder ever ratified as canon? No.**
- `carrier_delivered` appears in none of `ARCHITECTURE.md`, `ARCHITECTURE_MAP.md`, `GROUNDWORK.md` or `DECISIONS.md` (a scoped `git grep -c` printed no file).
- Canon names three states: `:50` "dispatched / gateway-accepted / confirmed-read"; `:835` "the three honest states"; the table header at `:840`.
- The fourth rung exists by the hand's declared widening (`test_migrations.py:150-162` `ALLOWED_WEAKENINGS["0070"]`; `KNOWN_WIDENINGS` at `:1435-1436`). It was doored as a consolidation, not as a canon rung.

**Did a door ever read the SMS cell against the table? None that I found.** The D3 door did it for email. Door 4448, lens A and door 4645 did not. Investigator 4650 did, and did not raise a fork because of ruling 71.

## 2. What each reading tells each person today

**The verifier (the stranger holding the export)**
- Every move seals `delivery.state_changed` with `{delivery_id, from, to, detail, wire, channel}` (`send.py:248-251`).
- `verifier/EXPORT_FORMAT.md` names no delivery state. `payload` is "opaque to the verifier" (`:84`). It "does not certify … fake receipt authenticity, human acknowledgment or physical delivery" (`:583-586`).
- So the stranger's only published glossary for `gateway_accepted` is canon §5.6a. Read by column, an SMS `sending → gateway_accepted` says a carrier's delivery receipt said delivered. Today it is a fake's accept (`wire: fake`); after activation it would be Twilio's 201.
- Under the code's reading, nothing published tells the stranger what the word means. Only code comments do.

**The operator (the case room)**
- Each `(channel, state)` rung renders with the seated tier sentence *the wire proves {state}, no more — never a read* (`CaseRoom.tsx:270-272`; A44-RAT 2026-08-16). The state is raw by his rule. Everything but `confirmed_read` and the two fates is classed `presumed` (`notice_read.py:44-56,118-124`).
- An SMS row after a provider accept therefore reads "the wire proves gateway_accepted, no more".
  - Under canon's reading that sentence is untrue until a carrier receipt arrives.
  - Under the code's reading it is true in the code's own vocabulary.
- `carrier_delivered` and `dispatched` are `null` and render raw (`lexicon.ts:351-353`).
- The drawing's "sent = gateway_accepted" terms tail is not rendered by any code: a grep of `web/src` finds it only in comments.

**The recipient**
- A recipient sees no delivery state.
- The notice page's prefetch window anchors on `accepted_at` (`app.py:1146-1157,1204`). That column is stamped at the first accept-class rung (`send.py:195-204,220-221`), which is the same moment under either reading.
- The recipient's real stake is the last inch.

**The last-inch sweep**
- It treats as reached: `_REACHED = ("gateway_accepted", "carrier_delivered", "confirmed_read")` (`restore_reach.py:225-227`; used at `:442,:460`).
- **Under the code's reading:** an SMS row is reached the moment the provider accepts it. The ratified SMS window "has nothing left to time" (`restore_reach.py:55-61`; `test_restore_reach.py:204-207,275`). A person whose text the provider took and no carrier ever delivered stays reached for good: no task, and no page even if they are high-need.
- **Under canon's reading:** the provider accept is `dispatched`, below the bar. With no carrier receipt by 30 minutes the person is unreached, and a high-need person pages the named human (ruling 4).
- Canon's B-13 cluster damper assumes exactly this. It is **NOT FOUND** in production code: a grep of `packages/spine` for `brownout|B-13|cluster|channel-failure|cohort` found only unrelated `CLUSTER` hits in `proof/`.

**The confession tally ("did we tell that person?", D-034)**
- It counts an SMS `gateway_accepted` row as reached (`confession.py:1430-1433,1588-1590`).
- **Under the code's reading:** yes, on Twilio's word.
- **Under canon's reading:** Twilio's word is our vendor's word. The tally's own docstring rejects exactly that for email: "while the worker recorded an ESP receipt at the MX rung, this tally answered YES on our own vendor's word" (`confession.py:1484-1486`).

**Aggregates that count a lower state as a higher one**
- **Under the code's reading:** none found. Both reached-sets are "gateway or better" on the code's own ladder, and the case room lists rungs separately.
- **Under canon's reading:** `restore_reach` and `confession_reach` each count an SMS row whose only evidence sits in canon's *dispatched* cell as reached. That is what `ARCHITECTURE.md:836-837` forbids.
- `run_send`'s `accepted` count (`send.py:955,1038`) mixes the two channels' accepts. It documents itself as "a row DRIVEN, which is not the same fact as a row REACHED" (`:1039-1042`) and is never shown as reach.

**The floors**
- **AC-1**, "delivery states present in the export" (`RULINGS_2026-09-24.md:392-393`): met under both readings.
- **AC-3**, "zero upward coercions" (`MERGED_FLOORS_PROPOSAL.md:55`):
  - Under canon's reading, every SMS accept is a coercion. Under the code's reading there are none.
  - DL-1 counts a coercion when the store admits a pair its model refuses (`test_delivery_receipt_matrix.py:682-683,721` at `bd16bd18d`).
  - Both the store and the model hold `sending → gateway_accepted` lawful, and the model sets `ACCEPT["sms"] = "gateway_accepted"` (`delivery_receipt_model.py:45-49` at `bd16bd18d`). So DL-1 cannot see this question by construction.

**Ledger rows that quote a rung:** AC-3 (`CAPABILITY_LEDGER.md:139`), R-S7.ceiling (`:290`) and J-3 (`:224`). L-S7 (`:134`) quotes none.

**The reporter (r17 only)**
- Ride-back seals `verification.ride_back_sent` with `"outcome": outcome` (`ride_back.py:421-425`), where `outcome = "gateway_accepted"` on an SMS provider accept (`ride_back.py:649`, at `d3c31be4`).
- That carries the code's reading into a new sealed payload.

## 3. The rungs against the providers' facts (R-0 only)

**Twilio.** The meanings are R-0's [Q] quotations, not byte-verified (`R0-RECORD.md:79,97`).

| Twilio status | What Twilio says it means [Q] | (a) canon as written | (b) the code |
|---|---|---|---|
| `accepted` (Messaging Service) / `queued` | "Twilio has received your API request…" / "The API request … was successful and the message is queued…" | **dispatched** ("provider API accept") → `dispatched` | `gateway_accepted` |
| `sending` | "in the process of dispatching … to the nearest upstream carrier" | no cell; stays `dispatched` | no word; stays `gateway_accepted` |
| `sent` | "The nearest upstream carrier accepted the outbound message." | no cell (the gateway cell needs a delivery receipt); stays `dispatched` | no word; stays `gateway_accepted` |
| `delivered` | "…confirmation of outbound message delivery from the upstream carrier." | **gateway-accepted** → `gateway_accepted` | `carrier_delivered` |
| `undelivered` / `failed` | a receipt "indicating that the outbound message was *not* delivered" (`failed`'s own meaning is not in R-0) | down to `failed` (canon's SMS row is silent on demotion) | `failed` |
| read | WhatsApp only | never | never |

- **No route on `main` turns Twilio's `MessageStatus` into `record_dlr`'s words.** The only SMS route is `POST /webhooks/sms/inbound`, for inbound messages (`app.py:704`). The SMS receipt callback "lands with the real Twilio adapter" (`send.py:47-49`).
- **By reading, not driven:** `POST /webhooks/email/events` finds a row by provider ref and checks no channel (`app.py:878-891`; `send.py:1516-1545`). A `delivery` event carrying an SMS row's ref would therefore move that row to `carrier_delivered` (`send.py:1482`). No SMS row exists in a running process today (L-S7: "a running process wires no provider").

**SES.** R-0's quotations here are [V], verbatim.
- `SendEmail` 200 with a `MessageId` "generated when the message is accepted", and "It's possible for Amazon SES to accept a message without sending it." That is ESP accept, `dispatched`, under both readings.
- The `Delivery` event's timestamp is "when Amazon SES delivered the email to the recipient's mail server", and `smtpResponse` is "The SMTP response message of the remote ISP that accepted the email". That is the MX 250, `gateway_accepted`, under both readings (`R0-RECORD.md:190,236`; `ESP_EVENTS` at `app.py:310-311`).
- Bounce goes to `failed`. Complaint goes to `failed` plus a suppression (ruling 7). Open and Click never count as read.

**Side by side.** Under canon as written, both channels' provider accepts land on the same rung. Both gateway rungs then mean the recipient's side of the network answered: the recipient's mail server, or the carrier. Under the code's reading, SMS gets the gateway rung for the provider's own answer, one hop earlier than email.

**One observation.** Twilio's `sent` is the only Twilio fact that is literally a carrier accepting the message. Canon's table has no cell for it.

## 4. Sentences on `main` that one reading makes false

**False under canon's column reading**
1. `send.py:137-138`: "SMS — "provider API accept" IS the gateway-accepted cell".
   - This is false as a statement about canon's *text* under either reading: the quoted phrase is the dispatched cell (`ARCHITECTURE.md:843`).
   - Its citation, `:799` (`send.py:133`), was the Email row when it was written.
2. The same claim, "per the same table / canon's evidence table", appears at:
   - `send.py:27-30`;
   - `0088:34-38`;
   - `test_migrations.py:394-396`;
   - `test_send_worker.py:266-267`;
   - `restore_reach.py:105-108`.

   Each is false as a reading of the table and true as a description of the code.
3. `0089:39-41`, and its catalog comment `0089:73-79`: "(sms: gateway_accepted; email: dispatched, per §5.6a)".
4. The AC-3 ledger row (`:139`): "Delivery states never coerce upward".
5. The R-S7.ceiling ledger row (`:290`): "A delivery row never claims more than its channel can know". It is false while an SMS row sits at `gateway_accepted` with no carrier receipt.
6. The J-3 ledger row (`:224`): "one of the four residents is reached". Okafor's row carries a fake's accept only, so under canon it is not "gateway-accepted-or-better".
7. Ruling 71's option text: "an SMS row reaching gateway_accepted … honest states of a fake" (`RULINGS_2026-09-24.md:400-401`; `DECISION-BRIEF-2026-09-24.md:314`). "Honest" is false for the SMS half under canon's reading. It is his selected text, so this is his to read, not the hand's.
8. The seated tier sentence as rendered for an SMS row: "the wire proves gateway_accepted, no more" (`CaseRoom.tsx:272`). It is untrue under canon until a carrier receipt arrives.
9. `delivery_receipt_model.py:5-6` on `main`: "Ruling71 … selects SMS/email fake wires and their accept states". Ruling 71's own text does not say that. On DL-1's branch: `ACCEPT … (§5.6a's table, ruling 71's wires)` (model `:48-49` at `bd16bd18d`).

**False under the code's reading**

10. `confession.py:1425-1426`: "`gateway_accepted` says the far side of the channel took the bytes (a carrier on SMS…)". The code writes that rung on the provider's API accept. By Twilio's words, a carrier accepts only at `sent`, which comes later.
11. `notice_read.py:49-50`: "`gateway_accepted` is the ceiling this room will claim". The same read classes `carrier_delivered` one line later (`:52`), and that rung sits above it.
    - The same claim is in the locked drawing's L400 and L433, and in `DESIGN.md:328,463-464,517-518,766,829`.
    - It is false only for an SMS row at `carrier_delivered`, which today only tests reach.
    - These are his drawn words: a fork for him, not a fix for the hand.
12. Canon itself goes stale under this reading:
    - `ARCHITECTURE.md:843` (the SMS row);
    - `:849-853` (the unreached law has no SMS clock to run);
    - `:854-862` (B-13's receipt brownout can trip no SMS timeout);
    - `:50` and `:835` (three states, where the store has a fourth rung on the ladder).
13. Ruling 4's SMS 30-minute timeout is not false text, but it times nothing (`restore_reach.py:55-61`).

**Independent of the fork, P3, flagged here and not judged**

14. The citation `ARCHITECTURE.md:799` has rotted. On `main` that line is §5.6's lifecycle prose; the table is at `:840-846`. It is cited at:
    - `send.py:28,133,1408`;
    - `app.py:836`;
    - `email.py:13`;
    - `0088:3`;
    - `test_cascade_cancel.py:19`;
    - `test_confession.py:2611`;
    - `test_migrations.py:375`;
    - `test_send_worker.py:254`.
15. The seated `delivery:failed` sentence, "the carrier failed it — nothing reached them" (`lexicon.ts:369`, A35-RAT row 12), also renders in two cases where no carrier was involved:
    - a provider's refusal at the wire (`send.py:1027-1031`);
    - email, where "Email has no carrier" (`confession.py:1479`).

    These are his words; I record this only as an observation.

**True under both readings.**
- The AC-1 row (`:137`) and the L-S7 row (`:134`).
- `EXPORT_FORMAT.md`, which names no state.
- The bound disclosures, e.g. "every `gateway_accepted` and `dispatched` below is a fake's accept" (`test_living_loop.py:65-68`; `test_journey_3_recipient_guided.py:102-104`). These describe the code truly.

## 5. The fork, laid out (nothing resolved)

### Option A: canon follows the store

**Draft for his ratification (the hand enacts canon only after his word).**

Replacement for `ARCHITECTURE.md:843`:

`| SMS | — (on SMS the provider's API accept is the gateway fact, recorded at gateway-accepted) | provider API accept — the SMS gateway took the message; not a carrier, not a handset | **never** — link-tap proxy only, bot-filtered, branded short domain | read does not exist on SMS; above gateway-accepted sits **carrier-delivered** — carrier DLR \`delivered\` (carrier-asserted; handset-level only where available); DLR fidelity varies by carrier — measured empirically at pilot |`

Add one sentence after the table: "SMS carries a fourth rung between gateway-accepted and confirmed-read — carrier-delivered, the carrier's DLR (store state `carrier_delivered`)." Also amend "three" at `:835` and at `:50`.

- **What each person is told.** The export's word becomes true for strangers. The operator's view is unchanged. The last-inch sweep keeps counting an SMS as reached on the provider's word, so the SMS 30-minute clock stays empty and B-13 has no SMS case.
- **Cost.** His canon text, plus two comment corrections (`confession.py:1425-1426`, `notice_read.py:49-50`). No migration, no bound file, no test change.
- **What breaks or stays broken.**
  - His drawing's "ceiling" words stay false for an SMS row at `carrier_delivered`.
  - A person whose text the provider took and no carrier delivered is never handed to a human.

### Option B: the code follows canon as written

The provider's SMS accept becomes `dispatched`, the carrier's `delivered` becomes `gateway_accepted`, and `carrier_delivered` goes unused on SMS.

**What changes in product code**
- `send.py:153`: `"sms": "dispatched"`.
- `_DLR_MOVE`'s SMS keys (`send.py:1482-1485`):
  - `(sms, delivered, dispatched) → gateway_accepted`;
  - identity keys at `gateway_accepted` and at `failed`;
  - `(sms, failed, dispatched) → failed`;
  - **a decision** for `(sms, failed, gateway_accepted)`: demote it, as email's "(bounces demote)" does, or refuse it loudly, as today's posture after `carrier_delivered` does. Canon's SMS row is silent on this.
- **The sibling cancel** is keyed on `to == "carrier_delivered"` (`send.py:1677,1701`). It must be re-keyed to "sms and `gateway_accepted`", and never fire on email's MX 250 (the trap `send.py:1714-1726` names).
- **The last-inch sweep:**
  - `restore_reach._REACHED` is unchanged, but the SMS 30-minute window comes alive;
  - the defensive `" delivered first"` arm (`restore_reach.py:306-325`) becomes live if an SMS `gateway_accepted` can demote.
- **The confession tally:** no code change. SMS reads `pending` until the carrier's receipt.

**The store**
- No edge changes. 0089 already admits `sending→dispatched`, `dispatched→gateway_accepted`, `dispatched→failed`, `gateway_accepted→failed` and `dispatched→outcome_ambiguous` (`0089:132-150`), and `db/apply_harness.py:1753-1767` already walks `sending→dispatched→gateway_accepted`.
- 0089's column COMMENT becomes false. Correcting it takes a new migration `01NN` (a COMMENT only) or a dated record.
- The headers of 0070 and 0088 cannot be edited (append-only).
- `carrier_delivered` can stay in the CHECK unused. Removing it would move `test_console_lexicon`'s map, `DESIGN.md` §11-A35 and `KNOWN_WIDENINGS`.
- `accepted_at` is stamped at the same moment.

**Tests**
- `test_send_worker.py` (the SMS control at `:266-299`);
- `test_restore_reach.py` (`:42,204-207,275` and the SMS legs);
- `test_cascade_cancel.py` (the `carrier_delivered` witnesses);
- `test_delivery_receipt_matrix.py` and `delivery_receipt_model.py` (the SMS branch at `:41-46`);
- `test_notice_page.py`, `test_console_notices.py`, `test_full_loop_rehearsal.py:884`;
- comments in `test_migrations.py` and `test_policy_floors.py:555`;
- DL-1's model.

**Bound files.** Each needs a door-judged re-binding under ruling 123, which is an instrument change under ruling 64: a register entry, an ordinary door, a bypass door, and new hashes in `tools/stranger_sources.json`.
- `test_journey_3` (`:301,473,510,543`);
- `test_journey_4` (`:440-441,530-531`);
- `test_living_loop` (`:845,1001-1002,1234-1236,1251-1252`).

**Also**
- r17's `ride_back.py:649` outcome word changes. This is cheapest before r17 lands.
- The ledger's AC-3, R-S7.ceiling and J-3 wording.
- The comments listed in §4.

**Before activation, not before the build:** an SMS status-callback route (no ledger row today) and B-13's damper (not found). Without them, every activated SMS turns unreached at 30 minutes and every high-need recipient pages.

- **What each person is told.** A stranger reading canon reads the export truly. The operator sees `dispatched` until the carrier's receipt. The confession tally says "pending". A recipient with no carrier receipt gets a human at 30 minutes, which is ruling 4 working.
- **Cost.** The most engineering: one maker unit, a witness maker, three re-bindings and the doors. It needs none of his words.

### Option C: keep the store's names, and move SMS's reach bar up to the carrier's receipt

**Draft for his ratification.**

SMS row:

`| SMS | — | provider API accept (the SMS gateway took it; not a carrier) | **never** — … | carrier-delivered (carrier DLR \`delivered\`, carrier-asserted; handset-level only where available) is SMS's reach bar; DLR fidelity varies by carrier |`

At `:849-850`: "a recipient with no projection at the channel's reach bar — gateway-accepted-or-better on email, carrier-delivered-or-better on SMS — within the channel-timeout … is **unreached**".

**Code.**
- Make the two reached-sets per channel: `restore_reach.py:227,442-460` and `confession.py:1430-1433,1588-1590`, with their witnesses.
- No send-path change, no migration, no bound-file state assertion.
- By reading only: journey 3's `last_inch opened == 2` (`:349`) is unaffected, because Okafor's accept is seconds old.
- DL-1, the matrix and the ride-back stay as they are.
- The J-3, AC-3 and R-S7.ceiling wording and the confession comment need rewording.
- The same prerequisites as B before activation.

- **What each person is told.** Everyone is told what B tells them, except the operator's rung names, which stay as built.
- **Cost.** A canon amendment by him, plus one small maker unit.
- **What stays broken.** The drawing's "ceiling" words stay false for SMS at `carrier_delivered`, as in A.

### Option C2 (a variant, recorded but not recommended)

- Provider accept becomes `dispatched`, Twilio's `sent` ("the nearest upstream carrier accepted") becomes `gateway_accepted`, and `delivered` becomes `carrier_delivered`. This is the ladder most faithful to the evidence.
- It needs a new receipt word, and a `(dispatched, carrier_delivered)` edge (a migration), because status callbacks come in no guaranteed order ("There is no guarantee that the status callback requests always arrive at your endpoint in the order they were sent" [Q]).
- It rests on `sent` callbacks being emitted, which R-0 does not establish.

### Recommendations

**First: B.** It is the only option under which every text that is his stays true as written, with nothing for him to amend:
- §5.6a's table;
- its unreached law and B-13;
- ruling 4's SMS clock;
- his locked drawing's "gateway_accepted is the ceiling".

It costs engineering, not his words. That cost is at its lowest now: no real wire, no real sealed data, DL-1 and r17 not yet landed, and the SMS callback route not yet built.

**Second: C.** It keeps the as-built fourth rung, which is real evidence: a carrier's receipt says more than a gateway's accept. It restores the protection for the person with the smallest code change, at the price of a canon amendment and the drawing's "ceiling" words.

**Not A.** It makes the empty SMS clock permanent, and makes "reached on the vendor's word" the rule for SMS. That is the same fault the build already cured for email on 2026-08-11.

### What is safe to build meanwhile

- **AD-1, the Twilio adapter at its seam: yes, unchanged under A, B and C.** The seam returns a ref or raises (`sms.py:46-49`); the rung is `send.py`'s decision. The plan's sentence "`gateway_accepted` means Twilio took it" (C `adapters-to-seams-PLAN-INV-4730/PLAN.md:367`) should be cited as the as-built reading, pending this fork.
- **AD-2, AD-3 and AD-4: yes.** The email ladder agrees under every reading, and the inbound SMS route carries no rung.
- **DL-1: yes, with two conditions.**
  - Its ordered-pair leg is independent of the rung. Its seeded sequences are unchanged under A and C; under B one constant and the model's SMS branch change.
  - Condition 1: its `ACCEPT["sms"]` comment should not credit §5.6a's table.
  - Condition 2: it should not claim AC-3's "zero upward coercions" for SMS. AC-3 cannot turn GREEN before the twelve in any case (ruling 149).
  - The delivery matrix already on `main` stands as is.
- **r17's ride-back: yes under A and C.** Under B one word changes.
- **Not safe:**
  - an SMS status-callback route (its Twilio-status-to-rung mapping *is* the fork);
  - any unit that promises a person "reached" on SMS;
  - activating a real Twilio account (his act) before this fork is answered.

## 6. Severity

**The case for P0.**
- It touches a foundation principle: "Honest AI — presumed ≠ confirmed" (`ARCHITECTURE.md:50`).
- He was told "honest states" for the SMS rung (D-7) without being shown that the table disagrees.
- The person-risk is latent: a high-need person whose text the provider accepted but no carrier delivered is never handed to a human (`restore_reach.py:55-61`).

**The case for P1.**
- No real wire exists ("NOTHING in this repo can reach a phone", `sms.py:7-8`), and activation is his act (ruling 138). No one can be harmed without the question passing through him.
- It misreads canon: `send.py:137` misquotes the cell.
- It would change committed verdicts: AC-3, R-S7.ceiling, J-3, and DL-1's pending AC-3 evidence.
- The code's reading was stated openly in comments from 2026-08-11 onward. It was never hidden.
- Ruling 71's question was about channels.

**My recommendation: P1 now, with a stated gate: it becomes P0 if the Twilio adapter is activated before this fork is answered.**

## The fork in plain words

When we text someone, three things happen in order. Twilio takes the message. A phone carrier accepts it. The carrier reports it delivered.

Your architecture says the middle honest state, "gateway-accepted", is earned only by the carrier's delivery report. The code gives it the moment Twilio takes the message.

This matters because the system decides whom it failed to reach from that state. Today, a text that Twilio took but no carrier ever delivered counts as "reached" forever. Nobody is asked to go and reach that person, and the 30-minute SMS timeout you ruled on 2026-08-11 never fires. Nothing real has been sent, so no one is affected yet.

Which do you want?
1. **Make the code follow your table (recommended).** This is engineering work with no change to your words. The 30-minute clock starts working. A real text account then needs the carrier-report channel built before it is switched on.
2. **Keep the code's names, but count a text as reached only when the carrier reports delivery.** Your table gets one new line to sign.
3. **Change your table to match the code.** This is cheapest, but a text counts as reached as soon as Twilio takes it.

Meanwhile, the Twilio adapter, the email adapters and the delivery matrix go ahead. No real text account is switched on until you answer.

## Could not establish

- **Twilio's own words.** Every Twilio meaning I used is [Q] (not byte-verified). R-0 does not give the meaning of Twilio's `failed`. That the create response carries `queued` rather than `accepted` is an inference. Which carriers never send a delivery receipt is not established; that decides how often option A leaves a person "reached" with no carrier receipt.
- **Door 4746's result** on DL-1.
- **r17's green status**, which came from the brief.
- **His intent at ruling 71** beyond the recorded text.
- **The restore-reach slate's proposal text** (what the SMS 30 minutes was said to wait for). It is not found outside the walled paths, and I opened none of them.
- **AC-3's twelve named conditions** (sealed lane; not read). They may include a condition on the SMS accept.
- **Three claims I made by reading only, not by running anything:**
  - that journey 3's last-inch count is unaffected under option C;
  - that the email webhook can move an SMS row to `carrier_delivered`;
  - that B-13's damper is absent (a grep of production code for five terms; a differently named implementation is not excluded).

## Closure

- **Worktree.** `<S>/4749/wt`, detached at `aec4670b`. `git status --porcelain --ignored` printed nothing. It was removed with `git worktree remove` (no `--force`), rc 0. `worktree list | grep -c scratchpad/4749` → `0`. `<S>/4749/` is empty.
- **Not done:** no container, no database, no test run, no network, no `gh`, no push, no stash, no commit, no `cd`. I wrote no report file; nothing is left under `<S>/4749/`.
- **Slips, disclosed.**
  1. Two zsh-specific failures: `"$c:ARCHITECTURE.md"` was read as the `:A` path modifier, and `echo =====` triggered equals-expansion. Both failed harmlessly and were re-issued correctly.
  2. Two pipes hid an exit status: `git grep -c … | cat`, and `git status … | head` followed by `echo $?`, which printed `head`'s status. In both cases the evidence I used was the empty output.
  3. I read maker 4733's worktree (`~/Work/.libration-platform-worktrees/dl1-delivery-matrix-4733`) with `git log`, `git show`, `git grep` and `grep` only, and wrote nothing there.
  4. Two `grep -rl` scans over C's `exchange/session-prepared-2026-09-25/` did not carry the wall-exclusion flags. They printed file names only, and none matched a walled pattern.
- **Walls.** No walled path was opened. The vault was not opened. No key or person-data was printed. The harness refused nothing.
- **Clock.** 18:42 IST, read with `date`.
