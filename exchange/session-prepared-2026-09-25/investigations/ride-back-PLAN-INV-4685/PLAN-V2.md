*Saved by the orchestrator from investigator 4685's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# INVESTIGATOR 4685 — PLAN v2: the ride-back ask (G-LS-1), and the window's end, as two units integrated together

## Basis

**Tips**
- **W2** `git rev-parse HEAD` → `276fde735d2e0a0aef960a2f956c703a3ca380c2` (the integrated Cut C tip). `git status --short` printed nothing.
- I ran nothing from W2 except one read-only import of `evals/statespec_shards.py` from my scratch script (`S/4685/v2/shards_tip.py`). I first read the module's top level: it has no import-time side effect. The lock is taken only in `main()`.
- **Records checkout C** was at `7838b25f` when read.

**What I read in C**
- `PRESUMED_RULINGS.md` PR-130 (:1445–1451), with PR-127, PR-129 and PR-132 (:1461–).
- Door 4689's report `S/4689/REPORT.md`, whole.
- The measured shard walls in `session-prepared-2026-09-25/investigations/statespec-d5ddb3f4-20260929/completed.txt`.

**Anchors**
- Every line number below was taken with `grep -n` at 276fde73. W2's working tree equals that tip.
- These files are byte-identical between 9887e5b5 and 276fde73 (`git diff --stat 9887e5b5 276fde73` over them printed nothing), so their anchors from v1 were re-grepped and hold: `verification.py`, `api/app.py`, `api/console_api.py`, `console/holds.py`, `notify/send.py`, `store/fold.py`, `statespec/model.py`, `notify/freeze.py`, `web/src/console/Holds.tsx`.
- Cut C changed six files: `ARCHITECTURE_MAP.md`, `design/console/DESIGN.md`, `test_governed_handoff_races.py`, `test_living_loop.py`, `triage/handoff.py`, `worker.py`. For those I re-read the tip.

**Run history and effort**
- My v1 run was interrupted by a network failure and resumed. This v2 was written in a fresh run.
- My definition pins extra-high effort; the founder asked for high. I ran as defined.

**Walls**
- No walled path was opened; every search excluded the held lanes; no vault.
- No container, no database test, no `gh`, no network.
- Nothing written outside `S/4685/v2/` (one parse script).

**Forecasts**
- Where I state a first red or a count that I did not run, it says "predicted, not run".

---

## §0 What exists at 276fde73

### 0.1 The beat and its gates (`packages/spine/worker.py`)

**The organ helper and its seam gate.**
- `beat:1646` defines `organ(name, fn, seam=None, seam_name="")` at :1677.
- Its gate at :1685–1687: "if seam_name and seam is None: out[name] = {"unconfigured": seam_name}; return".
- A stop is honoured between organs (:1681–1684: "A stop asked for BETWEEN organs is honored between organs").

**The seam split.** `handoff_fake = adapter if type(adapter) is GovernedHandoffFake else None` (:1674). `sms_adapter = None if handoff_fake is not None else adapter` (:1675).

**The organs, in order:**
- `emergency_handoff`, ungated (:1714);
- `understanding`, gated;
- **`lifecycle`, UNGATED** (:1725), with the comment at :1722–1724: "BEFORE DISPATCH, deliberately: nothing whose clock has run out gets a chance at the wire on this beat. The fence would refuse it anyway — this is the half that ENDS it instead of leaving it refused forever";
- **`dispatch`, gated on `sms_adapter`** (:1730–1733);
- `last_inch`, `chain`;
- `terminal`, gated on `sign + trusted_ca_pem` (:1742–1747);
- `ratified`, `workorder`, `stale`, `page`.

**`_expire:685`** ends notices on their own expiry and returns `{"expired": N}`.

**`_dispatch:833`** ("Arm, drain, release") returns `{"armed", "dispatched", "refused", "released"}`.

**`_terminal:1388`.**
- It moves `(active, verified_resolved, protect_complete)` → `resolved_pending_proof` → an export verified against the pinned CA → `seal_proof` → `resolved`.
- It is extensible by a list of `moves` (:1541–1554), each `commit_action`'d with `checkpoint_id` and `export_sha256` in the payload.
- **The non-zero-only precedent** (:1470–1477): "RULING 118 … the rail lets go of every recall first, here and not in the dispatch organ, which is gated on the SMS seam — a campus without one would otherwise hold its zero-audience cards on a recall nothing ever completes. The count rides out only when non-zero … so a beat that let nothing go reads as before."

**Production entry.** `main:2313` prints "worker: wires unconfigured — sms (no provider), …" at :2405. No SMS adapter exists in any deployment (`notify/sms.py:1–8`).

**Constants.** `BEAT_SECONDS = 30` (:343); `RATIFIED_PER_BEAT = 10` (:878); `_Partial:1210`.

### 0.2 The instruments that pin organ output

**Exact-dict assertions.**
- `test_terminal_organ.py:1027`: `self.assertEqual(out["lifecycle"], {"expired": 1})`.
- Exact `out["terminal"]` dicts at `test_terminal_organ.py:411, 503, 514, 638, 680, 860, 901, 965, 1082, 1521, 1567, 1643`, `test_worker_seams.py:507, 512`, and `test_living_loop.py:2684` (`{"resolved": 1, "returned": 0, "held": []}`).
- `dispatch` is read by key only: `test_journey_4…:418–420`, `test_living_loop.py:831–839`, `:920–936`.

**The organ list.** `test_living_loop.py:1286–1287` pins the stopped-before list, beginning `["emergency_handoff", "understanding", "lifecycle", "dispatch", "last_inch", "chain", …`.

**The source contract.**
- `tools/stranger.py::check_source:132` reads `tools/stranger_sources.json` (`reviewed_base` `ac26388c…`, 14 files).
- It refuses "source differs from reviewed contract: " + name when any digest differs.
- **The fourteen:** `packages/spine/tests/{__init__.py, db_util.py, local_tsa.py, stranger_capture.py, test_capability_ledger.py, test_journey_1…5 (five files), test_living_loop.py, test_third_party_verifier.py}`, `tools/stranger.py`, `verifier/verify_libration_export.py`. I listed them from the JSON.
- PR-132 records `test_stranger` RED at this tip: 34 tests, 44 errors, all on `test_living_loop.py`, caused by Cut C's line. Its re-binding is the founder's (FF-9).

### 0.3 The verification store, the page, consent, the holds read

**The attestation store.**
- `verification.py::attest_verification:191`; `FLOOR_CLASS = "operator_attestation"` (:176).
- The map read at :346–349; the weakening at :380–393; the resolve edge `commit_action(conn, tenant_id, card_id, "resolve_verified", …)` at :407.
- The module header :29–48 says the ask "CANNOT BE ENFORCED YET".
- Its only production caller is the console route `console_api.py:3306`, which maps `ValueError` to 409. That route's docstring says "WHAT THIS DOOR DOES NOT KNOW" at :3330–3335.

**The page.** `api/app.py::notice_page:986` (route :985) reads `delivery_projections.page_token`. On a miss it raises `HTTPException(404, "no such notice page")` (:1075).

**Consent and helpers.**
- `send.py::_consent_why:254` returns `{(member_ref, channel): (endpoint, why)}`.
- The Q-37 endpoint suppression (:360–372) is what catches a texted STOP. `sms_inbound`'s STOP writes it (`app.py:977`).
- `send.py::_signed_audience:413`; `templates.py::_place:289`, `::render:416`.

