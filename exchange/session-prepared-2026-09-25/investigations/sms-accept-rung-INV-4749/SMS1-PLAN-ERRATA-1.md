*Saved by the orchestrator from investigator 4749 (SMS-1 plan, Errata 1 after door 4767)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 4 of 4 in that transcript.*

# ERRATA 1 to the SMS-1 plan: cures for door 4767's B1 and B2, answers to A1–A15 (INVESTIGATOR 4749)

Hand-back time: Thu Oct 1 02:21:50 IST 2026, read with `date`.

**What these errata do**
- They amend C `exchange/session-prepared-2026-09-25/investigations/sms-accept-rung-INV-4749/SMS1-PLAN.md` (sha256 `3f0205cc…786e`, committed at C `959dccb19`).
- Every section below states only what changes. What it does not mention stands as the plan wrote it.
- **The four changes that matter most:**
  - A fourth bound file: journey 5.
  - A fixed accept-stamp set, so SMS-1 changes no email behaviour.
  - The door check, renamed `door=`, with a Bounce leg.
  - A done-condition that names all 55 affected modules.

## Basis

**The tips I read**
- `origin/main` `85434a0e40a8baea4ca094a29e73f407a55e47ff`, in a fresh detached worktree `<S>/4749/wt`, since removed. Its product tree is `aec4670b`'s: `git diff --stat aec4670b 85434a0e` lists 12 files, all under `exchange/` and `session/`.
- DL-1 at `c3e62e5c6114fd282169a719fa122164b8bddecb`, read via `git show`. Door 4746 refused it (B1); a comment-only re-cut is pending.
- r17 at `d3c31be4c45adb9e415cb00cef0437f7988480dd`, read via `git diff`/`git show`.
- C at `cbff5cbe1`:
  - door 4767's report, whole;
  - door 4746's `REPORT-DELTA-C3E62E5C.md:119-162`;
  - `RULINGS_2026-09-30.md`: rulings 159 (`:277-280`), 161 with its reading (`:300-321`), and batch 14 / ruling 171 (`:366-371`).

**Effort.** Extra-high, as my definition sets it; the founder asked for high.

**The hand's decisions I follow:** B2's first option, B1's three parts, A3, A1, A2, A5, A8, A12, A14 and A15, as the coordinator relayed them. I record them here as given.

