*Saved by the orchestrator from investigator 4685's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# INVESTIGATOR 4685 — PLAN v3 for the ride-back ask: consolidated after the founder's rulings 134–137 and 147, replacing v2, Amendment 1 and PR-135's adjudications as the one standing plan

**Why a consolidated v3 and not an amendment.** The rulings change the answer path, the attestation gate, the state model, the vocabulary, three instruments and five witnesses. Writing the build brief from v2, Amendment 1, PR-135 and a second amendment side by side would invite exactly the misreading the doors keep catching. This document stands alone: where it and any earlier text disagree, it governs. PR-135's adjudications are carried inside it, each where it bites. The founder's rulings are quoted from `C/exchange/RULINGS_2026-09-30.md`; they are not reworded.

## Basis

**Trees read, read-only.**
- **W2** is at `99b3b45b494cf9ff7d1b628635d987a07feb424c` (`git rev-parse HEAD`).
  - `git diff --stat 276fde73 99b3b45b` names two files only: `test_governed_handoff_races.py` and `tools/stranger_sources.json`. Every product file cited below is therefore byte-identical to 276fde73.
  - Anchors were re-taken with `grep -n` at this tip.
- **The witness branch.** `claude/gh-ride-back-witness-4696` at `f7b82e81` (parent `1be34465`), read with `git -C W2 show f7b82e81:<path>`.
- **The SMS unit.** `249bbac2`, read the same way. It is not yet in W2: `merge-base --is-ancestor 249bbac2 HEAD` reports it absent.
- **The records checkout C** is at `d92b4a23`. From it I read rulings 122–149, PR-134, PR-135, Amendment 1 and maker 4696's `REPORT.md`, all whole.

**What I ran.** Three Python scripts in `S/4685/a2/`:
- one imports `evals/statespec_shards.py` read-only (its top level has no side effects; I read it before importing);
- one parses `model.py` by AST, without executing it;
- one re-implements `test_assignment_words.py:87–114`'s parse on an in-memory copy of `ARCHITECTURE.md` to check the drafted cell.

I ran no W2 test, started no container, used no network and no `gh`, and opened no walled path. Every claim below that is not a read or a parse is marked "predicted, not run".

**Effort.** Run as defined (xhigh). The founder asked for high.

---

## §0 What exists at 99b3b45b (re-anchored)

**The beat** (`packages/spine/worker.py`).
- `beat:1646`. The organ helper `:1677` has its seam gate at `:1685–1687`.
- `sms_adapter` is split from the governed-handoff fake at `:1674–1675`.
- Organ order:
  1. `emergency_handoff`, ungated (`:1714`);
  2. `lifecycle` → `_expire:685`, ungated (`:1725`);
  3. `dispatch` → `_dispatch:833`, gated on `sms_adapter` (`:1730–1733`);
  4. `terminal` → `_terminal:1388`, gated on `sign + trusted_ca_pem` (`:1742`).
- `_expire`'s whole body is `ended = expire_due_notices(...)` and `return {"expired": len(ended)}` (`:709–714`). `expire_due_notices` is at `notify/lifecycle.py:466`.
- `_terminal`'s early return is at `:1518`, its export card choice at `:1527`, and its `moves` list at `:1534`. `recalled` rides out only when non-zero (`:1470–1477`). Production passes no SMS adapter (`:2405`).

**The resolve track** (`statespec/model.py`).
- The resolve actions are built in one loop (`:446–461`) of `(name, src, frm, to)` rows: guard `s.base is ACTIVE and s.resolve is frm`, effect `resolve=to`.
- `work_done` has one lawful forward exit, `resolve_verified` (`:454–456`, REFINEMENT `verification.confirmed` at `:832`), and the terminal `close_unverified` (`:311–319` → `verification.unobtainable` at `:817`).
- **No action moves `work_done → in_progress`.** `REOPENABLE` (`:55–58`) holds terminals only. `reopen_verdict_error` returns a `closed_not_campus` card to `triaged`. PR-12's "reopen word" concerns an audience added on the protect track (`audience_added` riding `impact.assessed`), not the resolve track.
- **The store keeps no transition list for cards.** `0003_cards_and_tuple.sql:44–79` holds the state CHECKs and the row invariants I2–I4 plus `prior_terminal_discipline`, and 0115 adds `stale_blocks_terminals`. No trigger on `spine.cards` reads `OLD.resolve`/`NEW.resolve` (a grep of every migration found none). Transitions are the model's, enforced by `route/apply.py::commit_action:156`: "hydrates every axis from the rows … asks the model's guard of that card, and writes the effect".
- **Instruments of the model:**
  - `test_migrations.py::test_tuple_checks_match_the_model` (state sets only);
  - `test_statespec.py`'s `TestExhaustiveModelCheck` (invariants, commutation, no dead law), `TestRefinementMap` (`:268`, `:279`) and `TestGeneratedTable` (`:444`, `TRANSITIONS.generated.md`).

**Readers of the `(active, work_done)` / `(active, in_progress)` pair outside the model** (`git grep` over product code):
- `verification.py:231`, `:410` (attestation requires `work_done`);
- `workorder/store.py::_walk_to_work_done:282–298`, which walks `('active','acknowledged'|'in_progress') → work_done` on our close `done` or THEIR close;
- `assign/store.py:503`;
- **`worker.py::_draft_work_orders`**, organ 9, which drafts a work order for every active card with `resolve IN ('owner_assigned','acknowledged','in_progress')` and no non-`closed` work order (`worker.py:1125–1129`).

**The closed literal table.**
- `spine.event_literals` (0002) is mirrored by `model.CLOSED_LITERALS` (`test_assignment_words.py:71`) and set-equal both ways with `ARCHITECTURE.md` §5.7's table (`:87`).
- `web/src/console/lexicon.ts` must be total over it (`test_console_lexicon.py:439`), and `design/console/DESIGN.md` §11's A35/A20 must carry the unmapped words and their counts (`:765`, `:784`).
- `store/fold.py::HUMAN_ACT_LITERALS` binds human acts; `test_human_act_actor.py`'s `HUMAN_ACTOR_SITES` (`:237`) and `_HUMAN_ACT_PAYLOADS` (`:353`) must cover each.

**The escalation seam.**
- `escalation.py::_open:314` does the task INSERT (`ON CONFLICT … DO NOTHING`, one open task per `(tenant, card, kind)`, index at `0115:61–63`), a seal, and `stale_pending = true`.
- `resolve_stale_task:346` is a named human with a reason; it clears `stale_pending` when the last open task closes.
- `read_stale_tasks:393` backs `GET /api/console/stale` (`console_api.py:1310`), answered at `:1330`.
- `escalation_tasks.kind` is free text with no CHECK (`0003:134–141`; 0115 adds the resolver columns).
- The page lane's arm 1 pages "every OPEN `spine.escalation_tasks` row" after hours (`paging.py:14`, `:208–225`).
- The holds read carries open tasks as `TaskHold{task_id, kind, opened_at}` (`console/holds.py:144`, `:276`), and `web/src/console/Holds.tsx:527` renders `{t.kind}` raw.