**The holds read.**
- `console/holds.py::CardHolds:202` carries six lists. The newest, `rest_holds` (:231), was added under ruling 118 and is read "by `notify/lifecycle.py::rest_holds`, the SAME function the terminal organ decides with" (:185–188).
- The route is `GET /api/console/cards/{card_id}/holds` (`console_api.py:1387`, gated by `require_operator`).
- **The web panel** `web/src/console/Holds.tsx`:
  - types the response at :126–137 and shape-checks the lists at :600–603;
  - computes `clear` from every list, rendered or not, at :620–631. Door 4613 A1's comment: "This surface renders neither list yet — their sentences are his to seat — so it stays SILENT there, never calm";
  - renders the calm sentence "Nothing holds this card open — no emergency hold, no obligation outstanding, no notice in flight, no clock waiting." at :648–653.

### 0.4 The enclosure precedent

- `0001_…:37`: `synthetic boolean NOT NULL DEFAULT false`. The seed tenant is `'Meridian Ridge University (synthetic)'` (:61–64).
- `0127:496–497`: `IF NOT EXISTS (… synthetic) THEN RAISE … CONSTRAINT='eh_synthetic'`.
- `triage/handoff.py::_fictional:200–206`: "The enclosure's one refusal: `_start` reads it under its table locks, and `sweep` at its entry before any nomination or write (PR-125 R1)"; `_fail("not_fictional", …)`. It is called at :218 and :1486–1487.

### 0.5 The store (quoted in v1; unchanged at the tip)

