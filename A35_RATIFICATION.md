# A35_RATIFICATION.md — the ratification sheet

> # ⚡ RETURNED AND FULLY RULED — 2026-08-14, the fifth council's sitting
> **Cite for every entry below: `A35-RAT 2026-08-14`.**
> The founder ruled every row in one sitting, by AskUserQuestion, in four
> rounds. **RATIFIED AS DRAFTED: rows 1–9, 12, 13, 14, 15, 16, 17, 18, and
> BOTH §4 sentences (16 sentences + 2 already-live).** **RULED RAW AS AN
> AXIS: rows 10–11 (`urgency:*`)** — "the two you never drew match the two
> you did", recorded as a ruling beside the three deliberately-raw words.
> **STRUCK: nothing.** Both §3 readings taken as drafted (R-a `notice.approved`
> → *Notice signed*, the drawing's word over the column's; R-b
> `impact.assessed` → *Audience assessed*). Row 17 keeps its deliberate
> over-length — *A human says they reached them* — because the resolve act
> records a CLAIM and no wire proves a knock on a door. Row 12's ratification
> RETIRES the build-authored orphan tail at `CaseRoom.tsx:228`, the last
> unmarked sentence R8 could not reach.
> **The 80 in the appendix are unchanged and still wait for their surfaces.**


*Founder ruling **C2-2**, second council, 2026-08-13: "I draft candidates ONLY
for the words that render on built surfaces today, each machine-marked
BUILD_AUTHORED; he strikes/rewrites/ratifies line by line; his word replaces
mine wherever he touches. The other ~83 wait for their surfaces."*

Companion to `design/console/DESIGN.md` §11-A35 (the held list) and
`web/src/console/lexicon.ts` (the map). Nothing on this sheet has landed.

---

## THE LAW OF THIS SHEET

1. **Every candidate below is mine, not yours.** Each one lands in the map
   marked `BUILD_AUTHORED` and stays marked until your hand touches it. The
   lexicon guard refuses the mark's absence, so a build-authored sentence can
   never quietly acquire your authority.
2. **Your word replaces mine wherever you touch it.** Strike it, rewrite it,
   or ratify it — all three are answers. A rewrite is not a correction of me;
   it is the only authorship this surface admits.
3. **A ratified entry gets your cite `A35-RAT 2026-08-13`**, in the same place
   the drawn entries carry their `L###` line number. The cite is what
   `test_console_lexicon.py` checks: a sentence with no cite goes RED.
4. **Nothing lands without this sheet returning.** An untouched row stays
   `null` and the surface keeps rendering the machine's own term — the safe
   direction, honest-ugly rather than fluent-false. No candidate on this sheet
   ships because it went unanswered.
5. **"The literal is enough" is a ruling**, not a non-answer, and it can be
   given per-axis. Rows 10 and 11 are recommended for exactly that.
6. Fictional register only. No candidate names a real person, place, or
   institution.

---

## §0 · THE MEASUREMENT — how "reachable" was decided

The map is total over 108 words; **98 are `null`**. This sheet covers the
subset that can reach a slot a built surface actually renders. That subset is
**18**. The other **80** have no slot yet and are listed in the appendix.

**There are exactly four rendering slots on the console today** (eight call
sites, `grep sentence( web/src/console/*.tsx`):

| Slot | File · line | Voice / face | Raw fallback |
|---|---|---|---|
| **The ledger headline** | `Ledger.tsx:118` · `.lentry h4` | human — `var(--ui)` 600 | **yes** — a null literal renders `.mono`, so the machine's word *looks* like the machine's word |
| **The notice kicker** | `CaseRoom.tsx:115` (state) + `:116` (urgency) · `.notekick` | human — `--struct-text`, amber when the state earns it | **no** — a null renders in the human face |
| **The delivery fate row** | `CaseRoom.tsx:219` · `.fate` | human — `--ink-muted` | **partial** — a build-authored tail at `CaseRoom.tsx:228` (`"… · did not reach the channel"`), which is itself an unratified sentence living outside the map |
| **The last inch's `why`** | `Escalations.tsx:291` · `.escwhy` | human — Switzer, `--ink-soft` | **no** — a null renders in the human face |

The channel helper (`CaseRoom.tsx:176`) feeds both the ladder and the fates;
its two nulls are unreachable for a different reason (appendix D).
**The posture strip renders no lexicon word at all** — it reads
`sends_open`/`thrown_by`/`reason` straight from `posture.py`, so there is
nothing on it for your hand.