**The intake's match.** `sms_inbound` computes `matched` = a live `member_contacts` SMS row for `from_number` (`app.py:780–786`) and records it in the report's provenance as `"endpoint_matched": bool(matched)` (`:802`). The precedent is migration 0078's comment (`:10–15`): "the phone-match recorded as PROVENANCE". Ruling 145 later named the tier word `phone_matched`, provenance only, not yet enacted.

**The SMS unit's arm** (at 249bbac2, not yet integrated).
- `triage/handoff.py:857` `_SMS_ONLY_ENGAGED` nominates "an `engaged` card with at least one report, EVERY report `member_sms`, and no episode yet".
- `sweep` runs it as pass 1b (`:1527`). "The guard records it manual_required / no_compatible_predecessor / discovery_only, and pass 5 pages the on-call human."

**What maker 4696 committed** (branch `claude/gh-ride-back-witness-4696`, tip `f7b82e81`).
- Class `RideBack` in `packages/spine/tests/test_verification.py`, with 19 tests: `Ran 19 tests in 84.735s / FAILED (failures=19)`, 0 errors, per its report. Also `Holds.test.tsx` (+30).
- Its measured D-13: an audience of exactly the reporter holds on its fixture (`recipient_count 1`, signed audience `['rb-d13-reporter']`, the live contact equal to `reporter_ref`).
- Its "INTERFACE AS WITNESSED" §1–§15 is binding on the builder, except where §5 below changes it.

**Bound and sealed files.** `tools/stranger_sources.json` binds fourteen files: `packages/spine/tests/{__init__, db_util, local_tsa, stranger_capture, test_capability_ledger, test_journey_1…5, test_living_loop, test_third_party_verifier}.py`, `tools/stranger.py` and `verifier/verify_libration_export.py`. `check_source` is at `tools/stranger.py:132`.

---

## §1 The design

### 1.1 In one paragraph

A named operator approves each ask for one card where `askable()` holds (ruling 136, "Operator now"). The worker sends it on the SMS seam: fake wires only, synthetic campuses only, and only to a number the intake matched to a member (ruling 137). The reporter's page asks one question.
- **YES** seals `verification.confirmed` and moves the card to `verified_resolved`.
- **NO** seals `verification.negative` and moves the card `work_done → in_progress`, by one new model edge (rulings 134 and 135). The answer shows on the operator's reads and in the maintainer's beat report. Organ 9 drafts the next work order. After the next fix (the next arrival at `work_done`), the reporter is askable again, and a named operator approves the new ask.
- **At the second NO** (a provisional count), the same transaction opens an escalation task that a named human must answer. It is visible on the stale lane and the holds read, and paged after hours.
- **"I can't tell from here"** seals nothing.

A lapsed window closes the card `closed_unverified` in the second unit, U-CU, which integrates together with U-RP. Every hold the machine makes has a bounded end. There is no person-held interim any more: PR-134's hold ends.

### 1.2 The store: migration 0128, U-RP's and the pair's only migration

**The ask table, as v2 §1.2 with Amendment 1:**
- Table: `spine.ride_back_asks`.
- Columns: `ask_id, tenant_id, card_id, report_id, approval_id, leaf, channel ('sms'), page_token (uuid UNIQUE), state, claimant, sending_at, provider_ref, wire, window_ends_at, answer ('yes'|'no'|NULL), answered_at, unsure_at, why, created_at`.
- Keys: composite foreign keys to cards, reports and approvals; `UNIQUE (tenant_id, approval_id)`.
- Partial `UNIQUE (tenant_id, card_id) WHERE state IN ('approved','sending','sent','outcome_ambiguous')`: one open ask per card, and the one fence against two approvals.
- CHECKs: `(state = 'answered') = (answer IS NOT NULL)`; a window where sent or later; a claimant with `sending_at` while sending; a visible `why` when suppressed, failed or withdrawn.
- RLS, FORCE, and the `tenant_isolation` policy.
- **Triggers.** One ENABLE ALWAYS row trigger BEFORE UPDATE OR DELETE with its own function (`spine.ride_back_ask_moves`, not `a_per_person_record_is_kept`), and one ENABLE ALWAYS statement trigger BEFORE TRUNCATE. The row trigger:
  - freezes `ask_id, tenant_id, card_id, report_id, approval_id, leaf, channel, page_token, created_at`;
  - freezes `window_ends_at` and `answer` once set;
  - admits only these moves: `approved → sending|suppressed|withdrawn`; `sending → sent|failed|outcome_ambiguous`; `sent|outcome_ambiguous → answered|lapsed|withdrawn`; and `unsure_at` NULL → a value once, on `sent|outcome_ambiguous`;
  - refuses DELETE.
- INSERT stays lawful in any state; the witnesses' `_fixture_ask` relies on that.

**The literal.** `INSERT INTO spine.event_literals (literal, namespace, added_version, note) VALUES ('verification.negative', 'verification', '0128-ride-back/v1', <note>)`. The note cites the founder's ruling 135 by number and does not claim the migration is his words.

**The migration's own landing condition.** It lands with or after the hand's enactment of the canon cell (§7), under ruling 95, after his ratification by digest, never before. Until then `test_assignment_words`' canon leg is RED on the build branch by construction.

### 1.3 The model's one new edge (ruling 134)

**Model changes** (`statespec/model.py`):
- The resolve loop (`:446–461`) gains a row: `("resolve_reopen", "§5.4, ruling 134: a reporter's No moves work_done → in_progress (verification.negative)", Resolve.WORK_DONE, Resolve.IN_PROGRESS)`. Guard `base ACTIVE and resolve WORK_DONE`; effect `resolve=IN_PROGRESS`.
- `REFINEMENT` gains `"resolve_reopen": ("verification.negative",)`, and `CLOSED_LITERALS` gains `"verification.negative"`.
- `TRANSITIONS.generated.md` is regenerated.
- No state set changes, so `test_tuple_checks_match_the_model` is unmoved.

**Is there an existing equivalent?** No. The terminal reopen family does not apply to an `active` card, and `reopen_verdict_error` goes to `triaged`. **I invent no second reopen:** this is the one edge the ruling names.

**Effect on the explorer.** The edge adds a `work_done ↔ in_progress` cycle, which is finite. The invariants are over base and protect, which it cannot violate, and the edge fires, so there is no dead law. Predicted, not run.

