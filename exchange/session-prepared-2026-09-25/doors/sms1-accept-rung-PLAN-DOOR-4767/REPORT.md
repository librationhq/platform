*Saved by the orchestrator from door 4767 (SMS-1 plan)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4767: the PLAN door on SMS-1 (investigator 4749's revised plan, under ruling 161)

## Basis
- **Who I am.** Door 4767, Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high. I ran as defined, at extra-high.
- **Independence.** I made none of what I judge: not the plan (investigator 4749), not DL-1 (maker 4733), not r17, not the rulings' records. I spawned no agent, pushed nothing, and used no network and no `gh`.
- **What I judged.** C `exchange/session-prepared-2026-09-25/investigations/sms-accept-rung-INV-4749/SMS1-PLAN.md`, sha256 `3f0205ccf15ddc8eab9b3ae01109da22279a6b64526447546b63f194277d786e`.
  - When I first read it, the file was untracked in C (HEAD `ec7e01475`).
  - It is now committed at `959dccb19`. `git show HEAD:… | shasum -a 256` gives the same digest at C HEAD `1c65504b1`.
- **The tips.**
  - `origin/main` `85434a0e40a8baea4ca094a29e73f407a55e47ff`. Its product tree is `aec4670b`'s: `git diff --stat aec4670b 85434a0e` shows 12 files, all under `exchange/` and `session/`.
  - DL-1 `c3e62e5c6114fd282169a719fa122164b8bddecb`: unlanded, four test-only commits on `aec4670b`. Door 4746 refused it (B1).
  - r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`.
- **What I read, whole unless noted.**
  - The standing brief and my unit brief.
  - The plan; INV-4749's `REPORT.md`.
  - Ruling 161, the hand's reading of it, and the D-17 correction.
  - Ruling 171 with its reading (C, BATCH 14; read after the coordinator's message).
  - Errata 1 E1 (`:54-121`).
  - Door 4746's `REPORT-DELTA-C3E62E5C.md`.
  - `TESTING_DOCTRINE.md`; THE_HANDOFF §8, §2.3–2.4 and §3.17–3.20.
  - STANDING_AUTHORITY rules 28, 33, 36, 38 and its 2026-09-14 checker-scope amendment.
  - CHECKER_CHANGES entries 22–24 and the notes after them.
  - DL-1's model and test at `c3e62e5c`.
  - In the product:
    - `send.py`: the header, `_ACCEPT_STATE`, `_move`, the accept in `_drive_queued`, `_DLR_MOVE`, `_COMPLAINT_CHANNELS`, `_dlr_row`, `record_dlr`;
    - `app.py`: `ESP_EVENTS`, `EmailEventIn`, `email_events`, the page's fetch window;
    - migration 0089;
    - `restore_reach.py:1-520` and `:667-726`; `confession.py:1422-1613`; `correction.py::_reach_holds`;
    - `notice_read.py`, `escalation_read.py`, `paging.py` arm 3, `disposition_read.py`, the wiring in `worker.py::main`;
    - `CaseRoom.tsx`, `Escalations.tsx`, `LateDisposition.tsx`, `lexicon.ts:340-405`;
    - r17's `ride_back.py:400-430` and `:630-660`.
- **What I ran.** Everything ran in my own detached scratch worktree `<S>/4767/wt` (made from W2, removed twice) and my own container `spine-intake-test-pg-4767`, one run at a time.
  - Three drives at `main`: the cross-door road, W-7's ESP leg, and journey 3's legs ①–②.
  - **A measuring probe of the plan's §1 product change.** It contains:
    - `_ACCEPT_STATE`;
    - the SMS keys of `_DLR_MOVE`;
    - `_DELIVERED_RUNG` and the re-keying;
    - `record_dlr(…, channel=None, wire=None)` with the door check first and the wire sealed on the move;
    - the route passing `channel="email"`.

    It was applied only in my scratch worktree and never committed. The diff is kept as `<S>/4767/drive/sim_sms1.diff` (sha256 `8d21e5f3…`), and the tree was restored to porcelain 0 after every use. It is a measuring instrument for the plan's census, not SMS-1.
  - Under the probe:
    - 45 test modules, one process each;
    - `tools/archmap.py --check`;
    - DL-1's matrix at `c3e62e5c`;
    - W-7's legs with the door check, and again without it (σ-door).
  - Three modules re-run at the untouched base.
- **Clock** (`date`): start Wed Sep 30 23:22:12 IST 2026; end Thu Oct 1 00:16:24 IST 2026.

## 1. The door check and the ceiling
- **The road, driven at `main`.** Script `drive_xdoor.py`, 23:35:05–23:35:25, `Ran 3 tests in 18.830s`, `OK`. The rows are seated, fictional SMS rows, verbatim:
  - `X1 POST /webhooks/email/events Delivery SM-xdoor1 -> 200 {'disposition': 'accepted'}`
  - `X1 sms row now: carrier_delivered`
  - `X1 email sibling now: ('endpoint_suppressed', 'cancelled: sms delivered first')`
  - `X1 delivery.state_changed seals added: 1`
  - `X1 endpoint_suppressed seals (channel, why): [('email', 'sibling_delivered')]`
  - `X1 case room read 200 [('email', 'endpoint_suppressed', 1, 'did_not_go'), ('sms', 'carrier_delivered', 1, 'presumed')]`
  - One more leg the plan did not name: `X2 POST Bounce SM-xdoor2 -> 200 {'disposition': 'accepted'} | sms row now: failed`. The unauthenticated ESP door can also **demote** an SMS row.
  - The plan's reading-only claim is CONFIRMED. The actual road is wider than the plan says.
- **Placement.** "Before the complaint's suppression and before any move" is right, and it matters more than the plan says.
  - `record_dlr` already rebinds a local named `channel` from the row twice: in the complaint block (`send.py:1639`) and in the retry loop (`:1648-1650`).
  - A parameter spelled `channel`, as in §1.4's signature, is overwritten by either of those. A check placed after them compares the row with itself and never fires (A3).
- **What the route answers when the check refuses.** Measured under the probe, 00:11:48:
  - `W7 Delivery on a dispatched SMS row -> 200 {'disposition': 'accepted'} | row now: dispatched | seals added: 0`
  - `W7 log: ["email webhook: delivered event refused — a 'sms' delivery answered through the 'email' door is refused, never absorbed"]`
  - The Bounce leg gives the same result, with `failed event refused`.
  - The anti-oracle is unchanged: at `main` an unknown ref answers `200 {'disposition': 'accepted'}` too.
- **σ-door, measured** (only the check removed from the probe, 00:12:18):
  - `W7 Delivery on a dispatched SMS row -> 200 … | row now: gateway_accepted | seals added: 1` and `W7 log: []`
  - `W7 Bounce on a dispatched SMS row -> 200 … | row now: failed | seals added: 1` and `W7 log: []`
- **The carrier's half under the probe:** `row now gateway_accepted | sealed payload … {'from': 'dispatched', 'to': 'gateway_accepted', 'detail': 'dlr:delivered', 'wire': 'fake', 'channel': 'sms'}`.
- **The ceiling is TRUE with the check.**
  - `record_dlr` has one production caller, `app.py:890`. The only other production hit is the import at `:38`.
  - No running process mints an SMS delivery row at all. `worker.py::main` hands neither seam to `run_forever` and prints "worker: wires unconfigured — sms (no provider), email (no provider)" (`:2401-2410`).
  - Today the ceiling therefore holds vacuously. The check is what keeps it true on the day a wire is configured before U5.

## 2. Every reader of the rung, by my own census
My census command: `git grep -c delivery_projections -- packages ':!packages/spine/tests'` found 10 modules; I also read the surfaces that render them.
- **`restore_reach`** (`_REACHED :227`, `_CLOSED :262-265`).
  - Before: an SMS the provider took is at the bar and is never timed.
  - After: it sits below the bar, and the ratified 30 minutes times it.
  - Its sentences at `:24-29`, `:46-67`, `:103-112`, `:225-226` become false; they are in §4.
  - Under D-1 (a), the defensive arm at `:306-325` stays unreachable (CONFIRMED).
- **The confession tally** (`:1430-1433`).
  - Before: "reached" on the provider's word. After: "pending" until the carrier's report.
  - The docstring at `:1511-1516` says `reached` "is driven by `test_confession`". That becomes false if both of that module's `reached` assertions are moved to `pending` (see B1b).
- **Correction holds.** Measured under the probe: the reopened card no longer returns on the provider's accept (`test_living_loop.py:2885`: `{'resolved': 0, 'returned': 0, 'held': []} != {… 'returned': 1 …}`). This is E-2's premise, CONFIRMED.
- **The case-room ladder.** The tier sentence renders the raw state. "`gateway_accepted` is the ceiling" (`notice_read.py:49-50`, `CaseRoom.tsx:25-26`, his drawing L400/L433) becomes true: no path writes `carrier_delivered` any more.
- **Paging arm 3** (`paging.py:165-199`). The code is unchanged; it is now fed by SMS timeouts.
- **The export and verifier.** They carry no delivery-state logic: `git grep -n "gateway_accepted\|dispatched\|state_changed" -- verifier tools/stranger.py packages/spine/proof` found nothing.
- **r17's ride-back.** The outcome word is only sealed (`ride_back.py:414-427`, band NULL at `0002:85`). No r17 code reads it; the ask's own state is `sent`/`outcome_ambiguous`.
- **The escalations surface (not read by the plan).**
  - `escalation_read.py` reads open tasks only, never a delivery state.
  - The row label "unreached" (`Escalations.tsx:324`) stays after a late carrier report. That is true by canon's definition: no projection at the bar *within* the timeout.
  - The calm sentence, seated A44-RAT (`:467-474`), reads "No one is unreached — every notice's audience has been reached, or its last inch is already worked." Its second clause overclaims for anyone inside an open window:
    - today, for email's 60 minutes and for any held row;
    - after SMS-1, for every SMS recipient's first 30 minutes too.

    These are his words, so this is not the build's to fix (A6).
- **Late disposition (not in the plan).** The chain is `disposition_read.py:111-116` → `LateDisposition.tsx:110`. Rows render raw. The sentence names only "email provider acceptance" among the things that "do not establish that people were reached". After SMS-1 it is incomplete, not false.
- **`REHEARSAL.md` (not in the plan).**
  - `:341-349` shows "the wire proves gateway_accepted" and "The accept is the ceiling sms can prove". §7 expects "2 unreached".
  - The file is dated to `0f46c56`. A hand walking it after SMS-1 reads `dispatched`, and after 30 minutes finds Okafor and Tam on the queue (A6).

## 3. The window comes alive
- **In a running process:** nothing. No SMS row exists there (see §1).
- **In tests:** nothing unintended, for four reasons.
  - No test lowers `channel_timeout_sms`: the only hits are in `test_policy_floors` docstrings and `test_restore_reach`'s own policy witnesses.
  - `run_send` stamps `accepted_at` with the database's `now()`.
  - My longest module under the probe ran 642.5 s (`test_governed_handoff`), far under 30 minutes.
  - Seated rows are unaffected, because `_REACHED` never looked at the channel.
- **Measured under the probe:** `test_restore_reach` `Ran 16 tests … OK`.
- **The storm before DM-1:** nothing can produce it. It needs real SMS rows, which need his activation, and E1 orders activation after SMS-1, U5, DM-1 and U6.
- **One unlisted failure path** (A9): a carrier report that outruns the worker's accept record.

## 4. Races, idempotence, failures
- **Two reports on a `dispatched` row.** The CAS loser re-reads and re-decides (`send.py:1646-1692`).
  - If `delivered` won: `failed` finds no key and raises the loud "ANOTHER PROVIDER EVENT … is NOT on the record" (`:1653-1661`).
  - If `failed` won: `delivered` is refused.
  - If two `delivered` race: the loser reads identity and breaks to the cancel. The cancel's `state = 'queued'` CAS admits exactly one.
  - All CONFIRMED by reading.
- **PR59.** Measured under the probe, with the incumbent test unchanged: `test_a_DELIVERED_primary_CANCELS_the_held_fallback` stays green with SMS seated at `gateway_accepted`. The re-keyed identity branch runs the cancel.
- **A report after the task opened.** The task stays open until a named human closes it (`restore_reach.py:678-683`). CONFIRMED.
- **The retry bound.** `TheExhaustionBoundIsPinned._chain` (`test_cascade_cancel.py:914-925`) reads `_DLR_MOVE` without regard to channel.
  - The longest non-identity chain under the plan is 2 (dispatched → gateway_accepted → failed), below `_DLR_ATTEMPTS = 3`.
  - Under the probe, `test_cascade_cancel`'s only red is `test_a_FAILED_primary…` at `:260`, which W-6 re-seats.
- **The door check's read and the move's read.** They cannot disagree on channel: 0089's first guard never lets `channel` change (`0089:84-97`).

## 5. D-1 (a)
- **No promise to a person changes.**
  - Today a failure after the carrier's delivered word is refused (`send.py:1450-1453`; `test_cascade_cancel.py:503-529`). SMS-1 renames the rung and keeps that posture.
  - R6 flag 5's fast path keeps its population: failures before the carrier's delivered report (`dispatched → failed`).
- **But the tree names the question as unruled.**
  - `send.py:75-77`: "late carrier contradiction after `carrier_delivered` (refused loudly today — recordability is D4's question)".
  - `:1452-1453`: "a recordability question nobody has ruled".
  - So (a) is the interim, not law (A8). (b) is his, as the plan says.

## 6. The witnesses
- **E-1.**
  - The first red at `:300` is CONFIRMED under the probe.
  - Okafor's email leg, driven at `main` (`drive_j3.py`, `Ran 1 test in 19.905s`, `OK`): `E1 Okafor's email rows on the first notice: []`. The first notice has four SMS rows and no email row, because ②'s beat gets no email wire. The cancel cannot fire and ⑨ is unchanged (A2).
- **E-2.**
  - At the base, the beat after `end(two)` returns `returned: 1`; the incumbent `:2885` is green at base. The new `beat() == waiting` therefore goes red first.
  - Its σ half "`_PENDING` loses `dispatched`" does not bite (A1).
  - It is not in the named E\* (A12).
- **E-3.** First reds CONFIRMED under the probe: journey 4 `:439`, the loop `:845`, the rehearsal `:868`.
- **W-4.** By reading, with base facts measured.
  - At base, `run_send` lands SMS at `gateway_accepted` (measured at journey 3's ②: `('loop-okafor', 'sms', 'gateway_accepted', None, False, True)`), and `derive_unreached` drops the person at `:467`. The first `assertIn("rr-wc-31")` therefore fails.
  - σ (the sms arm of `_CLOSED` dropped): the CASE yields NULL, so the person is never a candidate, and no E\* test times an SMS window.
  - Buildability notes are in A7.
- **W-5, against DL-1's `c3e62e5c` bytes, under the probe with DL-1's tests unchanged** (`Ran 16 tests in 18.671s`, `FAILED (failures=14)`).
  - The reds are:
    - the 64-cell test's cells `(sms, dispatched, delivered|failed)`, `(sms, gateway_accepted, delivered|failed)` and `(sms, carrier_delivered, delivered)`;
    - both completed replays;
    - both concurrent words;
    - the fake-send outcomes;
    - both interrupt/retry tests;
    - the sequences test, at `:781`: `('dispatched', True, True) != ('gateway_accepted', True, True)`;
    - **and `test_legacy_email_null_accept_anchor_fills_once_then_stays` at `:472`, which is not in W-5 (B2).**
  - `test_completed_sms_cancellation_replay…` (`:437`) and `test_retry_uses_current_queued_sibling…` (`:600`) stay green unchanged, because identity now cancels. Moving them is for fidelity, not necessity.
  - The cited lines are CONFIRMED at `c3e62e5c`. Compatibility with door 4746's cure is in A11.
- **W-6.** At base, with SMS re-seated at `dispatched`, `record_dlr` raises at `:239`, `:260` and `:273`: there is no `(sms, *, dispatched)` key (`send.py:1482-1485`). Both σ bite, by reading: `:242` and `:548`.
- **W-7.**
  - At base: `W7 POST Delivery SM-door -> 200 {'disposition': 'accepted'}`, `W7 sms row now: dispatched | seals added: 0`, then `W7 carrier half: TypeError: record_dlr() got an unexpected keyword argument 'channel'`. The predicted first red and the green-at-birth ESP half are CONFIRMED.
  - σ-door is CONFIRMED under the probe (§1).
- **W-8.** Under the probe, each listed module goes red at its listed first line:
  - `test_send_worker` `:227 :294 :468 :622 :995`;
  - `test_cascade_wire` `:239 :336 :585`;
  - `test_channel_suppressions` `:179 :192`;
  - `test_consent_carveout` `:156`;
  - `test_stop_during_hold` `:300 :355`;
  - `test_revoked_during_hold` `:397`;
  - `test_policy_floors` `:383`;
  - `test_notice_page` `:308`, and `:684` (`may not move dispatched → carrier_delivered`);
  - `test_confession` `:2259 :2391 :2529`, **plus the unlisted `:1667` (B1)**.
- **Seconds.** One run each under the probe, load1 5.8–13.7:
  - `test_cascade_cancel` 22.1 s (20 tests);
  - `test_restore_reach` 21.6 s (16);
  - `test_living_loop` 33.9 s (20);
  - journey 3 19.4 s; journey 5 19.6 s;
  - `test_confession` 30.2 s (53);
  - `test_notice_page` 41.7 s (23).

  No new module is added, so `statespec_shards.partition` is unchanged by construction.

## 7. Instruments and bound files
- **Four bound files move, not three** (B1): `tools/stranger_sources.json` lines 19, 20, 21 and 22. Journeys 1 and 2 and `test_capability_ledger` are OK under the probe.
- **The instrument words.** `test_migrations.py:392-402` and `db/apply_harness.py:1745-1751` change in comments only. Neither file is sealed (`tools/session.py:108-121`).
- **No incumbent instrument is weakened, measured under the probe:**
  - `test_console_lexicon` 17 OK, `test_capability_ledger` 3 OK, `test_migrations` 10 OK;
  - `test_access_matrix`, `test_tenant_coherence`, `test_schema_immutability`, `test_disposition_preflight` OK;
  - `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0). The map does not render `record_dlr`'s parameters or the new constant, which answers the plan's §9 question;
  - the exhaustion pin is green.
- **r17 and rule 36:** A4 and A5. **The register:** A10.

## 8. F-2, under ruling 171
- **Does the plan state truly when the wrong sentence can render?** Its operative sentence is true: "It cannot happen in a running process until U5 lands." With SMS-1's door check it holds, and it is conservative, because no running process mints an SMS row until a wire is configured.
- **But its framing, "A false sentence that SMS-1 makes reachable", is not true.** The sentence is reachable on `main` today.
  - Measured in X1: through the ESP route, the case-room read carries `('email', 'endpoint_suppressed', 1, 'did_not_go')`.
  - `CaseRoom.tsx:276-289` renders that with `lexicon.ts:363` as "they texted STOP — honored ahead of the roster".
  - It is also reachable wherever the carrier's half is played through the library with a queued sibling: in tests, or in a hand rehearsal.
  - SMS-1 narrows this: its check closes the ESP road (measured). Journey 3 cannot render it: there is no email leg (measured).
- **Nothing in SMS-1 needs to change for ruling 171.** SB-1 keys on the row's recorded reason, and SMS-1 leaves the cancel's `detail` (`send.py:1731,1737`) and its seal (`why: sibling_delivered`, `:1743-1747`) byte-identical. See A14 for what the landing and SB-1 must still do.

## 9. Can makers build from the plan without asking?
No, as written: see B1, B2, A1–A3 and A7. With those applied, yes.

## What a person sees
- **An operator in the case room** reads "presumed · the wire proves dispatched, no more — never a read · no human has confirmed it" for a text the provider took. After a carrier's report the same line says `gateway_accepted`. His seated tier sentence stays true.
- **A cancelled email sibling** still reads "they texted STOP — honored ahead of the roster" until SB-1 lands. That is true today on `main` as well.
- **An operator on the escalations surface**, 30 minutes after a text with no carrier report:
  - sees the person marked "unreached" with his seated reason sentence, first if high-need;
  - still sees "unreached" if the report comes later, which is true within canon's window;
  - sees the calm sentence overclaim during the first 30 minutes (his words).
- **The on-call** is paged at any hour for a high-need person, once per task.
- **The recipient** sees the same text and page. After activation, a person whose carrier never reports gets a human at 30 minutes.
- **The reporter** sees nothing.
- **A stranger** reading the export with canon's table now reads each SMS rung truly.

## BLOCKING
**B1. The plan's census of what SMS-1 moves is wrong, and a maker who follows it exactly leaves a bound end-to-end journey red outside the plan's own done-condition.** Under the probe of the plan's §1 change, three reds appeared that the plan does not name. At the untouched base all three modules are green (00:14:14–00:15:20, dirty 0: journey 5 `Ran 1 test … OK`, `test_confession` `Ran 53 tests … OK`, the matrix `Ran 13 tests … OK`).

(a) `test_journey_5_verifier_establishes.py:199`: `AssertionError: {'resolved': 0, 'returned': 0, 'held': []} != {'resolved': 0, 'returned': 1, 'held': []}`.
- Journey 5 is bound (`tools/stranger_sources.json:21`) and in the named E\* (`TESTING_DOCTRINE.md:147`).
- Its reopened card returns only once the confessed resident is reached. After SMS-1, a provider's accept no longer reaches her.
- So **four** bound files move: journeys 3, 4 and 5 and the living loop. The plan's "wrong in my inputs" item 3 ("really two journeys and the living loop") is itself wrong.
- Journey 5 needs the carrier's report played, as E-2 does: `reaching.report(…, loop.EP[loop.OKAFOR])` before the confession ends.
- Ruling 123's ceremony then covers four digests.
- §8's unit-2 done-condition ("the modules in §4 plus the three bound files ends OK") never runs journey 5. It would report OK over a red E\* journey; only the full oracle would stop the landing.

(b) `test_confession.py:1667-1670` (`test_ONE_SEALED_CORRECTION_IS_CONFESSED_ONCE`): `'pending' != 'reached'`. This test is in a module §4 lists, but not in W-8, so unit 2's own command cannot end OK.

**Cure:** an errata to §4, §5 and §8 before any witness is written:
- journey 5 as the fourth bound file, with its report leg, its first red, its σ and its digest;
- `:1667` added to W-8, saying whether it plays the report and keeps `reached`, or asserts `pending` (in the second case `confession.py:1511-1516` needs its words);
- a done-condition that runs, by name, every module that drives the send path, the beat, the receipt writer or the delivery rows. My 45-module list is at `<S>/4767/drive/census-list.txt` plus the five in `sim2`.

**B2. §1.1 changes an EMAIL behaviour that the plan says it leaves alone, and an incumbent witness on `main` and in DL-1 pins the old behaviour.**
- `_move` stamps `accepted_at` for any move whose target is in `sorted(set(_ACCEPT_STATE.values()))` (`send.py:220-227`). Under the plan that set shrinks from {`dispatched`, `gateway_accepted`} to {`dispatched`}.
- So an email row whose anchor is NULL (a pre-0089 row) no longer fills it at its MX move.
- Measured under the probe: `test_legacy_email_null_accept_anchor_fills_once_then_stays` gives `AssertionError: unexpectedly None` at `main`'s `:361` and at DL-1's `:472`. Both are green at base.
- §1.1 and §1.6 ("Nothing else in product changes"; the email keys "untouched") say otherwise, W-5 omits the test, and the builder would meet a red he may not edit, with a decision nobody made.
- No person or live row is affected. `confession.py:1498-1500` records that every database here is built from migration zero, and 0089's own header (`:48-55`) argues against inventing such an anchor.
- **Cure:** decide in the plan, before the witnesses are written:
  - either keep today's stamp set as an explicit constant, which changes nothing SMS-1 needs, because an SMS row always stamps first at `dispatched`;
  - or accept the change, move the witness in W-5 with its failure mode, cite 0089's header, and disclose it in the landing and the register entry.

  Either way, add `send.py:195-204` (the `_move` docstring's accept-moment paragraph, now false) to §4.

## Advisory
- **A1. E-2's σ half "`confession._PENDING` loses `dispatched`" does not redden E-2.**
  - With that σ, Tam's outcome becomes `unknown` (`confession.py:1606-1610`), which is still not `reached`. `_reach_holds` still returns reason `unreached` (`correction.py:434-471`), and the terminal still waits.
  - That σ is refused elsewhere: W-8's `test_confession:2391` and the rehearsal's `:953`.
  - Cure: E-2's σ should be "`_REACHED` gains `dispatched`" only.
- **A2. E-1's conditional is settled by measurement: there is no email leg at ②.**
  - The cancel cannot fire and ⑨'s withheld set is unchanged, so remove the "if".
  - Consequently no bound journey witnesses the sibling fate; SB-1 must bring its own witness.
- **A3. The door check: parameter name, a second ESP leg, and what the refusal may say.**
  - Name the parameter so that it cannot collide with the local `channel` at `send.py:1639` and `:1648-1650` (for example `door=`), or state that the check must run before both of those reads.
  - Add a `Bounce` leg to W-7. At `main` a spoofed Bounce demotes an SMS row (X2). Under σ-door after SMS-1 it lands `failed` silently, and `restore_reach` treats `failed` as a dead channel: it tasks at once and pages a high-need person.
  - Specify the refusal sentence's fields: the row's channel and the door only. The `_dlr_row` tuple carries the endpoint (`send.py:1524-1526`), and `app.py:913-914` logs the exception text.
- **A4. "r17 touches none of SMS-1's other files" is false.** r17 also changes:
  - `app.py` (hunks at 32, 1074, 1338);
  - `test_migrations.py` (1355–1737);
  - `tools/stranger_sources.json:17` (journey 1).

  The hunks are disjoint from SMS-1's. Correct the sentence, and say that whichever lands second recomputes its digests over the other's contract and records its own refusal first.
- **A5. Rule 36.** Ruling 161 is on C only (not on `main` `85434a0e`, not on r17), and ruling 171 was committed at C `1c65504b1`. W-5's new comment, the register entry and the landing cite 161. Cure: order a records landing that carries 161, 171 and the D-17 correction onto `main` before SMS-1's base, or word the landed text without the citation. Door 4746 gave the same advice for DL-1.
- **A6. Add the missed readers to §3:**
  - the escalations calm sentence (seated; it overclaims during any open window; his to read);
  - "unreached" after a late report (canon-true; state it);
  - `LateDisposition.tsx:110`, which names only email's provider acceptance;
  - `REHEARSAL.md:341-349` and its §7 count (dated `0f46c56`: add a docket line, or a step that plays the report).
- **A7. §4's words and makers' questions.**
  - Word list additions:
    - `test_restore_reach.py:274-277`;
    - the `# reached` comments at `test_living_loop.py:124,126` and `test_full_loop_rehearsal.py:220,222`.
  - Makers' questions to answer:
    - The rehearsal's own `FakeWire` (`test_full_loop_rehearsal.py:230-245`) has no `report` or `refs`. E-3's "`:953` … reports delivered" needs that class changed, or a direct `record_dlr` over the row's receipt.
    - W-4's `_notice` approves inside itself (`test_restore_reach.py:152-158`), so urgency must be set before `record_approval`, as DL-1's organic fixture does. Call `open_restore_reach_tasks(…, notice_id=n2)`: the class's campus is shared, and a campus-wide sweep would open every other witness's tasks.
    - W-7's `_active_notice("door")` needs `"door"` in the fixture's node tuple (`test_cascade_cancel.py:117-121`), or a reused suffix.
- **A8. Record D-1 (a) as a presumed ruling (rule 33), with its reversal cost** (one key, W-5's tuple, W21's expectation). §2 should call it the interim posture, because the tree names the question unruled (`send.py:75-77`, `:1452-1453`).
- **A9. A report that outruns the worker's accept record matches no row.** `receipt_ref` fills at the accept move (`send.py:218-219`, `:1043-1045`), and `_dlr_row` matches only on it. The report is refused, and at U5's route acknowledged. After SMS-1 that person reads unreached at 30 minutes, and a high-need person is paged. This errs toward sending a human, and email has the same gap today. Name it for U5 and DM-1.
- **A10. D-9 against the register's precedent.** Entry 22 entered a one-element change to an incumbent behaviour witness as a checker change, with its own bypass door. The 2026-09-14 amendment ("Ordinary product regression tests that preserve existing acceptance rules … may accompany an independently reviewed feature", `STANDING_AUTHORITY.md:218-220`) supports D-9. SMS-1's register entry should list every moved incumbent assertion (W-5, W-6, W-8, E-3, journey 5) and say why each is not a checker change, distinguishing entry 22.
- **A11. W-5 against DL-1 and door 4746's cure.**
  - Key W-5 by symbol, not by `c3e62e5c`'s line numbers. The cure's B1 rewrites exactly the three comments W-5 rewrites.
  - The cure's A11 probes seat rows by INSERT at every origin (`_insert`) and meet none of W-5's logic, so the two are compatible.
  - Name each test's own first red. In run order the module's first red is `test_1000_seeded…` at `:781`, not the 64-cell subTest.
- **A12. E-2 is not in the named E\*.** The labelled test, `test_the_REOPENED_card_RETURNS…` (added `897792fb6`, 2026-09-25), appears in none of TESTING_DOCTRINE §8.7–§8.9. Say "end-to-end by §2's letter", or admit it under ruling 159.
- **A13. The cost citation is wrong.** `DOOR-4612.md:111` is a multi-module run, not "the living loop's 41 tests". At `main` the loop is 20 tests (33.9 s under the probe).
- **A14. F-2 is answered by ruling 171.**
  - Do not carry F-2 or §3's "SMS-1 makes reachable" into SMS-1's landing as open or as true.
  - SB-1 must keep the " delivered first" fragment that `restore_reach.py:325` and `correction.py:448-456` read, or move those readers with it.
- **A15. Prefer the symbol to the literal in W-8 where the rung is not the test's subject** (floors, suppressions, carve-outs, holds): assert `send._ACCEPT_STATE["sms"]`, which is E1's own rule. Keep the literal where the rung is the subject: W-5, E-1, and the happy path in `test_send_worker`.

## Could not verify
- The probe is my reading of §1. The builder's bytes (placement, sentence, names) may differ; the census measures the plan's design, not SMS-1.
- W-4, W-6's re-seat, W-7, and the report legs for E-1, E-2 and journey 5 were not written or run by me. Their passing results after the build are not measured. W-4's and W-6's first reds rest on reading plus base measurements.
- Whether journey 5 needs more than the report leg: my run stops at `:199`, so any later leg's counts are not established.
- Twilio's meanings, which R-0 marks [Q].
- Whether r17's and SMS-1's contract edits merge cleanly: not run.
- CI (Linux, Python 3.12): not run. Idle seconds: every run was under other agents' load (load1 5–14).
- Whether any deployed database holds a pre-0089 email row: I rely on `confession.py:1498-1500` and reached no database but my own.
- Whether SB-1 will key on the row's detail or on the seal's `why`.

## Closure
- **Container.** `spine-intake-test-pg-4767` was removed by `db_util.stop_db` (`docker rm -f -v`) at each class cleanup.
  - `docker ps -a --filter name=spine-intake-test-pg-4767` gives 0 lines, and port 10268 has no listener.
  - Dangling volumes: four, from 2026-09-12 and 2026-09-15. None is from today, so none is mine.
- **Processes.** No process of mine is running (`ps` count 0).
- **Worktree.** Removed twice with `git worktree remove` (rc 0), and `worktree list | grep -c scratchpad/4767` gives 0. Porcelain was 0 before each removal, and the tree was restored after every probe use.
- **Scratch.** Everything written is under `<S>/4767/`: the drives, the probe, the census runner and runs, and read-only copies of DL-1's two test files.
- **Harness.** It blocked one foreground wait: "Blocked: sleep 45 followed by: … To wait for a condition, use Monitor with an until-loop … Do not chain shorter sleeps to work around this block." I did not re-issue it in any form; I polled with reads. Nothing else was refused.
- **Walls.** No network, `gh`, push, stash, `cd` or `&` chain. No walled path opened. Fictional data only; the phone numbers are in the fixtures' 555-01xx band and none was printed.

REFUSED