**The fallback asymmetry is the finding.** Only the ledger degrades honestly.
The other three slots put a machine token into a human-voice face, so an
unmapped word there does not read as *the machine's term shown plainly* — it
reads as *a sentence a human wrote*. That is why `channel_failed` is row 1 and
not row 12.

**Two producer facts bound the ledger rows.** `spine.events` has exactly one
writer, `fold_staging` (`store/fold.py:73`), and **`fold_staging` has no
production caller** — so no organ's seal reaches the ledger without a fold. Of
the 31 literals live organ code stages, only six are either *already observed
on the ledger surface* (`test_console_ledger.py:118-138`) or have a **routed**
producer one fold away. Those six are rows 13–18. The other 22 live-staged
literals sit behind organs with no wire to the console (appendix B) — which is
precisely what C2-1's living loop opens.

**The other three slots are not fold-gated.** They read
`spine.notices`, `spine.delivery_projections` and `spine.restore_reach_tasks`
directly, so rows 1–12 render the moment a row exists in that state. This is
why `notice.expired` sits in the appendix while `notice_state:expired` is row 7:
the axis-keyed map lets one incident's *state* speak on a live surface while its
*event* still waits for the fold.

---

## §1 · THE SHEET — 18 rows

`⌁` = your mark. Strike (**S**) · rewrite (**R**) · ratify (**✓**).

### Group I — the three direct-read slots (live now, not fold-gated)

| # | Word · axis | Where it renders | Nearest drawn precedent | My candidate | ⌁ |
|---|---|---|---|---|---|
| **1** | `reason:channel_failed` | Escalations · the last inch's `why` · **human voice, no fallback** | L355 `they texted STOP — honored ahead of the roster`; 0094's own column comment *"a channel is DEAD and no clock will fix it"* | *the channel is dead and no clock will fix it — the machine will not try again, so reaching them is a human's walk.* | S / R / ✓ |
| **2** | `notice_state:draft` | CaseRoom · notice kicker | L295 `Awaiting signature · urgent · overrides quiet hours, recorded` | *drafted, unsigned* | S / R / ✓ |
| **3** | `notice_state:approved` | CaseRoom · notice kicker | L295; L302 `sent = gateway_accepted` (the never-claim-more rule) | *signed, not yet sent* | S / R / ✓ |
| **4** | `notice_state:dispatching` | CaseRoom · notice kicker | L400 `gateway_accepted is the most this room will claim — never "read"` | *going out now* | S / R / ✓ |
| **5** | `notice_state:notice_active` | CaseRoom · notice kicker | L392 `Sends · open` | *live* | S / R / ✓ |
| **6** | `notice_state:notice_resolved` | CaseRoom · notice kicker | L430 `Notice ended` + L431 `act of D. Rivera · "repair confirmed by facilities"` | *ended by a human* | S / R / ✓ |
| **7** | `notice_state:expired` | CaseRoom · notice kicker | the same pair, read the other way — an expiry is the clock's and carries no act | *ended on its clock* | S / R / ✓ |
| **8** | `notice_state:withdrawn` | CaseRoom · notice kicker | safety fork #1's own law: *a wrong approval is recallable before it flies* | *withdrawn before it flew* | S / R / ✓ |
| **9** | `notice_state:rejected` | CaseRoom · notice kicker | L295's counterpart — the signature that did not come | *refused signature* | S / R / ✓ |
| **10** | `urgency:routine` | CaseRoom · notice kicker | **your own hand**: L295/L339 `urgent`, L331/L426/L476 `critical` — both raw | **ratify raw** — the two you drew are raw, so the class you never had to draw should match. (If you want words: *no clock on it*.) | S / R / ✓ |
| **11** | `urgency:elevated` | CaseRoom · notice kicker | the same two | **ratify raw**. (If you want words: *above routine, under urgent*.) | S / R / ✓ |
| **12** | `delivery:failed` | CaseRoom · delivery fate row, after the `✕` | L435 `✕ 1 release refused — stale epoch · re-approved · re-sent`; L355 | *the carrier failed it — nothing reached them* | S / R / ✓ |

### Group II — the ledger headline (fold-gated; producer routed or already observed)

