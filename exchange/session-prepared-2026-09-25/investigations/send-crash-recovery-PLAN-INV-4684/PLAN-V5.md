*Saved by the orchestrator from investigator 4684 (send-crash plan v5)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 7 of 7 in that transcript.*

# PLAN v5: send-crash recovery (G-A10-a; rulings 130, 131, 151 and 154; serves AC-10, J-3.delivery and J-4). Investigator 4684, report-only.

This document replaces plan v4 and Errata 1. A maker reads only this document. Everything in it is anchored at r17, `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. The one change between `fc7782e3` and `d3c31be4` is a comment line in `web/src/console/Holds.test.tsx` (`git diff --stat`), so every `fc7782e3` anchor from v4 holds at `d3c31be4`. Door 4688 confirmed the same.

## What changed since v4 + Errata 1, and why

| # | Change | Where | Cause |
|---|---|---|---|
| 1 | The case room's Delivery panel renders nothing where it said "Nothing has been dispatched for this notice yet." for an ended confession. The test is a comparison hoisted above `return (`. | §1.11 | B1 (i); the hand's cure |
| 2 | On an ended confession, the kicker reads the raw `approved · send_ended` plus its urgency and "harm correction". It keys on a server flag computed with the same constant as the holds split. | §1.11 | B1 (i); A9 |
| 3 | A Holds audience slot held by an ended confession renders a third state: `obligation · send_ended`, no sentence, no act. It never renders the "standing"/"has not finished" sentences. | §1.11 | B1 (ii) |
| 4 | Nothing points at a withdraw that no screen offers. The new block's rows carry no meta sentence, the confession page draft drops "Withdraw … in the case room", and the field comments name the route and say it has no screen. The withdraw screen is a separate unit in the operator-screens family. | §1.8, §1.11, §7 U4 | B1 (iii); A8 |
| 5 | The web witnesses assert that each pending reading is absent for the ended confession, and that the true readings are still present, unchanged, for an ordinary approved notice. | §5.3 W-CR, W-H | B1 (iv) |
| 6 | §2's promise and §3 are restated to exactly what the build renders, including what it leaves unchanged (F1, F2). | §2, §3 | B1 (v) |
| 7 | The flag rides on the notices read's nested `Confession` object (`send_ended: bool`), which no bound file pins. Journey 1's pin is untouched and no re-binding is needed for it. | §1.11, §6 D18 | A1, the smaller path |
| 8 | No `?? []`. The Holds file's own ride-back pattern is used (`=== undefined \|\| Array.isArray`, `?.length`, `?.some`). | §1.11 | A2 |
| 9 | D3c computes the harmed set first under D1's locks, stages the ending with the count, then inserts and stages the openings. The count is kept. No runtime assertion is written, because it could never fail (A4's rule). | §1.5, §1.10 | A3 |
| 10 | `open_ended_send_tasks` uses a plain INSERT. The named-resolution check and `ON CONFLICT` are dropped as unreachable, and E7's σ on them is withdrawn. | §1.10, §5.3 | A4 |
| 11 | Every dead-letter candidate is isolated. Any non-connection error is recorded by outbox id and exception type, never its sentence, and the step continues. The count is `recovered.dead_letter_refused`. DL-4 gains a second candidate to witness this. | §1.2, §1.5, §5.3 DL-4 | A5; A12 |
| 12 | Every `send_ended` task opens `high_need = false`, stated with its cause. The question goes to the founder beside ruling 4's most-at-risk clause. | §1.10, §8 item 5 | A6 |
| 13 | The reopened-card question states both roads (the machine-ended confession; the apology that expired unsent, which opens no task) and which option reaches which. Road 2 is re-driven in my own container. | §1.13, §8 item 4 | A7 |
| 14 | The correlation is spelled in one constant, `SEND_ENDED_CONFESSION`. | §1.11 | A9 |
| 15 | Web fixtures go through the incumbent `unknown`-typed readers, so `tsc -b` is green at U1′'s tip without casts. | §5.2, §5.3 | A10 |
| 16 | The hand records PR-186's no-mark decision against PR-177 and PR-181, and the changed screens go into his weekly screenshot set. | §7 U3 | A11 |
| 17 | The witnesses say "in order, as a subsequence". The model witness's legs are renumbered so each σ names the leg it turns. The σ predictions are corrected. | §5.3 | A12 |
| 18 | Prose the ending makes false is corrected in the unit: the door's three sites plus four more. | §4.1 row 8 | A13 |
| 19 | **Journey 4, a bound file, carries four sentences this unit makes false** (`:58-67`). Under PR-187 they are corrected in the same landing, with ruling 123's re-binding. v4 had docketed them (D10), which PR-187 no longer allows. | §4.4, §7 | PR-187; found by me, missed by v4 and by the door |
| 20 | The canon digest line marks "three … thirty minutes" as ruling 72's provisional settings. | §4.2 | A14 |
| 21 | The ruling 147 mark is also on the Holds third-state row, not only on the new block (PR-177: "every later operator-screen change carries it"). | §1.11 | ruling 147; PR-177 |
| 22 | F1 is carried to the founder: the case room's confession line still renders his drawn sentence "The correction reaches the same audience through the same machinery." on an ended confession. | §3, §8 item 6 | found by me |
| 23 | E10 item 4 was re-driven in my own container, `spine-intake-test-pg-4684`. It gives the same result as the door's drive. | §1.13, Basis | re-run what I rest on |

## Read first: where the hand's decisions, the door and the bytes differ

1. **B1 (iv)'s "presence unchanged for an ordinary approved notice" cannot include "recalled in the case-room".**
   - That sentence (`Holds.tsx:505-509`) is false for every approved notice at r17. No web surface calls the withdraw: `git grep withdraw -- web/src` outside tests finds only comments (`CaseRoom.tsx:647`, `:927`; `Holds.tsx:183`) and two lexicon keys. This is the door's own B1(c) finding, re-run.
   - A witness that pins its presence would pin a falsehood. The Holds witness therefore asserts that phrase's **absence** for the ended confession and says nothing either way about it for the ordinary notice.
   - The incumbent `AudienceRow` "live" meta has the same defect for an ordinary `approved` notice: "end the notice below, and this row ends with it" (`Holds.tsx:451-454`), while `NoticeRow` offers an end act only at `notice_active` (`:489`, `:511-526`).
   - Both, and the `RESOLVABLE_NOTICE` comment (`:181-183`), are pre-existing and not made false by this unit. Their cure belongs to the withdraw screen's unit (§7 U4), which makes them true or removes them.
   - This unit corrects only the comment at `:181-183`, with a dated line. The two rendered sentences are wording on an operator screen (ruling 147), and they wait for that unit.
2. **B1 (i) "raw state, or nothing": v5 renders nothing in the Delivery panel.**
   - Rendering the raw word there would add a rendered element to `CaseRoom.tsx`. PR-186's basis for no mark on the case room is that the change "mints no sentence and adds no element". An added element would break that basis and owe ruling 147's mark, which tooth 4 refuses (`test_console_panel_sentences.py:1210`).
   - The raw word already renders one element above, in the same card's kicker.
3. **The raw word is `send_ended`, not the rail's `dead_letter`.**
   - `dead_letter` is also the state a recall leaves an item in (`lifecycle.py:585`, `complete_recalls`). Rendering it would call a machine-ended apology by the recall's word.
   - `send_ended` is the one word this unit mints for exactly this fact. The ledger renders it (`notice.send_ended`, raw), the escalations queue renders it (reason, raw) and the Holds block renders it.
   - It is one module constant in each file. If the hand prefers `dead_letter`, one line changes.
4. **The kicker reads `approved · send_ended · urgent · harm correction`, not `approved · dead_letter · harm correction`.** A confession is `urgent` by default (`confession.py:235`), and the kicker's urgency leg is unchanged (`CaseRoom.tsx:138`).
5. **F1 is not among the hand's five readings but is false of an ended confession.**
   - `ConfessionLine` renders "… The correction reaches the same audience through the same machinery." (`CaseRoom.tsx:349-355`; A44 `confession:sealed`, L410, his drawn words) for every confession, including one whose send the machine ended.
   - Making it conditional rewrites the ratified fragment tooth 4 matches (`test_console_panel_sentences.py:560-562`). That is his re-ratification, or a ruling-64 checker change. It is not a maker's cure.
   - Hiding the whole line would hide the true tie to the corrected event, which an operator needs in order to seal the new correction ruling 154 requires.
   - It goes to him (§8 item 6). Meanwhile it renders unchanged, it is named in §2 and §3, and it is in the screenshot set.
6. **A3's runtime assertion is not written.** With A4's cure (plain INSERT, no skip path), every opening either returns its row or raises and rolls back the whole candidate, the ending included. The count is exact by construction. An assertion no sabotage can reach is what A4 says to drop. The equality is witnessed end to end instead (DL-5′ (3) and (5)).
7. **Journey 4 (bound, `tools/stranger_sources.json:20`) is made false by this unit at `:58-67`** (item 19 above). This was my error in v4 §4.4 ("stays docketed (D10)"), which PR-187 forbids. The door's A13 list also missed it.
8. **An API-only residual.** A discharge attempted by API on the ended confession's slot is refused with "a notice is standing to them right now. RESOLVE THE NOTICE instead" (`protect.py:176-184`).
   - That is pre-existing for any approved notice, and no screen offers that act while the slot is held (§1.11).
   - Named, not changed.

Nothing else in the hand's decisions contradicts the bytes.

## Basis

- **Tips.**
  - Product: r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`. I read it in my own detached scratch worktree `S/4684/wt`, created and then removed; `git worktree list | grep -c 4684` → 0. I also read W2's object store (`git show d3c31be4:<path>`).
  - Records C: `83721028b`. That is where I read rulings 147, 154 and 159 (`exchange/RULINGS_2026-09-30.md:174-178`, `:246-251`, `:277-281`), PR-186 and PR-187 (`exchange/PRESUMED_RULINGS.md:1896-1913`), and door 4688's `RECHECK-V4-ERRATA-1-REPORT.md` (read whole).
  - Witnesses: `55a1000c` (parent `1be34465`).
- **Re-run by me, not taken from the door.**
  1. **The model** with both new edges, in memory: 7144 states · 30,620 transitions · 48 actions; `notice_send_ended_0` and `notice_send_ended_kept_0` fire 292 each; 0 invariant violations, 0 commutation violations, no dead action. This matches the door.
  2. **The canon cell** (door's `canon_cell.py`, run on my worktree):
     - the cell is 807 bytes, sha256 `10c4f7d03c509bc4bcaa2b5f90c8e2ba3642e7109fdd6d629431b78683f2ff2d`;
     - `ARCHITECTURE.md:997` is 70 bytes, sha256 `4cbbd4b206182db9898c50fe119a72a1a19dce9f5c1033a7bc17fb8ffe99a9bd`;
     - canon goes from 93 to 94 words, adding exactly `notice.send_ended`, and ends equal to the mirror ∪ {`notice.send_ended`};
     - the gloss holds no `)` and no `·`.
  3. **Tooth 4 and the lexicon fallback census** against v5's exact `CaseRoom.tsx` edits (`S/4684/tooth4_v5.py`). The edits are the constant, the type field, the kicker variant, the hoisted `ended` and the Delivery condition.
     - Strings added: `[]`. Strings removed: `[]`. Unratified strings after the edits: `[]`.
     - The fallback sites on `CaseRoom.tsx` equal the pinned set: `True`.
  4. **Import cycles**, module level, AST (`S/4684/imports_v5.py`).
     - None of the new edges is a cycle: notice_read→dispatch, holds→dispatch, dispatch→confession, dispatch→restore_reach, paging→dispatch, rail_read→dispatch.
     - With the two new dispatch edges added, dispatch reaches none of paging, holds, notice_read, rail_read or worker.
     - notice_read and holds already reach dispatch today.
  5. **E10 item 4, driven** (`S/4684/drive_e10_rerun.py`, a copy of the door's drive, in `spine-intake-test-pg-4684`, `SPINE_TEST_WORKER=4684`). The run printed `Ran 21 tests in 43.460s OK`. The subclass inherited the incumbent twenty `LivingLoop` tests, which passed at r17 as a side effect.
     - S3: the expired apology's item is `('pending', 0, 'approved', True)`, and the refusal reads EXPIRED.
     - S4: withdraw → 200, `recalled: 1`.
     - S5: re-confessing the same correction → 409, "has ALREADY been confessed".
     - S6: a second correction's confession flew and was resolved → 200.
     - S7: three beats, `returned 0`; base `reopened_for_correction`; holds `[(c1, one, 'awaiting_confession', 1)]`.
     - This is the same result as the door's drive.
- **Read at r17** (anchors are cited where used):
  - `CaseRoom.tsx`, `Holds.tsx` and both of their tests;
  - `notice_read.py`, `holds.py`, `confession.py` (`:172-192`, `:228-240`, `:1296-1372`, `:1436-1585`), `restore_reach.py` (`:200-226`, `:584-800`), `protect.py:140-232`;
  - `dispatch.py:154-215` and `:984-1004`, `escalation.py:34-44`, `reassess.py:74-82`, `model.py:612-660`, `lifecycle.py:126-160` and `:500-520`, `criteria/people.py:75-82` and `:1060-1070`;
  - `test_console_panel_sentences.py` (`:168-232`, `:530-562`, `:840-1000`, `:1053-1081`, `:1275-1312`), `test_console_lexicon.py:900-1040`, `test_console_design.py:196-240`, `test_console_holds.py:405-560`, `test_console_route_guard.py:120-175`, `test_console_notices.py:262-290`;
  - journey 1 (`:218-220`, `:565-590`), journey 3 (`:240-262`), journey 4 (`:45-75`), `test_living_loop.py:501-510` and `:2770-2800`, `tools/stranger_sources.json`, `db_util.py:20-33`;
  - the `worker.py` diff `1be34465..d3c31be4`.
- **Predicted, not run.** Every first red and σ outcome below is predicted from the tests' own comparisons. None is measured, except where item 1, 2, 3 or 5 above measured it.
- **Clock:** this segment ran 21:30 to 21:55 IST, 2026-09-30, read with `date`. The run was compacted and resumed once, and every load-bearing anchor was re-taken after the resume.
- **Effort:** my definition pins extra-high. I ran as defined.

---

## §0 What exists (at r17 `d3c31be4`)

**The send path (`notify/send.py`).**
- `run_send:522` runs, in order:
  - claim with `lease_seconds=60` (`:545-546`);
  - fence (`:547-548`);
  - payload read (`:552-555`);
  - three post-fence `ValueError`s (`:571`, `:588`, `:633`);
  - the dispatch transaction (`:650`), whose first statement is `UPDATE spine.notices SET state = 'dispatching' … AND state = 'approved'` (`:659-662`);
  - the only production row inserts (`:701`, `:713`);
  - `_drive_queued` (`:730`) and `_activate` (`:761`).
- Channels are `["sms"] + (["email"] if email_adapter is not None else [])` (`:598-599`).
- `_move:164` commits in its own transaction (`:214`), with compare-and-swap `AND state = %(expect)s` (`:225`).
- `_drive_queued:803` commits `queued→sending` before `seam.send` (`:1022`, `:1025`).
- `_activate:1049` runs `UPDATE … SET state = 'notice_active'` (`:1055`).
- `resume_send:1070` has no production caller.
- `release_deferred:1119` catches `EpochStale` only (`:1198`).
- `mark_ambiguous:1750`.
- A freeze mid-loop leaves rows `queued` under a `dispatching` notice (`:236-241`).

**The rail (`notify/dispatch.py`).**
- `_assert_connection_contract:154` refuses a connection that is not autocommit, is in a transaction, or is not `read committed` (`:154-215`). Every "separate, later statement" below relies on it.
- `current_epoch:244`:
  - expiry at `:262`, raised at `:345-352`;
  - not approved at `:353-361`;
  - live freeze at `:421-425`;
  - over-cap at `:436-441`;
  - the epoch's versions at `:442-452`.
- `verify_hold_epoch:455`, with its revocation leg at `:580-594`.
- `claim_for_send:704` calls `current_epoch` (`:722`) **before** `UPDATE spine.outbox SET state = 'claimed' … AND state = 'pending'` (`:725-730`).
- `proceed_to_wire:738`:
  - first statement at `:756`;
  - recompute and compare → `_release` (`:780-791`);
  - fence at `:833`;
  - lease leg at `:1023`;
  - rowcount 0 → `_release` (`:1026-1033`).
- `_release:1037` runs `attempt_count = attempt_count + 1` (`:1045-1048`).
- Header gaps: NO REAPER (`:53`) and NO DEAD-LETTER (`:61-76`).
- The re-touch note (`:984-1003`) says "an edge NO statespec Action carries" (`:993`).

**The worker (`worker.py`, r17).**
- Header bullets are at `:196-207`.
- `CARDS_PER_BEAT=10` (`:340`), `BEAT_SECONDS=30` (`:344`).
- `_arm_approved:732`, `_pending_items:829` (pending filter at `:842`).
- `_dispatch:847`: arm, drain, release, then the ride-back ask's send in its own catch, reported under `ride_back` only when non-zero.
- `RATIFIED_PER_BEAT=10` (`:900`), `_Partial:1232`.
- `beat:1694`: organ order is emergency_handoff, understanding, lifecycle, dispatch, last_inch, chain, terminal, ratified, workorder, stale, then page (only with a `window_at` seam, `:1836-1839`).
- `main` calls `run_forever` with no adapter.

**Approval and lifecycle.**
- `record_approval` (`compose.py:573`) admits `draft`/`pending_approval` only (`:748-759`). It always inserts a new `approvals` row (`:850-858`) and stages `notice.approved` (`:891-896`). `approvals` is insert-only.
- `reassess.py`'s machine compare-and-swap (`:326-331`) refuses confessions (`:68-84`).
- `lifecycle.py`:
  - `_ACTS` (`:126-160`);
  - `_SERVES = {notice_resolved, expired}` (`:165`), so a withdraw serves no slot;
  - `_REST_REASON` (`:516-519`);
  - `complete_recalls` (`:560`).
- `locking.lock_notice_parent` takes the card, then the notice, each `FOR NO KEY UPDATE`.
- Routes (`console_api.py`):
  - notices `:972`, holds `:1397`;
  - withdraw `:1617` (approved only, `:1636`), resolve `:1687`, approve `:1775`, reject `:1871`;
  - escalation resolve `:2128`.

**Pages (`paging.py`).**
- `sweep_pages:86`:
  - the contact read returns `unconfigured` before any sending arm (`:155-162`);
  - arm 3 runs at any hour (`:165-199`);
  - then the window gate, then arms 1–2.
- `_page:249` uses `ON CONFLICT ON CONSTRAINT page_one_per_subject DO NOTHING`.
- The subject CHECK was last defined in 0127 (`:1897-1899`).

**The last inch (`restore_reach.py`).**
- `UnclassifiablePerson(ValueError)` carries `notice_id` and `member_refs` (`:205-223`).
- `_high_need:584` refuses a trace with no `high_need` key, or a person the traces do not resolve (`:630-651`).
- The opener's per-row transaction (`:753-797`) has the notice lock, the named-resolution check, `INSERT … ON CONFLICT … DO NOTHING RETURNING task_id` and the `restore_reach.opened` staging. It is **the only production writer of `spine.restore_reach_tasks`** (`git grep "INSERT INTO spine.restore_reach_tasks"` outside tests and `db/apply_harness.py`).
- The reason CHECK was last defined in 0094: three words.

**The confession.**
- A named-harm Recipient carries no computed need: "declared/high_need/under_doubt stay False" (`confession.py:183-186`; `Recipient.high_need = False`, `people.py:79`). Traces write the key (`people.py:1067`).
- A confession is `urgent` by default (`:235`).
- It seats its own audience slot (`:516-521`).
- The double-arm guard (`:1321-1347`) refuses the same correction while any of its confessions is armed or not approved.
- `confession_reach:1436` reads the harmed set from the approval's bound snapshot through the mirror (`:1536-1566`). It returns `{notice_id, correction_event_id, harmed, unsigned_deliveries}` (`:1575-1580`).
- The only production confession writer passes `correction_event_id` (`:1366`, via `_authorize_under_the_lease:1168`). So in production every confession's notices-read `confession` object is non-null (`notice_read.py:425-430`).

**The corrections.**
- `correction_holds` holds a reopened card's return until a confession ends honestly (`correction.py:341-378`, `:406-408`).
- `never_sent` is its return-hold word (`:188-190`).
- It governs only `reopened_for_correction` (`holds.py:310-312`).

**The surfaces an ended confession meets.**
- **`CaseRoom.tsx` (ruled; `test_console_panel_sentences.py:137`).**
  - Types: `Confession` `:64-68`, `CardNotice` `:83-98`.
  - `Kicker` (`:134-145`): `parts = [sentence(\`notice_state:${n.state}\`) ?? n.state]` (`:137`), then urgency, then `harm correction`.
  - `Delivery` (`:217-…`) renders `<p className="nodeliv">Nothing has been dispatched for this notice yet.</p>` whenever `n.deliveries.length === 0` (`:236-240`; row `delivery:none`, `test_console_panel_sentences.py:535-536`).
  - `ConfessionLine` (`:336-356`).
  - Each notice is an `<article className="card casenote">` (`:919`).
  - Sign and Refuse render only for `draft`/`pending_approval` (`:374`, `:660`).
- **`Holds.tsx` (unruled, `:200-204` of the sentence test; no exact docket).**
  - Types: `NoticeHold` `:113-118`, `CardHolds` `:138-153` (`ride_back?` optional).
  - `RESOLVABLE_NOTICE = 'notice_active'` (`:184`).
  - `AudienceRow` (`:432-478`): the live kicker is "obligation · a notice is standing to these people"; the live meta is "a notice on this slot has not finished … end the notice below, and this row ends with it"; a not-live slot offers the discharge `ReleaseAct`.
  - `NoticeRow` (`:485-529`): kicker "notice · still in flight"; meta at `:505-509`.
  - Shape guard `:613-619`, `clear` `:643-650`, `live={data.in_flight.some(…)}` `:698-699`, in-flight block `:705-717`.
- **The notices read** (`notice_read.py`): `Confession` (`:161-173`, `extra="forbid"`), `_NOTICES` (`:294-306`, notices aliased `n`).
  - Journey 1 pins the top-level key set: `NOTICE = [...]` (`:218-220`), asserted as `sorted(draft) == NOTICE` (`:571`), bound at `stranger_sources.json:17`.
  - No test pins the `Confession` object's keys (grep).
  - The route is on the docketed-open list (`test_console_route_guard.py:162-168`).
- **The holds read** (`holds.py`): `NoticeHold` `:127`, `CardHolds` `:227-259`, and the in-flight query `:293-299` over unaliased `spine.notices`. No test pins its key set (grep).
- **Web witnesses.**
  - `Holds.test.tsx`: `holds()` `:45-62`, `CLEAR` `:64-66`, `withRead(body: unknown, …)` `:68-80`, the ride-back precedent `:501-517`.
  - `CaseRoom.test.tsx`: `approved()` `:25-72`, `withNotices(body: unknown, …)` `:85-97`.
- `web/tsconfig.json` includes `src`, tests included (`:14`); `build` is `tsc -b && vite build` (`package.json:8`).
- The console design guard reads every console source, tests and comments included, and treats text after a colon as a CSS value (`test_console_design.py:196-233`).

**The model, homes and canon.**
- The model's notice actions are at `model.py:612-660`.
- `TRANSITIONS.generated.md` reads "7144 · 30036 · 46".
- The lexicon header reads "118 keys · 26 · 92 `null`", with `event` 9 of 93 and "eighty-four".
- `DESIGN.md` §11-A20 is at `:914` and §11-A35 at `:930`.
- Canon's closed table is at `ARCHITECTURE.md:985-1075`, with the `notice.` cell at `:995-997`.

**What follows.**
- Three strands exist today with no crash at all:
  - a freeze mid-loop leaves a notice `dispatching` for ever;
  - a post-fence `ValueError` leaves the item `executed` with no rows;
  - an expired `dispatching` notice gets `delivery.release_refused` sealed every beat.
- A refused send is retried for ever.
- An ambiguous-only person has no task.
- An apology that expires unsent holds a reopened card for ever, and nobody is tasked for its people (driven, Basis item 5).

---

## §1 The design

Everything runs at the head of the existing `dispatch` organ. The unit adds:
- one migration (01NN);
- no new organ and no new table;
- one new literal (`notice.send_ended`);
- two reason words (`outcome_unknown`, `send_ended`);
- one page kind (`send_dead_letter`);
- no new call to a wire.

### 1.1 The boundaries of one send

| # | Committed by | If the process dies here | Next beat can tell? | Lawful act |
|---|---|---|---|---|
| B0 | approval route | notice `approved`, no item | yes | arm (exists) |
| B1 | `_arm_approved` | item `pending` | yes | drain (exists) |
| B2 | claim (`:725`, lease 60 s) | item `claimed` | yes, once the lease has passed | **reap → `pending`** |
| B3 | fence (`:833`) | item `executed`, notice `approved`, zero rows | yes | **reset → `pending`** under the item lock (§1.3) |
| B4 | dispatch transaction | notice `dispatching`, rows `queued` | yes | drive **and activate** |
| B5 | consent withheld | row suppressed or queued | yes | as B4 |
| B6 | `queued→sending` committed, wire not called | row `sending` | **no** | mark ambiguous after A; **never re-drive** |
| B7 | wire called, answer unrecorded | row `sending` | no | as B6 |
| B8 | answer recorded | the rest queued | yes | as B4 |
| B9 | due rows driven, not activated | `dispatching` | yes | activate |
| B10 | DLR webhook | outside the beat | — | none |

### 1.2 `_dispatch`, merged with the ride-back ask

```python
def _dispatch(conn, *, tenant_id, adapter, claimant, email_adapter=None):
    recovered, trouble = _recover_sends(conn, tenant_id=tenant_id)          # NEW, first
    armed = _arm_approved(conn, tenant_id=tenant_id)                         # unchanged
    dispatched, refused = [], []
    for outbox_id in _pending_items(conn, tenant_id=tenant_id): ...         # the drain, unchanged
    try:
        released = release_deferred(conn, tenant_id=tenant_id, adapter=adapter,
                                    email_adapter=email_adapter)
    except Exception as exc:              # pre-existing escape, now reported
        if conn.closed:
            raise
        released = []
        trouble.append(f"release: {type(exc).__name__}: {exc}")
    try:                                  # the pair's ask send, unchanged, last
        asks = ride_back.send_due(conn, tenant_id=tenant_id, adapter=adapter,
                                  claimant=claimant, limit=RATIFIED_PER_BEAT)
    except Exception as exc:  # noqa: BLE001
        asks = {"errors": [{"code": "send", "error": type(exc).__name__}]}
    report = {"recovered": recovered, "armed": armed, "dispatched": dispatched,
              "refused": refused, "released": released,
              **({"ride_back": asks} if asks else {})}
    if trouble:
        raise _Partial(report, "; ".join(trouble))
    return report
```

**`_recover_sends(conn, *, tenant_id) -> tuple[dict, list[str]]`** runs five steps, in order.
- Each step is wrapped. An exception escaping a step is recorded as `"<step>: TypeName: sentence"`, or re-raised when `conn.closed`. The later steps and the drain still run.
- The steps:
  1. `reap`: `dispatch.reap_stale_claims(conn, tenant_id=…, grace_seconds=STALE_CLAIM_GRACE_SECONDS)` (§1.3).
  2. `dead_letter`: `dl = dispatch.dead_letter_refused(conn, tenant_id=…)` (§1.5). Then:
     - `recovered["dead_lettered"] = dl["dead_lettered"]`;
     - `recovered["contended"] += dl["contended"]`;
     - `recovered["dead_letter_refused"] = len(dl["refused"])`;
     - `trouble += [f"dead_letter: {r}" for r in dl["refused"]]`.
  3. `rearm`: `_rearm_dead_letters(conn, tenant_id=…)` (§1.7).
  4. `sweep`: `send.mark_ambiguous(conn, tenant_id=…, older_than_seconds=SEND_AMBIGUOUS_AFTER_SECONDS, out=recovered)`. It gains `ORDER BY d.delivery_id` and a per-row `except EpochStale` (`out["contended"] += 1`), and still returns an `int`.
  5. `activate`: `send.activate_stranded(conn, tenant_id=…)`. It lists `dispatching` notices `ORDER BY notice_id` and calls `_activate`, which now returns `bool`.

**`recovered`: each count, as defined by what the code counts.**
- `claims`: items moved `claimed → pending`.
- `executed_strands`: items moved `executed → pending` under the item lock.
- `dead_lettered`: items this beat ended (§1.5).
- `dead_letter_refused`: candidates whose ending raised a non-connection error and was rolled back this beat (§1.5, A5).
- `rearmed`: dead items returned to the rail under a fresh approval.
- `ambiguous`: rows moved `sending → outcome_ambiguous`.
- `activated`: notices moved `dispatching → notice_active`.
- `contended`: candidates listed and not moved, because their compare-and-swap matched nothing or their lock was held and skipped. Summed across the steps.

Every decision reads the database's `now()`. A seal refusal inside `release_deferred` still stops later notices in that beat; this is pre-existing and said plainly.

### 1.3 The item lock: both sides skip a locked item

**The claimant.** A new first statement goes in `run_send`'s dispatch transaction, before `:659`:
```sql
SELECT o.outbox_id FROM spine.outbox o
 WHERE o.tenant_id = %s AND o.outbox_id = %s AND o.side_effect_type = 'notice.dispatch'
   AND o.state = 'executed' AND o.claimant = %s
 FOR UPDATE SKIP LOCKED
```
- If no row comes back, it raises `EpochStale` containing "returned to re-validation, or held by another process at this moment; this dispatch mints nothing".
- The transaction rolls back, and the drain lists the refusal.

**The reaper: `dispatch.reap_stale_claims(conn, *, tenant_id, grace_seconds) -> {"claims","executed_strands","contended"}`.** It starts with `_assert_connection_contract` and `assert_session_tenant`.
- **Statement 0** (autocommit):
  ```sql
  SELECT o.outbox_id, o.state FROM spine.outbox o
   WHERE o.tenant_id = %(t)s AND o.side_effect_type = 'notice.dispatch'
     AND ((o.state = 'claimed' AND o.lease_expires_at < now() - make_interval(secs => %(grace)s))
          OR (<_EXECUTED_STRAND>))
   ORDER BY o.outbox_id
  ```
- **A `claimed` candidate** gets one autocommit compare-and-swap:
  ```sql
  UPDATE spine.outbox SET state = 'pending', claimant = NULL, claimed_at = NULL,
         lease_expires_at = NULL, claimed_epoch = NULL, attempt_count = attempt_count + 1
   WHERE tenant_id = %(t)s AND outbox_id = %(o)s AND state = 'claimed'
     AND lease_expires_at < now() - make_interval(secs => %(grace)s)
  ```
  Rowcount 1 counts `claims`; 0 counts `contended`.
- **An `executed` candidate** gets its own `with conn.transaction():`
  - Statement 1: `SELECT 1 … WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s AND o.state = 'executed' FOR UPDATE SKIP LOCKED`. No row → `contended`.
  - Statement 2, a separate, later statement: `SELECT 1 … AND <_EXECUTED_STRAND>`. No row → `contended`.
  - Statement 3: the same SET, `WHERE … AND state = 'executed'`. Then `executed_strands += 1`.
- **`_EXECUTED_STRAND`**, one module constant:
  ```sql
  o.state = 'executed'
  AND o.lease_expires_at < now() - make_interval(secs => %(grace)s)
  AND EXISTS (SELECT 1 FROM spine.notices n
              WHERE n.tenant_id = o.tenant_id
                AND n.notice_id::text = o.payload_ref->>'notice_id'
                AND n.state = 'approved'
                AND (n.expiry IS NULL OR n.expiry > now())
                AND NOT EXISTS (SELECT 1 FROM spine.delivery_projections d
                                WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id)
                AND NOT (EXISTS (SELECT 1 FROM spine.approval_tokens t
                                 WHERE t.tenant_id = n.tenant_id AND t.approval_id = n.approval_id
                                   AND t.kind = 'case' AND t.revoked_at IS NOT NULL)
                         AND NOT EXISTS (SELECT 1 FROM spine.approval_tokens t
                                 WHERE t.tenant_id = n.tenant_id AND t.approval_id = n.approval_id
                                   AND t.kind = 'case' AND t.revoked_at IS NULL)))
  ```
  - It never contains `t.body` or `SELECT body` (`test_notice_templates.py:1782-1796`).
  - The legs declared subsumed, in the `:861` convention: the rows leg, statement 1's `o.state`, and σ-B1-2 (merging statements 1 and 2).

**Single-winner, case by case:**
- Reaper holds the item: the claimant skips and mints nothing.
- Claimant holds it: the reaper skips.
- Claimant commits between statements 0 and 1: statement 2's new snapshot spares the item.
- Two reapers: the second skips.
- A double race can strand a freshly fenced item until lease + grace. It is late once, never twice.

**The invariant:**
- no waiter on an `executed` item's lock;
- every other outbox-row wait is between single autocommit statements;
- an INSERT never waits on a row lock.

**Never-twice mechanisms:**
- the fence;
- the notice compare-and-swap with 0070's UNIQUE and the no-delete trigger;
- the row compare-and-swap (`:225`);
- 0089's edge list;
- the item lock.

**Named ceilings:**
- The claimant is a PID.
- A frozen claimant strands its item until its session ends. `contended` is the only signal, and `idle_in_transaction_session_timeout` is the founder's (E-26).

### 1.4 Counting

**Counted:** every write that returns the item to re-validation.
- (a) `dispatch.py::_release` (`:1037`), called at `:784`, `:787` and `:1027`, **except when the freeze or the cap moved since the claim**;
- (b) the reaper's two resets.

**Not counted:**
- every refusal inside `claim_for_send` (expiry, not-approved, a live freeze, over-cap, bad policy rows, the claim's compare-and-swap, and a due item, §1.7);
- a fence-window `_release` under `_HELD_SINCE_CLAIM`.

**`_release`'s SET** becomes `attempt_count = attempt_count + CASE WHEN <_HELD_SINCE_CLAIM> THEN 0 ELSE 1 END`, with:
```sql
(SELECT p.version::text FROM spine.send_policy p WHERE p.policy_key = 'global_send_freeze')
    IS DISTINCT FROM outbox.claimed_epoch->'freeze_state'->'global'->>'version'
OR COALESCE((SELECT f.version FROM spine.tenant_send_freeze f
             WHERE f.tenant_id = outbox.tenant_id), 0)::text
    IS DISTINCT FROM outbox.claimed_epoch->'freeze_state'->'tenant'->>'version'
OR (SELECT p.version::text FROM spine.send_policy p WHERE p.policy_key = 'blast_radius_cap')
    IS DISTINCT FROM outbox.claimed_epoch->'policy_cap'->>'version'
```
A freeze after the fence leaves rows `queued` under `dispatching`, which is never a strand. **So a freeze or a cap ends no send.**

### 1.5 The dead letter (ruling 130), both branches

**The mark.**
- `state = 'dead_letter'`, `dead_lettered_at = now()`.
- Plus a new column, `spine.outbox.dead_letter_approval_id uuid` (01NN), holding the approval the ending ended. It is null for a recall's dead letter.
- No FK. *ponytail: a composite FK is possible (0006:37-38) but moves `test_tenant_coherence`'s pin 53; add it if a second writer appears.*

**Due.** One constant, `_DEAD_LETTER_DUE`:
```sql
outbox.attempt_count >= %(n)s
AND EXISTS (SELECT 1 FROM spine.notices dn
              JOIN spine.approvals da ON da.tenant_id = dn.tenant_id
                                     AND da.approval_id = dn.approval_id
             WHERE dn.tenant_id = outbox.tenant_id
               AND dn.notice_id::text = outbox.payload_ref->>'notice_id'
               AND dn.state = 'approved'
               AND da.approved_at <= now() - make_interval(secs => %(age)s))
```
`n` = `REFUSED_AFTER_ATTEMPTS` and `age` = `DEAD_LETTER_MIN_AGE_SECONDS`. Both are read as module attributes at call time.

**`dispatch.dead_letter_refused(conn, *, tenant_id) -> {"dead_lettered": int, "contended": int, "refused": list[str]}`.** It starts with `_assert_connection_contract`, then `assert_session_tenant`.

- **D0** (autocommit):
  ```sql
  SELECT outbox_id::text, payload_ref->>'notice_id' FROM spine.outbox
   WHERE tenant_id = %(t)s AND side_effect_type = 'notice.dispatch' AND state = 'pending'
     AND <_DEAD_LETTER_DUE> ORDER BY outbox_id
  ```
- **Per candidate, isolated (A5):**
  ```python
  for item, notice_id in candidates:
      try:
          with conn.transaction(), conn.cursor() as cur:
              ...                                    # D1–D3 / D3c below
          out["dead_lettered"] += 1
      except _Contended:                             # module-private; raised to roll back
          out["contended"] += 1
      except Exception as exc:  # noqa: BLE001 — per candidate, the sweep's own rule (P2-2)
          if conn.closed:
              raise
          out["refused"].append(
              f"outbox {item}: {type(exc).__name__}"
              + (f" ({len(exc.member_refs)} person(s) the sealed traces cannot classify)"
                 if isinstance(exc, UnclassifiablePerson) else ""))
  ```
  - **The exception's sentence is never recorded.** `UnclassifiablePerson`'s message names member refs (`restore_reach.py:640-647`), and a database error's detail can carry row values (ruling C3-4's log law).
  - A refused candidate stays `pending` and due. The claim's belt (§1.7) keeps it off the wire, and it is loud every beat until the record is repaired.
  - Later candidates, ordinary sends included, are still ended.
- **D1:** `locked = lock_notice_parent(cur, tenant_id=…, notice_id=…)`, card then notice, `FOR NO KEY UPDATE`. A `LookupError` becomes `_Contended`.
- **D2, a separate, later statement, and THE statement that ends the item:**
  ```sql
  UPDATE spine.outbox SET state = 'dead_letter', dead_lettered_at = now(),
         dead_letter_approval_id = %(a)s
   WHERE tenant_id = %(t)s AND outbox_id = %(item)s AND state = 'pending'
     AND <_DEAD_LETTER_DUE>
  RETURNING attempt_count, dead_lettered_at
  ```
  - `a` is `locked.approval_id` (A). No row → `_Contended`.
  - Then `SELECT approved_at FROM spine.approvals WHERE tenant_id = %(t)s AND approval_id = %(a)s`, which is A's time, read under the lock.
- **The ending's payload**, both branches:
  - `notice_id`, `from_state: "approved"`, `to_state`, `ended_approval_id: A`, `outbox_id`;
  - `counted_failures` (D2's `attempt_count`), `approved_at`, `ended_at` (D2's `dead_lettered_at`);
  - `count_threshold: REFUSED_AFTER_ATTEMPTS`, `min_age_seconds: DEAD_LETTER_MIN_AGE_SECONDS`;
  - `_actor: {"type": "system_job", "ref": "notify.dispatch"}`.
- **D3, an ordinary notice** (`not locked.harm_correction`), in order:
  1. reassess's compare-and-swap text: `UPDATE spine.notices SET state = 'pending_approval', approval_id = NULL WHERE tenant_id = %s AND notice_id = %s AND state = 'approved' AND approval_id = %s`, with A. Rowcount ≠ 1 → raise (rolled back, recorded).
  2. `INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, 'notice.send_ended', %s)`, with `locked.card_id` and the payload above plus `to_state: "pending_approval"`. This is the atomicity law (`ARCHITECTURE.md:891-894`).
  3. `complete_protect(cur, tenant_id=…, card_id=locked.card_id)` (U11g, as `reassess.py:343`).
- **D3c, a confession** (`locked.harm_correction`), in order, in the same transaction (A3):
  1. `reach = confession_reach(conn, tenant_id=…, notice_id=notice_id)`; `members = sorted(reach["harmed"])`.
     - This is the set the named human signed, read from A's bound snapshot (`confession.py:1536-1566`), computed under D1's card and notice locks.
     - `confession_reach` uses `conn.cursor()` and opens no transaction of its own.
  2. Stage `notice.send_ended` with the payload above, plus:
     - `to_state: "approved"`;
     - `correction_event_id: reach["correction_event_id"]` (`null` only for a library-path confession, which has no production caller);
     - `last_inch_tasks: len(members)`.
  3. `restore_reach.open_ended_send_tasks(cur, tenant_id=…, notice_id=…, card_id=locked.card_id, member_refs=members)` (§1.10). Each insert is followed by its own `restore_reach.opened` staging.
  4. No compare-and-swap on the notice, and no `complete_protect`. The notice stays `approved` under A. The confession law is untouched (`reassess.py:68-84`; `confession.py:1321-1347`).
- **The count is exact by construction.** Every insert returns its row or raises (0091's partial unique index), and a raise rolls back the candidate, ending included. No runtime assertion is written, because none could fail (Read first 6).
- **The order is the chain's.** The fold orders by `created_at`, which one transaction shares, then `staging_seq` (`fold.py:255-279`; 0096). So the chain reads the ending, then the openings.
- **Where it runs.** After `reap`, before the sweep.
  - Its texts carry no hook text of the committed witnesses.
  - D2 carries `SET state = 'dead_letter'` and `%(age)s`; `complete_recalls`' text has only the first.
- **Locks.**
  - The order is card → notice → item → new task rows.
  - D1 may wait (§1.13). D2 waits only on a claim's single autocommit statement.
  - No cycle: every writer takes the card before the notice, and the sweep's opener and the human resolve lock the notice first (`restore_reach.py:757-760`).

### 1.6 The new literal, `notice.send_ended`, and its homes

**Spelling.**
- First choice: **`notice.send_ended`**. It is the founder's verb in ruling 130, it takes the `notice.` namespace, and it has 0002's shape.
- Second choice: `notice.dead_lettered`. It is canon's verb, but "dead letter" already names the recall's rail state and the quarantine's.
- Refused: `notice.updated` and `notice.withdrawn`.

**Homes (U2).**
1. **01NN:** `INSERT INTO spine.event_literals (literal, namespace, added_version, note) VALUES ('notice.send_ended', 'notice', '01NN-send-crash/v1', '<note>')`.
   - The note is the build's own. It names rulings 130 and 154, both branches, the payload keys, what `counted_failures` counts, that it is card-scoped, and actor `system_job`/`notify.dispatch`.
2. **`statespec/model.py`**, after `notice_withdraw_approved_{j}`:
   ```python
   add(Action(f"notice_send_ended_{j}",
              "ruling 130: approved → pending_approval — the MACHINE ends an approved "
              "send after the provisional count of counted failures over the "
              "provisional minimum age (notice.send_ended); the approval is SUPERSEDED "
              "(the runtime clears approval_id and the event names it) and the approval "
              "event STANDS; Q-19 F3's fresh gate is the only way back to approved. "
              "Disposal-shaped (_has, like withdraw_approved). The runtime takes it for "
              "an ORDINARY notice only: it refuses more than the model, never less",
              _has(j, Notice.APPROVED),
              (lambda j: lambda s: _notice_set(s, j, Notice.PENDING_APPROVAL))(j)))
   add(Action(f"notice_send_ended_kept_{j}",
              "rulings 130, 154: the MACHINE ends an approved CONFESSION's send; the notice "
              "stays approved (one correction is confessed once; its re-approval would bind a "
              "sibling's snapshot), a new correction is needed, and a named human is sent to "
              "each harmed person (restore_reach.opened, ruling 131). A self-loop, sealed "
              "notice.send_ended with to_state approved; the runtime takes it for a "
              "confession only and refuses more than the model, never less",
              _has(j, Notice.APPROVED),
              (lambda j: lambda s: s)(j)))
   ```
   - Plus `"notice.send_ended"` in `CLOSED_LITERALS`, with a comment naming 01NN and rulings 130, 151 and 154.
   - Plus `REFINEMENT` rows `"notice_send_ended_": ("notice.send_ended",)` and `"notice_send_ended_kept_": ("notice.send_ended",)`.
   - Self-loops are lawful here (`operator_ratify`, `model.py:809-821`). The shared literal follows `notice_withdraw_`'s precedent.
3. **`TRANSITIONS.generated.md`**, regenerated. **Measured in memory:** 7144 states · **30,620 transitions** · **48 actions**, each new edge firing 292, 0 invariant and 0 commutation violations, no dead action. The generator's printed numbers go in the commit.
4. **`store/fold.py`: nothing.** The one writer supplies `system_job`, so `test_human_act_actor` requires nothing: no module gains a `"human"` constant.
5. **`lexicon.ts`:** three `null` keys, `event:notice.send_ended`, `reason:outcome_unknown` and `reason:send_ended`, the reason keys in order among `:405-418`, each with its indent-2 note.
   - The header re-counts by its own rule to **121 keys · 26 with a sentence · 95 `null`**; `event` 9 of **94**; "eighty-four" → **eighty-five**; the reason axis **3 of 5**, with only `notice_state` total.
6. **`DESIGN.md`**, list and counts only (PR-118's bound; no parenthetical, no mark).
   - §11-A20: `TOTAL over 121 words`; `… 94 · … · \`restore_reach_tasks.reason\` 5, **126 in all**`; `it is 94 event literals and 126 words in all`; `95 still wait`.
   - §11-A35: "NINETY-FIVE …"; the clause "0127's three governed-handoff words, 0128's `verification.negative` and 01NN's `notice.send_ended`, `outcome_unknown` and `send_ended`."; `TOTAL over **121 words** (the six registries' 126, minus the five raw ones)`.
   - The list gains the three entries.
   - The maker re-derives every number from `test_console_lexicon`'s functions.
7. **Canon's cell:** its own `canon:` commit (§4.2).

**The chains against the model.**
- **Ordinary:** `notice.approved` (A), then **`notice.send_ended`** (`notice_send_ended_0`), then either:
  - `notice.approved` (B) and `notice.dispatched`; or
  - `notice.rejected`.
- **Confession:** `notice.approved` (A), then **`notice.send_ended`** (`to_state: approved`, `notice_send_ended_kept_0`), then `restore_reach.opened` × n, then `page.sent` (where configured), then human acts: `restore_reach.resolved` per person and `notice.withdrawn`.

### 1.7 A stale approval can never fly late

**The store's guard (01NN).**
```sql
CREATE FUNCTION spine.outbox_dead_letter_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.state = 'pending' AND NEW.attempt_count = 0
     AND NEW.claimant IS NULL AND NEW.claimed_epoch IS NULL
     AND NEW.tenant_id = OLD.tenant_id AND NEW.payload_ref = OLD.payload_ref
     AND NEW.side_effect_type = OLD.side_effect_type
     AND NEW.dead_lettered_at IS NOT DISTINCT FROM OLD.dead_lettered_at
     AND NEW.dead_letter_approval_id IS NOT DISTINCT FROM OLD.dead_letter_approval_id
     AND EXISTS (SELECT 1 FROM spine.notices n JOIN spine.approvals a
                   ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id
                  WHERE n.tenant_id = OLD.tenant_id
                    AND n.notice_id::text = OLD.payload_ref->>'notice_id'
                    AND n.state = 'approved' AND NOT n.harm_correction
                    AND a.approved_at > OLD.dead_lettered_at) THEN
    RETURN NEW;
  END IF;
  RAISE EXCEPTION 'outbox item %: a dead letter returns to the rail only under a fresh human approval of its ordinary notice (ruling 130)', OLD.outbox_id;
END $$;
CREATE TRIGGER outbox_dead_letter_guard BEFORE UPDATE ON spine.outbox
  FOR EACH ROW WHEN (OLD.state = 'dead_letter') EXECUTE FUNCTION spine.outbox_dead_letter_guard();
ALTER TABLE spine.outbox ENABLE ALWAYS TRIGGER outbox_dead_letter_guard;
```
It is `CREATE FUNCTION`, never `OR REPLACE`. Its legs are witnessed as one.

**What else refuses a dead item:**
- the claim takes `pending` only;
- `_pending_items`;
- the reaper takes `claimed`/`executed` only;
- `resume_send`/`release_deferred` take `dispatching`/`notice_active` only;
- 0097;
- `_arm_approved`'s `NOT EXISTS`;
- for an ordinary notice, D3 detached A, and `record_approval` always inserts a new approval.

**The belt.** `claim_for_send`'s UPDATE gains `AND NOT (<_DEAD_LETTER_DUE>)`.
- Its parameters are named: `%(t)s`, `%(item)s`, `%(claimant)s`, `%(lease)s`, `%(epoch)s`, `%(n)s`, `%(age)s`. Never `%(o)s` or `%(grace)s`.
- Its text still begins `UPDATE spine.outbox SET state = 'claimed'`.
- Its refusal keeps `was not pending` and adds `, or is due to be dead-lettered (ruling 130)`.

**A fresh human approval, with the existing machinery only.**
- The ordinary ended notice reads `pending_approval`.
- `POST /api/console/notices/{id}/approve` (`:1775`) and `record_approval` are unchanged.
- The re-arm, `worker._rearm_dead_letters`, is one statement the guard admits:
  ```sql
  UPDATE spine.outbox o SET state = 'pending', attempt_count = 0
    FROM spine.notices n JOIN spine.approvals a
           ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id
         JOIN spine.cards c ON c.tenant_id = n.tenant_id AND c.card_id = n.card_id
   WHERE o.tenant_id = %s AND n.tenant_id = %s
     AND o.side_effect_type = 'notice.dispatch' AND o.state = 'dead_letter'
     AND n.notice_id::text = o.payload_ref->>'notice_id'
     AND n.state = 'approved' AND NOT n.harm_correction
     AND c.base <> ALL(%s) AND a.approved_at > o.dead_lettered_at
  ```
- Or a human rejects it (`:1871`).

**A confession's lawful ends** are:
- a named human's withdraw, `POST /api/console/notices/{id}/withdraw` (`console_api.py:1617`). **This is a route with no screen at r17**; its screen is §7 U4.
- or a NEW correction and confession (ruling 154; the guard at `confession.py:1321-1347`).

No machine path re-arms a confession.

### 1.8 The page (ruling 130)

- **Subject.** 01NN re-states `pages_subject_kind_check` with 0127's four kinds byte-identical, and appends `'send_dead_letter'`.
- **Arm 4 in `sweep_pages`**, after arm 3 and above the window gate: it runs at any hour. Nominate:
  ```sql
  SELECT o.dead_letter_approval_id, n.card_id, n.notice_id, o.outbox_id, o.attempt_count,
         a.approved_at, o.dead_lettered_at, n.harm_correction
    FROM spine.outbox o
    JOIN spine.notices n ON n.tenant_id = o.tenant_id AND n.notice_id::text = o.payload_ref->>'notice_id'
    JOIN spine.approvals a ON a.tenant_id = o.tenant_id AND a.approval_id = o.dead_letter_approval_id
    LEFT JOIN spine.pages p ON p.tenant_id = o.tenant_id AND p.subject_kind = 'send_dead_letter'
                           AND p.subject_id = o.dead_letter_approval_id
   WHERE o.tenant_id = %s AND <DEAD_LETTER_AWAITING> AND p.page_id IS NULL
   ORDER BY o.dead_lettered_at, o.outbox_id
  ```
- **`DEAD_LETTER_AWAITING`**, one constant in `dispatch.py` over aliases `o` and `n`, imported by `paging.py`, `rail_read.py` and (through `SEND_ENDED_CONFESSION`) the two reads:
  ```sql
  o.side_effect_type = 'notice.dispatch' AND o.state = 'dead_letter'
  AND o.dead_letter_approval_id IS NOT NULL
  AND ((NOT n.harm_correction AND n.state = 'pending_approval' AND n.approval_id IS NULL)
       OR (n.harm_correction AND n.state = 'approved' AND n.approval_id = o.dead_letter_approval_id))
  ```
  Every user supplies the correlation `o.tenant_id = n.tenant_id AND o.payload_ref->>'notice_id' = n.notice_id::text` (A9).
- `_page(…, subject_kind='send_dead_letter', subject_id=<the ended approval>, card_id=<the notice's card>, extra={"class": "send_dead_lettered", "notice_id", "outbox_id", "attempt_count", "approved_at", "dead_lettered_at", "harm_correction"})`.
- `out["dead_letter_pages"]` is always present.
- **Who:** the campus's one on-call contact, on the seam.
- **Facts:** `page.sent` carries those keys plus paging's own. There is no member ref, endpoint, body or approver handle.
- **No contact:** `unconfigured` before arms 3–4, and the read shows `paged: false`.
- **No window seam:** the page organ never runs (`worker.py:1836-1839`), the same ceiling as arm 3.
- One page per ended approval (`page_one_per_subject`).
- Ruling 128 (coalescing) is for emergencies. Ruling 129 bears by analogy only.
- **As built, a page carries facts and the raw kind; it carries no sentence.** The draft words (§8 item 1) wait for his seating. So ruling 154's "the page tells the named human on call plainly that a new correction is needed" is met in facts (`harm_correction: true`, kind `send_dead_letter`) until he seats the words.

### 1.9 The unknown outcome (ruling 131)

- **The word:** `outcome_unknown` first, `outcome_ambiguous` second.
- **01NN** re-states `restore_reach_tasks_reason_check` by 0094's discipline:
  - the three arms byte-identical;
  - two arms appended, `outcome_unknown` (ruling 131) and `send_ended` (rulings 130 and 154), each commented;
  - the COMMENT names five facts;
  - the `CHECK (reason IN (…))` shape is kept.
- **The rule** (`restore_reach.py`):
  - `_TIMED_OUT` holds today's clock clause;
  - `_CLOSED = f"(d.state IN ('failed', 'outcome_ambiguous') OR {_TIMED_OUT})"`;
  - `derive_unreached` adds `bool_or(<_TIMED_OUT>)`;
  - the reason becomes `"channel_failed" if any_dead else ("unreached_timeout" if any_timed_out else "outcome_unknown")`.
- **When:** immediately, in the same beat (`last_inch` follows `dispatch`).
- It is idempotent by the existing machinery.
- It is closed by a named human (`:2128`).
- **`correction.py:471`** keeps its code. Its comment and the word's definition (`:197-199`) are corrected.

### 1.10 A human goes to each harmed person (rulings 131 and 154)

**`restore_reach.open_ended_send_tasks(cur, *, tenant_id, notice_id, card_id, member_refs) -> int`.**
- It runs inside the caller's transaction and opens none of its own:
  ```python
  high = _high_need(cur, tenant_id, notice_id, set(member_refs))
  for m in member_refs:                      # sorted by the caller
      cur.execute("INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id, member_ref, "
                  "reason, high_need) VALUES (%s,%s,%s,'send_ended',%s) RETURNING task_id",
                  (tenant_id, notice_id, m, m in high))
      (task_id,) = cur.fetchone()
      cur.execute("INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                  "VALUES (%s,%s,'restore_reach.opened',%s)",
                  (tenant_id, card_id, json.dumps({
                      "task_id": str(task_id), "notice_id": notice_id, "member_ref": m,
                      "reason": "send_ended", "high_need": m in high,
                      "_actor": {"type": "system_job", "ref": "notify.restore_reach"}})))
  return len(member_refs)
  ```
- **A plain INSERT; no named-resolution check and no `ON CONFLICT` (A4).**
  - The only other writer of the table is the sweep's opener (`:771-779`), which never reaches a notice with no delivery rows.
  - D0 lists `pending` only, and D2 moves the item out of `pending` in this same transaction, so this runs once per ended item.
  - A task that somehow pre-existed raises 0091's unique violation. That rolls back the candidate and is recorded (§1.5): loud, never a silent skip.
- **Who is tasked:** exactly `members`, the set the named human signed. `_high_need` walks the same snapshot through the same mirror join, so `ghosts` and `blind` are empty unless the record is broken; if it is, the refusal is isolated (§1.5).
- **Every such task opens `high_need = false` today (A6).** A named-harm inclusion carries no computed need (`confession.py:183-186`; `people.py:79`). Arm 3 therefore never pages for these people.
  - This is exactly how the sweep already classifies a SENT confession's people, so it is pre-existing and not new here.
  - The ending's own page (arm 4) goes to the on-call at any hour with `harm_correction: true`.
  - The question goes to the founder (§8 item 5).
- **The reason word.** First choice `send_ended`, second `ended_unsent`. `never_sent` is refused, because it is `correction.py`'s return-hold word (`:188-190`).
- **What the human sees.** `GET /api/console/escalations` lists each person under the unchanged kicker "unreached" (`Escalations.tsx:324`), with:
  - `reason: "send_ended"`, raw (`:343`);
  - `high_need: false`;
  - the harm-correction fragment (`escalation_read.py:205-214`);
  - `notice_state: "approved"`.

  They close it by the incumbent resolve on that screen (`Escalations.tsx:169`; `console_api.py:2128`), sealing `restore_reach.resolved` in their name.
- **No apology words reach anyone not entitled to them.**
  - The escalation row carries no body.
  - The page carries no person and no words.
  - The only read joining a person to the words is the gated export.
- **Only confessions are tasked.** An ordinary ended send returns to the approval gate, and its audience is reached by the fresh approval's send.

### 1.11 The reads and the surfaces

**One predicate for "an ended confession".** `dispatch.py`:
```python
#: rulings 130, 154 — an approved CONFESSION whose send the machine ended.
#: Over alias `n` (spine.notices); the correlation is spelled here once.
SEND_ENDED_CONFESSION = (
    "n.harm_correction AND n.state = 'approved' AND EXISTS ("
    "SELECT 1 FROM spine.outbox o WHERE o.tenant_id = n.tenant_id "
    "AND o.payload_ref->>'notice_id' = n.notice_id::text "
    f"AND {DEAD_LETTER_AWAITING})")
```

**`GET /api/console/rail`** (new, `console/rail_read.py::read_rail`, `extra="forbid"`, behind `require_operator`, on `/quarantine`'s shape). The three lists are unchanged from v4:
- `refused: [{outbox_id, notice_id, card_id, notice_state, rail_state, attempt_count, expired}]`: states `pending`/`claimed`/`executed`, notice `approved`, at the count or expired.
- `unknown: [{notice_id, card_id, notice_state, channel, count, since}]`.
- `dead_lettered: [{outbox_id, notice_id, card_id, notice_state, attempt_count, approval_id, approved_at, dead_lettered_at, paged}]` over `DEAD_LETTER_AWAITING`.

The docstring states the contract, and the read carries no `recipient_ref`, endpoint, `page_token` or receipt.

**The notices read (A1).**
- `_NOTICES` gains the column `(<SEND_ENDED_CONFESSION>) AS send_ended`.
- `Confession` gains `send_ended: bool`, documented: "the machine ended this apology's send (rulings 130, 154); it will not go out on its approval".
- The top-level `CardNotice` key set is unchanged, so journey 1's pin (`:218-220`, `:571`) stays green and is not re-bound.
- **Why this path over re-binding journey 1:**
  - the flag belongs only to confessions, and only confessions carry this object;
  - it is computed server-side with the holds split's own constant, so no client re-derives the predicate (A9's drift);
  - re-binding journey 1 would add a second ruling-123 re-binding (two doors, a register entry, a digest line) for a key its ordinary draft would carry as `null` for ever.
- The docketed-open entry for this route stays true: it adds an operational boolean, not notice content.

**The holds read.**
- The in-flight query becomes one statement over alias `n`: `SELECT n.notice_id, n.audience_idx, n.state, (<SEND_ENDED_CONFESSION>) FROM spine.notices n WHERE n.tenant_id = %s AND n.card_id = %s AND n.state = ANY(%s) ORDER BY n.created_at, n.notice_id`. It is split in Python into `in_flight` (flag false) and `send_ended` (flag true).
- **Both lists come from the same rows, so their union is exactly the store's in-flight clause by construction.** No hold is hidden.
- `CardHolds.send_ended: list[NoticeHold] = []`, with the field comment: "rulings 130, 154: an approved confession whose send the machine ended. It holds the card, because the store counts it in flight (0126; `protect.py`'s discharge CAS; `model.py:124`), and it will never fly on this approval. Released only by a named human's withdraw — a route, `POST /api/console/notices/{id}/withdraw`, with no screen yet." The docstring counts an eighth list.

**`CaseRoom.tsx` (ruled; no mark, no new element; PR-186).**
- A module constant: `const SEND_ENDED = 'send_ended'`, with a comment naming rulings 130/154 and the surfaces that render the same raw word.
- Type: `Confession` gains `send_ended?: boolean`.
- **Kicker:**
  ```tsx
  const ended = n.confession?.send_ended === true
  const parts = ended
    ? [n.state, SEND_ENDED]
    : [sentence(`notice_state:${n.state}`) ?? n.state]
  ```
  The rest is unchanged. It reads `approved · send_ended · urgent · harm correction`.
- **Delivery:** `const ended = n.confession?.send_ended === true` is hoisted beside `rungs`/`fates`, above `return (`. The ratified block's condition becomes `{n.deliveries.length === 0 && !ended && (`. For an ended confession nothing renders there; the kicker one element above carries the raw word.
- **Measured:** tooth 4 sees no added or removed string, nothing unratified, and the fallback census is unchanged (Basis item 3). The marker proximity tooth (`:1053`) is unaffected: the `delivery:none` marker still sits inside its block, beside its sentence.
- `ConfessionLine` is unchanged (F1, §8 item 6).

**`Holds.tsx` (unruled; each change carries the mark, ruling 147/PR-177).**
- A module constant `const SEND_ENDED = 'send_ended'`, beside `RESOLVABLE_NOTICE`.
- Type: `CardHolds` gains `send_ended?: NoticeHold[]`, with a comment: always served, optional only so an older read still types.
- Shape guard (`:613-619`) gains `&& (h.send_ended === undefined || Array.isArray(h.send_ended))`.
- `clear` (`:643-650`) gains `&& !data.send_ended?.length`. **No `??` anywhere (A2).**
- **`AudienceRow` gains the prop `ended: boolean`**, passed as `ended={data.send_ended?.some((n) => n.audience_idx === a.audience_idx) === true}`. Precedence: `live` first (an in-flight notice on the slot makes the standing sentences true of that notice), then `ended`. When `!live && ended`:
  - kicker `` `obligation · ${SEND_ENDED}` ``;
  - meta: `status ` and the mono status only, with no sentence;
  - **no act** (neither `ReleaseAct` nor `Unsigned`), because the store refuses a discharge while the confession is approved (`protect.py:147-157`);
  - `<p className="exportnote">DRAFT, not locked</p>` as the row's last child.

  The live and not-live branches are byte-unchanged.
- **A new block after the in-flight block:**
  ```tsx
  {data && data.send_ended && data.send_ended.length > 0 && (
    <div className="card esccard">
      <p className="exportnote">DRAFT, not locked</p>
      <div className="escwhat">{`${data.send_ended.length} · ${SEND_ENDED}`}</div>
      {data.send_ended.map((n) => <EndedRow key={n.notice_id} n={n} />)}
    </div>
  )}
  ```
  `EndedRow` renders the kicker `` `notice · ${SEND_ENDED}` ``, `escwho` `{n.state}`, and a meta of only the mono notice id. **It carries no sentence and no act, and points at no recall.**
- The `RESOLVABLE_NOTICE` comment (`:181-183`) gains a dated line: no screen offers the withdraw yet.
- It uses existing tokens only (`.console .exportnote`, `console-shell.css:251`; `.console .mono`, `console-tokens.css:338`). The Ledger control is the precedent (`Ledger.tsx:363`).

**Other reads, all in existing shapes:**
- `/dispatch` lists the page, with its kind raw.
- The ledger renders `notice.send_ended` raw.
- `/escalations` lists `send_ended` and `outcome_unknown` raw.
- The case room shows an ordinary ended notice as `pending_approval`, "awaiting signature", with Sign and Refuse, which is true.

**What holds the card, and what releases it.**
- **While the ended confession is approved:** the store's in-flight clause.
  - It is named `send_ended` on the holds read and the Holds block, and `approved · send_ended` in the case room.
  - Release: a named human's withdraw (route only; §7 U4), sealing `notice.withdrawn`.
- **Then, on an active card:** the confession's own slot stays `unserved`, because a withdraw is not in `_SERVES` (`lifecycle.py:165`). It holds the card by the discharge law.
  - Release: a named human's discharge, which the panel then offers, sealed with their reason.
  - Last-inch tasks gate no terminal. Every release is a named human's sealed act.
- **On a reopened card:** the old correction holds the return for ever (§1.13; §8 item 4).

### 1.12 Provisional numbers (ruling 72) and what the count counts

| Constant | Home | Value | Ratifying it means |
|---|---|---|---|
| `SEND_AMBIGUOUS_AFTER_SECONDS` | `worker.py` | 60 | a send silent 60 s is recorded unknown |
| `STALE_CLAIM_GRACE_SECONDS` | `worker.py` | 30 | a claim silent for lease + 30 s returns to re-validation |
| `REFUSED_AFTER_ATTEMPTS` | `dispatch.py` (`rail_read.py` imports it) | 3 | three counted failures end a send once its approval is old enough, and list it before then |
| `DEAD_LETTER_MIN_AGE_SECONDS` | `dispatch.py` | 1800 | an approval that could not fly for thirty minutes after three counted failures is stale |

- Each carries `# PROVISIONAL (ruling 72, SR-4)`.
- `exchange/PROVISIONAL_SETTINGS.md` is NOT FOUND at C `83721028b`. The hand creates it.
- **Register row, drafted:**
  > "3 — PROVISIONAL (ruling 72). Counts every write that returns a send to re-validation: a refusal at re-validation after the claim (`dispatch.py::_release`, unless the freeze or cap moved since the claim) and a claim a dead worker left behind (the reaper's two resets). What would change it: a ratified number, or his ruling to count re-validation refusals only."
- **Digest words, drafted:**
  > "A send is ended after three counted failures to put it on the wire over at least 1,800 s — both numbers provisional under your ruling 72; refusals at re-validation and claims a dead worker left behind both count."

### 1.13 Failure cases and ceilings

- **A worker dies mid-recovery:** each move is one statement or one row transaction.
- **Two workers:** single-winner per row, and counts sum.
- **The database refuses a step:** it is recorded, and the drain runs. **One candidate refuses:** it is recorded by id and type, and the others are still ended (A5).
- **A clock jump of lease + R or more** reaps live claims. The fence or the claimant's lock still refuses.
- **The lock-wait ceiling (E-26).** Nobody waits on the rail item. D1 can wait on any transaction holding the card or the notice, and so can `_move`, `_activate`, and the fold's `chain_state` lock. The cure is E-26's.
- **A2's hole:** a strand whose case token was revoked with none live rests unlisted. Nothing in production writes `revoked_at`.
- **An expired approval** (in production, only a confession) is refused at the claim, never counted and never ended. It is listed in `refused` (`expired: true`).
- **Double page after hours:** the stale sweep's draft arm escalates a re-touched ordinary notice by its SLA, 30 or 240 minutes (0115:144-145; 0118:22-29).
- **Carry-over:** a count carried across a reassess re-touch, which has no production caller, is named.
- **A burst of dead letters** pages once per ended approval.
- **The reopened card, driven twice (road 2), on two roads:**
  - **Road 1, this unit's:** an ended confession stays `approved` and never ends honestly. So its correction holds `awaiting_confession` for ever (`correction.py:341-378`, `:406-408`), and re-confessing it is refused (`confession.py:1321`). A human is tasked for each person (§1.10).
  - **Road 2, today's:** an apology that expired before any beat sent it is refused at the claim every beat (`('pending', 0, 'approved', True)`), never counted, never ended, never paged and **tasks nobody**.
    - A withdraw (200) does not release the correction.
    - A second correction's confession can fly and end honestly, and the card still stays `reopened_for_correction` with `[(c1, one, 'awaiting_confession', 1)]` (Basis item 5).
  - An active card is not affected (`holds.py:310-312`).
- **`LateDisposition.tsx`'s facts line** counts `in_flight` only (`test_console_panel_sentences.py:221`). It will say 0 notices in flight for a card held by an ended confession. That is true, and its "Clearing these is not readiness" stands. The surface is unlanded (PR-30).
- **API-only residual:** the discharge refusal's sentence (`protect.py:176-184`) on the ended confession's slot. No screen offers that act.

---

## §2 What the machine may not do, restated to what the build renders

- **Never sends twice.** It adds no wire call.
- **Never leaves `pending` over a dispatched notice. Never re-drives** a `sending` or ambiguous row.
- **Never re-arms,** except a dead ordinary notice under a fresh human approval, which the guard admits and nothing else.
- **Ends a named human's approved send only** after `REFUSED_AFTER_ATTEMPTS` counted failures AND `DEAD_LETTER_MIN_AGE_SECONDS` since the approval (both provisional). The ending is:
  - **sealed** as `notice.send_ended` for both branches, in the ending's own transaction;
  - **listed** on the rail read;
  - **paged** where a contact and a window seam exist, with facts only until he seats the words.

  The machine never undoes it.
- **Never counts a freeze or a cap.**
- **Never lets a stale approval fly:** a due item is not claimed, and a dead item leaves only under a fresh approval of its ordinary notice.
- **Never re-touches or re-arms a confession.** It seals the confession's ending (`to_state: approved`) and, in the same transaction, sends a named human to each harmed person (`restore_reach.opened`, reason `send_ended`, `high_need = false`).
- **An ended confession is not shown as a send still to come on the case room or the Holds panel:**
  - the case room's kicker reads `approved · send_ended · <urgency> · harm correction`, never "signed, not yet sent";
  - its Delivery panel omits "Nothing has been dispatched for this notice yet.";
  - the Holds panel lists it in its own marked block under `send_ended`, never "in flight" or "recalled in the case-room";
  - its audience slot reads `obligation · send_ended`, with no act, never "a notice is standing to these people" or "has not finished".
- **Two things are unchanged on those surfaces, and named:**
  - the case room's confession line still renders his drawn sentence "The correction reaches the same audience through the same machinery." (F1, his);
  - an API discharge refusal on its slot still says a notice is standing (no screen reaches it).
- **Points no one at an act no screen offers.** The withdraw that releases an ended apology's hold is named in the read's field comment, the plan and the digest as a route with no screen yet.
- **Mints four words:** the literal, two reason words and the page kind. It seals only `notice.send_ended`, `page.sent` and `restore_reach.opened`. Reaps and activations stay unsealed rail moves.
- **Never reads the beat's `now`,** never runs inside a caller's transaction (except `open_ended_send_tasks`, inside the ending's own), and serves no person-data.

## §3 What a person sees

- **Recipient.** B2/B3: once, late. B4/B5/B9: once, next beat. B6/B7: nothing more; an unknown person is reached by a human under `outcome_unknown`.
- **The harmed resident whose apology's send was ended.** Nothing is sent. A last-inch task opens at once under `send_ended`, and a named human reaches them and closes it in their name.
- **The on-call.**
  - A page (with a contact and a window seam) whose kind is raw, with facts including `harm_correction`. The draft words wait for seating.
  - They ack it by the existing route.
- **The operator.**
  - **An ordinary ended send** reads `pending_approval`, "awaiting signature", with Sign and Refuse. Its Delivery panel says "Nothing has been dispatched for this notice yet.", which is true.
  - **An ended confession, in the case room:**
    - the kicker `approved · send_ended · urgent · harm correction`;
    - no Delivery sentence;
    - the triad (who approved, when);
    - the confession line with its tie and his drawn sentence (F1);
    - no act.
  - **On the Holds panel:**
    - a block marked "DRAFT, not locked" headed `1 · send_ended`, with the row `notice · send_ended`, `approved` and the id;
    - the slot `obligation · send_ended`, marked, with no act;
    - never the calm sentence.
  - **After a withdraw** (route only): the block empties, and the slot offers the discharge.
  - **The case room also renders `outcome_ambiguous` raw. A stranded notice reads "live."**
- **Maintainer:**
  - `dispatch.recovered`, including `dead_letter_refused`;
  - step and candidate failures in `errors["dispatch"]`, carrying an id and a type, never a person.
- **Verifier:**
  - an ordinary notice's chain reads `notice.approved` (A), `notice.send_ended`, then the second approval or `notice.rejected`;
  - a confession's chain reads `notice.approved` (A), `notice.send_ended`, `restore_reach.opened` per person, and `page.sent` where configured, then the humans' acts.
- **Ruling 147 attaches to both components.** A design door that built neither judges both. `Holds.tsx` carries the mark on the new block and the new row state. `CaseRoom.tsx` carries none, by the hand's decision (PR-186), recorded against PR-177 and PR-181 (§7 U3). Both screens go into his weekly lock-or-strike screenshots (ruling 147).

---

## §4 The paths

### 4.1 What the builder changes (U2)

| # | Path | Change |
|---|---|---|
| 1 | `db/migrations/01NN_<name>.sql` (numbered at integration, after 0128) | `pages_subject_kind_check` + `'send_dead_letter'`; `restore_reach_tasks_reason_check` + `'outcome_unknown'`, `'send_ended'` and the COMMENT; `dead_letter_approval_id uuid` + COMMENT; the guard, trigger and `ENABLE ALWAYS`; the `notice.send_ended` literal row, whose note covers both branches |
| 2 | `notify/dispatch.py` | the two constants; `_HELD_SINCE_CLAIM` in `_release`; `_DEAD_LETTER_DUE`; `DEAD_LETTER_AWAITING`; `SEND_ENDED_CONFESSION`; `_EXECUTED_STRAND`; `reap_stale_claims`; `dead_letter_refused` (D0–D3, D3c, per-candidate isolation, `refused`); the imports of `confession_reach`, `open_ended_send_tasks` and `UnclassifiablePerson`; `claim_for_send`'s WHERE, named parameters and sentence; prose appended at `:53-76`, `:209`, `:555`, `:1049-1056` and **`:984-1003`** ("an edge NO statespec Action carries": the state edge `approved → pending_approval` is now carried by `notice_send_ended_{j}`, refined to `notice.send_ended`; reassess's re-touch is still refined by no action) |
| 3 | `notify/send.py` | the claimant lock; `mark_ambiguous(out=None)`; `_activate → bool`; `activate_stranded`; prose `:51`, `:79`; `resume_send`'s docstring |
| 4 | `worker.py` | the two constants; `_recover_sends`; `_rearm_dead_letters`; `_dispatch` as §1.2; prose `:196-207`, `:849-857` |
| 5 | `paging.py` | arm 4 with `harm_correction` in `extra`; `dead_letter_pages`; docstrings |
| 6 | `console/rail_read.py` (new) + `api/console_api.py` | the read and the `/rail` route |
| 7 | `notify/restore_reach.py` | `_TIMED_OUT`, `_CLOSED`, the aggregate and the reason; `open_ended_send_tasks`; appended prose (`:64-67`, `:98`, `_CLOSED`'s comment) |
| 8 | prose only, dated and appended in each file's convention | `notify/correction.py:197-199`/`:471`; `console/escalation_read.py:192-195` (five words); `console/dispatch_read.py:99-100`; `notify/lifecycle.py:577-581`, **`:132-135`** (pending_approval gains a non-test writer, `dispatch.py::dead_letter_refused`) and **`:505-515`** (a second road into `pending_approval`: the machine's ended send, whose item rests `dead_letter`, is not counted by `rest_holds`, and flies again only after a fresh signature re-arms it); **`protect.py:199-227`** (the writer inventory gains `dispatch.py`'s CAS; "That second edge has NO PRODUCTION CALLER today" becomes false for `approved → pending_approval`, which now has one, under the card lock `complete_protect` takes); **`escalation.py:38-42`** (`pending_approval`'s writers now include one with a production caller); **`notify/reassess.py:77-80`** (as row 2's note) |
| 9 | `statespec/model.py`, `TRANSITIONS.generated.md` | both actions, `CLOSED_LITERALS`, both `REFINEMENT` rows; **`notice_reject_{j}`'s source string (`:630-633`) gains a dated clause that `pending_approval` now has a second writer with a caller (ruling 130)**; regenerated (7144 · 30,620 · 48) |
| 10 | `web/src/console/lexicon.ts` | three `null` keys; header counts |
| 11 | `design/console/DESIGN.md` | §11-A20 and §11-A35, list and counts only |
| 12 | `tests/test_notify_dispatch.py` | docstring prose `:398` |
| 13 | `tests/test_migrations.py` | `ALLOWED_WEAKENINGS["01NN"] = ["DROP CONSTRAINT", "DROP CONSTRAINT"]` with its reason; `KNOWN_WIDENINGS` entries `("01NN", "spine.pages.subject_kind", "0127", ("send_dead_letter",))` and `("01NN", "spine.restore_reach_tasks.reason", "0094", ("outcome_unknown", "send_ended"))`; the ALWAYS anchor 106 → 107 at `:1355-1356`, `:1709-1711`, `:1726-1731`; RLS stays 64 |
| 14 | `db/apply_harness.py` | `probe_01NN_send_crash()` from `main`: `bogus_kind` refused and `send_dead_letter` lands; `seemed_quiet` refused, and both new reason words land on a real task row; a dead-letter move with no fresh approval is refused, naming the guard |
| 15 | `tests/test_governed_handoff.py` | `:3168`, `:3187` gain `'dead_letter_pages':0` |
| 16 | `ARCHITECTURE_MAP.md` | `python3 tools/archmap.py > ARCHITECTURE_MAP.md` |
| 17 | `console/notice_read.py` | `Confession.send_ended`; `_NOTICES`' column |
| 18 | `console/holds.py` | the one-statement split; `CardHolds.send_ended`; docstrings |
| 19 | `web/src/console/CaseRoom.tsx` | `SEND_ENDED`; the type; `Kicker`'s variant; `Delivery`'s hoisted `ended` and condition |
| 20 | `web/src/console/Holds.tsx` | `SEND_ENDED`; type, guard, `clear`; `AudienceRow`'s `ended` state with its mark; `EndedRow` and the marked block; the `:181-183` comment |
| 21 | `tests/test_journey_4_maintainer_recovers.py` | **its own commit after the build, words only (§4.4)** |
| 22 | `ARCHITECTURE.md` | **the `canon:` commit, last** (§4.2) |

**Unmoved, with reasons:**
- `test_schema_immutability`;
- `test_tenant_coherence` (no FK; 53);
- `test_access_matrix`;
- `test_store_hold_upgrade`;
- `test_statespec`'s incumbent tests;
- `test_restore_reach`;
- `test_paging`/`test_walked_reach` (per-key asserts);
- `test_notify_dispatch.py:388`;
- journey 4's assertions (claim-time freeze; its stalled release counts 1; its approval is seconds old);
- `test_verification.py:2814`;
- `test_console_panel_sentences` (measured, §1.11);
- `test_console_lexicon`'s fallback census (measured);
- `test_console_route_guard`;
- `test_console_notices`/`test_console_holds` (no key pins).

### 4.2 The canon commit (ruling 151)

- It replaces one line, `ARCHITECTURE.md:997`: 70 bytes, sha256 `4cbbd4b206182db9898c50fe119a72a1a19dce9f5c1033a7bc17fb8ffe99a9bd` (re-hashed at r17).
- Subject: `canon: notice.send_ended — the machine's ended send enters the closed table (the founder's rulings 130 and 154; his ruling 151)`.
- The replacement is **807 bytes** with its newline, **sha256 `10c4f7d03c509bc4bcaa2b5f90c8e2ba3642e7109fdd6d629431b78683f2ff2d`** (re-run):
  ```
  resolved · clarify_sent · stale_escalated · addition_dispatched ·
  send_ended
  *(minted in 0129 — the founder's rulings 130 and 154 of 2026-09-30, the
  cell enacted under his ruling 151: after a provisional count of counted
  failures to put an approved notice's send on the wire, over at least a
  provisional minimum age since its approval, the machine ends that send.
  An ordinary notice returns from approved to pending_approval for a fresh
  human approval; a confession, confessed once by law, stays approved, a
  new correction is needed, and a named human is sent to each harmed
  person. Sealed in the same transaction as the ending. Card-scoped, the
  notice's own card; the payload names the ended approval, the counted
  failures and their span; actor the system_job notify.dispatch, never a
  human act)* ·
  ```
- **Parse (re-run):** 93 → 94 words, adding exactly `notice.send_ended`; equal to the store after 01NN; no `)` and no `·` in the gloss.
- If integration numbers the migration other than 0129, the builder re-computes the bytes and the digest.
- Canon enumerates no reason word and no page kind (grep), so those two get no cell.
- **Digest lines, drafted (A14):**
  > "New word in canon's closed table: `notice.send_ended` — the machine ended an approved notice's send after three counted failures to go out over at least thirty minutes (both numbers provisional under your ruling 72); an ordinary notice waits for a fresh signature, and an apology stays signed but dead, needs a new correction, and a named human is sent to each person it was for. Rulings 130 and 154; enacted under 151; strike it and it is renamed by one migration."

  > "`outcome_unknown` — the last-inch reason for a person nobody can say was reached; ruling 131; its sentence waits for you."

  > "`send_ended` — the last-inch reason for a person whose apology's send was ended before it left; rulings 130 and 154; its sentence waits for you."

  > "`send_dead_letter` — the page kind for an ended send; ruling 130."

  > "The withdraw that releases an ended apology's hold is a route with no screen yet; its screen is a unit in the operator-screens family (ruling 147)."
- **With the cell in the unit, `test_assignment_words` is green at the unit's tip.**

### 4.3 Journey 3 (ruling 131, then ruling 123)

- **The assertions** (witness maker, U1′):
  - `:349`: `opened` 2 → 3;
  - `:355-359`: the list gains `(TAM, "outcome_unknown", False)` after Nadia, and the message is re-worded;
  - `:370`: gains Tam.
- **The prose**, struck and appended by the file's convention: `:39`, `:46-50`, `:78-81`, `:82-85`, `:127-129`.
- **Re-binding (U3):** `stranger_sources.json:19`, under ruling 123's six conditions, in order:
  1. the refusal recorded first;
  2. an ordinary door;
  3. a second door on the digest and on no weakening;
  4. the register entry;
  5. `git revert` as the path back;
  6. the digest line.

### 4.4 Journey 4: the words this unit makes false (PR-187)

- **The file.** `test_journey_4_maintainer_recovers.py` is bound (`stranger_sources.json:20`, `0856af7b…`). Its gap list says, at r17:
  - `:58-59` a dead claimant's item "stays `claimed` forever — `dispatch.py`'s NO REAPER";
  - `:60-61` "`resume_send` and `mark_ambiguous` have no production caller";
  - `:62-65` "an ordinary person whose only row is ambiguous gets no last-inch task";
  - `:66-67` "no dead-letter and no retry ceiling".

  This unit makes the first, the `mark_ambiguous` half of the second, the last clause of the third, and the fourth false.
- **Under PR-187:** a words-only, dated correction in the same landing, as its own commit after the build. Each clause is struck and appended in the file's own convention with what is now true:
  - the reaper returns it after lease + a provisional 30 s, counted;
  - `mark_ambiguous` is run by the worker's recovery step; `resume_send` still has no production caller; a stranded `dispatching` notice is activated;
  - `outcome_ambiguous` is still terminal and `delivery.resent_on_ambiguity` still has no producer, but the person now gets a last-inch task under `outcome_unknown` (ruling 131);
  - a repeatedly refused send is ended after the provisional count over the provisional minimum age, sealed, listed and paged (ruling 130).

  It also notes that journey 4 does not walk these, and that `test_send_deferral.SendCrashRecovery` does.
- **No assertion moves.**
- **Re-binding (U3):** line 20, under ruling 123's six conditions, beside journey 3's.
- **My search** of the other bound files (journeys 1, 2 and 5, `test_living_loop`, `test_capability_ledger`, `test_third_party_verifier`) for sentences about reapers, dead letters, `mark_ambiguous`, `resume_send`, the last inch, ambiguity and flight found nothing else this unit makes false. That is a grep, not a reading of every sentence, and the ordinary door re-checks it.

### 4.5 Bound and sealed

- **Sealed:** none touched.
- **Bound:** journeys 3 and 4 change and are re-bound by the hand. Journey 1 is untouched (A1). `test_living_loop` is imported only.
- **Prose that must survive every rewrite:**
  - a send is ended only after the count AND the age, visibly and sealed;
  - a freeze or a cap is never counted;
  - a dead letter returns to the rail only under a fresh human approval of its ordinary notice;
  - the machine never re-touches or re-arms a confession, and sends a human to each person its ended apology was for;
  - an ended confession is not shown as a send still to come;
  - an unknown outcome is tasked under its own word and never re-sent;
  - nobody waits on the rail item.

---

## §5 The witnesses

Unless stated, every id is `packages.spine.tests.test_send_deferral.SendCrashRecovery.<name>`.

### 5.1 The ten committed at `55a1000c`: each carries to r17 unchanged, re-cut by cherry-pick; none is replaced

**Why they carry.**
- `55a1000c` adds only `test_send_deferral.py` (+1455).
- That file is byte-identical at `1be34465` and `d3c31be4` (`git diff --stat` prints nothing).
- `1be34465` is not an ancestor of r17 (`merge-base --is-ancestor` → 1), so the ten are re-cut by `git cherry-pick 55a1000c` onto r17.
- The borrowed race helpers `CutCCursor`, `cutc_watch` and `_until` are byte-identical at both commits (`test_governed_handoff_races.py:283-345`, `:736-760`, hashed: `20c0188b…` at both).
- `worker.py` changed between them only by the ride-back ask's housekeeping, send and window's end, each reported under `ride_back` or `closed` only when non-zero.
- **Every first red is to be re-taken on r17 by the witness maker. I ran none of them.**

| Test (line at `55a1000c`) | Failure mode | First red (4702, `1be34465`) | σ | At r17 under v5 |
|---|---|---|---|---|
| `test_A5_a_FAILING_RECOVERY_STEP_leaves_the_DRAIN_running` (`:885`) | a recovery step's failure stops sends | `'reap: RuntimeError: fictional fault' not found in ''` | let a step's exception escape `_recover_sends` | **carries.** v5 keeps the step-level form `"<step>: TypeName: sentence"`; the per-candidate form is used only inside `dead_letter` |
| `test_I_2_TWO_WORKERS_sweep_ONE_ROW_once` (`:931`) | a second worker's sweep fails or seals twice | `0 != 1` | drop `mark_ambiguous`'s per-row `except EpochStale` | carries |
| `test_I_B1a_a_STALE_CLAIMANT_woken_after_a_RESET_MINTS_NOTHING` (`:1029`) | a claimant past its fence dispatches over `pending` | `(1) Y never reached a claim` | delete the claimant's lock | carries (statement texts unchanged) |
| `test_I_B1b_the_REAPER_never_WAITS_and_never_RESETS_a_HELD_item` (`:1106`) | a reset over a held claimant; the beat waits | `0 not greater than or equal to 1` | drop `SKIP LOCKED` from statement 1 | carries |
| `test_I_B1c_STATEMENT_2_spares_a_DISPATCHED_notice` (`:1186`) | a commit between statements 0 and 1 | `(1) Y never listed the item…` | σ-B1-3, drop statement 2 | carries |
| `test_I_B1d_the_CLAIMANT_never_WAITS` (`:1260`) | a claimant waits on the reaper | `(1) Y never reached its statement 2…` | drop the claimant's `SKIP LOCKED` | carries |
| `test_I_B2_the_GUARD_spares_EVERY_PAST_SEND` (`:1348`) | the reset takes an item it must spare | `{} != {…}` | one per leg | carries (`_EXECUTED_STRAND` unchanged) |
| `test_I_R_the_READ_shows_what_only_a_HUMAN_can_end` (`:1480`) | a retried or expired send is shown nowhere | `('executed', 0) != ('executed', 1)` | drop `executed`; the expiry arm; `n.state='approved'` | carries (the rail read's `refused` is unchanged; its approvals are seconds old, so nothing is due) |
| `test_W1_a_SEND_CRASH_recovered_ONCE_and_a_STRANGER_verifies_it` (`:1605`) | stranded `dispatching`; a `sending` row never honest; re-send; the unknown not shown | `'dispatching' != 'notice_active'` | remove the `activate_stranded` call | carries (no `window_at`, so arm 4 never runs; no candidate is due; `errors == {}` holds) |
| `test_the_DEAD_CLAIMANT_and_the_POST_FENCE_STRAND_are_each_SENT_ONCE_I_1` (`:1713`) | a dead claim stays claimed; a strand stays executed | `[] != [('loop-okafor', …)]` | remove the reaper's claimed arm | carries |

**What the witness maker adds for the confession branch** (§5.3):
- DL-5′, which replaces v4's DL-5;
- the model witness's kept-edge legs (6)–(9);
- the two web witnesses W-CR and W-H;
- also, not confession-specific: DL-4's second candidate (A5), and the "as a subsequence" wording in DL-1, DL-2 and DL-5′.

### 5.2 Rules binding every witness

- **Connections:** `os.environ["SPINE_DATABASE_URL"]`, `loop.T1`, `worker._connect` and `races.cutc_watch` only (`test_suite_integrity.py:320-342`).
- **Before the build, nothing ERRORS:**
  - no new name is imported;
  - new keys are read by `.get(…, {})`;
  - new constants are patched with `mock.patch.object(dispatch, name, value, create=True)`;
  - new functions are reached only through beats or routes.
- **Ageing:** leases by SQL. The minimum age is patched, never written.
- **Threads:** daemons, with bounded joins registered before release.
- **Preconditions and cleanup:** QUIET first; `_end_own` last.
- **Order:** every new witness sorts before `test_the_…`.
- **Apparatus changes** (no committed assertion moves):
  - QUIET gains "a dead letter awaiting a human";
  - `_end_own` gains `pending_approval` → reject;
  - new constants:
    - `RAIL_DEAD`;
    - `PAGE_FACTS`: §1.8's `extra` keys plus paging's own, `_actor` aside;
    - `SEND_ENDED_KEYS`: `{notice_id, from_state, to_state, ended_approval_id, outbox_id, counted_failures, approved_at, ended_at, count_threshold, min_age_seconds}`;
    - `SEND_ENDED_CONFESSION_KEYS`: `SEND_ENDED_KEYS | {correction_event_id, last_inch_tasks}`;
    - `DL_END = "SET state = 'dead_letter'"`, `AGE = "%(age)s"`, `WIRE_ENTRY`.
- **Web witnesses (A10):**
  - every fixture that carries a field the build adds (`confession.send_ended`, `send_ended`) is passed through the incumbent readers typed `unknown`: `withNotices(body: unknown)` (`CaseRoom.test.tsx:85`) and `withRead(body: unknown, status, seat)` (`Holds.test.tsx:68`);
  - those bodies are built from the typed helpers by spread, as the ride-back case does (`Holds.test.tsx:501-517`);
  - no typed helper (`notices()`, `holds()`, `mockWire()`) receives a fresh literal carrying the new field;
  - so `tsc -b` is green at U1′'s tip and after U2, with no cast.
- **The design guard reads test comments** (`test_console_design.py:196-233`). No console test file may write a CSS colour word (for example the word for the failing colour) as an unquoted word after a colon, a `#` followed by 3–8 hex digits, or `color(`. Write "fails", never the colour.

### 5.3 New witnesses (U1′)

**Two shared constructions.**
- **Refused at the fence:** `_approved_notice(text)`, then `_newer_snapshot(card)`.
- **A stall cycle:** first assert `worker._arm_approved(...) == 1` (or the confession route's arming). Then, per cycle: `claim_for_send(…, claimant="fictional-stalled", lease_seconds=600)`, `_age_lease`, and `assertRaises(EpochStale): proceed_to_wire(…)`, counting +1.

**`test_DL_1_a_send_REFUSED_past_its_COUNT_is_ENDED_SEALED_SHOWN_PAGED_and_a_STRANGER_verifies_it`**
- **Failure modes:** retried for ever; ended before its count; ended silently; person-data in the page or the event.
- **Construction:**
  - refused at the fence;
  - `sign, ca, ca_path = self._authority()`;
  - M patched to 0;
  - assert that no on-call contact exists, then insert `fictional-oncall-dl` (deleted in cleanup);
  - A read by SQL;
  - beats b1–b5 with `window_at=lambda _: "business_hours"`;
  - a human rejects after b4.
- **Assertions:**
  1. `('pending', 1)` then `('pending', 2)` (holds on base);
  2. `('pending', 3)`;
  3. **after b4, `('dead_letter', 3)`**;
  4. every wire is empty;
  5. the notice reads `('pending_approval', None)`, and A's row stands;
  6. b4: `recovered.dead_lettered == 1`, `page.dead_letter_pages == 1`; b5: 0; no `dispatch`/`page` error;
  7. exactly one `spine.pages` row `WHERE subject_kind = 'send_dead_letter'`, with `(A, card)`;
  8. the read's `dead_lettered` holds exactly this entry, `refused` omits it, and the JSON carries no `loop-`, `+1555015` or `@example.edu`;
  9. reject → 200, and the read omits it;
  10. `_one_authority(sign)`; `_skeptic` is GREEN; this notice's literals, **in order, as a subsequence**, are `notice.approved`, `notice.send_ended`, `notice.rejected`; the `send_ended` payload's keys equal `SEND_ENDED_KEYS`, with `ended_approval_id` A, `to_state` `pending_approval`, `counted_failures` 3 and no person marks; exactly one `page.sent` for A has `PAGE_FACTS` and `harm_correction: false`.
- **First red (predicted):** (3), `('pending', 4) != ('dead_letter', 3)`. A FAIL.
- **σs:**
  - delete the call → (3);
  - drop the count leg → (1);
  - skip D3's compare-and-swap → (5);
  - drop D3's staging → (10);
  - delete arm 4 → (6);
  - delete the `dead_lettered` query → (8).
- About 18 s.

**`test_DL_2_a_DEAD_LETTER_flies_by_NO_PATH_until_a_FRESH_APPROVAL_and_then_ONCE`**
- As v4.
- (10) reads "in order, as a subsequence": `notice.approved` (A), `notice.send_ended`, `notice.approved` (≠ A), `notice.dispatched`, with the payload keys `SEND_ENDED_KEYS`.
- **First red:** (1), `('executed', 3)`.
- **σs:**
  - drop `CREATE TRIGGER` → (6);
  - delete `rearm` → (8);
  - skip D3 → (7).
- About 15 s.

**`test_DL_3_the_MINIMUM_AGE_holds_a_send_back_from_its_end`**
- As v4.
- **First red:** (2).
- **σ:** drop the age leg → (1).
- About 6 s.

**`test_DL_4_a_DUE_send_is_never_CLAIMED_while_its_ending_FAILS_and_ONE_failure_stops_NO_OTHER`** (extended for A5)
- **Failure modes:**
  - between the count and the ending, the stale approval flies;
  - one candidate's failure stops every later candidate, ordinary sends included.
- **Construction:**
  - two notices, K1 and K2, each armed with three stall cycles;
  - M patched to 0;
  - one beat on `self._watch(before_statement=…)`, whose hook raises `RuntimeError("fictional fault")` **once**, on the first text containing both `DL_END` and `AGE`;
  - `worker.beat(conn, tenant_id=loop.T1, adapter=w, claimant="fictional-dl4", now=loop.NOW)`.
- **Assertions:**
  1. **exactly one of K1's and K2's items reads `('pending', 3)` and the other `('dead_letter', 3)`**; the pending one is `faulted`;
  2. `f"dead_letter: outbox {faulted}: RuntimeError" in out["errors"]["dispatch"]`, and the text `fictional fault` is **not** in it (no exception sentence rides out);
  3. `recovered.dead_letter_refused == 1` and `recovered.dead_lettered == 1`;
  4. `w.sent == []`;
  5. `_refusals(out, faulted)` carries `due to be dead-lettered`;
  6. a plain beat gives both `('dead_letter', 3)`, with nothing sent.
- **First red (predicted):** (1). On base, both items are claimed and sent (`('executed', 3)` twice). A FAIL.
- **σs:**
  - the catch moved outside the loop (step-level only) → (1), both `pending`;
  - record `str(exc)` → (2);
  - drop the claim's belt → (4).
- About 7 s.

**`test_DL_5_an_ENDED_CONFESSION_keeps_its_approval_SEALS_its_end_and_SENDS_a_HUMAN_to_each_harmed_person`** (DL-5′; replaces v4's DL-5)
- **Failure modes:**
  - the machine re-touches or re-arms a confession;
  - its ending is unsealed;
  - no human is sent;
  - a read shows it as a send to come;
  - the task leaks the apology's words;
  - a second task or seal on a re-run;
  - a withdraw quietly serves the slot.
- **Construction:**
  - an ordinary notice sent by `_beat(wire=loop.FakeWire())`;
  - `_correct(card, notice)` (harmed: Okafor), `_beat()`, `q = _confess(card)`, whose item the route arms;
  - three stall cycles on q's item;
  - M patched to 0;
  - `sign, ca, ca_path = self._authority()`;
  - an on-call contact, as in DL-1;
  - the confession's body read beforehand from `GET …/cards/{card}/notices` (`words.body`);
  - b1 = `worker.beat(…, window_at=lambda _: "business_hours", sign=sign, now=loop.NOW)`.
- **Assertions:**
  1. **q's item `('dead_letter', 3)`**;
  2. q reads `('approved', A)`;
  3. exactly one staged `notice.send_ended` for q, whose keys (`_actor` aside) equal `SEND_ENDED_CONFESSION_KEYS`, with `to_state` `approved`, `ended_approval_id` A, `correction_event_id` the correction and `last_inch_tasks` 1;
  4. `GET /api/console/escalations` lists Okafor for q with `reason: "send_ended"`, `high_need: false` and `notice_harm_correction: true`, and its JSON does not contain the confession's body;
  5. exactly one staged `restore_reach.opened` for Okafor on q, reason `send_ended`, `high_need` false, with `staging_seq` greater than the ending's;
  6. `GET …/cards/{card}/notices`: q's `confession.send_ended` is `true`;
  7. `GET …/cards/{card}/holds`: q is in `send_ended` and not in `in_flight`, and q's slot is in `unserved`;
  8. exactly one `spine.pages` row, `subject_kind = 'send_dead_letter'`, `subject_id` A, whose staged `page.sent` carries `harm_correction: true`;
  9. approve on q → 409, and the SQL write is refused, naming `outbox_dead_letter_guard`;
  10. b2 opens no second task and stages no second ending;
  11. resolve on Okafor's task → 200, and b3 opens nothing (a step of the walk; its route is `test_console_escalations`');
  12. withdraw q → 200; then the holds read has q in neither list **and q's slot still in `unserved`**, the rail read omits q, and q's `confession.send_ended` is `false`;
  13. `_one_authority(sign)`; `_skeptic(card, ca_path)` is GREEN; q's literals, **in order, as a subsequence**, are `notice.approved`, `notice.send_ended`, `restore_reach.opened`, `restore_reach.resolved`, `notice.withdrawn`; `page.sent` is present for A.
- **First red (predicted):** (1). On base, b1 sends q, giving `('executed', 3)`. A FAIL.
- **σs** (one hunk each):
  - apply D3's re-touch to confessions → (2);
  - drop D3c's staging → (3);
  - stage `last_inch_tasks: 0` → (3);
  - **drop the `open_ended_send_tasks` call → (4)** (the count is computed first, so (3) holds);
  - the flag column answers `false` → (6);
  - the split puts every row in `in_flight` → (7);
  - drop `harm_correction` from arm 4's `extra` → (8);
  - D0 and D2 also take `dead_letter` → (10).
- About 20 s.

**`test_FC_a_FREEZE_or_a_CAP_counts_nothing_at_the_CLAIM_or_the_FENCE_and_ends_no_send`**
- As v4: t0 (claim-time), t1 (tenant), t2 (cap), t3 (global at the fence), t4 (plain).
- **First red:** (2).
- **σs:**
  - count every claim attempt → (1);
  - the tenant, cap and global legs → (2), (3), (4);
  - drop the CASE → (2)–(5).
- About 8 s.

**`packages.spine.tests.test_statespec.TestSendEndedEdge.test_the_MACHINE_ends_an_APPROVED_send_back_to_the_GATE_or_KEEPS_it_and_nothing_else_moves`** (new class; shard 2)
- **Construction:** walk as `TestWithdrawFromApproved` does.
- **Assertions:**
  1. `"notice_send_ended_0"` is in the names;
  2. its guard is true only at approved;
  3. `replace(effect(s), notices=s.notices) == s`, and the notice is `PENDING_APPROVAL`;
  4. after it, approve and reject are enabled and dispatch is disabled;
  5. its `REFINEMENT` row is present, and the word is in `CLOSED_LITERALS`;
  6. `"notice_send_ended_kept_0"` is in the names;
  7. its guard is true only at approved;
  8. `effect(s) == s`;
  9. `REFINEMENT["notice_send_ended_kept_"] == ("notice.send_ended",)`.
- **First red:** (1). A FAIL.
- **σs:**
  - guard widened to `APPROVED, DISPATCHING` → (2);
  - effect → `WITHDRAWN` → (3);
  - kept guard widened → (7);
  - **kept effect → `PENDING_APPROVAL` → (8)**.

**Journey 3** (CHANGE, §4.3).
- **First red:** `:349`, `2 != 3`.
- **σ:** drop `'outcome_ambiguous'` from `_CLOSED` → `:349`.

**W-CR: `web/src/console/CaseRoom.test.tsx`, new `describe`: "rulings 130 and 154 — an ENDED apology reads as ended, never as a send to come"** (vitest)
- **Fixture:**
  ```ts
  withNotices({ card_id: CARD, notices: [
    { ...approved(), notice_id: N_ENDED, state: 'approved', harm_correction: true, deliveries: [],
      confession: { correction_event_id: CE, corrected_literal: 'correction.issued',
                    corrected_at: '2026-08-11T18:22:40.000Z', send_ended: true } },
    { ...approved(), notice_id: N_ORD, state: 'approved', deliveries: [] } ] })
  ```
  The fictional ids follow the file's own `CARD`/`CE` shapes.
- **Expectations,** per `article.casenote` in order:
  - ended card:
    - `.notekick` text is `approved · send_ended · urgent · harm correction`;
    - the card's text matches none of `/\byet\b/`, "signed, not yet sent", "standing", "has not finished" or "recalled in the case-room";
    - it has no `.nodeliv`;
  - ordinary card:
    - its kicker contains "signed, not yet sent";
    - its `.nodeliv` text is "Nothing has been dispatched for this notice yet." (both unchanged and true).
- **First fail (predicted):** the ended kicker reads `signed, not yet sent · urgent · harm correction`. An expectation FAIL, not an error; the fixture passes `tsc -b`.
- **σs:**
  - drop the kicker variant → the ended kicker expectation;
  - drop `!ended` → the ended card carries "yet";
  - key the variant on `state === 'approved'` alone → the ordinary kicker expectation.

**W-H: `web/src/console/Holds.test.tsx`, new `describe`: "rulings 130 and 154 — an ENDED send is its own marked block, its slot has a third state with no act, and the calm never speaks"** (vitest)
- **Case 1:**
  ```ts
  withRead({ ...holds(CLEAR),
    unserved: [{ audience_idx: 0, status: 'unserved' }, { audience_idx: 1, status: 'unserved' }],
    in_flight: [{ notice_id: NOTICE, audience_idx: 1, state: 'approved' }],
    send_ended: [{ notice_id: ENDED, audience_idx: 0, state: 'approved' }] }, 200, SEAT)
  ```
  - One `.esccard` contains "DRAFT, not locked" and `1 · send_ended`. Its row contains `notice · send_ended` and ENDED. That card contains neither "in flight" nor "recalled in the case-room".
  - Slot 0's `.esc` (containing "audience 0"):
    - contains `obligation · send_ended` and "DRAFT, not locked";
    - contains none of "standing", "has not finished", "recalled in the case-room" or "still owed";
    - offers no "Hold to discharge the obligation" and no unsigned "discharge this obligation".
  - Slot 1's `.esc` still contains "a notice is standing to these people" and "has not finished" (unchanged).
  - The in-flight card still contains "notice · still in flight" (unchanged).
  - ENDED appears in no in-flight row.
  - The witness says nothing about "recalled in the case-room" for NOTICE (Read first 1).
- **Case 2:** `withRead({ ...holds(CLEAR), send_ended: [{ notice_id: ENDED, audience_idx: 0, state: 'approved' }] })`. Then `.esccalm` and `.escrefused` are null.
- **First fail (predicted):** case 1's block expectation (no `send_ended` text). A FAIL.
- **σs:**
  - drop the `ended` prop → slot 0 offers the discharge;
  - compute `live` from `in_flight ∪ send_ended` → slot 0 reads "standing";
  - drop the block → the block expectation;
  - `clear` without `send_ended` → case 2's calm.
- **Declared, not witnessed:** the shape guard's new leg (the server always serves a list; the ride-back leg has the same status).

**Not witnessed, declared:**
- σ-B1-2;
- `_EXECUTED_STRAND`'s subsumed legs;
- the guard's legs;
- the re-arm's belts;
- the reason precedence for a mixed person;
- the Holds shape-guard leg.

**Dropped:**
- the isolated `outcome_unknown` witness (journey 3 refuses its sabotage);
- the named-resolution σ (A4: the check is gone).

### 5.4 Runtime (a projection, not measured)

- `test_send_deferral` is in shard 4 (25 modules; measured 553.0 s at an earlier tip, not at r17).
- The class adds about 75 s over v4's new witnesses: DL-5′ at 20 s and DL-4 at 7 s. The class comes to about 165–230 s, and shard 4 to about 715–785 s, against the 1,800 s bound.
- The model witness and `explore` add under a second to shard 2.
- The two web cases run in the web gate, in seconds.

---

## §6 Decisions

- D1: both sides skip a locked item.
- D2: recovery inside `_dispatch`, merged with the ask.
- D3: activation plus the existing release.
- D4: constants plus the register.
- D6: per-row isolation in the sweep.
- D7: the read's three lists.
- D8: the hand creates the register.
- D9: an ordinary door, a bypass door and a design door.
- D10: journey 4 is corrected in the landing (PR-187), replacing v4's docket.
- D11: `test_send_deferral`.
- D12: the `rail` read.
- D13: an ended ordinary send returns to Q-19's fresh gate.
- D14: the page in the page lane, at any hour.
- D15: one count.
- D16: `_release` does not count a moved freeze or cap.
- D17: the ending is sealed under `notice.send_ended` in both branches; its cell is enacted in the unit.
- D18: the ended-confession flag rides on the notices read's `Confession` object (A1).
- D19: the Delivery panel renders nothing for an ended confession (keeping "adds no element").
- D20: the Holds slot's third state, and the marked block, with no sentence and no act.
- D21: a plain INSERT in `open_ended_send_tasks` (A4).
- D22: per-candidate isolation carrying id and type, never the sentence (A5).
- D23: compute the harmed set first, keep the count, write no unreachable assertion (A3).
- Per-step lock-wait cures: none (E-26).

---

## §7 The cut

**U1′: the witnesses** (maker 4702, which made the ten).
- On a branch off r17 `d3c31be4`:
  1. `git cherry-pick 55a1000c`;
  2. one commit: §5.2's apparatus, DL-1…DL-4, DL-5′, FC, the model witness, journey 3's move, W-CR and W-H.
- **Done, by run lines on this tip:**
  - the ten fail where they failed (re-taken on r17);
  - every new witness FAILs, never ERRORs, at its named first assertion;
  - the six `Deferral` tests are green;
  - journey 3 FAILs at `:349`;
  - `test_stranger` is RED only with journey 3's source-differs sentence, captured as the refusal recorded first;
  - `test_assignment_words`, `test_suite_integrity`, `test_tenancy_guard`, `test_archmap` and `test_console_design` are green;
  - `test_statespec` fails only its new test;
  - `npm --prefix web test`: W-CR and W-H FAIL at their named expectations and the rest is green;
  - **`npm --prefix web run build` is green (A10)**.
- Doored by a witness door.

**U2: the build** (a builder the orchestrator names, not 4702).
- On U1′'s tip, in order:
  1. product and migration commits (§4.1 rows 1–20);
  2. **journey 4's words-only commit** (row 21, §4.4);
  3. **the `canon:` commit** (row 22).
- **Done:**
  - U1′ is green;
  - every σ is kept as a diff with its red run line;
  - these pass whole: `test_send_deferral`, `test_send_worker`, `test_confession`, `test_notify_dispatch`, `test_terminal_organ`, `test_paging`, `test_walked_reach`, `test_restore_reach`, `test_console_escalations`, `test_console_lexicon`, `test_console_panel_sentences`, `test_console_design`, `test_console_holds`, `test_console_notices`, `test_migrations`, `test_schema_immutability`, `test_statespec`, `test_human_act_actor`, `test_assignment_words` (both legs), `test_governed_handoff`, journeys 1–5 (journeys 3 and 4 by assertion; their digests wait on U3), `test_living_loop`, `test_tenancy_guard`, `test_console_route_guard`, `test_archmap`, `test_suite_integrity`, `test_verification`;
  - `db/apply_harness.py`;
  - `npm --prefix web test` and `run build`;
  - `tools/archmap.py --check`;
  - `test_stranger` is RED only on journeys 3's and 4's digests;
  - then the root's full oracle.
- **Doored by:**
  - **an ordinary door**, which also checks the canon cell against rulings 130, 154 and 151 and the store (the cell parses to exactly `notice.send_ended`; canon equals the store both ways; the gloss is true of D3, D3c, §1.10, the payloads and both edges), and re-greps the bound files for sentences made false;
  - **a bypass door** (§1.3's invariant; D1's waits; no cycle card → notice → item → task; a census of every wire path: `send.py:1022`, `:1025`, the email seam, `ride_back._send_one`'s `adapter.send`);
  - **a design door that built neither component**, judging `CaseRoom.tsx`'s kicker and Delivery change and `Holds.tsx`'s third state and marked block (ruling 147). Its report rides the landing.

**U3: the hand.**
- the re-bindings of journeys 3 and 4 (lines 19 and 20), each under ruling 123's six conditions with its second door;
- `exchange/PROVISIONAL_SETTINGS.md` (created; four rows);
- `exchange/CHECKER_CHANGES.md` entries: `test_migrations`, `apply_harness`, `test_governed_handoff`, the lexicon/DESIGN moves, both re-bindings;
- **an entry pointing back to PR-186, PR-177 and PR-181 (A11):** PR-186's no-mark decision on `CaseRoom.tsx` narrows PR-181's "adds, moves and words nothing" to "mints no sentence and adds no element". The Holds changes carry the mark, per PR-177;
- **his weekly screenshot set (ruling 147)** gains:
  - the case-room card of an ended confession (the kicker, the absent Delivery sentence, and the confession line of F1);
  - the Holds panel's marked block and third-state slot;
- the digest lines of §4.2;
- E\* admissions under ruling 159, door-checked (DL-1, DL-2, DL-5′, W1, journey 3's change);
- the ledger rows on landing (ruling 125).

**U4: the withdraw screen**, a separate unit in the operator-screens family, not this unit.
- The act that releases an ended apology's hold, and any approved notice's.
- Derived under ruling 147, with a design door and the mark.
- Its landing also resolves the incumbent Holds pointers of Read first 1.
- Until it lands, the withdraw exists only as `POST /api/console/notices/{id}/withdraw`.

**F-3** (the rail read's screen) stays unruled and API-only.

Maker ≠ checker throughout.

---

## §8 WHAT GOES TO THE FOUNDER

Nothing of his is resolved by this plan. For each item: what it decides, my first and second recommendation, and what is built meanwhile.

1. **Words to seat (SR-5).** All are drafts, and none is carried in code.
   - `reason:outcome_unknown`: *"nobody can say whether the guidance reached them — the send left and its answer never came back, so the last inch is a human's to walk."*
   - `reason:send_ended`: *"the send to them was ended before it left, and the apology will not go out on that approval — a named human goes to them."*
   - `event:notice.send_ended` (ledger headline): *"Send ended — it could not go out and waits for a fresh signature."*
   - Ordinary page: *"A send of protective guidance was ended: it failed {count} counted times since it was approved at {approved_at}, and it will not go out on that approval. A named human may approve it afresh, or reject it — open the case."*
   - Confession page: *"An apology to people our guidance harmed was ended before it went out: it failed {count} counted times since it was approved at {approved_at}, and it will not go out on that approval. The law confesses a correction once, so a new apology needs a new correction. A last-inch task is open for each person it was meant for, so that a named human reaches them."*

   **It decides** the words people read in place of raw machine words. **First:** seat them as drafted. **Second:** strike or redraft any. **Meanwhile:** the lexicon keys are `null`, so every surface renders the raw word, and pages carry facts and the raw kind.
2. **The provisional numbers (ruling 72).** Four numbers: 60 s to call a silent send unknown; 30 s of grace after a lease; **three counted failures**; **thirty minutes** since the approval. The register row and the digest words say "provisional".

   **It decides** when a send is called unknown, when a dead claim is returned, and when an approved send is ended. **First:** ratify as drafted. **Second:** name other numbers (each is one constant). **Meanwhile:** they run as provisional, marked in code and in the register.
3. **The count fork.** Is a claim a dead worker left behind a counted failure?
   - **(a) As built: yes.** A crash-looping or poison send (for example a campus with no timezone for a held class) is ended, shown and paged like any refused send.
   - **(b) No: re-validation refusals only.** Such a send is retried every lease + grace for ever, never listed at the count, never ended and never paged. I-R's assertions change. A second counter would be a migration.

   **It decides** whether a crash loop can end an approved send. **First:** (a), canon's "repeatedly-failing item". **Second:** (b), the literal reading of "refused again and again at re-validation". **Meanwhile:** (a).
4. **A card reopened for correction, held for ever, on two roads.**
   - **Road 1 (this unit):** an apology whose send the machine ended stays signed and never ends honestly. So its correction holds the card's return for ever. A human is sent to each person.
   - **Road 2 (today, driven twice):** an apology that expired before it was ever sent is refused every beat, never counted, never ended and never paged. **Nobody is sent to its people.** It also holds the return for ever, even after a withdraw and after a second correction's apology flies.
   - **(a) Accept it.** Both roads leave the card reopened for ever, and its holds read says `awaiting_confession`.
   - **(b) A correction whose apology the machine ended is complete when a named human has resolved every harmed person's last-inch task** (canon's "the human accepting IS the terminal", `correction.py:273`). **This reaches road 1 only;** road 2 opens no task, so it stays as (a). It is its own unit, with §5.9's return row brought to him in exact words (ruling 95).
   - **(c) A new correction supersedes the old one by name,** as a named human's sealed act. **This reaches both roads.** It changes the correction law, and it fits ruling 154's "a new apology needs a new correction".
   - *(A note, his to take or leave: letting the machine also end an approved apology whose expiry passed unsent would bring road 2 under ruling 154's "a human goes" and under (b). It is a second trigger for the ending beside the count, so it is his word.)*

   **It decides** how a correction whose apology can never fly releases the card. **First:** (c), because it reaches both roads and keeps every release a named human's sealed act. **Second:** (b). **Meanwhile:** (a). Nothing in `correction_holds` changes in this unit.
5. **The most-at-risk question for harmed people.** Everyone named as harmed in an apology is recorded as ordinary need, because a named-harm inclusion carries no computed need (`confession.py:183-186`). So a harmed person who is also in the most-at-risk class of his fourth clause (ruling 4) gets an ordinary task and is not paged under arm 3.
   - This is already true when an apology is sent (the sweep). This unit adds the ended apology's tasks under the same rule.
   - The ending's own page reaches the on-call at any hour.

   **It decides** whether a harmed person keeps their most-at-risk standing. **First:** compute need for named-harm people as §5.5 does for everyone else, so the class is the same class wherever a person appears (a sealed-snapshot change in its own unit). **Second:** keep it as built, declared. A third, broader option is to treat every harmed person as high need. **Meanwhile:** every such task is ordinary.
6. **F1, his drawn sentence on an ended apology.** The case room's confession line ends with his words "The correction reaches the same audience through the same machinery." That is not true of an apology whose send the machine ended.

   **It decides** whether that sentence renders on an ended apology. **First:** it is withheld there while the line keeps the tie to the corrected event; that needs his re-ratification of the row or a ruling-64 checker change. **Second:** it stays as is, declared. **Meanwhile:** unchanged, and in his screenshot set.
7. **For his weekly lock-or-strike (ruling 147); not a question.** The two changed screens (the case room's ended-apology card; the Holds panel's marked block and slot). The Holds changes carry "DRAFT, not locked". The case room carries no mark, by the hand's decision recorded against PR-177, PR-181 and PR-186.

---

## Could not verify

1. Every first red and every σ outcome on r17, the ten included. All are predicted from the tests' comparisons. Measured: only the model numbers, the canon cell, tooth 4 and the fallback census against v5's `CaseRoom.tsx` edits, the import graph, and E10's road 2.
2. Tooth 4 and the census against v5's `Holds.tsx` edits. Holds is unruled and has no exact docket, so tooth 4 does not scan it. By reading, no `??` is added.
3. That `tsc -b` accepts W-CR's and W-H's fixtures. This is argued from the `unknown`-typed readers and the ride-back precedent, not compiled.
4. That the builder's model code equals my in-memory replica, and that `explore`'s diamonds hold for the builder's exact text.
5. That `git cherry-pick 55a1000c` applies cleanly on r17. This is argued from byte-identity; I ran no cherry-pick (it would write).
6. That no other sentence in a bound file is made false. I did a grep over reaper, dead letter, `mark_ambiguous`, `resume_send`, the last inch, ambiguity and flight, not a full reading.
7. D1's waits and the absence of a cycle: reasoned from statement texts and lock orders.
8. The runtime of the class and of shard 4 at r17.
9. The trigger function's house idiom (a pinned `search_path` or not).
10. That `cutc_watch`'s `before_statement` sees named-placeholder text (the ten rely on it too).
11. That the route recipes build DL-5′'s confession, DL-4's two due items and FC's hook points as sequenced.
12. The reason precedence for a mixed person.
13. CI's Python 3.12 against the local 3.14.
14. The exact file of the founder's weekly screenshot set. Ruling 147 names the practice ("you lock or strike them weekly from screenshots"); I found no file for it.

## Closure

- **Wrote nothing in any tree.**
  - My scratch worktree `S/4684/wt` was clean (`status --porcelain` → 0) and is removed: `git worktree list | grep -c 4684` → 0.
  - The files are in `S/4684/` only:
    - `drive_e10_rerun.py`;
    - `drive_e10_rerun.log`, which carries one fictional 555-01xx number;
    - `tooth4_v5.py`, `imports_v5.py`;
    - `volumes-before.txt`, `volumes-after.txt`.
- **Container.**
  - `spine-intake-test-pg-4684` was started and removed with `-v` by `db_util`; `docker ps -a | grep -c 4684` → 0.
  - The volume listing changed during my run only by other workers' containers (`-4733` gone, `-4741` new; a transient volume that was not mine vanished before I could inspect it). None of mine remains.
  - I touched no other worker's container.
- **Walls.** No network, no `gh`, no walled path, no vault path; fictional data only. The harness refused nothing.
- **Not done:** the `SessionStart` hook asked me to write a marker under the project's `.claude/.oriented/`. As a report-only sub-agent I wrote nothing there. I verified the pins read-only: `CARD_SHA256 = e6859954…923a`; `1_Vision.md` sha256 begins `512407f882187748`.
- **Clock:** Wed Sep 30 21:55:24 IST 2026 (`date`). This segment ran from 21:30 IST.