**My census, reproducible from the commands alone (door 4767's lists were scratch and are gone)**
- **Production readers of delivery rows:** `git grep -c delivery_projections -- packages ':!packages/spine/tests'` gives 10 modules:
  - `api/app.py`, `api/console_api.py`;
  - `console/disposition_read.py`, `console/holds.py`, `console/notice_read.py`;
  - `notify/confession.py`, `notify/correction.py`, `notify/lifecycle.py`, `notify/restore_reach.py`, `notify/send.py`.
- **Test modules, the union of two greps (52):**
  - (a) `git grep -l -E 'worker\.beat\(|_beat\(|run_send\(|resume_send\(|release_deferred\(|record_dlr\(|/webhooks/email/events|delivery_projections|derive_unreached\(|open_restore_reach_tasks\(|confession_reach\(|correction_holds|mark_ambiguous\(' -- 'packages/spine/tests/test_*.py'` gives 41;
  - (b) the modules that import `notify.send`, `worker`, `notify.restore_reach`, `notify.confession`, `notify.correction`, or `console.notice_read`/`holds`/`disposition_read`.
- **Beat call sites:** `worker.beat(` or a `_beat(` helper appears in 14 test modules: `test_confession`, `test_governed_handoff`, `test_governed_handoff_races`, `test_health_seam`, journeys 1–5, `test_living_loop`, `test_overlay_release`, `test_terminal_organ`, `test_walked_reach`, `test_worker_seams`.

## §0 What exists (additions)

- **`record_dlr` rebinds a local `channel` from the row twice:**
  - in the complaint block: `_, _, _, _, channel, _, endpoint = _dlr_row(…)` (`send.py:1639-1640`);
  - in the retry loop's unpack (`:1648-1650`).
- **The receipt fills at the accept move:** `receipt_ref = COALESCE(%(ref)s, receipt_ref)` (`send.py:219`, reached from `:1043-1045`). `_dlr_row` matches only on that receipt.
- **The accept-stamp set is derived today** from `_ACCEPT_STATE` (`send.py:227`: `sorted(set(_ACCEPT_STATE.values()))`), which is {`dispatched`, `gateway_accepted`}.
  - The `_move` docstring's accept-moment paragraph (`:195-204`) names those values per channel.
  - Two incumbent witnesses pin that the MX move fills a NULL (legacy) email anchor: `test_legacy_email_null_accept_anchor_fills_once_then_stays` at `main` `:352-367` and at DL-1 `:463-478`.
- **The unauthenticated ESP door moves SMS rows both ways today.** Door 4767 drove this at `main` (its report §1, X1/X2):
  - a `Delivery` for an SMS row's ref moves the row to `carrier_delivered` and cancels an email sibling;
  - a `Bounce` demotes it to `failed`.
- **The confession docstring** says: "`reached`, `pending`, `suppressed` and `no_delivery_record` are driven by `test_confession`" (`confession.py:1511-1512`).
- **Journey 5** (bound; E\*) walks a reopened card whose confession is sent over `loop.FakeWire` (`:192-194`), ended (`:195-198`), and returned (`:199`: `{"resolved": 0, "returned": 1, "held": []}`).
- **The rulings on `main`** stop at ruling 160 (records part 15, `85434a0e`). Rulings 161–175 are on C only.

## §1 The design (corrections)

**1.1 The accept (B2, cured).**
- `_ACCEPT_STATE = {"sms": "dispatched", "email": "dispatched"}`, as planned.
- **`_move` no longer derives the stamp set from it.** An explicit constant keeps today's set:

      _STAMPS_THE_ACCEPT = ("dispatched", "gateway_accepted")

  `_move`'s `"accept"` parameter (`send.py:227`) reads that constant.
- **Consequences:**
  - An SMS row stamps at `dispatched`, the first accept-class rung it reaches.
  - The carrier's later move to `gateway_accepted` cannot re-date it: the `COALESCE`, plus 0089's guard at `:109-115`.
  - An email row stamps as today, including a NULL legacy anchor filling at its MX move.
  - **No email behaviour changes**, and both legacy-anchor witnesses stay green unmoved.
- The `_move` docstring's accept-moment paragraph (`send.py:195-204`) is re-worded. It must say:
  - the stamp set is its own constant;
  - both channels' provider accepts now land at `dispatched`;
  - the second accept-class rung (`gateway_accepted`, the carrier's or the MX's report) cannot re-date the stamp;
  - a row with no anchor fills at its report, as today.

**1.4 The door check (A3).**
- The parameter is **`door`**, keyword-only, default `None`: `record_dlr(conn, *, tenant_id, provider_ref, status, door=None, wire=None)`. It cannot collide with the local `channel`.
- **Order inside `record_dlr`:**
  1. the status word (`:1626-1628`, unchanged);
  2. **then the door**: when `door` is given, read `_dlr_row` once, and if the row's channel is not `door`, raise `ValueError`;
  3. then the complaint's suppression (`:1629-1645`);
  4. then the moves.
- **The refusal sentence carries two fields only, the row's channel and the door:**

      f"a {row_channel!r} delivery answered through the {door!r} door is refused, never absorbed"

  It never carries the ref, the endpoint or the person. `app.py:913-914` logs the exception text.
- **Who passes what:**
  - `email_events` passes `door="email"` (`app.py:890-891`);
  - the fakes' carrier report passes `door="sms"`;
  - U5's route passes `door="sms"`;
  - library callers that pass nothing are unchanged.
- The check's read and the move's read cannot disagree on channel: 0089's first guard freezes `channel` (door 4767 §4).

**1.5 The disclosure.** When `wire` is given, the receipt move passes `wire=wire, channel=<the row's channel>` to `_move`. That is the loop's local, which is right there.

**A9 (for U5 and DM-1, not SMS-1).** A carrier report that outruns the worker's accept record matches no row, because the receipt fills only at the accept move.
- It is refused, and at U5's route acknowledged.
- After SMS-1 that person reads unreached at 30 minutes, and a high-need person is paged.
- This errs toward sending a human, and email has the same gap today.

**1.8 Migration: none (unchanged).** 0089's comment is still carried by the first later migration on `spine.delivery_projections`.

**Rule 36 (A5): decided.** SMS-1's landed text cites ruling 161 (in comments, the register entry and the landing message). Ruling 171 is cited only to say F-2 is answered and SB-1 owns the sibling sentence.
- Neither ruling is on `main` (`85434a0e` carries up to 160).
- **Decided:** SMS-1's base must follow a records landing that carries `RULINGS_2026-09-30.md` through ruling 171 (with the hand's readings and the D-17 correction) onto `main`.
- **Why cite rather than omit:** ruling 161 is the unit's whole authority. It changes an acceptance rule, which the 2026-09-14 amendment reserves to the founder (`STANDING_AUTHORITY.md:220`), and a landed comment or register entry that hid its basis would be the weaker record.
- **Second option,** only if that records landing cannot precede SMS-1: the landed text grounds the rung in canon §5.6a (on `main`) and names no ruling number; the register entry is completed by a later records landing.