**The next fix, in the store's terms.** After the move, organ 9's own set read drafts a new work order, because the old one is `closed` and the card is `in_progress` (`worker.py:1125–1129`). A named human closes it `done` by the console route, and `_walk_to_work_done` takes `('active','in_progress') → work_done`. "The next fix" is therefore the next arrival at `work_done` after the NO, and it needs no new code.

### 1.4 `askable(cur, tenant_id, card_id, *, at)`: the one predicate

It is asked at approval (`at="approve"`), at the send (`"send"`) and at the answer and the page's GET (`"answer"`). It returns `(bool, term)`, with the first failing term; the terms are checked in this order:
1. `not_fictional`: the tenant is `synthetic`.
2. `not_ride_back_class`: the leaf's mapped class is `reporter_ride_back`, read by the leaf helper extracted from `verification.py:263–345`.
3. `not_work_done`: the card is `('active','work_done')`.
4. `overlay`: the overlay is not in `{engaged, contact_attempted}`.
5. `protect_incomplete`: `protect = 'protect_complete'`.
6. `elevated`: every report is `shield_level = 'default'`.
7. `not_one_report`: exactly one report.
8. `not_an_sms_report`: it is `member_sms` with a visible `reporter_ref`.
9. **`number_unmatched`** (ruling 137): `reports.provenance->>'endpoint_matched' = 'true'`. The intake's own fact is read as a reach precondition, never as authentication. Ruling 145's tier word is never read here.
10. `people_beyond_the_reporter`: the newest ordinary-lineage snapshot's `recipient_count = 1`, and its one person, resolved by `send._signed_audience`, has a live SMS contact equal to `reporter_ref` (D-058's promotion, literal).
11. **Consent** (`opted_out` / `no_endpoint`), at `approve` and `send` only: `_consent_why(... urgency='routine' ...)[(reporter_ref,'sms')][1] is None`. Its member-belief leg never matches a phone number; a texted STOP is caught by the Q-37 endpoint suppression (A17).

The consent term is skipped at the answer: a STOP governs texts, never the reporter's own click (PR-135 A2). The WITHDRAW pass likewise never asks consent.

### 1.5 The acts

Lock order everywhere: the card `FOR UPDATE`, then the ask `FOR UPDATE`. Time is always the database's `now()`.

**(a) APPROVE: `POST /api/console/cards/{card_id}/ride-back` `{reason}`.**
- Gated by `require_operator`, `extra="forbid"`, one plain visible line.
- Per ruling 136, "a named operator approves each ask". **Connecting any real SMS provider brings the question back to him first.** The earned rung is NOT built: "not built until the per-ask route has landed and the threshold is ratified".
- `ride_back.approve` runs one transaction:
  1. The enclosure check, before any other read.
  2. Lock the card.
  3. `askable(at="approve")`.
  4. Refuse when the newest ask is open or `lapsed`, or when an escalation of kind `ride_back_negatives` is open (§1.7).
  5. Render the words.
  6. INSERT the approval (`rendering_hash = token.commit_fields(...)`; the recipient by `report_id`; `snapshot_digest` NULL) and the ask, `approved`.
  7. Stage `verification.class_selected{class, leaf, leaf_source, ask_id, approval_id, actor, _actor: human operator}`.
  8. Commit.
- A racing second approval meets the partial unique index; the route maps it to 409.
- **The attestation refusal and this route land in the same commit set or neither lands** (door A1).

**(b) HOUSEKEEPING: inside `_expire` (the ungated `lifecycle` organ), called FIRST and in its own catch** (PR-135 A1). `expire_due_notices` has no per-notice isolation.
- Each ask is isolated, and each move is its own transaction under the card and ask locks.
- Its report rides out under `lifecycle["ride_back"]` only when non-zero, so `test_terminal_organ.py:1027`'s exact `{"expired": 1}` holds.
- A failure is recorded as the exception's type name plus a fixed code, never its text (A13).
- The passes:
  - **NOT_SENT.** `approved` asks older than PROVISIONAL `UNSENT_ASK_SECONDS = 900`, measured from the later of `created_at` and the end of the ratified quiet window (PR-135 A5), → `withdrawn('not_sent')`.
  - **RECOVER.** `sending` asks older than PROVISIONAL `STALE_SENDING_SECONDS = 300` → `outcome_ambiguous`, with the window set and `verification.ride_back_sent{…, outcome: "outcome_ambiguous", recovered: true}` sealed. Never re-sent.
  - **LAPSE.** `sent|outcome_ambiguous` asks past their window → `lapsed`, on the row.
  - **WITHDRAW.** Open asks where `askable(at="send")` is false → `withdrawn(<why>)`. The why is `card_moved` when the card left `('active','work_done')`, else `not_askable:<term>`. It never asks consent.
  - **COUNT.** `answered_no` is the number of active cards whose newest ask is `answered/no`, present only when non-zero. It renames the witnessed `held_by_no`; see §5.

**(c) SEND: inside `_dispatch` (the `dispatch` organ, gated on `sms_adapter`), after the notices, in its own catch.**
- At most `RATIFIED_PER_BEAT` asks, oldest first. The report rides under `dispatch["ride_back"]` only when non-zero.
- **T1**, one transaction:
  1. Lock the card, then the ask.
  2. `state = 'approved'`; else stop and count `contended`.
  3. `askable(at="send")`, or → `withdrawn`.
  4. The shared switch-read extracted from `freeze.py:136–144`: if frozen, leave the ask `approved` and count `frozen`.
  5. The ratified quiet window, via `notify/cascade.py::_in_quiet_hours:106` and `_next_window_end:120`: inside it, leave the ask `approved` and count `quiet_hours` (PR-135 A5).
  6. If the words' hash no longer equals `approvals.rendering_hash` → `withdrawn('words_changed')`.
  7. Consent fails → `suppressed('opted_out'|'no_endpoint')`, on the row only (D-9 SECOND, A16).
  8. Otherwise → `sending`.
- **The wire**, with no transaction open: `adapter.send(endpoint=reporter_ref, body=f"{SMS}\n{base}/n/{token}", client_ref=str(ask_id))`.
- **T2**, one transaction:
  - accept → `sent` with the window, sealing `verification.ride_back_sent{…, outcome: "gateway_accepted"}`;
  - `SendRefused` → `failed('provider_refused')`, with no seal;
  - `SendAmbiguous` → `outcome_ambiguous`, with the window and the seal.