**The state model** (`statespec/model.py`):
- `work_done → verified_resolved` (`resolve_verified`, :454–456);
- `close_unverified` (:311–319), whose guard needs `resolve is WORK_DONE and protect is PROTECT_COMPLETE and terminals_unblocked(s)`; its REFINEMENT word is `verification.unobtainable` (:817);
- `late_not_campus` and `merge` also leave an active card (:281–296). **None of `close_unverified`, `late_not_campus` or `merge` has a production producer** (door 4689's grep, claim 1).

**Vocabulary.**
- `verification.negative` exists nowhere in the store.
- D-058's ratified text names a competing spelling, `negative_received` (`exchange/MERGED_DRAFTS_PROPOSAL.md:279`).

**Approvals.** `spine.approvals` is INSERT-only (`0006:190–193`), and every production reader reaches it by approval id or through a notice.

**Cards with nobody beyond the reporter.**
- A zero-audience estimate rests at `impact_estimated`, and `no_impact_determination` has no producer (`notify/draft.py:163–166`).
- So **such a card can never reach any terminal today**. This gap predates the unit and this unit does not change it.

---

## §1 The design

### 1.1 In one paragraph

A named operator approves each ask for one card, where `askable()` holds. That creates a `spine.approvals` row, a `spine.ride_back_asks` row, and the seal `verification.class_selected{class: reporter_ride_back}`.
- **No new organ.** The ask's clock housekeeping runs inside the existing ungated `lifecycle` organ. The send runs inside the existing `dispatch` organ, which is already gated on the SMS seam (§6 D-1).
- **The page.** The reporter's link `/n/{token}` shows the seated lead, one seated question and three buttons. A GET writes nothing.
  - **YES** seals `verification.confirmed` through `commit_action("resolve_verified")`.
  - **NO** is written on the row only, and seals nothing (PR-130).
  - **"I can't tell from here"** is written on the row only, seals nothing, and leaves the window running.
- **Attestation is refused only while an ask is open, or while the card waits for its closure.** Every such wait is bounded:
  - an unsent ask is withdrawn after a provisional bound, and attestation then falls through to today's recorded weakening;
  - a sent ask ends by answer or by the ratified 72 h window;
  - a lapsed or NO card is closed `closed_unverified` by the terminal organ in the second unit (U-CU), which integrates together with this one.

### 1.2 The ask row: migration (next free number at landing; §8)

**`spine.ride_back_asks` columns:**
- `ask_id uuid PK DEFAULT gen_random_uuid()`
- `tenant_id` → tenants
- `card_id` (FK `(tenant_id, card_id)` → cards)
- `report_id` (FK `(tenant_id, report_id)` → reports)
- `approval_id` (FK `(tenant_id, approval_id)` → approvals; `UNIQUE (tenant_id, approval_id)`)
- `leaf text NOT NULL`
- `channel text NOT NULL CHECK (channel = 'sms')`
- `page_token uuid NOT NULL DEFAULT gen_random_uuid() UNIQUE`
- `state` (CHECK) ∈ `approved, sending, sent, outcome_ambiguous, suppressed, failed, answered, lapsed, withdrawn`
- `claimant text`, `sending_at timestamptz`, `provider_ref text`, `wire text`, `window_ends_at timestamptz`
- `answer text` (CHECK `answer IS NULL OR answer IN ('yes','no')`, and `(state = 'answered') = (answer IS NOT NULL)`), `answered_at`, `unsure_at`
- `why text` (CHECK: visible when the state is `suppressed`, `failed` or `withdrawn`; a fixed machine code, never `str(exc)`)
- `created_at timestamptz NOT NULL DEFAULT now()`

**CHECKs:**
- `state NOT IN ('sent','outcome_ambiguous','answered','lapsed') OR window_ends_at IS NOT NULL`;
- `state <> 'sending' OR (claimant IS NOT NULL AND sending_at IS NOT NULL)`.

**Index.** `UNIQUE (tenant_id, card_id) WHERE state IN ('approved','sending','sent','outcome_ambiguous')`: at most one open ask per card. This index is the ONE fence against two approvals (§5 W-RACE).

**RLS.** `ENABLE`, `FORCE`, and the house `tenant_isolation` policy.

**Triggers** (two, both `ENABLE ALWAYS`, with their own trigger function):
1. A row trigger BEFORE UPDATE OR DELETE. It:
   - refuses DELETE;
   - freezes `ask_id, tenant_id, card_id, report_id, approval_id, leaf, channel, page_token, created_at`;
   - freezes `window_ends_at` and `answer` once set;
   - admits only these moves: `approved → sending|suppressed|withdrawn`; `sending → sent|failed|outcome_ambiguous`; `sent|outcome_ambiguous → answered|lapsed|withdrawn`; plus the one same-state write `unsure_at NULL→value` on `sent|outcome_ambiguous`.
2. A statement trigger BEFORE TRUNCATE that refuses.

It is not the kept-forever function `a_per_person_record_is_kept` (§6 D-9).

**No endpoint column and no literal.** The bytes go to `spine.reports.reporter_ref`, read at the send. **This unit mints no word and edits no canon** (PR-130).

**Row codes used in `why`, fixed:** `not_sent`, `card_moved`, `not_askable:<term>`, `words_changed`, `not_fictional`, `opted_out`, `no_endpoint`, `provider_refused`.

### 1.3 `askable(cur, tenant_id, card_id, *, at)`: the one predicate

It is asked at approval (`at="approve"`), at the send (`at="send"`) and at the answer (`at="answer"`), always under the card lock. It is true only when all of these hold:
1. **synthetic**: `spine.tenants.synthetic` is true. This is the structural enclosure, `_fictional`'s rule.
2. **class**: the map's class for the card's leaf is `reporter_ride_back`. The leaf is read by the helper extracted from `attest_verification:263–345`, one copy.
3. **tuple**: the card is `('active','work_done')`, its overlay is not in `{engaged, contact_attempted}`, and its `protect = 'protect_complete'`. The protect term exists so the card's closure has a lawful path (§1.7). It makes zero-audience cards unaskable; they keep today's recorded weakening (§0.5).
4. **one reporter**: exactly one report on the card, with `shield_level = 'default'`, `source_channel = 'member_sms'`, and a visible `reporter_ref`.
5. **nobody beyond the reporter**: the newest ordinary-lineage `impact_snapshots.recipient_count` is 1, and its one person, resolved by `send._signed_audience`, has a live SMS `member_contacts` endpoint equal to the report's `reporter_ref`. This is D-058's promotion rule read literally (`MERGED_DRAFTS_PROPOSAL.md:251–252`).
6. **consent** (only at `approve` and `send`, where bytes may be sent): `_consent_why(cur, tenant_id=…, legs=[(reporter_ref, 'sms', reporter_ref)], urgency='routine', safety_adjacent=False, harm_correction=False)[(reporter_ref, 'sms')][1] is None`.
   - The member-belief leg never matches, because a phone number is not a `member_ref`. The Q-37 endpoint suppression is what catches a STOP (A17).
   - Consent is not asked at the answer: STOP governs texts, not the reporter's own click.

It returns `(bool, term)`, where the term names the first failing clause.

### 1.4 The acts: transactions, lock order, failures

**Lock order, everywhere:** the card `FOR UPDATE`, then the ask `FOR UPDATE`. All time is the database's `now()`.

**(a) APPROVE: `POST /api/console/cards/{card_id}/ride-back` `{reason}`.**
- Gated by `require_operator`; the body is one visible plain line, `extra="forbid"`.
- **Authority.** A named operator approves each ask: canon's v1 shape, "operator-approved in v1" (`ARCHITECTURE.md:263`), recorded as a presumed ruling under ruling 100 (PR-130). **Connecting any real SMS provider re-opens this authority as the founder's** (FF-A).
- It calls `ride_back.approve(conn, tenant_id, card_id, approver_ref, reason)`, which runs one transaction:
  1. The enclosure check before any other read: not synthetic → `ValueError`, "not_fictional".
  2. Lock the card.
  3. `askable(at="approve")`.
  4. The newest ask must not be `answered/no` or `lapsed`; those cards close unverified.
  5. Render the words (§1.6).
  6. INSERT `spine.approvals`: `card_id`, `approver_ref`, `reason`, `rendering_hash = token.commit_fields(<artifact fields>)`, `artifact` naming the recipient by `report_id`, `snapshot_digest` NULL.
  7. INSERT the ask with `state 'approved'`.
  8. Stage `verification.class_selected {class: "reporter_ride_back", leaf, leaf_source, ask_id, approval_id, actor, _actor: {type: human, ref: approver}}`.
  9. Commit.
- A second approval meets the partial unique index. The route maps that `UniqueViolation` to 409 with the store's sentence. Every other store refusal is 409 with its sentence; an unseen card is the flat 404.
- **This route and the attestation refusal land in the same commit set, or neither lands** (A1).

**(b) HOUSEKEEPING: inside `_expire`, the `lifecycle` organ, ungated.** This is `ride_back.housekeep(conn, tenant_id)`. Each ask is isolated in its own `try`, and each move is its own transaction under the card and ask locks. **It never raises out of `_expire`**: a failure is recorded in its report. Its report rides out under `lifecycle["ride_back"]` only when non-zero, so `{"expired": 1}` stays exact (`test_terminal_organ.py:1027`).

The passes:
1. **NOT_SENT.** `approved` asks with `created_at <= now() - PROVISIONAL unsent_ask_seconds` → `withdrawn('not_sent')`. This is B1's cure: in every deployment without a wire, an approved ask ends and attestation falls through.
2. **RECOVER.** `sending` asks with `sending_at <= now() - PROVISIONAL stale_sending_seconds` → `outcome_ambiguous`. The window is set from `verification_params` (72 h, ratified). The pass seals `verification.ride_back_sent{…, outcome: "outcome_ambiguous", recovered: true}`. It never re-sends.
3. **LAPSE.** `sent|outcome_ambiguous` asks with `window_ends_at <= now()` → `lapsed`, on the row only.
4. **WITHDRAW.** Open asks where `askable(at="send")` is now false → `withdrawn('card_moved' | 'not_askable:<term>' | 'not_fictional')`, on the row.

**(c) SEND: inside `_dispatch`, the `dispatch` organ, gated on `sms_adapter`, after the notice sends.** This is `ride_back.send_approved(conn, tenant_id, adapter, claimant)`, taking at most `RATIFIED_PER_BEAT` asks, oldest first. It is isolated per ask and never raises out of `_dispatch`; `dispatch["ride_back"]` appears only when non-zero. Per ask:
- **T1**, one transaction:
  1. Lock the card, then the ask.
  2. Require `state = 'approved'`. If it is not, count `contended` and stop.
  3. `askable(at="send")`, or → `withdrawn(term)`.
  4. The freeze, read through one switch-read extracted from `freeze.py:136–144` and shared with `_refuse_under_freeze`. If frozen: leave the ask `approved`, count `frozen`.
  5. Recompute the words; if their hash ≠ `approvals.rendering_hash` → `withdrawn('words_changed')`.
  6. Consent fails → `suppressed('opted_out' | 'no_endpoint')`, **on the row only, no seal** (D-9 SECOND, A16).
  7. Otherwise `UPDATE … SET state='sending', claimant, sending_at=now()`; commit.
- **The wire**, with no transaction open: `adapter.send(endpoint=reporter_ref, body=f"{sms}\n{base}/n/{page_token}", client_ref=str(ask_id))`. `base` is read as `send.py:965` reads it.
- **T2**, one transaction:
  1. Lock the card, then the ask.
  2. On accept: `sending → sent` with `provider_ref`, `wire = adapter.wire`, and `window_ends_at = now() + nonresponse_hours`; seal `verification.ride_back_sent{ask_id, leaf, class, channel, wire, outcome: "gateway_accepted", window_ends_at, approval_id}`.
  3. On `SendRefused`: → `failed('provider_refused')`, with no seal. The why is a fixed word, never the provider's text (A14).
  4. On `SendAmbiguous`: → `outcome_ambiguous`, with the window and the seal.

The organ race (two beats contending for one ask) is fenced three times: the card lock, the locked state re-read, and the trigger's move list. No one-hunk sabotage reddens it, so no isolated witness is written for it (disclosed, A3).

**(d) ANSWER: `GET /n/{token}` and `POST /n/{token}/{word}`.**
- In the GET, `notice_page`'s delivery path is unchanged. Only on its miss does it look up a live ask (`state IN ('sent','outcome_ambiguous')`, window open, tenant synthetic) and render the page. That branch writes nothing.
- The POST takes no body (§6 D-3). One transaction:
  1. An **unlocked SELECT filtered by tenant, live state, open window and synthetic** finds `card_id`. No lock is taken for a dead token (A14).
  2. Lock the card, then the ask.
  3. Re-check live state and `askable(at="answer")`.
  4. `unsure` → `UPDATE … SET unsure_at=now() WHERE unsure_at IS NULL`. No seal.
  5. `yes` → `state='answered', answer='yes', answered_at`; then `commit_action(conn, …, "resolve_verified", {class: "reporter_ride_back", leaf, ask_id, answer: "yes", "_actor": {"type": "human", "ref": "reporter-of:<report_id>"}}, expect_base="active", expect_resolve="work_done")`. That seals `verification.confirmed`.
  6. `no` → `state='answered', answer='no', answered_at`. **Nothing staged.**
  7. Commit.
- Every refusal is the unknown-token response, byte for byte (§1.5).

**(e) ATTEST: the refusal, inside `attest_verification` under its lock, only when `mapped == 'reporter_ride_back'`.** Let "newest" be the card's newest ask.
- **Refuse** when:
  - newest is `approved|sending|sent|outcome_ambiguous` (open, each bounded);
  - newest is `answered` with `no`, or `lapsed`. The card closes `closed_unverified` in U-CU; attesting would dress a person's "not fixed", or silence, as verified (D-058: "a card cannot wait out a person-facing window and call silence an attestation", `MERGED_DRAFTS_PROPOSAL.md:249–250`);
  - there is no ask, or newest is `withdrawn` with a why other than `not_sent`, and `askable(at="approve")` is true ("ask the reporter first").
- **Fall through** to today's recorded weakening when newest is `withdrawn('not_sent')`, `suppressed` or `failed`, or `askable()` is false.
- The sentences are the store's machine sentences, each naming the ask's raw state.
- The dated in-place correction of `verification.py:29–48` and of `console_api.py:3330–3335` lands in the same commit.

### 1.5 The token and the uniform refusal

- The token is 122 random bits, one per ask, frozen by the trigger. It encodes nothing, and never appears in a seal, the export, a log or the organ's report.
- Its lifetime is the ratified window.
- One YES or NO spends it; `unsure` does not.
- The refusal shape: an unknown, forged, spent, expired, moved-card, non-synthetic or bad-word token gets `404 {"detail":"no such notice page"}`, the same status, body and headers as today's unknown token (`app.py:1075`).

### 1.6 The page, the words, and the NO on the row

**The words.** Constants in `ride_back.py`, copied byte for byte from `exchange/SEATED_SENTENCES_2026-09-24.md`:
- the SMS (:12);
- the lead (:15);
- the twelve questions (:21–32). Their set equals the map's twelve ride-back leaves, per v1's and door 4689's reads;
- the buttons "Yes", "No", "I can't tell from here" (:34, ASCII apostrophe; the label spelling per :17);
- the after-answer "Thank you. That is recorded against your report." (:35).

**`{place}`** = `templates._place` over the card's single entity: the newest ratification's `entities`, else the routing seal's `reached`. Any count other than one refuses the approval.

**Markup and interim words.**
- `lang=en`, charset, viewport, no script, and `notice_page`'s three headers.
- A `<fieldset>` whose `<legend>` is the question, and three native `<button formaction=…/yes|no|unsure>`.
- **While FF-D waits** (A15), the maker renders two of his seated sentences verbatim on this new surface. This is a choice of placement, disclosed, and his to overturn:
  - the `<title>` is the leaf's seated question;
  - the page's first line is the SMS's seated first sentence, "If this is an emergency, call 911 or campus safety now." Every other member page carries an emergency line.

**What the row carries for a NO:** `state='answered'`, `answer='no'`, `answered_at`, and nothing else. For `unsure`: `unsure_at`, set once. The page's "That is recorded against your report." stays true in both cases: the row is the record, and it names the report.

### 1.7 The window's end: unit U-CU, integrated together with U-RP

**The move.**
- In `_terminal`, a fourth kind of move is added to `moves`: `(card_id, "close_unverified", lambda card: {"ask_id": …}, {"expect_base": "active", "expect_resolve": "work_done"})`.
- It covers the cards `ride_back.closable(cur, tenant_id)` names: `('active','work_done')`, `protect_complete`, and newest ask `lapsed` or `answered/no`.
- The early return (:1515) and the export's card selection (:1522–1524) include them.
- The seal is `verification.unobtainable`, with `checkpoint_id` and `export_sha256` in the payload (X-11, the `reterminalize` precedent). The actor is `worker.terminal`. **The payload carries no answer.**
- The count rides out as `closed` only when non-zero, so every exact `terminal` dict in §0.2 is unchanged.

**The hold is gated where every terminal is.** Closure needs the proof authority (`sign + trusted_ca_pem`). Without it, no card reaches any terminal: that is canon's "a terminal that cannot yet finalize holds visibly", and it predates this unit. Such a card stays visible on the holds read (§3).

**The NO's interim exit.** A NO card closes `closed_unverified` at the next configured terminal beat (FF-C (e)). This is the smallest lawful way to carry both of PR-130's decisions:
- "A NO is recorded on the row and seals nothing";
- "no integrated tip may hold a card with no exit".

Holding the card has no lever. Attesting over the NO would seal `verification.confirmed` while the NO sits off-chain, which is false.

### 1.8 Provisional numbers (ruling 72; the hand records them in `exchange/PROVISIONAL_SETTINGS.md`)

- `unsent_ask_seconds = 900`, PROVISIONAL. It must exceed a beat (`BEAT_SECONDS = 30`) by a wide margin.
- `stale_sending_seconds = 300`, PROVISIONAL. It must exceed the adapter's slowest call.
- The window, 72 h, is RATIFIED and read from `verification_params`, never a literal.

---

## §2 What the machine may not do

- **Never on a real campus.** It never approves, sends or accepts an answer on a non-synthetic campus. That is structural, not dependent on the absence of a wire.
- **Never sends:**
  - without a named operator's approval row;
  - to a STOPped endpoint;
  - into a live emergency overlay;
  - on an elevated card, a multi-report card, or a card with people beyond the reporter;
  - under a freeze;
  - with words whose hash differs from the approved ones;
  - twice for one ask.
- **Never seals:**
  - the NO, or "I can't tell";
  - `ride_back_sent` for a refusal;
  - `confirmed` from a GET, after the window, on a moved card, or with class `operator_attestation`.
- **Never holds a card without a bounded end.** An unsent ask is withdrawn after the provisional bound; a sent ask ends by answer or window; a lapsed or NO card closes in U-CU.
- **Never claims who answered.** `verification.confirmed{actor human "reporter-of:<report_id>"}` claims only this: a YES arrived through the per-ask link sent to the number that report `<report_id>` came from. It does not claim who held the link. The console renders it "act of reporter-of:<uuid>" (`web/src/console/Ledger.tsx:183–198`).
- **Never cancels a human-approved send silently.** A withdrawal (card moved, overlay, elevated, words changed, not synthetic) is written on the row with its why, and appears on the holds read until it ends.
- **Never parses a texted reply.** F-009 (A) ruled that; a texted YES is START (`app.py:754`) and any other text is a new report. This is a disclosure, not a fork.
- **Never reaches a real person.** Fake adapters only; fiction only (`example.edu`, `555-01xx`).

---

## §3 What a person sees

**Reporter.**
- One SMS: the seated sentence and a link.
- A page with the lead, one question and three buttons, then the seated thank-you.
- A spent or expired link: the flat 404.

**Operator.**
- The approve route (API only). It is the eleventh console act with no screen, which grows AC-7's screen debt; `test_journey_2_operator_accepts.py:191` lists ten.
- The attest route's 409 sentences.

**Where each hold is visible.** On the gated **holds read** `GET /api/console/cards/{card_id}/holds`, a seventh list `ride_back: list[RideBackHold]`: `{ask_id, state, answer, unsent_until, window_ends_at}`, raw row codes, no words. It is read by `ride_back.holding_ask`, the same function the attestation gate and `closable` decide with (the ruling-118 precedent).

| hold | holds read | card ledger | console queue |
|---|---|---|---|
| open ask (`approved`/`sending`/`sent`/`outcome_ambiguous`) | `ride_back` row | `verification.class_selected`, then `verification.ride_back_sent`, raw (`lexicon.ts:307–311` null) | the card is `active`/`work_done` (`console/queue.py`) |
| NO (`answered`, `no`) | `ride_back` row | **nothing new** | same |
| lapse (`lapsed`) | `ride_back` row | no `confirmed` | same |

- On the web the Holds panel adds the list to its `clear` computation and **stays silent, never calm** (door 4613 A1's precedent). Rendering its rows is his words (FF-D).
- After U-CU closes the card, the ledger shows `verification.unobtainable`, raw. **From then on no surface shows the NO**: the row keeps it, and no read serves it.

**Maintainer.** `lifecycle.ride_back` and `dispatch.ride_back` counts appear only when non-zero; `terminal.closed` likewise.

**Verifier.** The chain carries `class_selected` → `ride_back_sent` → `confirmed` or `unobtainable`. There is no number, token or report text. The published CLI is literal-agnostic (`verify_libration_export.py:438–451`) and is unchanged.

**What a stranger can and cannot learn about a NO until the word exists** (for the founder, plainly): a stranger reading the sealed chain learns that the reporter was asked, on which channel and wire, and that no confirmation came before the card closed unverified. They **cannot** tell a reporter who said "not fixed" from one who said nothing or said "I can't tell from here". All three read the same. The NO lives only on the ask's row, and after closure no operator surface shows it.

**Words.**
- Seated and used verbatim: the SMS, the lead, the twelve questions, the buttons, the thank-you.
- Placed verbatim on a new surface pending FF-D: the title and the safety line.
- NOT SEATED, and raw or absent in this unit: a page refusal sentence (the incumbent 404 stands), any word for the holds rows, the NO's seal word, and how `{actor}` fills in "Verified: the fix held, attested by {actor}." (SEATED:64).

---

## §4 The paths, and every incumbent instrument

### U-RP (the ask; carries the migration)

| path | one of the fourteen? | why |
|---|---|---|
| `db/migrations/<next>_the_reporter_is_asked.sql` | no | §1.2 |
| `packages/spine/ride_back.py` (new) | no | `askable`, `approve`, `housekeep`, `send_approved`, `answer`, `holding_ask`, words, page |
| `packages/spine/verification.py` | no | the refusal; the extracted leaf/class helper; the dated correction of :29–48 |
| `packages/spine/api/app.py` | no | the GET miss-branch; `POST /n/{token}/{word}` |
| `packages/spine/api/console_api.py` | no | the approve route; the dated correction of :3330–3335 |
| `packages/spine/worker.py` | no | one call in `_expire`, one in `_dispatch`, both non-zero-only; docstring sentences |
| `packages/spine/notify/freeze.py` | no | the one switch-read, extracted |
| `packages/spine/console/holds.py` | no | `RideBackHold`, and `CardHolds.ride_back = []` |
| `web/src/console/Holds.tsx`, `Holds.test.tsx` | no | type, shape check, `clear` (silent, never calm), and its vitest witness |
| `packages/spine/notify/templates.py` | no | prose only: :94–97's "every production path to member-facing bytes goes through `render_body`" is corrected by a dated note |
| `packages/spine/store/fold.py` | no | prose only: the comment at :170–174 ("the day they land they re-seat these words") gets a dated note that the ride-back's `confirmed` stays a human act |
| `packages/spine/tests/test_zz_ride_back.py` (new) | no | the witnesses (§5) |
| `ARCHITECTURE_MAP.md` | no | regenerated |
| incumbent tests below | none | moves only |

### U-CU (the window's end; no migration)

| path | one of the fourteen? |
|---|---|
| `packages/spine/worker.py` (`_terminal`) | no |
| `packages/spine/ride_back.py` (`closable`) | no |
| `packages/spine/tests/test_zz_ride_back.py` (a second class, appended) | no |
| `ARCHITECTURE_MAP.md` (if the generator's output moves) | no |

**Neither unit changes any of the fourteen bound files under the first recommendation of §6 D-1.** Neither changes `verifier/verify_libration_export.py`: the export is literal-agnostic, and closure uses an existing word.

### Incumbent instruments, and the lawful move for each

1. **`test_migrations`.**
   - ENABLE ALWAYS 104 and ENABLE RLS 63 (`test_migrations.py:1715–1725`): +2 and +1 by the new DDL's statement counts. The source regex counts statements, so this is exact by construction. Each move gets a dated docstring entry.
   - `_gapless:1478` and `rls_law:1879` must hold. `no_silent_weakening:1565`: the migration drops nothing.
2. **`test_tenant_coherence`.** Governed FKs 50 (:284–285): +3 predicted (three composite edges). RI triggers 440 (:380–381): +16 predicted, by the message's own ×4 rule, for four FKs into tenant-scoped tables. Predicted, not run. Dated entries.
3. **`test_access_matrix`.** Surfaces 84 (:251–252) → 85, with a dated entry, "granted to no matrix role".
4. **`test_rls_probe`.** It probes the new table at run time. No edit; a "not probed" result is cured in the table, never in the probe.
5. **`test_human_act_actor`.** `HUMAN_ACTOR_SITES` (:237) gains `ride_back.py` with its measured count of `"human"` constants and the literals `verification.class_selected` and `verification.confirmed`, both already in `HUMAN_ACT_LITERALS`. No new literal, so `_HUMAN_ACT_PAYLOADS` (:353) is unchanged.
6. **`test_schema_immutability`.** The kept-forever census (:446–467) is unchanged, because the ask uses its own trigger function (§6 D-9).
7. **`test_notice_templates` OnlyReader** (:1780–1795). `ride_back.py` must not contain `spine.notice_templates`, `t.body` or `SELECT body`.
8. **`test_terminal_organ`, `test_worker_seams`, `test_living_loop` exact outputs** (§0.2). Unchanged, by the non-zero-only rule.
9. **`test_living_loop` organ list** (:1286–1287). Unchanged under D-1's first recommendation. Under its second, it gains `"ride_back"`, and then:
   - **`test_stranger` refuses, 34 tests, until the founder authorizes the re-binding (FF-9)**;
   - the register entry is his (FF-3);
   - integration waits on him for both acts.
10. **`test_stranger`** (the fourteen-file contract). Not moved by either unit under D-1's first recommendation. It is RED at this tip for PR-132's cause, which is not this unit's. **No witness is appended to any of the fourteen.** The witnesses import `test_living_loop.LivingLoop._authority`/`_skeptic` and `test_notice_page.Adapter`, and edit neither.
11. **`test_archmap`.** Regenerate the map.
12. **`test_suite_integrity`.** Each new class builds its own database; no skip.
13. **`test_console_route_guard`.** The new route is gated; `/n/…` is outside its scope.
14. **`test_journey_2` `NO_SCREEN`** (:191). Not moved: Holds.tsx calls no new route. The screen debt grows, disclosed.
15. **`test_console_lexicon`, `test_assignment_words`, `DESIGN.md` §11, `ARCHITECTURE.md`.** Not touched: no word is minted.

---

## §5 The witnesses, red-first

**Where they live.** `packages/spine/tests/test_zz_ride_back.py`. The name is chosen to sort last. Importing W2's `evals/statespec_shards.py` read-only and calling its own `discover()` and `partition(mods, 6)` gives:
- 153 modules at the tip, the last being `test_writer_order`;
- `test_zz_ride_back` lands in **shard 4** and **moves no existing module**;
- `test_governed_handoff` stays in shard 6 and `test_governed_handoff_races` in shard 1;
- by contrast, `test_ride_back` would land in shard 3 and move 43 modules.

**Projected wall time: +60 to 90 s, derived, not measured.**
- Two DB classes at ≈15 s each for container and migrations ("≈ 15 s of every DB module", `testing-inventory-INV-4507.md:169`).
- About 20 tests at ≈1 s each, scaled from `test_living_loop` (18 tests, 25.05 s) and `test_notice_page` (18 tests, 19.53 s), both including their container (INV-4507:91, :97).
- Two CLI runs.
- Shard 4 measured **553.0 s** in the full oracle at this tip (PR-132, C:1463), so it projects to ≈615–645 s. The fullest shard, 6, measured 1214.5 s. Both are under the sealed 1,800 s cap.

**Rules for every witness.**
- **The build-free run has no ERROR.** `setUpClass` seeds only existing tables. Every test's first assertion runs before any new table, module or route is touched. Constants are imported inside the test, after that first assertion.
- **The recurring first red.** Most first reds are the approve route: `assertEqual(status, 200)` receiving **405**. That is predicted, not run, on PR-82's measured 405 for a missing console POST, where the SPA's GET catch-all answers.
- **Finiteness.** No skip, no clock override, no trigger disablement. Waits are bounded: 10 s for lock-wait polls, 600 s for the CLI.
- **Fixtures.**
  - The entrance campus is seeded on the `prepare_living_campus` pattern (`test_living_loop.py:404`): one `entrance` node; a `route_to` edge with `{"issue_class":"access.entrance"}`; one reporter member with an SMS contact `+15550161`, a `role` membership on the entrance, and an `example.edu` email; the campus timezone.
  - The stub mind answers `access.entrance` and that entity.
  - **D-13 is the maker's first act:** measure that the beat's assessment gives `recipient_count == 1` and resolves to the reporter. Predicted, not run. If it does not, stop and report.
  - `Adapter` (`test_notice_page.py:72`) records `(endpoint, body, client_ref)`.

### U-RP: class `RideBack`

**E1, the story (G-LS-2's words, by routes and beats).**
- *Walk:*
  1. SMS report by route.
  2. BEAT.
  3. Notice approved by route; BEAT with `Adapter` + `FakeMail`; notice resolved by route. Assert `protect_complete` with no `UPDATE`.
  4. Assign, acknowledge, console close with cause `done`. Answer the stale clock.
  5. **Attest with a lawful weakening** (`reason_code`, `evidence`, `override_reason`): expect **409** and the ride-back refusal's own sentence.
  6. Approve the ask; BEAT: exactly one SMS, whose body equals the seated SMS with `{place}` filled, then `\n{base}/n/{token}`.
  7. GET the page; POST `unsure` (nothing staged); POST `yes`.
  8. BEAT with the local-TSA `sign` and its CA: the card is `resolved`.
  9. The route export, run through the published CLI in its own process with the head pinned: `GREEN:`. The chain carries `class_selected{reporter_ride_back}` → `ride_back_sent` → `confirmed{reporter_ride_back}`, and no `operator_attestation`.
- *No* `record_poll`, protect `UPDATE` or re-anchor.
- *First red:* step 5 answers 200 before the build. Predicted, not run: no refusal exists today, and the weakening is lawful (A2).
- *σ:* delete the refusal hunk.

**W-NW, no adapter (B1).**
- *Construction:* the askable card from E1's steps 1–4 on its own card. Assert attestation 409 (the first red, 200 before the build). Then, after that first red, INSERT fixture rows: an `approvals` row and an `approved` ask with `created_at = now() - 960 s`. Run `worker.beat(conn, tenant_id=…, adapter=None, …)`.
- *Assertions:* `out["dispatch"] == {"unconfigured": …}`; `out["lifecycle"]["ride_back"]["withdrawn"] == 1`; the ask is `withdrawn('not_sent')`; attestation with a lawful weakening now returns 200.
- *σ:* remove the NOT_SENT pass, or move housekeeping into `_dispatch`.

**W-AT, the attestation matrix.**
- *Refused:* askable with no ask; each open state; `answered/no`; `lapsed`.
- *Falls through:* `withdrawn('not_sent')`, `suppressed`, `failed`, a `member_web` report, a non-synthetic campus, a zero-audience card, elevated, two reports.
- Each row asserts its sentence. Ask rows are inserted after the first red.
- *First red:* the askable-no-ask row (200 before the build).
- *σ:* the open-ask branch removed.

**W-TOK, one refusal shape.**
- *Assertion:* the unknown token, a forged one, a spent one, an expired one (a fixture row born past its window, since INSERT is lawful at the schema), a moved card, a bad word and a non-synthetic campus, by GET and POST, are **byte-equal to each other and to today's unknown-token response** (status, body, headers). Nothing is written.
- *First red:* the approve route (405).
- *σ:* drop the window clause in `answer`.

**W-NO.**
- *Assertion:* the row reads `answered/no`; no staging row; the card stays `('active','work_done')`; the page shows the seated thank-you; the holds read shows `{state: "answered", answer: "no"}`; attestation 409; a second answer is refused.
- *First red:* 405.
- *σ:* `no` routed to `resolve_verified`.

**W-UNSURE.**
- *Assertion:* nothing staged; `unsure_at` set once; a later `yes` seals `confirmed`.
- *First red:* 405.
- *σ:* `unsure` recorded as `answer='yes'`, which passes the CHECK.

**W-STOP.**
- *Assertion:* a STOP by the SMS route after approval, then a BEAT → no bytes; `suppressed('opted_out')`; no staging row; attestation falls through (200).
- *First red:* 405.
- *σ:* skip consent at T1.

**W-FREEZE.**
- *Assertion:* freeze by route → nothing sent, the ask stays `approved`; lift → exactly one send.
- *First red:* 405.
- *σ:* skip the switch-read.

**W-RACE, the second approval.**
- *Construction:* two concurrent approve POSTs, the test holding the card row lock and polling `pg_locks` until both wait (bounded 10 s), then releasing.
- *Assertion:* exactly one 200 and one 409; one ask, one `approvals` row, one `class_selected`.
- *First red:* 405.
- *σ:* drop the partial unique index. The index is the one fence.

**W-RECOVER.**
- *Construction:* after the first red, a fixture `sending` row older than 300 s; BEAT with no adapter.
- *Assertion:* `outcome_ambiguous`, sealed with `recovered: true`, and no `send`.
- *σ:* the RECOVER comparison inverted.

**W-LAPSE.**
- *Assertion:* a fixture `sent` row born past its window; BEAT with no adapter → `lapsed`.
- *σ:* skip LAPSE.

**W-WITHDRAW.**
- *Assertion:* the card moved (overlay engaged by the tripwire route) → `withdrawn('card_moved' | 'not_askable:overlay')`, visible on the holds read.
- *σ:* skip WITHDRAW.

**W-PRIV, a privacy boundary.**
- *Assertion:* every `event_staging` and `events` payload and actor for the card, the approval artifact, the page HTML and `json.dumps(beat output)` contain neither the reporter's number, the token nor the report text.
- *σ:* add `endpoint` to the `ride_back_sent` payload.

**W-WORDS.**
- *Assertion:* each constant is found byte for byte in the seated file's §1, read from disk. The page has `lang`, a `<title>`, a `<legend>`, three native buttons and the three headers.
- *σ:* one byte.

**W-ENCL, the enclosure.**
- *Construction:* flip `synthetic` false inside the test's own DB.
- *Assertion:* approve → 409 `not_fictional`, nothing written; an ask approved earlier is never sent and becomes `withdrawn('not_fictional')`; attestation falls through.
- *First red:* 405, where 409 is expected.
- *σ:* drop the synthetic term.

**W-WORDS-CHANGED.**
- *Assertion:* the entrance is relabelled in a new graph release between approval and BEAT → nothing sent; `withdrawn('words_changed')`.
- *σ:* skip the hash re-check.

**W-WHO.**
- *Assertion:* elevated, overlay, two reports, zero-audience → approve 409, nothing written.
- *σ:* drop the elevated term.

**W-HOLDS (python).** The holds read carries `ride_back` rows in raw codes.
- *First red:* 405, from its approve step.
- *σ:* the read omits the list.

**W-HOLDS (vitest, `Holds.test.tsx`).** A response with a non-empty `ride_back` list renders no calm sentence.
- *First red, before the build:* the calm sentence renders. Predicted, not run.
- *σ:* drop `ride_back.length` from `clear`.

### U-CU: class `RideBackWindowsEnd`, appended after U-RP

**C1.**
- *Construction:* the askable card; a fixture ask `sent`, born past its window; a BEAT with no authority → still `work_done`, and the holds read shows `lapsed`; a BEAT with `sign` + CA.
- *Assertion:* the tuple becomes `('closed_unverified','closed_unverified','protect_complete')`; `verification.unobtainable` is sealed with its checkpoint; `terminal.closed == 1`; the route export is GREEN in the CLI.
- *First red:* the tuple stays `active/work_done`. Predicted, not run.
- *σ:* remove the close move.

**C2.**
- *Assertion:* an `answered/no` ask's card closes the same way, and the payload carries no answer.
- *σ:* `closable` excludes `answered/no`.

**C3.**
- *Assertion:* a `sent` ask with its window open does not close.
- *σ:* `closable` ignores the window.

**Not written, disclosed.** The organ's T1 race has no one-hunk σ (§1.4c). It could be added only by designing a single fence.

---

## §6 Decisions for the orchestrator

**D-1. Can the unit be built without a new organ?** YES.
- *Evidence:*
  - `lifecycle` is ungated and runs before dispatch "so nothing whose clock has run out gets a chance at the wire" (`worker.py:1722–1725`). That is exactly the ask's NOT_SENT, RECOVER and LAPSE.
  - `dispatch` is gated on `sms_adapter` (:1730–1733), which is exactly the send's gate.
  - The non-zero-only precedent (:1470–1477) keeps `test_terminal_organ.py:1027`'s exact `{"expired": 1}`.
  - `dispatch`'s readers read by key (§0.2).
- *Costs:*
  - Clarity: two incumbent organs carry a class they did not; the docstrings are amended.
  - Isolation: the ride-back passes must never raise out of `_expire` or `_dispatch`, or they would erase those organs' own reports. They report their failures inside `ride_back`.
  - The stop law: the passes inherit the incumbents' places. A stop between `lifecycle` and `dispatch` skips the sends but not the housekeeping, which is the right order anyway. A stop cannot fall between the notice sends and the ride-back sends; they finish together, as notice sends do.
- *Recommendations:*
  - **First:** no new organ. `test_living_loop.py` is unchanged, and integration waits on no founder act beyond what PR-132 already owes.
  - **Second:** a `ride_back` organ, ungated, with the send gated inside it. That changes `test_living_loop.py:1287`, so `test_stranger` refuses (34 tests) until his re-binding (FF-9), and the register entry is his (FF-3). My draft of his entry: *"`test_living_loop.py`'s stopped-before list gains `ride_back` after `dispatch`: the ride-back organ, ungated, its send gated on the SMS seam inside it. The test's claim is unchanged (every organ honours a stop between organs). Revert with the organ, never alone."*

**D-2. The rail.** The ask row is its own class-specific rail, on 0127's precedent (`emergency_handoff_outbox`). This departs from `dispatch.py:651`'s "the outbox is the rail for all", disclosed.

**D-3. The path.** Answers go by body-less POSTs on `/n/{token}/{word}` (no form parser in the sealed `pyproject.toml:9–14`), and the GET falls back on a miss.

**D-4. The words.** Constants with a byte-equality witness. The prose at `templates.py:94–97` is corrected.

**D-5. The actor** is `reporter-of:<report_id>` (door-verified consumers).

**D-6. The third answer** is recorded as `unsure_at`, once.

**D-7. A refused send** is `failed('provider_refused')` on the row only.

**D-8. The promotion rule** is read literally inside `askable()`, together with the protect term (§1.3). Both are overturnable by him.

**D-9. The ask's delete guard.**
- First: its own trigger function, which leaves the kept-forever census as it is.
- Second: reuse `a_per_person_record_is_kept` and move the census to three tables, a checker change.

**D-10. Where the witnesses live.**
- First: `test_zz_ride_back.py` (shard 4, no module moves).
- Second: new classes at the end of `test_verification.py` (shard 3, 673.8 s at this tip; no module moves).

**D-11. Anchor moves** (`test_migrations`, `test_tenant_coherence`, `test_access_matrix`, `test_human_act_actor`) are dated entries on PR-111's and PR-116's precedent. I recommend the bypass door reads them, conservatively.

**D-12. The sequence** is PR-130 (3): the notify lane, after send-crash recovery. Its reaper may touch `_dispatch` (PR-129), which is a textual neighbour of this unit.

---

## §7 Forks for the founder (none built by these units)

**FF-C, one decision: what a reporter's NO does, and its word.** Canon's own terms apply: "delay is never a quiet veto anywhere" (`ARCHITECTURE.md:1487`; also :355 and :676).

| option | what it is | what it costs | what it forecloses | recommendation |
|---|---|---|---|---|
| (a) hold | Hold the card at `work_done` with no clock and no lever. | This is a quiet veto of a person's "not fixed": invisible except on the holds read, and nothing can move it. | Any exit until you rule. | Not recommended, and not buildable under "no card without an exit". |
| (b) reopen | A new resolve edge `work_done → in_progress`, sealed by the NO. D-058: "splits scope or reopens". | Your hand in §5.9; one model action; a new word. | Nothing. | **First.** |
| (c) splits scope | The NO opens a new card for the still-broken thing, linked to the first, which closes unverified. | A new card's lineage, and who owns it. | Nothing. | **Second.** |
| (d) visible escalation | The card is held with a floor-4 escalation, visible and clocked (an escalation arm plus a word). | A clock value (provisional), an arm, a word. | Nothing. | Viable. |
| (e) interim: closed unverified | What these units build: the card closes `closed_unverified`, and the NO lives on the row only. | The chain cannot tell a NO from silence (§3). | The reopening of such cards; they are closed. | Interim only. |

**The word, stated once.** Seal the NO as either:
- `verification.negative`, the spelling F-009 (A) and ruling 90's seated text use ("seals confirmed or negative", `FORKS.md:456–457`; "seals `negative`", SEATED:17); or
- `verification.negative_received`, the spelling the ratified D-058 map uses (`MERGED_DRAFTS_PROPOSAL.md:279`).

With either, a cell goes in `ARCHITECTURE.md` §5.7's closed table, which is yours alone ("edited by no one but him", `RULINGS_2026-09-24.md:504`; also :635–636).

- *Recommendation:* (b) with `verification.negative`, the spelling in your own two rulings; the NO then seals, and U-CU stops closing NO cards.
- *The judgment asked:* which of (a)–(e); which spelling; whether you write the cell.

**FF-A's conditions.**
- *What it is:* a named operator approves each ask. That is built now, as a presumed ruling. **Connecting any real SMS provider re-opens it as yours**, together with what must be true first:
  - the routine quiet-hours window honoured (`notify/cascade.py::plan_channels:129`, reused);
  - the proof authority configured, so that a lapse has its exit;
  - a decision on the spoofable From (`app.py:717`).
- *Cost:* none now.
- *Forecloses:* a standing authority (option B) is not built.
- *Recommendation:* keep (A) until a pilot demands (B).
- *The judgment asked:* confirm (A), and the three pre-wire conditions.

**FF-B: which reporters may be asked.**

| option | what it costs | what it forecloses |
|---|---|---|
| (1) SMS reporters only (built) | Web reporters are never asked. | Web reporters' ride-back. |
| (2) web reporters whose ref names a live member contact | A self-asserted ref can direct a text to another member. | Nothing. |
| (3) email to web reporters whose ref is an email | Your seated email words (none exist). | Nothing. |
| (4) SMS limited to `endpoint_matched` numbers | Unmatched texters are not asked. | Asks to unmatched numbers. |

- *Recommendation:* (1), then (4) before any real wire.
- *The judgment asked:* which.

**FF-D: the words** (§3, "Words").
- *What it is:* the seated sentences placed on new surfaces (the title and the safety line), and the missing ones: a page refusal, a word for the holds rows, `{actor}` for a reporter's "Verified…", and the class-phrasing note at SEATED:66 against ruling 90.
- *Cost:* a sitting.
- *Forecloses:* nothing.
- *Recommendation:* seat a title and a refusal line.
- *The judgment asked:* the words.

**FF-9 and FF-3.** Needed only under D-1's second recommendation.

**FF-F.** His own lane's question for `access.entrance` is walled from me. The sweep map rates it not blocking.

---

## §8 The cut: order, dependencies, done

1. **U-RP is built first.** It carries the migration. It waits for send-crash recovery to land (PR-130 (3); at most one migration-bearing unit in flight).
   - One maker and its own door; the bypass door reads the anchor moves (D-11).
   - **Done:**
     - the witnesses are committed red, at their named first assertions, with 0 errors (`Ran N … FAILED (failures=N)`);
     - the product commits turn them green;
     - a σ log per witness shows red under σ and green without, with its E\* column;
     - §4's incumbents are green;
     - the sealed files and the fourteen bound files are byte-identical (sha256 against `tools/stranger_sources.json`);
     - the CLI's `GREEN:` line is captured.
   - **Not integrated alone.**
2. **U-CU is built second, on U-RP's branch tip.** No migration. One maker (a different agent from U-RP's, recommended), its own door.
   - **Done:** C1–C3 red, then green; σ logs; `test_terminal_organ`, `test_worker_seams` and `test_living_loop`'s exact `terminal` dicts green.
3. **Before the pair integrates, the orchestrator checks:**
   - both doors SAFE;
   - U-CU's commits sit on U-RP's, and they integrate as one fast-forward, so no tip holds U-RP without U-CU;
   - E1 and C1 green on the combined tip;
   - the full oracle on the combined tip, noting that `test_stranger` is RED at this tip for PR-132's cause until the founder's FF-9 act;
   - the fourteen bound files byte-equal to the contract;
   - D-13's measurement recorded.

---

## §9 What I could not establish

- **D-13**, a reporter-alone audience seated from an `entrance` by a `role` membership. Predicted from `criteria/people.py:388–397`, which resolves memberships on any reached entity. Not run.
- **Whether protect completes with no `UPDATE`** after the notice resolves (E1 step 3). Not run.
- **The 405 first reds.** Predicted on PR-82's measurement at another tip. Not run.
- **Runtimes**, including shard 4's projected wall (derived only).
- **`test_tenant_coherence`'s +3/+16.** Arithmetic from its own messages. Not run.
- **Whether the non-synthetic flip in W-ENCL conflicts with any fixture** of the living campus pattern.
- **The contents of his lane (FF-F).**
- **Whether send-crash recovery (PR-129 v2) will take a migration.** That decides whether this unit's number is 0128 or later.

---

## What changed since v1

- **B1.** Housekeeping moved outside the seam gate, into the lifecycle organ. An unsent ask ends in `withdrawn('not_sent')` and attestation falls through. Witnessed by W-NW, a beat with no adapter. (§1.4b, §1.4e, §5)
- **A1.** The refusal and the approve route land in one commit set, or neither lands. (§1.4a, §8)
- **A2.** E1, W-AT and W-NO attest with a lawful weakening payload and assert the refusal's own sentence. (§5)
- **A3.** The organ race is fenced three times with no one-hunk σ, so it is disclosed and not written. The approval race's one fence is the index, witnessed by W-RACE. `lost_race` was dropped and `contended` is counted. (§1.4c, §5)
- **A4.** Every witness names its first red; ask-table fixtures and constant imports come after it; the build-free run has no ERROR. (§5)
- **A5.** Every σ passes through the schema; for example, `unsure` recorded as `answer='yes'`, and RECOVER's comparison inverted. (§5)
- **A6.** Added: W-LAPSE, W-WITHDRAW, W-PRIV, W-TOK's byte-equality and W-RACE. (§5)
- **A7.** `askable()` is the one predicate, asked at approve, send and answer. Withdrawals fall through only for `not_sent`; others re-ask `askable()`. (§1.3, §1.4e)
- **A8.** Each hold is visible on the gated holds read in raw codes, and the web panel stays never-calm. FF-C names option (a) a quiet veto and adds "splits scope" and a visible escalation. (§3, §7)
- **A9.** U-CU closes lapsed and NO cards; the two units integrate together. (§1.7, §8)
- **A10.** No mint and no canon edit. The literal, its spelling and the cell go to him as one decision. (§7 FF-C)
- **A11.** The enclosure is structural (the synthetic term, and `not_fictional` at approval). FF-A is recorded, and a real wire re-opens it. (§1.3, §1.4a, §7)
- **A12.** FF-B gains email for web reporters and `endpoint_matched`. (§7)
- **A13.** The census entry, the kept-forever choice (D-9), the second-site prose (`templates.py:94–97`, `console_api.py:3330–3335`, `verification.py:29–48`, `fold.py:170–174`), the screen debt and the shard budget are all addressed. (§4, §5)
- **A14.** `why` is a fixed word; the POST does an unlocked, filtered SELECT before any lock; §2 says exactly what the seal claims. (§1.2, §1.4d, §2)
- **A15.** The title and safety line are placed verbatim pending FF-D, disclosed. (§1.6)
- **A16.** D-9 SECOND: a STOP is written on the row only. (§1.4c)
- **A17.** `_consent_why`'s map shape and the member-belief miss are stated; STOP rests on Q-37. (§1.3)
- **A18.** Sequencing: after send-crash recovery, one migration-bearing unit at a time. (§6 D-12, §8)
- **A19.** Smaller: no literal train, no D-9 seal. LAPSE stays, because U-CU consumes it and it must run ungated. (§1)

## The cut per unit: commits, red first, and the exact paths

**U-RP.** Migration: the next free number at landing (0128 if nothing lands first; SR-3).
1. `test: the ride-back ask's witnesses, red`: `packages/spine/tests/test_zz_ride_back.py` (class `RideBack`), and `web/src/console/Holds.test.tsx` (the never-calm witness).
2. `db: the ask row`: `db/migrations/<next>_the_reporter_is_asked.sql`; `packages/spine/tests/test_migrations.py`; `test_tenant_coherence.py`; `test_access_matrix.py`. These are the dated anchor moves.
3. `feat: the ask`:
   - `packages/spine/ride_back.py`, `verification.py`, `api/app.py`, `api/console_api.py`, `worker.py`, `notify/freeze.py`, `console/holds.py`;
   - `web/src/console/Holds.tsx`;
   - `packages/spine/notify/templates.py` and `store/fold.py` (prose only);
   - `packages/spine/tests/test_human_act_actor.py` (the census entry).
4. `chore: ARCHITECTURE_MAP.md regenerated`.

**U-CU.** No migration.
1. `test: the window's end, red`: `packages/spine/tests/test_zz_ride_back.py` (class `RideBackWindowsEnd`, appended).
2. `feat: a lapsed or refused ask closes unverified`: `packages/spine/worker.py` (`_terminal`), `packages/spine/ride_back.py` (`closable`).
3. `chore: ARCHITECTURE_MAP.md regenerated`, only if the generator's output moves.

Neither unit touches any of the fourteen bound files, any sealed file, `verifier/verify_libration_export.py`, `ARCHITECTURE.md`, `lexicon.ts` or `DESIGN.md`.