## §2 What the machine may not do (additions)

- **D-1 (a) is an interim posture, not law (A8).**
  - The tree names the question unruled: `send.py:75-77` ("recordability is D4's question") and `:1452-1453` ("nobody has ruled").
  - The machine refuses a failure report after the carrier's `delivered` word, keeps the row, and says so loudly.
  - It is recorded as a **presumed ruling** (rule 33), with:
    - **reversal cost:** one `_DLR_MOVE` key; W-5's model tuple (`"gateway_accepted"` joins the SMS `failed` tuple); U5's W21 expectation;
    - **undo:** add the key, re-run W-5 and W21.
  - Option (b), demote, stays the founder's.
- **It never lets an SMS row's report enter through another channel's door**, in either direction: a `Delivery` (a false reach) or a `Bounce` (a false death, which fast-paths a task and a page).
- **The ceiling (restated).** Until U5 lands, no road in a running process moves an SMS row to `gateway_accepted`.
  - This holds **only with 1.4**.
  - Today it holds vacuously: no running process mints an SMS row (`worker.py::main`, door 4767 §1).

## §3 What a person sees (corrections)

**Withdrawn (A14).** The plan's "a false sentence that SMS-1 makes reachable" is not true.
- The STOP sentence on a cancelled sibling is reachable on `main` today, through the ESP road (door 4767 X1).
- SMS-1's door check narrows that road.
- F-2 is answered by ruling 171: SB-1 keys the fate by the row's recorded reason, and SMS-1 leaves the cancel's detail and seal byte-identical.
- **SB-1 must keep the `" delivered first"` fragment,** which `restore_reach.py:325` (`_ENDING_MARKS`) and `correction.py:448-456` read, or move those readers with it.

**Added (A6)**
- **The escalations calm sentence** (his, seated A44-RAT; `Escalations.tsx:471-473`): "No one is unreached — every notice's audience has been reached, or its last inch is already worked."
  - It overclaims for anyone inside an open window: today for email's 60 minutes and any held row; after SMS-1, for every SMS recipient's first 30 minutes too.
  - These are his words. The hand carries it to him in the digest; SMS-1 does not touch it.
- **"unreached" after a late carrier report** (`Escalations.tsx:324`): the task stays, labelled unreached, until a named human closes it (`restore_reach.py:678-683`). That is canon-true: there was no projection at the bar *within* the timeout.
- **Late disposition** (`LateDisposition.tsx:110`): "…and email provider acceptance do not establish that people were reached". After SMS-1 it is incomplete (an SMS provider acceptance is not reach either), not false.
  - The sentence carries no seating mark in the file.
  - A reworded draft ("…and a provider's acceptance on either channel…", *DRAFT — not seated*) goes to the hand's word queue. SMS-1 does not edit it.