**(d) ANSWER: `GET /n/{token}` (miss branch) and `POST /n/{token}/{word}`.**
- **Validation before any read.** The word must be in `{yes, no, unsure}` and the token UUID-shaped (PR-135 A11). The first read is an unlocked SELECT filtered by tenant, live state, open window and synthetic, so a dead token takes no lock.
- **The GET renders only if the POST would accept now:** the same live-state, window, synthetic and `askable(at="answer")` reads, without locks. The POST re-checks everything under its locks. **This settles maker 4696's question (i): its W-TOK is right, and v2 §1.4d was too loose.** A page offering a question its own POST will refuse tells a person they can answer when they cannot. One predicate everywhere (A7).
- The POST, in one transaction, after the card and ask locks and the re-check:
  - **`unsure`**: `UPDATE … SET unsure_at = now() WHERE unsure_at IS NULL`. No seal; the window keeps running.
  - **`yes`**: `answered/yes`, then `commit_action(..., "resolve_verified", {class: "reporter_ride_back", leaf, ask_id, answer: "yes", "_actor": {"type": "human", "ref": "reporter-of:<report_id>"}}, expect_base="active", expect_resolve="work_done")`.
  - **`no`**:
    1. Let `n = 1 +` the card's prior `answer = 'no'` asks.
    2. If `n >= RIDE_BACK_NEGATIVES_BEFORE_ESCALATION` (PROVISIONAL, 2), open the escalation (§1.7) and take its `task_id`.
    3. Set the ask `answered/no`.
    4. `commit_action(..., "resolve_reopen", {class, leaf, ask_id, answer: "no", negatives: n, [escalation_task_id], "_actor": {human, "reporter-of:<report_id>"}}, expect_base="active", expect_resolve="work_done")`. That seals `verification.negative` and moves `resolve` to `in_progress`.
    5. Commit.
- Every refusal is the unknown token's response byte for byte (`404 {"detail":"no such notice page"}`, `app.py:1075`).
- **What a seal's actor claims.** An answer arrived through the per-ask link sent to the number report `<report_id>` came from. It does not claim who held the link.

**(e) ATTEST: the gate inside `attest_verification`, after the map read (`verification.py:349–358`), only when `mapped == 'reporter_ride_back'`.**
- **Refuse** when:
  - an open `ride_back_negatives` escalation is on the card ("a named human answers the escalation first");
  - the newest ask is open (`approved`, `sending`, `sent`, `outcome_ambiguous`);
  - the newest ask is `lapsed` (it closes unverified; D-058: "a card cannot wait out a person-facing window and call silence an attestation");
  - there is **no current ask** and `askable(at="approve")` is true ("ask the reporter first").
- **No current ask** means no ask at all, or the newest is `answered/no`, or `withdrawn` for a why other than `not_sent`. A NO always moves the card off `work_done` in its own transaction, so a card found at `work_done` whose newest ask is a NO has arrived there again since, by a new fix.
- **Fall through to today's recorded weakening** when the newest ask is `withdrawn('not_sent')`, `suppressed` or `failed`, or when `askable()` is false.
- Two dated corrections land with the gate: `verification.py:29–48` ("CANNOT BE ENFORCED YET") and `console_api.py:3330–3335`.

### 1.6 The page

- Server-rendered on `_notice_html`'s pattern (D-3), with `lang`, charset, viewport, no script and the three incumbent headers.
- Content, in order:
  1. the seated safety sentence;
  2. the seated lead with `{place}`;
  3. a `<fieldset>`/`<legend>` holding the leaf's seated question, which is also the `<title>`;
  4. three `<button formaction=…/yes|no|unsure>` with the seated labels;
  5. after an answer, the seated "Thank you. That is recorded against your report." This stays true after a NO: the NO is sealed and on the row.
- **It carries the mark "DRAFT, not locked"** (ruling 147: member pages are built functional and accessible and carry that mark until his design round).
- Words are constants in `ride_back.py`, byte-equal to `SEATED_SENTENCES_2026-09-24.md` §1. The maker's pinned names are `SMS`, `LEAD`, `QUESTIONS`, `THANKS`, `BUTTONS`, and a new `DRAFT_MARK`.

### 1.7 The escalation after the second NO (ruling 134)

**Design 1, chosen: an escalation task through the existing floor-4 seam.**
- `escalation.py` gains `open_task(cur, *, tenant_id, card_id, kind) -> task_id | None`, extracted from `_open` (the INSERT with `ON CONFLICT … DO NOTHING RETURNING`, then `UPDATE spine.cards SET stale_pending = true`). `_open` calls it and still seals as before, so there is one writer of the task and the axis.
- The NO's transaction calls `open_task(kind='ride_back_negatives')`, and records the task id inside the NO's own `verification.negative` seal. There is no separate seal, because no existing word is true of "a second No": `report.stale_escalated` names a clock that ran out.
- **What a person sees:**
  - `GET /api/console/stale` lists `{task_id, card_id, kind: "ride_back_negatives", opened_at, age_minutes}`, the kind in raw code;
  - the card's holds read carries it in `open_tasks`, rendered raw by `Holds.tsx:527`;
  - after hours, the page lane's arm 1 pages the on-call human, because it pages every open escalation task (`paging.py:208–225`);
  - a named human answers with `POST /api/console/stale/{task_id}/resolve` and a reason, which clears `stale_pending`;
  - `stale_pending` also blocks every terminal until then (`0115:72–74`).
- **Cost:** a PROVISIONAL constant; one extraction in `escalation.py`; no migration, no organ, no word.
- The lever is a named human's answer. While the task is open, approval and attestation are refused. After it is answered, the next fix is asked about as before.

**Design 2, not chosen: a page directly** (`paging._page` with a new `subject_kind`). It costs a widening of `pages_subject_kind_check` (a migration plus its `ALLOWED_WEAKENINGS` and `KNOWN_WIDENINGS` entries). It is after-hours only, has no business-hours surface, and has no answering act other than the page acknowledgment. **Design 1 carries it with what exists.**

### 1.8 The window's end: U-CU, integrated together with U-RP

- `worker.py::_terminal` gains the cards `ride_back.closable(cur, tenant_id)` names: newest ask `lapsed`, card `('active','work_done')`, `protect_complete`.
- They join the early return (`:1518`), the export's card choice (`:1527`), and `moves` (`:1534`) as `(card_id, "close_unverified", lambda card: {"ask_id": …}, {"expect_base": "active", "expect_resolve": "work_done"})`. The seal is `verification.unobtainable` with `checkpoint_id` and `export_sha256`.
- `closed` rides out only when non-zero, so every exact `terminal` dict (`test_terminal_organ.py:411…1643`, `test_worker_seams.py:507`, `:512`, `test_living_loop.py:2684`) is unmoved.
- **A NO is never closable.** A NO moves the card itself, and a card back at `work_done` after a NO is owed a new ask.
- Closure is gated on the proof authority, as every terminal is (X-11).