| # | Word · axis | Where it renders | Nearest drawn precedent | My candidate | ⌁ |
|---|---|---|---|---|---|
| **13** | `event:notice.drafted` | Ledger · entry headline | L426 `Case opened`, L430 `Notice ended`, L438 `Correction issued` | *Notice drafted* | S / R / ✓ |
| **14** | `event:notice.approved` | Ledger · entry headline | the same three; L71/L208 `Hold to sign & send` · `signs R. Okafor` | *Notice signed* — **a reading**, see §3 | S / R / ✓ |
| **15** | `event:impact.assessed` | Ledger · entry headline | the same three; L397 `61 residents · cap 150 — within`; L403 *"you act on the audience, not the person"* | *Audience assessed* — **a reading**, see §3 | S / R / ✓ |
| **16** | `event:notice.withdrawn` | Ledger · entry headline | the same three | *Notice withdrawn* | S / R / ✓ |
| **17** | `event:restore_reach.resolved` | Ledger · entry headline | §5.6a's weight-note: *"your claim to have reached them — never a delivery the wire proved"* | *A human says they reached them* | S / R / ✓ |
| **18** | `event:redirect.deflection_sealed` | Ledger · entry headline | L400's never-claim-more rule (the overlay was **shown**; nothing proves it was read) | *Shown a better door* | S / R / ✓ |

---

## §2 · THE CANDIDATES IN FULL — edit inline

*Each block is the candidate alone, with room around it. Strike through what
you reject; write over what you want. What you leave untouched stays `null`
and the surface keeps the machine's term.*

**The shape rules I worked to, derived from your eight**, so you can break them
knowingly rather than by accident:

- **Ledger headlines** — Sentence case, two or three words, past participle,
  no article, no period, and **no subject**. Your `Case opened — gas odor,
  Halvorsen Hall` has a subject in the drawing, but `Ledger.tsx` appends
  nothing today: the head renders alone. Only the head belongs in the map.
- **Kicker words** — lowercase, one to three words, no article. They join on
  ` · ` beside the urgency and `harm correction`.
- **Fate rows and the `why`** — lowercase, the fact first, then ` — ` and the
  honest consequence. Never softened, never apologised for.

---

### 1 · `reason:channel_failed` — **the loudest row on the sheet**

> the channel is dead and no clock will fix it — the machine will not try
> again, so reaching them is a human's walk.

This renders **bare on a live safety surface today**. 0091's CHECK admitted two
reasons and `Escalations.tsx` answered two; 0094 widened it to three for R6's
dead-channel fast-path and nothing gave the third any words. An operator
working the last inch reads the token `channel_failed` in the human-voice face,
where DON'T 5 demands a reason. `notify/restore_reach.py:455` produces it and
the standing rehearsal proves it reaches the screen.

The candidate borrows your own 0094 column comment — *"a channel is DEAD and no
clock will fix it"* — and matches the two sibling sentences already in that
slot, which are also mine and are also on this sheet (§4).

⌁ ______________________________________________________________________

### 2–9 · the notice kicker

The kicker joins on ` · `, so each of these sits beside the urgency word and
reads as one line: `signed, not yet sent · urgent · harm correction`.

> **2 · `draft`** — drafted, unsigned
>
> **3 · `approved`** — signed, not yet sent
>
> **4 · `dispatching`** — going out now
>
> **5 · `notice_active`** — live
>
> **6 · `notice_resolved`** — ended by a human
>
> **7 · `expired`** — ended on its clock
>
> **8 · `withdrawn`** — withdrawn before it flew
>
> **9 · `rejected`** — refused signature

Six and seven are the pair that carries your L430/L431 discrimination onto the
second surface. You attached *Notice ended* to `notice.resolved` and not
`notice.expired` because the `who` line reads *act of D. Rivera · "repair
confirmed by facilities"* — a named human ending it with a reason. An expiry is
the clock's and carries no act. **The kicker is where an operator meets that
distinction first**, before any ledger entry exists, so if the pair is wrong
here it is wrong in the place it matters most.

Three claims nothing the wire has not proven: an approved notice has a
signature and no dispatch. Four avoids "sent" for the same reason your own
delivery panel does.

⌁ ______________________________________________________________________

### 10–11 · urgency — **a ruling, not a sentence**

You wrote `urgent` and `critical` raw in your own mono kicker, five times
across three screens. The honest reading is that the two classes you never had
to draw should match the two you did.

> **My recommendation: rule `urgency:*` raw as an axis.** One line closes both
> rows and closes the axis for good.

If you want words instead, my candidates are *no clock on it* (`routine`) and
*above routine, under urgent* (`elevated`) — but I think the raw word is
better, and I am saying so rather than filling the slot because it was empty.

⌁ ______________________________________________________________________