- **`REHEARSAL.md:341-349`, and its §7 count "2 unreached"** (`:447`; dated to `0f46c56`): after SMS-1, a hand walking it reads `dispatched`, and after 30 minutes finds Okafor and Tam on the queue as well. The hand adds a dated docket line at SMS-1's landing; SMS-1 does not edit the walkthrough.

**E-1 settled (A2).** Journey 3's ② has **no email leg**: door 4767 measured "Okafor's email rows on the first notice: []".
- The report cannot cancel anything there, and ⑨'s withheld set is unchanged.
- No bound journey witnesses the sibling fate; SB-1 brings its own witness (ruling 171).

## §4 The paths (corrections)

**Product**
- `send.py`, adding to the plan's list:
  - `_STAMPS_THE_ACCEPT`;
  - `:227` reads it;
  - **`:195-204`**, the `_move` docstring's accept-moment paragraph (B2);
  - the `door` parameter and its check;
  - `:75-77` and `:1450-1453` re-worded as the interim posture (A8).
- `app.py:890-891` passes `door="email"`, not `channel=`.
- `confession.py:1511-1516`: **unchanged**, because `test_confession:1667` keeps `reached` (see W-8).

**Words, added (A7), all in files already on the list**
- `test_restore_reach.py:274-277` ("an SMS accept IS the bar");
- `test_living_loop.py:124`, `:126` (`# reached` → "accepted by the wire; reached only when the carrier reports");
- `test_full_loop_rehearsal.py:220`, `:222` (the same).

**Bound files: four, not three (B1).**

| file | contract line |
|---|---|
| `test_journey_3_recipient_guided.py` | `tools/stranger_sources.json:19` |
| `test_journey_4_maintainer_recovers.py` | `:20` |
| `test_journey_5_verifier_establishes.py` | `:21` |
| `test_living_loop.py` | `:22` |

Ruling 123's ceremony covers **four digests**, one per file.

**r17 (A4, corrected).**
- "r17 touches none of SMS-1's other files" is false. r17 also changes:
  - `packages/spine/api/app.py`: hunks at `@@ -31,0 +32`, `@@ -1072,0 +1074,19`, `@@ -1317,0 +1338,46`;
  - `packages/spine/tests/test_migrations.py`: hunks from `+1355` to `+1737`;
  - `tools/stranger_sources.json:17` (journey 1).
- All of these are disjoint from SMS-1's hunks (`app.py:890-891`, `test_migrations.py:392-402`, contract lines 19–22).
- **Whichever of r17 and SMS-1 lands second** recomputes its digests over the other's contract, and records its own `check_source` refusal first.

**Register entry (A10, replaces D-9).** SMS-1's entry lists every moved incumbent assertion (W-5, W-6, W-8's literal group, E-3, journeys 3/4/5 and the loop). For each it gives:
- the old expectation and the new;
- the basis, ruling 161;
- the σ class it still refuses.

It says why none of them is an ordinary regression test: they change an acceptance rule (the rung), which is founder-reserved (`STANDING_AUTHORITY.md:220`) and here authorized by ruling 161. It **distinguishes entry 22** (`CHECKER_CHANGES.md:386-397`): that entry added a tooth to the stop law's own list, while SMS-1 moves an expected value to his ruled rung and every assertion keeps its teeth. The bypass door judges each of these alongside the four re-bindings and the two instrument comments.

## §5 The witnesses (corrections and additions)

**Costs** are from door 4767's measured runs, under load (its §6):
- `test_living_loop` 20 tests, 33.9 s (**not** "41 tests, 70.9 s": that citation, `DOOR-4612.md:111`, was a multi-module run; A13);
- `test_cascade_cancel` 20, 22.1 s; `test_restore_reach` 16, 21.6 s; `test_confession` 53, 30.2 s; `test_notice_page` 23, 41.7 s;
- journey 3 19.4 s; journey 5 19.6 s.