### 1.9 Provisional numbers (ruling 72)

**The home.** Each is a constant in `packages/spine/ride_back.py`, marked PROVISIONAL at its definition. Each has a row in `exchange/PROVISIONAL_SETTINGS.md` giving value, reason and what would change it. That file does not exist yet on W2 or C; the hand creates it at first use (SR-4, `exchange/DECISION-BRIEF-2026-09-24.md:437`).

| constant | value | reason | what would change it |
|---|---|---|---|
| `UNSENT_ASK_SECONDS` | 900 | must exceed a beat (`BEAT_SECONDS = 30`, `worker.py:343`) widely | his ratification |
| `STALE_SENDING_SECONDS` | 300 | must exceed the adapter's slowest call | same |
| `RIDE_BACK_NEGATIVES_BEFORE_ESCALATION` | 2 | "After a second No" (ruling 134) | "the count a provisional setting (72)" |

**Not set:** ruling 136's earned-standing threshold. It is not built.

**Ratified, not provisional:** the window, 72 h (`0005` `nonresponse_hours`).

---

## §2 What the machine may not do

- **Asks.** It never asks on a non-synthetic campus, to an unmatched number, on an elevated, multi-report, emergency-overlaid or protect-incomplete card, or with people beyond the reporter.
- **Sends.** It never sends:
  - without a named operator's approval of that ask;
  - under a freeze or in the ratified quiet hours;
  - with words other than the approved ones;
  - twice for one ask.
- **Seals.** It never seals `confirmed` from a GET, after the window, or on a card that moved. It never seals `unobtainable` over a NO, and never seals "I can't tell".
- **Attestation.** It never lets an operator attest while an ask is open, a window has lapsed, a second-No escalation is unanswered, or the reporter is askable with no current ask.
- **Holds.** It never holds a card without a bounded end or a named human's lever:
  - unsent asks end in 900 s after quiet hours;
  - sent asks end by answer or by the 72 h window;
  - lapses close;
  - a NO reopens the work;
  - a second NO waits on a named human's answer.
- **Parsing.** It never parses a texted reply (F-009 (A)).
- **Reach.** It never reaches a real person: fakes only, fiction only.

---

## §3 What is shown

**The reporter.**
- One SMS per ask: the seated words and a new link per ask.
- A page with the mark "DRAFT, not locked".
- The seated thank-you after YES, NO or "I can't tell".
- After the next fix, a second SMS with the same seated words. They are true again: "the work you reported has been recorded as done".
- An old link gets the flat refusal.

**The operator** (existing shapes, raw codes where no word is seated):
- The card ledger `GET /api/console/cards/{card_id}/ledger` (`console_api.py:895`) lists `verification.negative` with the actor rendered "act of reporter-of:<uuid>" (`Ledger.tsx:183–198`). Values do not travel (`console/ledger.py:55–60`); the literal is the answer.
- The holds read `GET /api/console/cards/{card_id}/holds` carries the `ride_back` row `{ask_id, state: "answered", answer: "no", why, unsent_until, window_ends_at}` while that NO is the newest ask.
- At the second NO, the same read carries the `open_tasks` row of kind `ride_back_negatives`, as does `GET /api/console/stale`.
- The web Holds panel shows the escalation's kind raw and stays silent, never calm, for the `ride_back` list (door 4613 A1's rule).
- The console queue shows the card `in_progress`.

**The maintainer.**
- The beat report `lifecycle.ride_back.answered_no` and `page.pages_sent` after hours.
- The export: `verification.negative` in the chain with `{class, leaf, ask_id, answer, negatives, [escalation_task_id]}`.
- The published verifier reads it like any literal (`verify_libration_export.py:439–451`), so a stranger can now tell a NO from silence. v2's stated cost is gone.

**Words drafted, all marked DRAFT — not seated.** None is wired; the lexicon stays `null` and the code renders raw codes:
- `event:verification.negative`, the console headline: DRAFT — not seated: "Not fixed: the reporter answered No, and the work reopened."
- The escalation kind `ride_back_negatives` on the stale lane and in holds: DRAFT — not seated: "The reporter has said twice that the fix did not hold."
- The holds `ride_back` row for an answered No: DRAFT — not seated: "The reporter answered No; the work is reopened until the next fix."

---

## §4 Paths, instruments, and bound and sealed files