### 12 · `delivery:failed`

> the carrier failed it — nothing reached them

The fate row already prints `2 SMS · ` ahead of this, so the sentence is the
tail. `_DID_NOT_GO` is `{endpoint_suppressed, failed}` and you drew the first
one, so this is the only delivery word that can reach the human-voice fate slot
at all — the other six land on the `.prov` mono tier line, which is the machine
voice by your own drawing (L378) and stays raw.

**One thing to know before you rule.** Today this slot has a fallback tail at
`CaseRoom.tsx:228` — `"… · did not reach the channel"` — which is a
build-authored sentence living **outside** the map, on the surface, unmarked.
It is the second home R8 closed everywhere else and it survived here because
the fallback is not a map entry. Ratifying row 12 retires it; striking row 12
leaves it standing and I would then want your ruling on it separately.

⌁ ______________________________________________________________________

### 13–18 · the ledger headlines

> **13 · `notice.drafted`** — Notice drafted
>
> **14 · `notice.approved`** — Notice signed
>
> **15 · `impact.assessed`** — Audience assessed
>
> **16 · `notice.withdrawn`** — Notice withdrawn
>
> **17 · `restore_reach.resolved`** — A human says they reached them
>
> **18 · `redirect.deflection_sealed`** — Shown a better door

Thirteen, fourteen and fifteen are the only three literals ever *observed* on
the ledger surface. Sixteen, seventeen and eighteen have routed producers and
appear the moment a fold runs.

Seventeen is longer than your headline shape on purpose, and I would rather be
struck for the length than for the claim. The resolve act records a claim, not
a receipt — no wire proves a knock on a door — and a headline reading *Reached*
would be the console asserting a delivery nothing witnessed. If you want it
short, *Claimed reached* holds the same line in two words.

Eighteen keeps the same discipline: the overlay was **shown**. Nothing proves
the person read it or walked through the door.

⌁ ______________________________________________________________________

---

## §3 · THE READINGS — questions, not words

A reading is where the machine cannot discriminate and the drawing can. Two
are already recorded in §11-A35; this sheet adds two more, and they are
flagged rather than assumed.

**R-a · `notice.approved` → *Notice signed* (row 14).** The wire word is
`approved`. Every hand you drew on the act says **sign**: `Hold to sign & send`
(L71, L208, L268), `signs R. Okafor` (L71), `Awaiting signature` (L295). The
ledger headline is the human voice, so the question is whether your act's word
or the column's word belongs in it. I chose yours. Say if the column's is
right.