No new module is added, so the partition is unchanged.

**J-5. Journey 5: the reopened card returns only after the carrier reports** (bound; E\*; the fourth bound file).
- **Construction:** after `self.assertEqual(reaching.sent, [loop.EP[loop.OKAFOR]])` (`:194`) and before the confession is ended (`:195`), add:

      reaching.report(self.conn, loop.T1, loop.EP[loop.OKAFOR])

  This is `loop.FakeWire.report`, from E-2's `FakeWire` change. Everything else stays: `:199` expects `returned: 1`.
- **First red on base:** the new line raises `TypeError: record_dlr() got an unexpected keyword argument 'door'` (signature `send.py:1548-1549`). This is an API red, said plainly.
  - The leg is the fixture that keeps journey 5 true under ruling 161.
  - Its behaviour (no return on the provider's word) is E-2's witness.
- **σ (product):** delete `("sms", "delivered", "dispatched")` from `_DLR_MOVE`. The report raises `ValueError` at the new line.
- **Without the leg** after the build, `:199` is red: `{'resolved': 0, 'returned': 0, 'held': []}` (door 4767 B1a).
- **Digest:** contract line 21. **Cost:** about +0.1 s. **Finite:** no waits.
- Whether any later leg of journey 5 moves is not established. Door 4767's run stopped at `:199`.

**E-1 (settled, A2).** Remove the email-leg conditional. ⑨'s withheld set is unchanged.

**E-2 (A1, A12)**
- **σ:** "`confession._REACHED` gains `dispatched`" only. The `_PENDING` half does not bite: Tam reads `unknown`, which still holds the card (`confession.py:1606-1610`; `correction.py:434-471`).
- **E\* status:** end-to-end by `TESTING_DOCTRINE.md` §2's letter, but not in the named E\* (§8.7–§8.9). If the hand asks, it is admitted under ruling 159 by a dated append, door-checked.

**W-5 (A11): keyed by symbol and test name, not by `c3e62e5c`'s line numbers.** DL-1's re-cut (door 4746's B1 cure) rewrites the same three comments to be true before and after ruling 161. So SMS-1 changes:
- the model's `ACCEPT["sms"]` value;
- `expected()`'s SMS branch;
- a comment only if the cure's wording still names the old rung.

Its A11 probes seat rows by INSERT and meet none of W-5's logic.

Each test's own first red on base (the model changed, the product not):

| test | first red |
|---|---|
| `test_1000_seeded_sequences…` (first in run order) | `_walk`'s landing check: `('gateway_accepted', True, True) != ('dispatched', True, True)` |
| `test_all_64_store_origin_receipt_cells` | subTest `(sms, dispatched, delivered)`, at `error is None == want.admitted` |
| both `_completed_replay`s | the initial-state assertion, keyed by `ACCEPT["sms"]` |
| `test_fake_send_outcomes…` | its want, taken from `ACCEPT` |
| `test_same_word_concurrent_sms_calls…` | `answers == ["returned"] * 4` |
| the two interrupt retries | `assertRaises(Interruption)`; base raises `ValueError` first |
| the cancellation replay and `test_retry_uses_current_queued_sibling…` | re-seated at `dispatched` for fidelity, so red at their first `record_dlr` |

**B2's effect on W-5:** none. The legacy-anchor test is unmoved.

**W-7 (A3, A7)**
- **Construction:** `"door"` is added to the node tuple at `test_cascade_cancel.py:117-121`.
- **Legs:**
  - the `Delivery` leg as planned;
  - **plus a `Bounce` leg on a second SMS row seated at `dispatched`**: 200, the row stays `dispatched`, no seal, and no restore-reach task (`open_restore_reach_tasks(…, notice_id=…)`);
  - the carrier's half: `record_dlr(…, status="delivered", door="sms", wire="fake")`;
  - the refusal's log line carries the row's channel and the door, and neither the ref nor the endpoint.
- **σ-door** (the check removed): `Delivery` → `gateway_accepted`, and `Bounce` → `failed` plus a task, both silent. Door 4767 measured both.

**W-4 (A7).**
- The sent notice cannot use `_notice`, which approves inside itself (`test_restore_reach.py:152-158`). Build it inline, as DL-1's organic fixture does: `assess_and_draft` → set urgency `urgent` → `record_approval` → outbox → `run_send`.
- Call `open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n2)` (signature at `restore_reach.py:667-668`); the campus is shared.

**W-8 (B1b, A15), split into two groups**

(i) **Literal, where the rung is the test's subject.** Each goes red on base at the line door 4767 measured:
- `test_send_worker` `:227`, `:251` (the happy path);
- `test_send_worker` `:294` (the per-channel control);
- `test_cascade_wire` `:239`, `:336`, `:585`;
- `test_confession` `:2391` (the tally's content: `{"outcome": "pending", "channels": {"sms": "dispatched"}}`).

(ii) **Symbol, `send._ACCEPT_STATE["sms"]` (E1's rule, `test_living_loop.py:2067-2070`), where the rung is not the subject** (floors, suppressions, carve-outs, holds, bypasses). These are converted in the witness commit; they are green before and after, and so are not red-first witnesses:
- `test_send_worker` `:468`, `:622`, `:995`;
- `test_channel_suppressions` `:179`, `:192`;
- `test_consent_carveout` `:156`;
- `test_stop_during_hold` `:300`, `:307`, `:355`;
- `test_revoked_during_hold` `:397`;
- `test_policy_floors` `:383`;
- `test_notice_page` `:308`;
- `test_confession` `:2259`, `:2529`;
- `test_full_loop_rehearsal` `:868-869`, `:883`;
- journey 4 `:439-444`, `:530-531` (its moves list becomes symbol-built);
- the loop's `:845`, `:1001-1002`, `:1234-1236`, `:1251-1252`.

Journey 3 keeps literals: the rung is its subject (E-1).

**`test_confession.py:1667` (`test_ONE_SEALED_CORRECTION_IS_CONFESSED_ONCE`, B1b): decided, it plays the report and keeps `reached`.**
- Before the final tally, read `first`'s SMS row `receipt_ref`, then call `record_dlr(…, status="delivered", door="sms", wire="fake")`.
- The assertion `"reached"` at `:1667-1670` stands.
- So `confession.py:1511-1516` stays true without edit: `reached` is driven here, and `pending` at `:2391` and by the email-only witness (`:2605-`).
- **First red on base:** the report call's `TypeError`.
- **σ:** delete the `("sms", "delivered", "dispatched")` key → `ValueError`; or `_REACHED` loses `gateway_accepted`.

**The rehearsal (A7).** Its own `FakeWire` (`test_full_loop_rehearsal.py:230-245`) is not changed. `:953` reads Okafor's confession SMS row `receipt_ref` by SQL and calls `record_dlr(…, door="sms", wire="fake")` before asserting `reached`.

## §6 Decisions for the orchestrator (revised)

- **D-1:** settled as the interim posture under a presumed ruling (§2).
- **D-2:** unchanged. Seal the wire on the receipt move in SMS-1.
- **D-3:** unchanged. No migration.
- **D-4:** unchanged, and corrected by A4 (§4).
- **D-5:** unchanged. DL-1 lands first, re-cut. SMS-1 keys W-5 by symbol, so it survives the cure. If DL-1 is dropped, the plan's fallback applies.
- **D-6, D-7, D-8:** unchanged. D-7's renames become symbol conversions (A15).
- **D-9:** replaced by §4's register paragraph (A10).
- **D-10:** amended. U5's route passes **`door="sms"`** and its wire.
- **New D-11:** the order of records and units. First, a records landing carrying rulings 161–171 onto `main` (A5); then DL-1; then SMS-1; then SB-1 (ruling 171), before U5.

## §7 Forks for the founder (revised)

- **F-2:** answered by ruling 171. Not carried as open (A14).
- **For him, in the digest, as observations with drafts; SMS-1 blocks on none of them:**
  - the escalations calm sentence's overclaim during open windows (§3; his seated words);
  - the late-disposition sentence's email-only wording (a draft, not seated);
  - D-1 (b), should he prefer demotion.
- **F-3** (DM-1): unchanged.

## §8 The cut (corrected)

**Order:** records landing (rulings 161–171) → DL-1 (re-cut) → SMS-1/W → SMS-1/B → doors → the hand → landing. SB-1 follows, before U5. U5 and DM-1 are unchanged.

**Done-condition for SMS-1/W and SMS-1/B (B1c).** One sequential run per commit, `SPINE_TEST_WORKER=<id> python3 -B -m unittest`, over these **55 modules** named one by one (the 52 of the census, plus `test_stranger`, `test_capability_ledger` and `test_paging`):

`test_access_matrix` `test_cascade_cancel` `test_cascade_wire` `test_channel_suppressions` `test_confession` `test_consent_carveout` `test_console_approve` `test_console_escalations` `test_console_freeze` `test_console_holds` `test_console_instruction` `test_console_lexicon` `test_console_notices` `test_console_reject` `test_console_text_boundary` `test_correction` `test_damper` `test_delivery_receipt_matrix` `test_disposition_preflight` `test_drain_worker` `test_epoch_hold` `test_full_loop_rehearsal` `test_governed_handoff` `test_governed_handoff_races` `test_health_seam` `test_journey_1_member_reports` `test_journey_2_operator_accepts` `test_journey_3_recipient_guided` `test_journey_4_maintainer_recovers` `test_journey_5_verifier_establishes` `test_lifecycle` `test_living_candidate` `test_living_loop` `test_migrations` `test_model_routing` `test_notice_page` `test_overlay_release` `test_policy_floors` `test_q34_q35` `test_reason_visible` `test_restore_reach` `test_revoked_during_hold` `test_schema_immutability` `test_send_deferral` `test_send_worker` `test_stop_during_hold` `test_tenant_coherence` `test_terminal_organ` `test_verification` `test_walked_reach` `test_worker_seams` `test_workorder` `test_stranger` `test_capability_ledger` `test_paging`

(all under `packages.spine.tests.`)

- **At W:** the run ends `FAILED`, and the only reds are those §5 names:
  - E-1, E-2, J-5, E-3's literal lines;
  - W-4, W-5, W-6, W-7;
  - W-8 group (i);
  - `test_confession:1667`'s report call.
- **At B:** it ends `OK`, except `test_stranger`, which refuses and names the four bound files. That is the refusal recorded first.
- **Plus:** `python3 -B tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. Door 4767 measured that the map renders neither the new parameters nor the constant.
- **After the hand's four-digest re-binding:** `test_stranger` passes, "14 files bound".
- **If r17 is in the base:** the same list, with r17's `test_verification` (`:1947`, `"dispatched"`). It is already named.

## §9 What I could not establish (additions)

- Whether journey 5 has a leg after `:199` that the report changes. Door 4767's run stopped there; I did not run it.
- The builder's exact bytes. Door 4767's probe measured the plan's design, not SMS-1; my errata change the parameter name, the stamp constant and the Bounce leg, none of which it ran.
- The timing of the records landing carrying rulings 161–171, and of DL-1's re-cut.
- Whether the census's grep-(b) additions all actually reach delivery rows. They are named because they import the modules that do; the definition errs toward running more.

## Closure

- **Worktree:** `<S>/4749/wt` at `85434a0e`. `git status --porcelain --ignored | wc -l` gave `0`. It was removed with `git worktree remove` (rc 0), and `worktree list | grep -c scratchpad/4749/wt` → `0`.
- **Written, only under `<S>/4749/`:** the census lists `census.txt` (41), `census2.txt`, `census3.txt` and `census-union.txt` (52). All are reproducible from the two commands in Basis.
- **No** container, database, test run, network, `gh`, push, stash, commit or `cd`.
- **Read-only:** W2's object store (`git show`/`git diff`) and C.
- **Walls:** no walled path opened; the vault not opened; fictional data only. The harness refused nothing.