**U-RP's paths** (none is one of the fourteen bound files; none is sealed):
- `db/migrations/0128_the_reporter_is_asked.sql`
- `packages/spine/ride_back.py` (new)
- `packages/spine/verification.py`
- `packages/spine/statespec/model.py`, `packages/spine/statespec/TRANSITIONS.generated.md`
- `packages/spine/store/fold.py` (`HUMAN_ACT_LITERALS` gains `verification.negative`; the dated note at `:170–174`)
- `packages/spine/escalation.py` (`open_task`)
- `packages/spine/api/app.py`, `packages/spine/api/console_api.py`
- `packages/spine/worker.py` (`_expire`, `_dispatch` calls only)
- `packages/spine/notify/freeze.py`
- `packages/spine/console/holds.py`
- `packages/spine/notify/templates.py` (prose at `:94–97`)
- `web/src/console/Holds.tsx`, `web/src/console/lexicon.ts`
- `design/console/DESIGN.md` §11 (A35/A20, PR-118's precedent)
- `ARCHITECTURE_MAP.md`
- Tests: `test_verification.py`, `test_statespec.py`, `test_migrations.py`, `test_tenant_coherence.py`, `test_access_matrix.py`, `test_human_act_actor.py`, `web/src/console/Holds.test.tsx`

**U-CU's paths:** `worker.py` (`_terminal`), `ride_back.py` (`closable`), `test_verification.py` (class appended), and `ARCHITECTURE_MAP.md` if it moves.

**Bound files.**
- **Neither unit changes any of the fourteen.** `test_living_loop.py` is unchanged: no new organ.
- No witness is appended to a bound file.
- `verifier/verify_libration_export.py` is unchanged; it is literal-agnostic.
- So no re-binding under ruling 123 is owed.

**Sealed files.** None is touched. `statespec/model.py` is not sealed.

**Canon.** `ARCHITECTURE.md` gets the §5.7 cell by the hand's enactment only after the founder's digest (§7). The builder does not write it.

**Incumbent instruments and their lawful moves:**
- `test_migrations`: ENABLE ALWAYS 104 → 106 and RLS 63 → 64, counted from the migration's own statements, with dated entries.
- `test_tenant_coherence`: governed foreign keys 50 → 53 and RI triggers 440 → 456 (predicted, not run), with dated entries.
- `test_access_matrix`: surfaces 84 → 85.
- `test_rls_probe`: automatic.
- `test_assignment_words`: the mirror moves with `model.py`; **the canon leg turns green only with the enacted cell.**
- `test_console_lexicon`: `lexicon.ts` plus DESIGN.md §11.
- `test_human_act_actor`:
  - `HUMAN_ACTOR_SITES` gains `ride_back.py` with its measured count and literals `class_selected`, `confirmed` and `negative`;
  - `_HUMAN_ACT_PAYLOADS` gains a `verification.negative` payload, or tooth one raises KeyError (door A13);
  - `test_the_VERIFICATION_words_are_REFUSED_without_their_human_BY_NAME` (`:810`) names the third word.
- `test_statespec`: the generated table.
- `test_schema_immutability`: unmoved, because the ask has its own trigger function.
- `test_notice_templates` OnlyReader: `ride_back.py` avoids the three strings.
- `test_console_route_guard`: the new route is gated.
- `test_archmap`: regenerate the map.
- `test_suite_integrity`: each class builds its own database.
- **Exact organ outputs:** `test_terminal_organ.py:1027` and the `terminal` dicts are unmoved by the non-zero-only rule.
- **`test_stranger`:** unmoved.

---

## §5 The witnesses, by test id

All live in `packages/spine/tests/test_verification.py`, class `RideBack`, unless named otherwise.

**Two rules for the witness maker** (not the builder). The changes are **new commits on the witness branch; its history is never rewritten.** The red run is repeated on the product tip the build will start from, including the SMS unit once it is integrated. It must again show every witness red at its named first assertion, with 0 ERROR.

### The 19 committed witnesses

| # | test id (short) | verdict | what changes; the first red on the witness branch's base |
|---|---|---|---|
| 1 | `test_E1_the_REPORTER_is_ASKED_and_a_YES_ends_the_card_through_the_VERIFIER` | **CHANGE** | `:1845`'s `assertNotIn("held_by_no", …)` becomes `"answered_no"`. First red unchanged: `:1811`, 200 ≠ 409. |
| 2 | `test_W_AT_…FALLS_THROUGH_otherwise` | **CHANGE** | The `answered/no` row (`:1977`) now expects `ask the reporter first`, since a NO at `work_done` belongs to an earlier cycle. A row is added: an open `ride_back_negatives` task refuses with the escalation sentence. First red unchanged: `:1966`, 200 ≠ 409. |
| 3 | `test_W_ENCL_…` | KEEP | — |
| 4 | `test_W_FREEZE_…` | KEEP | — |
| 5 | `test_W_HOLDS_…` | KEEP | — |
| 6 | `test_W_LAPSE_…` | KEEP | — |
| 7 | `test_W_NO_a_reporters_NO_is_RECORDED_HELD_and_NEVER_closed` | **REPLACE** (a checker change: its assertions of PR-134's interim are withdrawn) | Replaced by `test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work`, below. |
| 8 | `test_W_NW_…` | KEEP | — |
| 9 | `test_W_PRIV_…` | **CHANGE** | Adds a NO leg on its own card. The scan covers the staged `verification.negative` payload and actor, and the escalation row where one opens. First red unchanged: `:2370`, not 200. New σ leg: `endpoint` added to the negative's payload. |
| 10 | `test_W_QUIET_…` | KEEP | — |
| 11 | `test_W_RACE_…` | KEEP | — |
| 12 | `test_W_RECOVER_…` | KEEP | — |
| 13 | `test_W_STOP_…` | KEEP | — |
| 14 | `test_W_TOK_…BYTE_for_BYTE` | **CHANGE** | Its moved-card leg restores `overlay='none'` in a `finally` right after `_dead` (`:2766–2767`), so no engaged SMS-only card outlives the test (question (ii)). Its GET refusal of a moved card's live token is KEPT: right (§1.5d). First red unchanged: `:2738`. |
| 15 | `test_W_UNSURE_…` | KEEP | — |
| 16 | `test_W_WHO_…` | **CHANGE** | Adds the ruling-137 row (below). Its overlay row already restores (`:2855–2857`). First red unchanged: `:2856`, not 409. |
| 17 | `test_W_WITHDRAW_…VISIBLY` | **CHANGE** | The cause becomes the elevated shield: a fixture UPDATE of `spine.reports.shield_level`, W-AT's own idiom (`:1996–1997`), a column 0006 declares mutable. The expected why and holds row become `not_askable:elevated`, replacing `card_moved`. First red unchanged: `:2903`. |
| 18 | `test_W_WORDS_…a_person_can_use` | **CHANGE** | Adds: the page carries `DRAFT, not locked` (ruling 147). First red unchanged: `:2941`. |
| 19 | `test_W_WORDS_CHANGED_…` | KEEP | — |

**The ruling-137 row added to W-WHO.**
- *Construction:* a texted report from a phone with no live member contact at intake, so provenance `endpoint_matched: false`. Then a fixture roster write seats that member's contact, so every later term holds.
- *Assertion:* approve → 409 naming `number_unmatched`; nothing written.
- *σ:* drop the match term.

### New witnesses the rulings require

**N1, `test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work`** (replaces #7).
- *Failure mode:* a person's "not fixed" is not sealed, or not visible, or does not reopen the work.
- *Construction:* approve, send, POST `no`.
- *Assertions:*
  - the ask is `answered/no`;
  - exactly one staged `verification.negative`, with actor `('human','reporter-of:<report_id>')` and payload `{class, leaf, ask_id, answer, negatives: 1}`;
  - the card is `('active','in_progress','protect_complete')`;
  - the seated thank-you;
  - the holds row `(ask_id, "answered", "no")`;
  - the ledger lists `verification.negative`;
  - attestation is refused by the tuple sentence;
  - each word on the spent link → the unknown-token bytes;
  - BEAT → `lifecycle.ride_back.answered_no` equals the campus count;
  - a proof beat seals no `verification.unobtainable`.
- *First red:* approve not 200 (predicted, not run).
- *σ:* the NO seals but omits the edge (card stays `work_done`) → red at the tuple.

**N2, `test_W_REASK_after_a_NO_the_NEXT_FIX_asks_the_reporter_AGAIN`.**
- *Failure mode:* after a NO the reporter is never asked again, or the old link still answers.
- *Construction:* NO → BEAT (organ 9 drafts a new work order) → the console close of that work order, cause `done` → `('active','work_done')`.
- *Assertions:* attestation refused with `ask the reporter first`; the old token → flat refusal; approve → 200; BEAT → a second SMS with a new token different from the first; YES → `verified_resolved`; the staged order is `negative` then `confirmed`.
- *First red:* approve not 200.
- *σ:* approval refuses when the newest ask is `answered/no` (the interim rule) → red at the second approval.

**N3, `test_W_ESCALATE_the_SECOND_NO_opens_a_clock_a_NAMED_HUMAN_answers`.**
- *Failure mode:* a second "not fixed" reaches no named human.
- *Construction:* two NO cycles, with the fictional on-call contact seated as `test_journey_2_operator_accepts.py:186–187` does.
- *Assertions:*
  - at the second NO, exactly one open task of kind `ride_back_negatives` and `stale_pending = true`;
  - the seal carries `negatives: 2` and the task id;
  - `/api/console/stale` and the holds read's `open_tasks` carry it raw;
  - `worker.beat(…, window_at=lambda _n: "after_hours")` writes one `spine.pages` row with subject `escalation_task`;
  - approval and attestation are refused while it is open;
  - `/api/console/stale/{task}/resolve` by the seat clears `stale_pending`, and approval after the next fix is 200.
- *First red:* approve not 200.
- *σ:* the comparison `>=` becomes `>` → red at the task assertion.

**N4, `test_statespec.py::TestReopenEdge.test_the_NO_edge_fires_only_from_WORK_DONE_and_moves_only_RESOLVE`** (shard 2).
- *Failure mode:* the new edge is wider than ruled, or maps to no closed word.
- *Assertions:* `resolve_reopen` is among the actions (the first assertion, a FAIL before the build, never an ERROR); it fires only from `(active, work_done)`; it moves only `resolve` to `in_progress`; `REFINEMENT` → `verification.negative`.
- *σ:* the guard drops its resolve clause → red at the `in_progress` negative case.

**U-CU, class `RideBackWindowsEnd` appended after `RideBack`:**
- **C1.** A lapsed ask's card closes `closed_unverified` over a GREEN export (published CLI) and seals `verification.unobtainable`; `terminal.closed == 1`.
  - *First red:* the tuple stays `work_done` (predicted, not run). *σ:* remove the close move.
- **C2, reshaped, GREEN AT BIRTH.** After a NO and the next fix, a card at `work_done` whose newest ask is `answered/no` is never closed, and attestation refuses `ask the reporter first`.
  - *σ (mandatory):* `closable` also names `answered/no` → red at the tuple.
- **C3, GREEN AT BIRTH.** A `sent` ask with its window open is not closed.
  - *σ:* `closable` ignores the window.

**What the rulings change in "THE INTERFACE AS WITNESSED":**
- **Constants:** add `RIDE_BACK_NEGATIVES_BEFORE_ESCALATION = 2`, `ESCALATION_KIND = "ride_back_negatives"` and `DRAFT_MARK = "DRAFT, not locked"`; the others are unchanged.
- **Report keys:** `lifecycle.ride_back.held_by_no` is renamed `answered_no`, with the same "present only when non-zero".
- **Why codes:** `card_moved` now means only "the card left `('active','work_done')`"; every other withdrawal is `not_askable:<term>`. W-WITHDRAW pins `not_askable:elevated`. New refusal terms: `number_unmatched` and the escalation.
- **Holds rows:** keys unchanged. The `answered/no` row shows while that NO is the newest ask, and the escalation appears in `open_tasks`.
- **Attestation sentences:** the `'answered' 'no'` refusal is retired; the escalation sentence is new.
- **Seal payloads:** `verification.negative`'s, as in N1 and N3.

### Maker 4696's question (ii), answered

**Which fixtures build SMS-only engaged cards.** W-WHO (engaged and restored, with no beat between), W-TOK (engaged at `:2766`, never restored) and W-WITHDRAW (engaged at `:2896`, then a beat). Every RideBack card is `member_sms`-only.

**What happens once the SMS unit is integrated.** The emergency handoff organ, first in every beat and ungated, nominates any such card still engaged (`_SMS_ONLY_ENGAGED`, `handoff.py:857` at 249bbac2). It writes a manual episode, and pass 5 pages. That is right for the product and wrong for these witnesses, which would carry the handoff's rows into later tests on the shared campus. Whether it would break a later `_walk`'s `assertEqual(out["errors"], {})` (`:1465`, `:1485`) is not established.

**The cure** is in #14 and #17 above: after them, no engaged SMS-only card exists when any beat runs, so the arm finds nothing on this campus. The witnesses are re-run red on the tip that includes the SMS unit.

---

## §6 Decisions for the orchestrator

- **D-1. No new organ** (PR-134 (4) stands). The housekeeping runs first in `_expire`, the send inside `_dispatch`, and both report only when non-zero.
- **D-2. The escalation is Design 1** (§1.7), with `open_task` extracted in `escalation.py`.
- **D-3. The GET asks the same predicate as the POST** (§1.5d), adopting 4696's W-TOK.
- **D-4. One migration (0128) carries the ask table and the literal.** The pair integrates only after the founder's digest and the hand's enactment of the cell.
  - The second option splits the literal into 0129, so that the table could land earlier. **Not recommended:** the NO path cannot exist without the word, and PR-134's interim is ended.
- **D-5. DESIGN.md §11's A35/A20 register moves by PR-118's precedent.** Please confirm it is not "sealed in structure" under ruling 147 for this kind of edit (an enumerative register entry, no visual language).
- **D-6. The page stays server-rendered on `_notice_html`'s pattern**, with the mark. Whether ruling 147's "existing member tokens" requires `web/src/tokens.css` values on a server page is not established; the second option is a follow-up when the member design round lands.

---

## §7 For the founder: only what is his

**1. The canon cell, DRAFT for the founder's ratification by digest.**
- It replaces `ARCHITECTURE.md:1045` ("class_selected · ride_back_sent · sample_sent · confirmed · unobtainable ·") in §5.7's closed literal table with the eight lines below.
- 505 bytes, sha256 `5e1c8190659e316b86c9b717672c67e881584c525f0cd593a46eb6504bee4888` (bytes kept at `S/4685/a2/cell.txt`).
- Checked with `test_assignment_words.py:87–114`'s own parse, re-implemented in `S/4685/a2/cell.py`. It adds exactly `verification.negative` to the canon set; before the change canon equals `model.CLOSED_LITERALS`, and after it canon equals that set plus `verification.negative`. I read and re-implemented the test; I did not run it.
- The citation carries no `)` or `·`, and no backticked dotted word, so the parser strips it whole.
- It names migration 0128. If SR-3 allocates another number, the bytes and the digest change, and the hand re-brings it.

```
class_selected · ride_back_sent · sample_sent · confirmed · negative
*(founder-ruled 2026-09-30 — his ruling 135, the spelling of his fork
ruling F-009's option A and of the ride-back sentence he seated on
2026-09-24, minted in 0128: a reporter's No to the ride-back ask, sealed
against the card the ask's token names, which moves the resolve track
from work_done back to in_progress by his ruling 134. Card-scoped; the
reporter's own act, seated in the fold's human-act census)* ·
unobtainable ·
```

**2. Optional: the §5.9 prose, DRAFT for the founder's ratification by digest.**
- To append after "an unobtainable verification exits `closed_unverified`." (`ARCHITECTURE.md:1515–1516`).
- 201 bytes, sha256 `5c4fb48777c4db87700cc54121cec827307d530b3293695102a551aeba7ed509` (`S/4685/a2/s59.txt`).
- No instrument pins this prose (grep), and the generated table is authoritative (H-5), so the build does not wait on it.

```
A reporter's No to the ride-back ask moves the track `work_done →
in_progress`, sealed `verification.negative` (his ruling 134): the work
reopens, and after the next fix the reporter is asked again.
```

**3. The DRAFT — not seated words of §3**, for his seating batch.

**4. Three provisional numbers** for his weekly ratification: 900 s, 300 s and 2.

None beyond these. The promises to a person (asked again after the next fix; escalation to a named human) are his rulings as given.

---

## §8 The cut, the commits, the paths, the migration

**Order.** The witness changes come first, on the witness branch, by the witness maker (not the builder). The build of U-RP follows, then U-CU. Doors:
- an ordinary door on each;
- one bypass door over the pair, charged with the enclosure, the token, the anchor moves, the `test_human_act_actor` and `test_statespec` edits, and the new edge;
- the pair integrates as one stack, only after the hand's enactment of the §7 cell is in or beside it.

**The witness maker.** New commits on `claude/gh-ride-back-witness-4696`:
1. `test: the ride-back witnesses meet rulings 134–137 and 147`: the CHANGE and REPLACE rows of §5, plus N1–N3, in `packages/spine/tests/test_verification.py`.
2. `test: the NO edge's model witness`: N4, in `packages/spine/tests/test_statespec.py`.

Done: the red run on the build's base tip shows every witness red at its named first assertion with 0 ERROR, and `Holds.test.tsx` red as before.

**U-RP**, the builder, on the witness branch's tip. It carries migration **0128**, the next free number (SR-3); nothing is ahead of it, since PR-135 put the 0127 amendment after it and send-crash recovery carries none.
1. `db: the ask row and the word`: `db/migrations/0128_the_reporter_is_asked.sql`; `test_migrations.py`, `test_tenant_coherence.py` and `test_access_matrix.py` (dated anchor moves).
2. `feat: the NO edge`: `statespec/model.py`, `statespec/TRANSITIONS.generated.md`, `store/fold.py`, `test_human_act_actor.py` (census entries).
3. `feat: the ask`: `ride_back.py`, `verification.py`, `escalation.py`, `api/app.py`, `api/console_api.py`, `worker.py` (`_expire`, `_dispatch`), `notify/freeze.py`, `console/holds.py`, `notify/templates.py`, `web/src/console/Holds.tsx`, `web/src/console/lexicon.ts`, `design/console/DESIGN.md`.
4. `chore: ARCHITECTURE_MAP.md regenerated`.

Done: every witness green; a σ log per witness; incumbents green **except `test_assignment_words`' canon leg**, which turns green with the enactment; the fourteen bound files unchanged against the base tip (PR-135 A11).

**U-CU**, a third maker, on U-RP's tip. No migration.
1. `test: the window's end, red`: class `RideBackWindowsEnd` (C1–C3) appended to `test_verification.py`.
2. `feat: a lapsed ask closes unverified`: `worker.py` (`_terminal`), `ride_back.py` (`closable`).
3. Map regenerated, if it moves.

**The orchestrator checks before the pair integrates:**
- both doors and the bypass door SAFE;
- the enactment commit of the §7 cell present;
- E1, N1–N3 and C1 green on the combined tip;
- the full oracle on the combined tip;
- the fourteen byte-equal to `tools/stranger_sources.json`;
- the SMS unit integrated first, with the witnesses re-run on that tip.

---

## §9 Runtime

**Measured basis.** Maker 4696's red run: `test_verification` went from 18.831 s to 101.385 s (+82.6 s) with the 19 witnesses red. Green is not measured.

**Projection, derived:**
- Green `RideBack` runs its sends, answers and proof beats; the proof beats export and verify the whole campus, which grows as tests add cards. I project about +150 to +250 s in total.
- N1 to N3 add about +20 to +40 s (two walks each).
- The U-CU class adds about +30 to +50 s (its own database, about 15 s by `testing-inventory-INV-4507.md:169`, plus its proof beats).
- `test_statespec`'s N4 adds under 1 s, in shard 2 (737.4 s in PR-132's oracle).

**Shard.** Importing the partition read-only: `test_verification` is in **shard 3** (673.8 s in the full oracle at 276fde73, PR-132), and it moves no module. Shard 3 projects to about 850 to 1,000 s, under the sealed 1,800 s cap. No time lands in shard 6 or shard 1.

---

## What changed since v2 and Amendment 1

- **PR-134's interim (a NO held with no exit) is ended.** A NO seals, reopens and escalates (rulings 134, 135).
- **The vocabulary train returns:** the literal, the model, the fold, the lexicon, DESIGN.md, and the canon cell by digest.
- **Who is asked** gains the intake-match term (ruling 137).
- **The GET** asks the POST's predicate.
- **Two fixtures** stop leaving engaged SMS-only cards.
- **The escalation** rides the floor-4 seam.
- **The page** carries ruling 147's mark.
- Everything else from v2, Amendment 1 and PR-135 is carried unchanged: no new organ; housekeeping first; quiet hours; D-9 SECOND; `test_verification.py`; the pair integrates together.

## Could not verify

- Any green behaviour, any σ, the green runtime, and the full oracle. Nothing was run.
- Whether organ 9, on the real tip, drafts the second work order for a reopened card exactly as its SQL reads (`worker.py:1125–1129`). Predicted, not run.
- Whether the explorer's space and commutation checks stay clean with the new cycle. Predicted, not run.
- Whether the handoff arm's rows would in fact break a later walk's `errors == {}`. The cure removes the case rather than measuring it.
- What ruling 147's "existing member tokens" names for a server-rendered page (D-6).
- Whether DESIGN.md §11's register edit is the hand's under ruling 147 (D-5).
- The SMS unit's integrated tip, which did not exist when I read.
- `test_tenant_coherence`'s +3 and +16: arithmetic from its own messages.

## Closure

- My writes are only under `S/4685/`:
  - `a2/cell.py`, `a2/cell.txt`, `a2/s59.txt`, `a2/where.py`;
  - earlier: `v2/shards_tip.py`, and `shards.py`, `shards2.py`, `cutc_mods.txt`.
- No tree edited, no container, no network, no `gh`.
- No walled path opened.
- No harness refusal occurred.
