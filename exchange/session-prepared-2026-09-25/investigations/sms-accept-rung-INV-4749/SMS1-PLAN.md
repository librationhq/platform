*Saved by the orchestrator from investigator 4749 (SMS-1 plan, revised after the coordinator's message)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# PLAN — SMS-1: under ruling 161, an SMS provider's accept is `dispatched`, and only the carrier's delivery report earns `gateway_accepted` (INVESTIGATOR 4749)

Hand-back time: Wed Sep 30 23:10:16 IST 2026, read with `date`.

**The plan in brief**
- **The code change is small.** One map value changes, and so do the SMS keys of the receipt-move table.
- **The sibling cancel is re-keyed.** It fires on the rung SMS reaches when the carrier reports delivered, and never on email's MX 250.
- **Two things are added to the receipt writer:**
  - A door check. It makes the coordinator's ceiling true (§1.4).
  - The report's wire, sealed on the move (§1.5).
- **No migration, and no store edge.** Every move SMS-1 needs already exists in 0089's edge list.
- **The cost is in the witnesses.**
  - The three bound files (journey 3, journey 4, the living loop) are re-bound under ruling 123.
  - DL-1's model is re-derived.
  - About a dozen existing tests move their expected SMS rung.
- **The ceiling:** until U5's status route lands, no road in a running process moves an SMS row to `gateway_accepted`.

## Basis

**The tips I read**
- `origin/main` `aec4670ba83f7613a85f83a33628e2034ffa5c3e`: my detached worktree `<S>/4749/wt`, made from W2 and since removed.
- DL-1 at `c3e62e5c` (W2's local branch `claude/dl1-delivery-matrix-4733`), read with `git show`. Its earlier tip `bd16bd18d` was also read.
- r17 at `d3c31be4c45adb9e415cb00cef0437f7988480dd`, read with `git show`/`git grep`. Only `ride_back.py`, `test_verification.py` and the r17-vs-main diff were read.
- Records checkout C at `7fb00e4b8`:
  - `exchange/RULINGS_2026-09-30.md:298-321` (ruling 161 and the hand's reading);
  - `…/adapters-to-seams-PLAN-INV-4730/PLAN-V2-ERRATA-1.md:54-121` (E1; D-17);
  - PR-187.

**Effort.** Extra-high, as my definition sets it. The founder asked for high.

**What I found wrong or imprecise in my inputs, checked against the bytes**
1. **The ceiling needs SMS-1's door check.** The coordinator's ceiling is "until U5 lands no SMS row can reach `gateway_accepted` by any road". On `main` that is false by reading:
   - `POST /webhooks/email/events` finds the row by provider ref alone (`app.py:878-891` → `send.py:1516-1545`: `WHERE d.tenant_id = %s AND d.receipt_ref = %s`).
   - It then picks the move off the row's own channel (`send.py:1651`).
   - So a `Delivery` posted there with an SMS row's ref moves that SMS row.
   - The ceiling therefore holds only with §1.4's door check, which I make part of SMS-1. I did not drive this.
2. **Errata 1's route step 6 calls `record_dlr(status=…)` with no channel and no wire** (`ERRATA-1.md:86-87`). After SMS-1, U5's route must pass `channel="sms"` and its wire (§1.4–1.5). This is a note for the adapters' planner.
3. **"Three end-to-end journeys re-bound" is really two journeys and the living loop.** The three bound files that move are `test_journey_3_recipient_guided.py`, `test_journey_4_maintainer_recovers.py` and `test_living_loop.py`.
4. **Door 4746's A12 list, as relayed to me, is incomplete.** Beyond the parts it names, DL-1 at `c3e62e5c` pins SMS rungs by literal in all of these, and every one moves (§5 W-5):
   - `_completed_replay` (`:290`, `:313`);
   - `test_same_word_concurrent_sms_calls_all_return_once` (`:404`, `:407`);
   - `test_completed_sms_cancellation_replay_preserves_sibling_and_seals` (`:437`);
   - `_interrupt_after_carrier_commit` (`:493`);
   - the three retry tests (`:537`, `:566`, `:600`);
   - the test header (`:22-27`);
   - the model's docstring and `ACCEPT` comment (`:5-8`, `:16-22`, `:60-62`).
5. **r17 green:** not measured.

## §0 What exists

**The accept**
- `packages/spine/notify/send.py::_ACCEPT_STATE:153` is `{"sms": "gateway_accepted", "email": "dispatched"}`.
- It is applied at `:1043-1045`: `to=_ACCEPT_STATE[channel], provider_ref=ref`.
- `_move:164` stamps the accept moment only at an accept-class rung: `accepted_at = COALESCE(accepted_at, CASE WHEN %(to)s = ANY(%(accept)s) THEN now() END)` (`:220-221`), with `"accept": sorted(set(_ACCEPT_STATE.values()))` (`:227`).
- It seals `delivery.state_changed` with `{"delivery_id", "from", "to", "detail", **({"wire": wire, "channel": channel} if wire else {})}` (`:248-251`).

**The receipt writer**
- The signature is `record_dlr(conn, *, tenant_id, provider_ref, status)` (`send.py:1548-1549`). Only three words are accepted (`:1626`).
- The row is found by its provider ref (`_dlr_row:1516`). The move is `_DLR_MOVE.get((channel, status, state))` (`:1651`), with the channel taken from the row.
- An absent key is a loud `ValueError` (`:1652-1661`).
- Identity: `if to == state:` … `if to == "carrier_delivered": break` … `return` (`:1662-1679`).
- The move itself is `_move(… detail=f"dlr:{status}")` (`:1680-1683`). It passes no wire.
- The sibling cancel:
  - The condition is `if to == "carrier_delivered":` (`:1701`).
  - It cancels still-`queued` siblings on other channels: `state = 'endpoint_suppressed'`, detail `cancelled: {channel} delivered first`.
  - It seals `delivery.endpoint_suppressed` with `why: sibling_delivered` (`:1727-1747`).
- `_DLR_MOVE`'s SMS keys (`:1482-1485`):
  - `("sms","delivered","gateway_accepted") → "carrier_delivered"`;
  - `("sms","failed","gateway_accepted") → "failed"`;
  - two identities, at `carrier_delivered` and at `failed`.
- The email keys (`:1486-1493`) are untouched by SMS-1.

**The roads in a running process**
- The only production caller of `record_dlr` is `email_events` (`app.py:890-891`, with `ESP_EVENTS` at `:310-311`).
- `POST /webhooks/sms/inbound` (`app.py:704`) takes texts, not reports.
- No SMS report route exists; ledger row G-I-2g (`CAPABILITY_LEDGER.md:213`) is `[absent]`.
- No running process wires a provider (L-S7, `:134`), so no SMS row exists in a running process.

**The store**
- The state CHECK allows nine states (`0070:43-47`). The fill-once accept guard is at `0089:109-115`. The ceiling is `0006:124-125`: `state <> 'confirmed_read' OR channel IN ('in_app','push','voice')`.
- The edge list (`0089:132-150`) includes:
  - `('sending','dispatched')`, `('sending','gateway_accepted')`, `('sending','failed')`, `('sending','outcome_ambiguous')`;
  - `('gateway_accepted','carrier_delivered')`, `('gateway_accepted','failed')`, `('gateway_accepted','confirmed_read')`, `('carrier_delivered','confirmed_read')`;
  - `('dispatched','gateway_accepted')`, `('dispatched','failed')`, `('dispatched','confirmed_read')`, `('dispatched','outcome_ambiguous')`;
  - `OR OLD.state = NEW.state`.
- **Every move SMS-1 uses is already there.**
- The column comment (`0089:73-79`) reads: "(sms: gateway_accepted; email: dispatched, per §5.6a)". No code or test reads column comments: `git grep` finds `obj_description` only, on other objects.

**The readers of the rung**
- The last inch:
  - `_REACHED = ("gateway_accepted", "carrier_delivered", "confirmed_read")` (`restore_reach.py:227`);
  - `_CLOSED` (`:262-265`);
  - `if reached: continue` (`:467`);
  - `int(rows[key]["minutes"])` (`:354`);
  - the code's own statement that the SMS window "governs no reachable row" (`:55-61`).
- The confession tally: `_REACHED`/`_PENDING` (`confession.py:1430-1433`); "reached" wins, then "pending" (`:1584-1590`).
- The correction holds (`correction.py::_reach_holds:422-480`): a harmed person not reached, with a channel still live, holds the card as `unreached`.
- The case room:
  - It groups `(notice, channel, state)` with no detail (`notice_read.py:313-318`).
  - The tier sentence *the wire proves {state}, no more — never a read* (`CaseRoom.tsx:270-272`) is seated.
  - Fate sentences are keyed by state alone (`CaseRoom.tsx:289`). `delivery:endpoint_suppressed` reads 'they texted STOP — honored ahead of the roster' (`lexicon.ts:363`).
- The page lane pages every unresolved high-need task, at any hour (`paging.py:170-199`).

**On r17**
- `ride_back.py:649`: `state, outcome = "sent", "gateway_accepted"`.
- It is sealed as `"outcome": outcome` (`:414-427`), and `test_verification.py:1947` asserts `"outcome": "gateway_accepted"`.
- The literal's payload band is NULL (`0002:85`), so changing the word needs no migration.
- r17 touches none of SMS-1's other files; its diff against main was read.

**DL-1 at `c3e62e5c`**
- The model:
  - `ACCEPT = {"sms": "gateway_accepted", "email": "dispatched"}` (`delivery_receipt_model.py:63`);
  - the SMS branch of `expected()` (`:109-114`);
  - docstrings that call the SMS rung "the founder's open question" (`:16-22`, `:60-62`).
- The test derives the sequences' landing (`:764`) and the reachable cells (`:150`) from `ACCEPT`.

**What is witnessed today**
- The send path's accept rung: `test_send_worker.py:219-252`, `:253-299`.
- The sibling cancel: `test_cascade_cancel.py:237-279` and `:531-551`.
- The receipt cells and replays: `test_delivery_receipt_matrix` (main, and DL-1).
- Journeys and the loop:
  - journey 3: `:300-306`;
  - journey 4: `:439-444` and `:530-531`;
  - the living loop: `:845`, `:1001-1002`, `:1234-1236`, `:1251-1252`;
  - the reopened card's return: `:2879-2885`.
- **No test times an SMS window.** `test_restore_reach.py:204-213` says so.

## §1 The design

**1.1 The accept.** `_ACCEPT_STATE = {"sms": "dispatched", "email": "dispatched"}`.
- The table stays a table: an unknown channel still raises `KeyError` (`:149-152`).
- The accept set becomes `["dispatched"]`. Both channels stamp `accepted_at` at the provider's accept.
- The carrier's later move to `gateway_accepted` is not in the set, so it never re-stamps; 0089's guard would refuse a re-stamp anyway.

**1.2 The receipt moves (SMS keys).**

| key | move |
|---|---|
| `("sms","delivered","dispatched")` | `"gateway_accepted"` |
| `("sms","delivered","gateway_accepted")` | `"gateway_accepted"` (identity) |
| `("sms","failed","dispatched")` | `"failed"` |
| `("sms","failed","failed")` | `"failed"` (identity) |

- **A failure after `gateway_accepted`:** no key, so it is refused loudly (recommended, D-1). The other option is `→ "failed"`.
- **Both `carrier_delivered` keys are deleted.** No path writes that state any more. A row seeded there that receives a report is refused loudly, as `test_cascade_cancel.py:503-529` already shows for `failed`.
- **The retry bound still holds.** The longest non-identity chain is 1 edge for SMS (2 under demote) and 2 for email, below `_DLR_ATTEMPTS = 3`. `test_cascade_cancel.py:927` pins this.

**1.3 The sibling cancel, keyed by channel.**
- One constant: `_DELIVERED_RUNG = {"sms": "gateway_accepted"}`. This is the rung whose evidence is a network's report that the message reached the person's own device. Email has none: an MX 250 is a server, and bounces still demote.
- The identity branch (`:1677`) and the cancel (`:1701`) both test `to == _DELIVERED_RUNG.get(channel)`.
- An email row at `gateway_accepted` never cancels anything.

**1.4 The door check (required for the ceiling).**
- `record_dlr(conn, *, tenant_id, provider_ref, status, channel=None, wire=None)`.
- When `channel` is given, the first read of the row refuses a row on another channel with `ValueError`: "a {row} delivery answered through the {channel} door is refused, never absorbed".
- The check runs **before** the complaint's suppression (`:1629-1645`) and before any move.
- `email_events` passes `channel="email"` (`app.py:890-891`). Its existing `ValueError` path answers 200 and logs a warning, as the anti-oracle already does.
- Library callers (tests) pass nothing and are unchanged. U5's route passes `channel="sms"`.

**1.5 The disclosure.**
- When `wire` is given, the receipt move seals `{"wire": wire, "channel": <row channel>}`, the same shape `_move` already uses (`:248-251`).
- Ruling 71 amends Phase 1 to "states disclosed as a fake's states in the export" (`RULINGS_2026-09-24.md:416-417`). Under ruling 161, SMS reach is earned by the report, so the report must carry its wire.
- The ESP route passes none, which is unchanged: an existing gap for email, not widened.

**1.6 Nothing else in product changes.**
- `restore_reach`, `confession`, `correction` and `notice_read` code is untouched: their reached sets already name `gateway_accepted` as the bar.
- SMS rows now arrive below the bar. The ratified 30 minutes (`channel_timeout_sms`) starts timing them, and the high-need page follows the task mark.

**1.7 ride-back.** `ride_back.py:649` becomes `state, outcome = "sent", "dispatched"`.

**1.8 Migration: none (decided).**
- 0089's catalog comment stays stale. No code or test reads it (§0), and a migration would put a person-protecting change into the stack's queue.
- It is recorded two ways:
  - a dated docket line from the hand at landing, naming the stale comment;
  - the correction rides the first later migration that touches `spine.delivery_projections`. The named candidate is DL-2, which must redefine `delivery_moves_are_lawful`.
- The headers of 0070 (`:16-17`), 0088 (`:34-38`) and 0089 (`:39-41`) are immutable. Their correction is the same docket line.

**Transactions, locks and timeouts.**
- Each receipt move is one transaction under compare-and-swap (`_move:214-251`).
- The cancel is its own later transaction. PR59's retry of the same report recovers an interrupted cancel; the logic is unchanged and re-keyed.
- No new lock and no new timeout.

**What happens on each failure**
- **A worker dies between the provider's accept and the record.** The row is stranded in `sending` and swept to `outcome_ambiguous`. Unchanged.
- **Two reports race on a `dispatched` row.**
  - The CAS loser re-reads (`:1646-1700`).
  - If `delivered` won, `failed` finds no key at `gateway_accepted` and raises the loud "ANOTHER PROVIDER EVENT … is NOT on the record" sentence. Under demote it lands `failed`.
  - If `failed` won, `delivered` finds no key at `failed` and is refused loudly.
- **A report arrives after the 30-minute task opened.** The person reads reached, but the task stays open until a named human closes it (`resolve_restore_reach_task`). This is email's behaviour after 60 minutes today; it is not changed here (§3, §9).
- **A report arrives through another channel's door:** refused (1.4).
- **The clock:** `accepted_at` and the sweep both read the database's `now()`. No Python clock is involved.
- **Freeze and stale approval:** the fence is untouched.
- **The fake.** A fake wire never reports unless its test calls it (§5). No running process creates SMS rows at all.

## §2 What the machine may not do

- Record an SMS row at `gateway_accepted` on a provider's accept.
- Earn `gateway_accepted` for an SMS row except through a `delivered` report at the SMS door. That door is the library seam in tests until U5, and U5's signed route after it.
- Write `carrier_delivered` on any path.
- Claim read on SMS or email (0006).
- Cancel a queued sibling on email's MX 250, on a provider's accept, or on a failure.
- Rewrite a carrier-reported delivery on a later contradictory word (D-1 as recommended). It refuses loudly and keeps the row.
- Count an SMS person "reached" before the carrier's report, in the confession tally, the correction holds or the last-inch sweep.
- Age an `accepted_at`, or change the ratified 30- or 60-minute windows. Tests seat rows instead.
- Report on the fake's behalf when the fake was not told to.
- The last inch stays a named human's act. A task's opening is not reach, and a close is a claim, not a receipt (unchanged).

## §3 What a person sees

| who | before SMS-1 | after SMS-1 |
|---|---|---|
| **Operator, case room: the provider took the text** | "N on SMS · the wire proves gateway_accepted, no more — never a read" | "N on SMS · the wire proves dispatched, no more — never a read". `dispatched` is raw (the lexicon has it `null`; `.prov` is the machine's voice by his drawing). |
| **Operator, case room: the carrier reports delivered** | `carrier_delivered` (tests only) | "the wire proves gateway_accepted, no more — never a read". Now true to canon, and his drawing's "gateway_accepted is the ceiling" (L400/L433) is true as written. |
| **Operator, last inch** | an SMS the provider took is never tasked | At 30 minutes with no carrier report: a task, reason `unreached_timeout`, with his seated words: "the channel window ran out and the machine could not confirm reaching them — the last inch is a human's to walk." (`lexicon.ts:402-404`). A high-need person opens at the earliest lapse; an ordinary one only when every channel has lapsed (R5). |
| **On-call, high-need** | never paged for this case | paged at any hour, content-minimal ("someone high-need is unreached — open the console"; `paging.py:170-199`) |
| **Operator, reopened card** | a confession by text returns the card at once | the card holds `unreached` until the carrier reports, or until the last inch is walked |
| **Recipient** | the same text, link and page | The same text, link and page, with the prefetch window anchored identically. What changes is that a person whose carrier never reports gets a human at 30 minutes (high-need: paged). |
| **Reporter (r17 ride-back)** | nothing visible; the sealed outcome reads `gateway_accepted` | nothing visible; the sealed outcome reads `dispatched` |
| **Verifier** | the SMS move reads `sending → gateway_accepted` (wire fake) | `sending → dispatched` (wire fake). Only on a report: `dispatched → gateway_accepted`, detail `dlr:delivered`, wire and channel sealed. Read with canon's table, each rung now means its cell. `EXPORT_FORMAT.md` is unchanged (payload opaque). |
| **Maintainer** | — | the `accepted_at` catalog comment is stale until 1.8's carrier |

**A false sentence that SMS-1 makes reachable.** When the carrier reports an SMS delivered, a queued email sibling is cancelled as `endpoint_suppressed`.
- The case room groups fates by state alone (`notice_read.py:313-318`), so it renders "◦ 1 email · they texted STOP — honored ahead of the roster" (`lexicon.ts:363`). Nobody texted STOP.
- This is his seated word and is not the build's to rewrite. §7 F-2 carries it.
- It cannot happen in a running process until U5 lands, because no road reaches the rung before then.

**On the fake wire, no carrier report ever arrives unless the fake sends one.** To keep the journeys' "reached" true:
- `test_living_loop.py::FakeWire:139` keeps `self.refs[endpoint] = ref` on send.
- It gains `report(conn, tenant_id, endpoint, status="delivered")`, which calls `record_dlr(…, channel="sms", wire=self.wire)`. That is the carrier's half, played through the library until U5.
- Journey 3's `Phones:181` inherits it.
- Only the legs that claim reach call it: journey 3's Okafor, and the living loop's reopened-card Tam.
- Journey 4 and the loop's first test claim none, so their rungs are renamed only.

## §4 The paths

**Product (the builder)**
- `packages/spine/notify/send.py`:
  - the value at `:153`;
  - `_DLR_MOVE`'s SMS keys (`:1482-1485`);
  - the `record_dlr` signature, the door check, and the wire seal on the receipt move (`:1548`, `:1651`, `:1680-1683`);
  - `_DELIVERED_RUNG` and the re-keying at `:1677` and `:1701`;
  - words at `:26-33`, `:76-77`, `:133-152`, `:1406-1421`, `:1450-1453`, `:1464-1480`, `:1556-1562`, `:1709-1726`, with §5.6a cited by name instead of `ARCHITECTURE.md:799`.
- `packages/spine/api/app.py:890-891`: pass `channel="email"`.
- `packages/spine/notify/restore_reach.py` (words only):
  - `:24-29`, `:46-53` (`failed` is no longer the only below-bar resting state after an accept);
  - `:55-67` (the SMS window is now live);
  - `:103-112`, `:225-226`;
  - `:306-325` (the defensive arm now keys on SMS `gateway_accepted`, whose outbound edges are `failed`/`confirmed_read`; still unreachable under refuse).
- `packages/spine/notify/confession.py:1422-1429` (words only).
- `packages/spine/notify/email.py:9-18` (words only; "WHICH IS LESS THAN SMS's" is false after SMS-1).
- `packages/spine/console/notice_read.py:49-53` (words only; `carrier_delivered` is written by no path).
- `packages/spine/ride_back.py:649`: only if r17 is on `main` at build (D-4).
- `ARCHITECTURE_MAP.md`: regenerated by `tools/archmap.py`, and only if `--check` fails.

**Instruments (words only; register)**
- `packages/spine/tests/test_migrations.py:394-396` and `:399-402` (comments).
- `db/apply_harness.py:1749-1751` (comment; the printed line stays true).

**Tests (the witness maker; §5):**
- `delivery_receipt_model.py` and `test_delivery_receipt_matrix.py` (DL-1's versions);
- `test_restore_reach.py`, `test_cascade_cancel.py`, `test_send_worker.py`, `test_cascade_wire.py`, `test_confession.py`, `test_notice_page.py`;
- `test_channel_suppressions.py`, `test_consent_carveout.py`, `test_stop_during_hold.py`, `test_revoked_during_hold.py`, `test_policy_floors.py`, `test_full_loop_rehearsal.py`;
- `test_verification.py` (r17; D-4).

**Bound files (ruling 123, one digest each, in the same landing):** `test_journey_3_recipient_guided.py`, `test_journey_4_maintainer_recovers.py`, `test_living_loop.py`, and their three lines in `tools/stranger_sources.json` (the hand's commit).

**Records (the hand):**
- a `CHECKER_CHANGES.md` entry (next free number);
- ledger words (§7);
- the docket line (1.8);
- the digest line.

**Migration: none.** **Moved anchors:** three bound digests only.

**Incumbent instruments met**
- **`test_migrations`:** no migration. The ALWAYS/RLS anchors, `ALLOWED_WEAKENINGS`, `KNOWN_WIDENINGS` and `GLOBAL_TABLES` are untouched; only comments change.
- **Untouched** (no table, foreign key, route, act or template): `test_tenant_coherence`, `test_rls_probe`, `test_access_matrix`, `test_human_act_actor`, `test_notice_templates`, `test_statespec` (the model carries no delivery rung).
- **`test_console_lexicon` and `DESIGN.md` §11:** no new word, and the state set is unchanged at nine.
- **`test_archmap`:** `--check`.
- **`test_suite_integrity`:** new tests go into existing classes.
- **`db/apply_harness`:** comment only; no edge changes, so its witnesses stay valid.
- **`test_capability_ledger`** (bound): its file is unchanged; the hand's row words must keep it green.
- **`test_stranger`:** refuses until the re-binding, which is the recorded refusal.
- **Sealed fifteen:** none on the list. **Canon:** unchanged.

## §5 The witnesses, red first

Unless noted, base B0 is `main` with DL-1 landed; §8 covers r17. A witness maker who is not the builder commits all of these red first. Seconds are estimates:
- the living loop's 41 tests ran 70.9 s (`evidence/doors/first-email-optout-2026-09-26/DOOR-4612.md:111`);
- `test_cascade_cancel`'s 20 tests ran 16.5 s (`evidence/doors/deletion-batch-2026-09-25/BYPASS-4571.md:448`).

**No new module**, so `statespec_shards.partition` deals exactly as today.

**E-1. Journey 3: the recipient's text is `dispatched` until her carrier reports** (bound; E\*; `test_journey_3_recipient_guided.py`).
- **Failure mode:** a provider's accept is recorded as reach, or the carrier's report is not what earns it.
- **Construction:** the journey's own `Phones` (`:181`, which inherits `FakeWire.report`).
  - After ② (`:294`): `_rows(notice)[OKAFOR] == ("dispatched", None)`.
  - Then `phones.report(self.conn, T1, EP[OKAFOR])`, and she reads `("gateway_accepted", "dlr:delivered")`. `_move` writes `detail = COALESCE('dlr:delivered', detail)`.
  - If her first notice's email leg is `queued` at that moment, it reads `endpoint_suppressed`, detail containing "delivered first". The maker measures that leg's state first.
  - ⑧ (`:472-474`) becomes `("gateway_accepted", "dlr:delivered")`.
  - ⑨ (`:508-512`): the wire set becomes `("sms","dispatched","fake")`, plus one new assertion. The report move `(sms, dispatched → gateway_accepted, wire fake, detail dlr:delivered)` appears in the export, and the stranger stays GREEN.
  - ⑨'s withheld set gains `(OKAFOR, "email", "sibling_delivered", notice)` if the cancel fired.
  - Docstring words at `:37`, `:44`, `:103-104`, `:140`.
- **Surface:** the rows, the route export, the published CLI.
- **First failure:** the dict at `:300-306`. The base's `_ACCEPT_STATE` (`send.py:153`) lands her at `gateway_accepted`; nothing earlier in the test reads her rung.
- **σ:** `_ACCEPT_STATE["sms"]` reverted.
- **Finite:** no waits added.
- **Cost:** under +0.2 s.

**E-2. The living loop's reopened card holds on a text nobody's carrier has confirmed** (bound; E\*; `test_living_loop.py:2729`).
- **Failure mode:** a confession by text is counted as telling the harmed person on the provider's word.
- **Construction, at `:2879-2885`:**
  - after `end(two, …)`, a new `beat()` equals `waiting`, and `holds() == [(c2, two, "unreached", 1)]`;
  - then `reaching.report(self.conn, T1, EP[TAM])`;
  - then `beat() == {"resolved": 0, "returned": 1, "held": []}`, as today.
- **Plus the `FakeWire` change** at `:139-153` (`refs`, `report`), with an import of `record_dlr`, and a docstring change at `:65-68`: "every `dispatched` below is a fake's accept, and every SMS `gateway_accepted` a fake carrier's report the test plays".
- **Surface:** the holds route, the worker's beat, the verified route export at the end of the test.
- **First failure:** the new `beat() == waiting`. On base, Tam's row is `gateway_accepted`, which is in `confession._REACHED`, so `_reach_holds` returns no hold and the terminal organ returns the card.
- **σ:** `confession._PENDING` loses `dispatched`, or `_REACHED` gains it.
- **Finite:** one extra beat.
- **Cost:** +1–3 s (estimate).

**E-3. The corrections that move with the rung** (no new failure mode).
- Journey 4 (bound): `:439-444` become `dispatched`; `:530-531` becomes `["dispatched", "dispatched", "failed", "sending", "sending", "sending"]`.
- The living loop's first test:
  - `:845` becomes `"dispatched"`;
  - the message at `:838-840` "two reached" becomes "two accepted by the wire";
  - `:1001-1002` becomes `("sms","dispatched")`;
  - `:1234-1236` and `:1251-1252` become sms `dispatched`.
- `test_full_loop_rehearsal.py`:
  - `:868-869` become `dispatched`;
  - `:878-884` key the rung as `"dispatched"`;
  - `:953` becomes `"pending"`, then the rehearsal's own `FakeWire` (`:230`) reports delivered, and it reads `"reached"`.
- **First failure in each:** the first line listed, for the same reason as E-1.

**W-4. The sweep times a text the provider took** (`test_restore_reach.py`, class `RestoreReach`).
- **Failure mode:** the ratified 30 minutes times nothing, so a person whose carrier never reports gets no human.
- **Construction:**
  - `n1 = self._notice("clock", members=["rr-wc-sent"])` (`:122`).
  - Add an SMS `member_contacts` row, urgency `urgent`, and an outbox row, following the pattern of `test_delivery_receipt_matrix.py::_notice(organic=True)` (`:95-117` at `aec4670b`).
  - `run_send` over a local fake (wire `"fake"`, ref `SM-{client_ref[:8]}`, as `test_living_loop.py:139-153`). Read the row's state S. This is the send path's own resting accept.
  - `n2 = self._notice("clock", members=["rr-wc-31", "rr-wc-29"], declared=["rr-wc-hn"])`.
  - `_row(n2, ref, "sms", S, ago_minutes=31 | 29 | 31)` (`:161`). `accepted_at` fills once (the module's own method, `:8-15`).
- **Assertions:**
  - `rr-wc-31` is unreached with reason `unreached_timeout`;
  - `rr-wc-29` is not;
  - `rr-wc-hn` is unreached and marked high-need;
  - `rr-wc-sent` is not unreached (inside its window);
  - `open_restore_reach_tasks` opens exactly those two, `high_need` as marked.
- **First failure:** `assertIn("rr-wc-31", …)`. On base S is `gateway_accepted`, and `if reached: continue` (`:467`) drops the person.
- **σ** (distinct from E\*, since nothing in E\* times an SMS window): drop `WHEN 'sms' THEN %(sms)s` from `_CLOSED` (`:262-265`).
- **Finite:** no waits and no clock override.
- **Cost:** about +1 s.
- **The page itself** is `test_paging`'s subject, and it reads this mark.

**W-5. The ceiling and the receipt moves: DL-1's model, re-derived** (`delivery_receipt_model.py` and `test_delivery_receipt_matrix.py` at DL-1's landed tip; `c3e62e5c` lines).
- **Model:**
  - `:63` becomes `ACCEPT = {"sms": "dispatched", "email": "dispatched"}`, with the comment at `:60-62` rewritten to "§5.6a's evidence table, ruling 161";
  - `:109-114` becomes: SMS `delivered` at `("dispatched", "gateway_accepted")` → `Answer(True, "gateway_accepted")`, and `failed` at `("dispatched", "failed")` → `Answer(True, "failed")`;
  - under demote, `gateway_accepted` joins the `failed` tuple;
  - the docstring at `:5-8` and `:16-22` states ruling 161; "the founder's open question" is removed.
- **Test:**
  - header `:22-27`;
  - `_completed_replay` `:290` (`"dispatched"`) and `:313` (final `"gateway_accepted"`);
  - `:362`: take the want from `ACCEPT[channel]`, not a literal;
  - `:404`/`:407`: origin `dispatched`, final `gateway_accepted`;
  - `:437`, `:537`, `:566`, `:600`: SMS origin `dispatched`;
  - `:493`: `"gateway_accepted"`;
  - `:822`: docstring.
- **Derived with no edit:** the sequences' `landed` (`:764`), `_reachable` (`:150`) and the 64 cells (through `expected`).
- **Failure modes:** a receipt writes a rung above `gateway_accepted` on SMS or email (the ceiling), a provider accept landing at the gateway, a contradiction rewriting a delivery.
- **First failure:** the 64-cell test's subTest `(sms, dispatched, delivered)`. It wants `admitted`; the base has no such key, so `record_dlr` raises (`send.py:1652`).
- **σ:** restore `("sms","delivered","gateway_accepted") → "carrier_delivered"`. Cell `(sms, gateway_accepted, delivered)` wants identity and goes red. Under refuse, also restore `("sms","failed","gateway_accepted") → "failed"`: cell `(sms, gateway_accepted, failed)` wants refused.
- **Cost:** ±0 s (same cell and sequence counts).

**W-6. The sibling cancel** (`test_cascade_cancel.py`).
- `_two_channel_notice` (`:163-180`) seeds SMS at `'dispatched'`, the resting accept.
- `test_a_DELIVERED_primary_CANCELS_the_held_fallback` (`:237-254`):
  - **First failure:** `record_dlr` at `:239` raises; the base has no `("sms","delivered","dispatched")` key (`send.py:1651-1661`).
  - **σ:** the cancel keyed back to `to == "carrier_delivered"` leaves the email `queued`, red at `:242`. No E\* test covers the cancel.
- `test_a_FAILED_primary…` (`:256-265`) and `test_a_sibling_AT_THE_WIRE…` (`:267-279`): the first failure is the base's `ValueError` at `:260`/`:273`.
- `test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling` (`:531-551`) is unchanged and green at birth. **σ for the re-key:** the condition written as `to == "gateway_accepted"` without the channel cancels the queued SMS on an MX 250, red at `:548`.
- Docstring at `:7-24`.
- **Cost:** ±0 s.

**W-7. The door** (`test_cascade_cancel.py`, a new test).
- **Failure mode:** an SMS row earns `gateway_accepted` through the ESP's unauthenticated door, which breaks the ceiling.
- **Construction:**
  - `_active_notice("door")`, plus an SMS row seated at `'dispatched'` with receipt `SM-door`.
  - `self._hook("SM-door", "Delivery")` → 200. The row stays `dispatched` and `_state_seals()` is unchanged.
  - Then `record_dlr(…, status="delivered", channel="sms", wire="fake")` → `gateway_accepted`, and its staged payload carries `wire: "fake"` and `channel: "sms"`.
- **First failure on base:** the carrier-half call raises `TypeError` (unexpected keyword `channel`; signature `send.py:1548-1549`).
- **Green at birth, by construction:** the ESP half, because the base has no `(sms, delivered, dispatched)` key. Its proof is **σ-door**: remove the check, or the route's `channel="email"`, and the SMS row moves through the ESP route (red).
- **Cost:** under 1 s.

**W-8. Existing isolated tests that move with the rung** (the first failure in each is its first listed line, for the reason in E-1):

| file | lines |
|---|---|
| `test_send_worker.py` | `:10-11` (docstring), `:227` (becomes `["dispatched"] * 3`), `:251` (becomes `gateway_accepted` ×2 and `failed`), `:266-299` (docstring and SMS control at `:296`), `:468`, `:622`, `:996` |
| `test_cascade_wire.py` | `:238-241`, `:338`, `:565-586` (becomes `["dispatched", "dispatched"]`) |
| `test_channel_suppressions.py` | `:179`, `:192` |
| `test_consent_carveout.py` | `:156` |
| `test_stop_during_hold.py` | `:300`, `:307`, `:355` |
| `test_revoked_during_hold.py` | `:397` |
| `test_policy_floors.py` | `:383`; comment `:555` |
| `test_confession.py` | `:2261`; `:2393` (clean becomes `{"outcome": "pending", "channels": {"sms": "dispatched"}}`); `:2530`; docstring `:2612` |
| `test_notice_page.py` | `:308` (becomes `"dispatched"`); `:683-685` (the fixture's fast report becomes `UPDATE … state = 'gateway_accepted'`; the base row's own `gateway_accepted` makes it an identity; green at birth; the fixture follows the new resting state); docstring `:670-672` |
| `test_restore_reach.py` | docstrings `:36-42`, `:204-213`, `:222-226`; fixture `:432` becomes `"gateway_accepted"`, comment `:403-409` |
| r17 `test_verification.py` | `:1947` becomes `"outcome": "dispatched"` (D-4) |

**Not witnessed by SMS-1** (this is U5's W21, `ERRATA-1.md:95-103`): a signed Twilio report through a route, the `sent` status, a forged signature, the 204 answer.

**What SMS-1's witnesses can show without the route:**
- the accept is `dispatched` (E-1 through the worker's beat, W-8);
- no reach before a report (E-2 through the routes and the beat; W-4's clock; the confession tally);
- the report's effect through the carrier's half at the library seam: the rung, the cancel, identity, refusal (W-5, W-6);
- the report disclosed as a fake's in a verified export (E-1);
- the ESP door refused (W-7, through the real route).

**Ceiling, stated.** Until U5 lands:
- `record_dlr`'s only production caller is the ESP route, and SMS-1 gates it to email rows.
- So no road in a running process moves an SMS row to `gateway_accepted`.
- The rung is reached only by the tests' library calls, which are disclosed in each file, and by seating rows.
- Once a real wire exists, every SMS person would be unreached at 30 minutes. That is why activation waits for U5 and the damper.

## §6 Decisions for the orchestrator

**D-1. A failure report after `gateway_accepted`.**
- (a) **Refuse loudly.**
  - It is today's posture after the carrier's word, renamed (`send.py:1450-1453`; `test_cascade_cancel.py:503-529`).
  - Canon's SMS row licenses no demotion; its email row says "(bounces demote)".
  - The defensive arm stays unreachable, and a spoofed contradiction cannot un-reach anyone.
  - Twilio documents `delivered`/`undelivered` as terminal alternatives; R-0 does not establish a demotion after `delivered`.
- (b) **Demote to `failed`.**
  - This is the duplicates-over-drops direction: a human goes if the carrier retracts.
  - It changes what a person is told, so it is the founder's (§7).
- **First recommendation (a); second (b).** W21 reads whichever is chosen from `_DLR_MOVE`.

**D-2. Seal the wire on receipt moves (§1.5).** Recommended: in SMS-1, because ruling 71 requires disclosure. Second: in U5 only.

**D-3. The catalog comment.** Decided in §1.8. The alternative is a COMMENT-only `01NN` migration, which joins the queue. Recommended: no migration.

**D-4. The ride-back word.** Whichever lands second, r17 or SMS-1, carries `ride_back.py:649` and `test_verification.py:1947`. The two paths are disjoint, so this is safe in either order.

**D-5. The order against DL-1.** SMS-1 stacks on DL-1's tip and lands after it, so `main` never goes red. A12's reds are exactly W-5's re-derivation, in one landing.
- **If DL-1 has not landed:** SMS-1 bases on `c3e62e5c` and waits.
- **If DL-1 is re-cut:** re-apply W-5 to its landed bytes.
- **If DL-1 is dropped:** SMS-1 edits `main`'s PR59 files instead: model `:5-8`, `:41-46`; test `:179`, `:202`, `:251`, `:293`, `:296`, `:326`, `:382`, `:426`, `:455`, `:489`. Any later DL-1 must then carry `ACCEPT["sms"] = "dispatched"`.

**D-6. A real-wait end-to-end test of the 30 minutes.** It would lower the policy to 1 minute, wait 61 s, and let a beat open and page. Precedent: `test_notice_page`'s `_window`. **Recommended: no.** W-4 plus E-2 carry it for about 1 s instead of more than 61 s.

**D-7. Journey 4 and the loop's first test.** Renamed only; recommended, since they claim no reach.

**D-8. Drop the `carrier_delivered` keys.** Recommended. The alternative is keeping identity for seeded legacy rows.

**D-9. Moving a floor-witness's expectations (W-5) is not a checker change.** Recommended: the ordinary door judges it against ruling 161. Second: fold it into SMS-1's register entry.

**D-10. Tell the adapters' planner:** U5's route calls `record_dlr(status, channel="sms", wire=<its wire>)`.

## §7 Forks for the founder

**Nothing beyond ruling 161 is needed for SMS-1** if D-1 takes (a), which changes no promise. If D-1 takes (b), it becomes his: it changes whether a human is sent after a contradicting carrier word.

**F-2. The operator's fate sentence for a cancelled sibling.**
- His seated `delivery:endpoint_suppressed` reads "they texted STOP — honored ahead of the roster" (`lexicon.ts:363`, L355).
- The case room groups fates by state alone (`notice_read.py:313-318`), so an email the machine withheld because the text arrived first would read as a STOP.
- **Options:**
  - (a) the case room keys that fate by the row's reason, with his new word;
  - (b) rule the literal enough.
- **Draft, "DRAFT — not seated":** *"not sent — the text reached them first"*.
- **Recommendation:** (a) first, (b) second.
- **What can be built meanwhile:** all of SMS-1. The sentence cannot render wrongly in a running process until U5 lands. It must be answered before U5 lands, or disclosed in U5's landing.

**F-3 (for the damper unit DM-1, not SMS-1).**
- Canon's B-13 holds per-recipient timers during a receipt brownout (`ARCHITECTURE.md:853-862`).
- His ruling 4 says "unreached HIGH-NEED pages the named human immediately at timeout".
- Does a brownout hold a high-need person's page, or page once for the cohort and per person? DM-1's plan puts it to him.

**Words to seat:** none for SMS-1. **Canon cells:** none. **Provisional numbers:** none for SMS-1; DM-1 will need them.

## §8 The cut

| unit | who | base | done when (commands and expected lines) |
|---|---|---|---|
| 0. DL-1 | its maker; door 4746 | `aec4670b` | on `main`, CI green |
| 1. SMS-1/W, red first | a witness maker, not the builder | DL-1's tip, plus r17 if landed | `SPINE_TEST_WORKER=<id> python3 -B -m unittest` over the modules in §4 plus the three bound files ends `FAILED`, with only the reds §5 names |
| 2. SMS-1/B | the builder | 1 | the same command ends `OK`; `python3 -B tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`; `test_stranger` refuses, naming the three bound files (the refusal recorded) |
| 3. Doors | two doors | 2 | an ordinary door on 1–2, and a bypass door on the re-bindings and instrument words: "does this bind unreviewed bytes or weaken the instrument?" → NO |
| 4. The hand | — | 3 | the three digests in `tools/stranger_sources.json`; `test_stranger` passes, "14 files bound"; register entry, docket line (1.8), ledger words, digest; landed under ruling 89 |

**File owners**
- The witness maker: every test file, including the three bound files.
- The builder: product files and instrument words.
- The hand: the contract JSON and the records.

**Ledger words (the hand's, on landing)**
- AC-3: add "a provider's accept is `dispatched` on both channels; only a carrier's (SMS) or recipient MX's (email) report earns `gateway_accepted` (ruling 161)". Its "with the wire sealed on every move" is already overbroad: the ESP route's receipt moves seal no wire.
- J-3: "reached by the fake carrier's report the test plays (the library seam until U5)".
- R-S7.ceiling: true as written.

**Owed before activation (named, sized, sequenced; not planned)**
- **U5, the three signed provider webhooks** (D-17; `ERRATA-1.md:69-108`), including `POST /webhooks/sms/twilio-status`.
  - It lands after SMS-1.
  - It needs SMS-1's `channel`/`wire` parameters (D-10), and U1's `StatusCallback` on every create (`:77`).
  - It re-binds journey 1.
  - Its W21 is the only proof of the road.
  - Planned by the adapters' planner.
- **DM-1, canon's B-13 storm damper** (the channel-failure-cluster detector: `ARCHITECTURE.md:853-862`; `DECISIONS.md:1047-1048`). It is not found in `packages/spine` (a `grep` for `brownout|B-13|cluster|channel-failure|cohort`).
  - Plan first.
  - A migration is likely: an incident record or a page subject, and possibly a word he mints.
  - Its thresholds are provisional numbers (ruling 72).
  - Its operator surface is derived from `DESIGN.md`, with a design door (147).
  - F-3 goes to him.
  - One to two makers.
  - It can be planned now and built after SMS-1, in parallel with U5.
- **Activation (his act) waits for:** SMS-1, U5, DM-1, U6, and ruling 136's question (`ERRATA-1.md:110-115`).

## §9 What I could not establish

- Per-test seconds: estimated, not measured.
- Whether journey 3's first-notice email leg for Okafor is `queued` when the fake reports. This decides E-1's cancel and ⑨ lines; the maker measures it first.
- Door 4746's final verdict, and DL-1's landed bytes.
- r17's landing time, and its green status.
- Whether Twilio ever sends `undelivered` after `delivered` (not in R-0; its quotations are [Q]).
- The email webhook's cross-door road: by reading only, not driven.
- Whether `tools/archmap.py` renders `record_dlr`'s new keyword-only parameters.
- Whether the escalations surface tells an operator that a person with an open task was later reached. I did not read it; this is email's behaviour today.
- An adjacent stale sentence, which is P3 and not SMS-1's: `cascade.py:73-77` says "nothing yet reads the sibling row's fate", but the cancel has existed since 2026-08-08.
- An adjacent latent defect, which is not SMS-1's: the timeout row's CHECK allows fractional minutes (`0091:139` `> 0`), and `_policy` truncates with `int()` (`restore_reach.py:354`). A ratified 0.5 would become 0.

## Closure

- **Worktree:** `<S>/4749/wt` at `aec4670b`. `git status --porcelain --ignored` printed nothing. It was removed with `git worktree remove` (rc 0), and `worktree list | grep -c scratchpad/4749` → `0`. `<S>/4749/` is empty.
- **No** container, database, test run, network, `gh`, push, stash, commit or `cd`.
- **Read-only access to others' trees:** DL-1 and r17 were read with `git show`/`git grep` against W2's object store; nothing ran there. C was read only.
- **Written:** nothing but this hand-back. No report file.
- **Walls:** no walled path opened; the vault not opened; fictional data only. The harness refused nothing.