**R-b · `impact.assessed` → *Audience assessed* (row 15).** The literal is
sealed by `criteria/people.py::seal_assessment`, which decides **who is
affected** — an audience, in your own word (L397's `audline`, L403's *"you act
on the audience, not the person"*). *Impact assessed* is closer to the wire and
further from the drawing. I chose the drawing. Either is defensible; only one
is yours.

**Still open from §11-A35, unchanged and not re-argued here:** the
`report.received` → *Case opened* reading, the `notice.resolved` → *Notice
ended* reading, and the urgency question that rows 10–11 now put a
recommendation against.

---

## §4 · THE TWO SENTENCES ALREADY LIVE THAT ARE NOT YOURS

These two are **mapped**, not null — they were already build-authored prose in
`Escalations.tsx::why()` and R8 moved them into the lexicon and marked them
rather than re-authoring them. They render on the last inch **today**. They
have never been ratified, so under this sheet's law they are candidates like
any other, and they are the siblings row 1 has to sit beside.

| Word | Live sentence (mine) | ⌁ |
|---|---|---|
| `reason:endpoint_suppressed` | *their endpoint is suppressed, and they are still owed this notice on another handle — the obligation survives the suppression.* | S / R / ✓ |
| `reason:unreached_timeout` | *the channel window ran out and the machine could not confirm reaching them — the last inch is a human's to walk.* | S / R / ✓ |

If you strike either, the slot goes bare the way `channel_failed` is bare now
— which is the honest outcome and worth saying out loud before you decide.

---

## §5 · APPENDIX — the 80 that wait

*No slot, no sheet. Each line says why, so the whole queue is visible and the
reason is checkable rather than asserted. `98 null = 18 on the sheet + 80
here.`*

### A · 50 event literals with **no producer anywhere** — the vocabulary is minted, nothing writes it

*In `db/migrations/0002` (+0076/0079/0084/0094/0095) and in
`statespec/model.py:549-592`, but no `INSERT INTO spine.event_staging` in
`packages/` outside tests. A `REFINEMENT` entry is not a write. Three
(`degrade.entered`, `access.export_generated`, `appeal.opened`) exist only as
schema self-test rows in `db/apply_harness.py`.*

`access.audience_viewed` · `access.door_answered` · `access.export_generated` ·
`access.export_superseded` · `access.holder_registered` · `access.member_view` ·
`anchor.superseded` · `appeal.answered` · `appeal.opened` · `appeal.routed` ·
`assign.acknowledged` · `assign.assigned` · `assign.stale_escalated` ·
`card.merged` · `card.proof_finalized` · `card.reopened` ·
`card.reterminalized` · `claim.ratified` · `correction.reach_expired` ·
`degrade.entered` · `degrade.exited` · `delivery.post_gap_attested` ·
`delivery.reconciled_send` · `delivery.resent_on_ambiguity` ·
`delivery.suppressed_shadow` · `impact.danger_flagged` · `impact.expanded` ·
`notice.addition_dispatched` · `notice.clarify_sent` · `notice.corrected` ·
`notice.stale_escalated` · `notice.updated` ·
`protect.obligation_discharged` · `redirect.contact_attempted` ·
`redirect.handoff_confirmed` · `report.dispositioned` · `report.media_stored` ·
`report.stale_escalated` · `restore.performed` · `retention.clock_paused` ·
`retention.clock_resumed` · `retention.exit_accounting` ·
`retention.hold_lifted` · `retention.hold_placed` · `retention.shredded` ·
`verification.class_selected` · `verification.confirmed` ·
`verification.ride_back_sent` · `verification.sample_sent` ·
`verification.unobtainable`

### B · 22 event literals **staged by live organ code that has no wire to the console**

*Real producers with a `file:line`, behind an organ nothing routed calls — and
the ledger needs a `fold_staging` that nothing production calls either. These
are the words C2-1's living loop will hand the ledger; they get their sheet
when it lands.*

> **⚡ C2-1'S LIVING LOOP LANDED IN THIS TREE (ARC-δ), AND THE "WHY NOT
> TODAY" COLUMN BELOW IS NOW FALSE FOR THIRTEEN OF THESE TWENTY-TWO WORDS.**
> `packages/spine/worker.py` is a runnable process
> (`python3 -m packages.spine.worker`) whose beat calls
> `walk.understand_and_route` → `run_pipeline` → `assess_and_draft`,
> `run_send`, `release_deferred`, `expire_due_notices`,
> `open_restore_reach_tasks` and `fold_staging`; the confession got its two
> human routes. So the rows reading *"test-only"* · *"no production
> caller"* · *"no caller"* · *"no worker calls it"* · *"needs a delivery row
> only `run_send` creates"* now have one — for
> `understand.step_completed` · `understand.abstained` ·
> `understand.pipeline_completed` · `understand.pipeline_degraded` ·
> `route.resolved` · `route.exception` · `notice.expired` ·
> `notice.dispatched` · `delivery.state_changed` ·
> `delivery.endpoint_suppressed` · `delivery.release_refused` ·
> `delivery.page_fetched` · `restore_reach.opened`.
> **`impact.reassessed`, `notice.rejected` and the seven `workorder.*` words
> are UNCHANGED and still have no caller.** Nothing on this sheet needs
> re-deciding because of it — these words still have no sentence of yours,
> which is what the sheet is about — but the reachability column is the
> evidence for WHICH words an operator meets first, and it must not be read
> as still true. **The 13 above are now words a live campus can put on the
> ledger.***

> **⚡ ONE MORE ROW WENT FALSE AFTER THE NOTE ABOVE WAS WRITTEN:
> `notice.rejected` HAS A CALLER (measured 2026-08-19).** The ARC-δ note
> above lists it among the words that "are UNCHANGED and still have no
> caller", and the table row below reads *"`reject_notice` has no caller"*.
> Both were true when they were written (`c9f0232b`, 2026-08-14) and both
> stopped being true the next day: **D-078's refusal act landed at
> `9154f5d` on 2026-08-15**, and `reject_notice` is now called in
> production at `packages/spine/api/console_api.py:1067`, behind
> `POST /api/console/notices/{notice_id}/reject` — a named human's NO, in a
> live console seat. This appendix simply predates it.
>
> **NOTHING RATIFIED IS TOUCHED BY THIS NOTE, AND THAT IS DELIBERATE.** The
> sentences above and the row below are left standing verbatim — the same
> append-only discipline the ARC-δ note used, and the same discipline
> `notice.rejected`'s own act obeys. What is corrected here is the
> REACHABILITY COLUMN, which this appendix says of itself *"must not be read
> as still true"*; no decision on this sheet moves, because a word having a
> caller has never been what the sheet is about. `impact.reassessed` and the
> seven `workorder.*` words are re-measured at this tip and **are still
> without a caller** — `reassess_notice`'s only callers are witnesses
> (`test_reassess.py`, `test_confession.py`), and the `workorder` package is
> still imported by nothing under `api/`. That half of the sentence above
> holds. **The word is CALLER and not PRODUCER, deliberately:** this appendix
> is B, whose heading is *"staged by live organ code"* and whose second column
> gives every row a real `file:line` — appendix **A** is the one for words with
> *"no producer anywhere"*. Every word named here has always had a producer.
> What `notice.rejected` gained on 2026-08-15 is the wire.

| Literal | Producer | Why not today |
|---|---|---|
| `understand.step_completed` · `understand.abstained` | `understand/runs.py:236` | `walk.py::understand_and_route` is test-only |
| `understand.pipeline_completed` · `understand.pipeline_degraded` | `understand/pipeline.py:961` | same |
| `route.resolved` · `route.exception` | `route/apply.py:110` | same |
| `impact.reassessed` | `notify/reassess.py:221` | `reassess_notice` has no caller |
| `notice.expired` | `notify/lifecycle.py:66` → `:219` | `expire_notice`/`expire_due_notices` have no caller *(the **state** is row 7)* |
| `notice.rejected` | `notify/lifecycle.py:69` → `:219` | `reject_notice` has no caller *(the **state** is row 9)* |
| `notice.dispatched` | `notify/send.py:459` | inside `run_send`, no production caller |
| `delivery.state_changed` | `notify/send.py:213` | routed via the DLR webhook, but needs a delivery row only `run_send` creates |
| `delivery.endpoint_suppressed` | `notify/send.py:1197`, `:530`; `lifecycle.py:188` | same data block |
| `delivery.release_refused` | `notify/send.py:822` | `release_deferred` has no caller |
| `delivery.page_fetched` | `api/app.py:957` | routed at `GET /n/{token}`, same data block |
| `restore_reach.opened` | `notify/restore_reach.py:599` | `open_restore_reach_tasks` is worker-shaped; no worker calls it |
| `workorder.drafted` · `workorder.pushed` · `workorder.linked` · `workorder.sync_degraded` · `workorder.status_changed` · `workorder.closed` · `workorder.conflict_detected` | `workorder/store.py` (`:201`, `:246`, `:259`, `:272`, `:165`, `:586`, `:444`) | the whole package is not imported by `api/` |

### C · 6 delivery states with **no human-voice slot by your own drawing**

*They reach the ladder's `.prov` tier line, which L378 fills with machine words
(`confirmed · three agreeing reports · sealed e-99f2 ⛓`). Only
`_DID_NOT_GO = {endpoint_suppressed, failed}` reaches the fate row, and you
drew the first.*

`delivery:carrier_delivered` · `delivery:confirmed_read` · `delivery:dispatched`
· `delivery:outcome_ambiguous` · `delivery:queued` · `delivery:sending`

### D · 2 channels **the wire never plans**

*`notify/send.py:333` plans `["sms"] + (["email"] if email_adapter …)`. No live
path dispatches on either of these, so neither can reach `chan()`.*

`channel:in_app` · `channel:push`

---

## §6 · WHAT HAPPENS WHEN THIS SHEET RETURNS

1. Every **✓** and every **R** becomes a map entry in `web/src/console/lexicon.ts`
   carrying your cite `A35-RAT 2026-08-13`, and drops out of `BUILD_AUTHORED`.
2. Every **S** stays `null`. The surface keeps the machine's term and the row
   stays on §11-A35.
3. §11-A35's held list and the map's `null` keys are re-derived together —
   `test_console_lexicon.py` already holds them equal, so the register cannot
   quietly fall behind the code.
4. An axis-wide ruling (rows 10–11) is recorded as a ruling in the map's header
   beside the three deliberately-raw words, with the same shape of cite.
5. `npm run gate` + the python oracle go green or nothing lands.

**Nothing on this sheet is blocking.** Every one of the 18 renders honestly
today. What is blocked is the drawing being fully built: §5.7's ledger reads in
your voice for three literals out of 81, and in the machine's for the rest.
