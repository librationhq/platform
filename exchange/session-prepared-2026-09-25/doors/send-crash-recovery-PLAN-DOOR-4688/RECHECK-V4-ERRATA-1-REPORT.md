*Saved by the orchestrator from door 4688 (send-crash plan v4 and Errata 1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 5 of 5 in that transcript.*

# DOOR 4688: delta re-check of the send-crash recovery plan v4 and its Errata 1, judged at r17 `d3c31be4`

## Basis
- **Who I am.** I am DOOR 4688, Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined.
- **What I made.** None of it. Investigator 4684 wrote v4 and Errata 1, maker 4702 wrote the witnesses, and no build exists. My part in this plan's history is judging its earlier versions (rounds 1–4). I wrote nothing in any product or records tree.
- **Tips.**
  - Product: r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`. `git -C W2 rev-parse claude/r17-integration` returns the same sha.
  - The Errata is anchored at `fc7782e3`. `git diff --stat fc7782e3 d3c31be4` names one file, `web/src/console/Holds.test.tsx`, one comment line. So every `fc7782e3` anchor holds at the judged tip.
  - Records C: HEAD `6f5db3c3`. It moved from `6be19d3e` during this round when PR-184, PR-185 and PR-186 were appended; I read PR-186. Rulings read at C `822cd0bb`.
- **Read whole:**
  - `PLAN-V4.md` and `PLAN-V4-ERRATA-1.md`;
  - `STANDING-DOOR-BRIEF-r17.md`;
  - my `AMENDMENT-1-REPORT.md`, and the BLOCKING sections of my `REPORT.md`, `RECHECK-REPORT.md` and `RECHECK-2-REPORT.md`;
  - rulings 130, 131, 147, 151 and 154 verbatim with the hand's readings;
  - PR-118, PR-177, PR-178, PR-181, PR-182 and PR-186.
- **Read at `d3c31be4`, in the ranges named below:**
  - `console/holds.py` (whole) and `Holds.tsx` (whole);
  - `CaseRoom.tsx` (:60-260 and :400-945), `notice_read.py` (:236-330), `escalation_read.py` (:120-260), `Escalations.tsx` (:315-400);
  - `restore_reach.py` (:570-830), `confession.py` (:56-64, :150-260, :498-530, :1295-1400, :1420-1600), `correction.py` (:169-480);
  - `lifecycle.py` (`_ACTS`, `_end_notice`, `expire_due_notices`), `protect.py` (:160-235), `dispatch.py` (:244-275, :340-355, :415-445, :980-1006), `locking.py`;
  - `model.py` (:170-215, :588-672), `explore.py` (:98-200), `table.py`;
  - `test_console_panel_sentences.py` (:60-230, :760-1000, :1205-1215), `test_console_lexicon.py` (the fallback census, :905-1040), `test_assignment_words.py`, `test_statespec.py` (:262-295, :336-348), the `test_migrations.py` anchors;
  - journey 1's `NOTICE` pin, `test_living_loop`'s U11i walk;
  - the `lexicon.ts` header, `DESIGN.md` :914 and :930, and 0097 and 0126 excerpts.
- **What I ran.** All of it lives in `S/4688/`, and I removed the worktree at the end.
  1. `explore_v4e1.py`: the model with v4's edge and E2's edge added in memory.
  2. `canon_cell.py`: the cell rebuilt from the Errata's own bytes.
  3. `imports.py`: the module-level import graph (AST).
  4. `tooth4_probe.py`: tooth 4 and the lexicon fallback census, run against the planned edits.
  5. `drive_e10.py`: E10 item 4, driven through the product's routes and beats in my own container.
- **Clock.** 18:09:14 to 18:39:51 IST, 2026-09-30, read with `date`.

## Findings

### 1. Earlier blocking findings, one by one
- **Round 1 B1 (the reset was not single-winner against a live claimant).** Cured, and unchanged by the Errata. v4 §1.3:
  - the claimant's first statement is `FOR UPDATE SKIP LOCKED` in `run_send`'s dispatch transaction;
  - the reaper's statement 1 is `SKIP LOCKED`, and statement 2 is a separate later statement.
  - Witnesses I-B1a–d are among the ten at `55a1000c`, re-cut by cherry-pick.
- **Round 1 B2 (the executed-arm guard had no witness).** Cured. `_EXECUTED_STRAND`'s legs are each sabotaged at I-B2 (v4 §5.1).
- **Round 1 B3 (the read could not show the retry loop).** Cured. The rail read's `refused` covers `pending`, `claimed` and `executed` at the count or at expiry (v4 §1.10), and I-R witnesses it.
- **Round 2 B1 (unbounded wait on the item lock).** Cured. SKIP LOCKED is on both sides, and the invariant "no waiter on an executed item's lock" is in v4 §1.3.
- **Round 3.** SAFE; there was nothing to cure.
- **Round 4 B1 (the ending of an ordinary notice was unsealed).** Cured.
  - v4 §1.5 D3 stages `notice.send_ended` in the transaction that ends the item, with the model edge `notice_send_ended_{j}` and the canon cell.
  - E2's D3c extends the seal to confessions (`to_state: approved`, the self-loop `notice_send_ended_kept_{j}`).
  - DL-1 (10) and DL-5′ (3)/(13) assert that the chain carries the ending.
  - One internal contradiction in D3c's order remains (A3).
- **Round 4 advisories.**
  - A1 re-anchored; A2 adopted and extended (E5); A3 is §1.2; A4 and A5 are in §5.3; A6 is in §8.
  - A7 is superseded by ruling 154 and E4; A8 is carried as §1.11's register row and E10 item 3; A9 is superseded (E4: ruling 147 attaches).
  - A10 is in §1.12; A11 is §1.4 and FC's t0 leg.

### 2. The plan door's charge over what v4 and the Errata changed

**D1–D3c: the transaction and its order.**
- Lock order is card → notice (`lock_notice_parent`) → item (D2) → new task rows.
  - The sweep's opener and the human resolve lock the notice first (`restore_reach.py:757-760`). No cycle.
  - D3c's writes are all in one transaction: item, staged ending, task rows, staged openings. `LockedNotice` carries `card_id`, `harm_correction` and `approval_id` (`locking.py`).
- The fold orders by `created_at` (the transaction's start, so one transaction ties), then `staging_seq`. So staged order decides the chain (`fold.py:255-279`; 0096).
- E2's text contradicts itself on that order (A3).

**`open_ended_send_tasks`.**
- **Idempotency.** Holds, but by D2 and D0, not by what E1 names.
  - D2 is single-winner and the item leaves `pending`. D0 lists only `pending`, so the opener runs exactly once per ended item.
  - No task on the confession can exist beforehand: it has no delivery rows, so the sweep never reaches it.
  - So 0091's `ON CONFLICT` and the named-resolution check are unreachable in this path (A4).
- **Refusal isolation.** It covers `UnclassifiablePerson` only (a `ValueError` subclass, `restore_reach.py:205`). Any other error from the new joins aborts the whole step at that candidate every beat (A5).
- **Who is tasked.**
  - `member_refs` is `confession_reach`'s signed set: reason refs → `memberships ∪ declared_dependencies`, unfiltered (`confession.py:1541-1566`). `_high_need` walks the same snapshot through the same mirror join, also unfiltered (`restore_reach.py:584-664`).
  - `people.py:1067` writes `high_need` on every sealed trace. So `ghosts` and `blind` are empty: everyone the named human signed is tasked, and nobody else.
  - Every such task carries `high_need = false`, because the confession's snapshot carries no computed need (`confession.py:186`; `Recipient.high_need = False`, `people.py:79`) (A6).
  - No person-data reaches the ending's payload, the page or the trouble line.

**E4's two reads and two components.**
- **The union claim.** "The two lists' union is exactly the store's clause" is true of the bytes: `in_flight` is `NOTICE_IN_FLIGHT` minus the ended confessions, and `send_ended` is the complement within `NOTICE_IN_FLIGHT`. 0126 (`:50`, `:127`, `:135`) and `model.py:124` state the same set.
  - `DEAD_LETTER_AWAITING` is correlated to the notice only through `n.approval_id = o.dead_letter_approval_id`; E4 elides the correlation (A9).
- **No hold is hidden.** None.
- **No refused act is offered.**
  - `protect.py:147-187` refuses a discharge while any notice on the slot is in flight, and `live` withholds it.
  - `NoticeRow` offers resolve only at `notice_active`.
- **But the surfaces still read the ended confession as pending (B1).**
- `?? []` is refused by an incumbent census (A2).
- The new `rail_state` key breaks a bound journey (A1).

**E5's homes and the canon cell.**
- **The model.** Measured: base 7144 states / 30036 transitions / 46 actions. With both edges: **7144 / 30620 / 48**, `notice_send_ended_0` 292, `notice_send_ended_kept_0` 292, 0 invariant violations, 0 commutation violations, no dead action. That is exactly E5's prediction.
- **The lexicon header.** 118 keys · 26 · 92 `null`, `event` 9 of 93, "eighty-four". Three `null` keys give 121 · 26 · 95, 9 of 94, "eighty-five", and a reason axis of 3 of 5, all as E5 says.
- **`DESIGN.md`.** :914 reads 118 / 93 / 3 / 123 / 92, and :930 reads NINETY-TWO / 123, with the clause E5 replaces present verbatim. E5's 121 / 94 / 5 / 126 / 95 and NINETY-FIVE follow.
- **`test_migrations`.** The `KNOWN_WIDENINGS` shape matches `test_migrations.py:1434-1441`. The ALWAYS anchor 106 is at :1356, :1710 and :1726-1731.
- **The cell, recomputed from the Errata's bytes.**
  - **807 bytes, sha256 `10c4f7d03c509bc4bcaa2b5f90c8e2ba3642e7109fdd6d629431b78683f2ff2d`**, equal to E5.
  - `ARCHITECTURE.md:997` is **70 bytes, `4cbbd4b2…a9bd`**, equal.
  - The canon leg's parse goes 93 → 94, adds exactly `notice.send_ended`, and ends equal to `CLOSED_LITERALS ∪ {notice.send_ended}`.
  - The gloss holds no `)` and no `·`, and it is true of D3, D3c, E1, the payloads and both edges.
  - The digest line states "three … thirty minutes" without "provisional" (A14).

**E7's witnesses and predicted first reds.** By reading, the first reds hold:
- DL-5′ (1): on base, b1 sends the confession, giving `('executed', 3)`;
- the model witness (1);
- the CaseRoom case: the kicker reads "signed, not yet sent";
- the Holds case: no `send_ended` text.

Two predictions are wrong or mislabelled (A4, A12). U1′'s web fixtures meet `tsc -b` (A10).

**E8's paths.** Rows 18–22 exist, and their anchors are true. Two things are missing: journey 1 (A1), and prose the ending makes false (A13).

**E9's cut.** Buildable once B1 is cured and A1–A3 and A10 are applied.

**Anchors named wrong.** Everything else I checked is true at `d3c31be4`, including:
- `restore_reach.py:584`, `:764-770`, `:771-779`, `:782-797`;
- `confession.py:1321`, `:1443`, `:1536`, `:516-521`, `:56-64`;
- `correction.py:188-190`, `:273`, `:341-378`, `:406-408`;
- `holds.py:293-299`, `:310-312`; `notice_read.py:294-306`;
- `CaseRoom.tsx:83`, `:134-145`; `Holds.tsx:613-619`, `:698-699`;
- `Escalations.tsx:324`, `:343`; `escalation_read.py:192-195`, `:205-214`;
- `console_api.py:1617`, `:2128`; `model.py:809-821`; `test_statespec.py:339-346`;
- `test_console_panel_sentences.py:200`, `:1210`, `:221`.

The wrong ones are:
- E4 calls `NoticeRow`'s meta "unchanged and true" (B1c);
- E6: "never reads a dead confession as pending on any surface" (B1);
- E4's `?? []` (A2);
- E7's σ "drop the named-resolution check → (11)" (A4);
- the section map's "§1.6 item 2 replaced by E5" (A12).

**E11, settled here.**
1. A withdrawn confession's slot stays `unserved` (read: `lifecycle.py` `_SERVES` = {`notice_resolved`, `expired`}; withdraw is not in it).
2. Tooth 4 does not see the `Kicker` variant (measured).
3. There is no import cycle, transitively (measured).
4. 30,620 / 48 (measured).
5. `_high_need` classifies every confession snapshot (read), with the A6 caveat.
6. The reopened-card consequence (driven; §3).

### 3. E10: what stays the founder's; item 4's present behaviour
- **The statement of present behaviour is TRUE, by reading and by a drive.** The drive: `drive_e10.py` in `spine-intake-test-pg-4688`, on the incumbent U11i walk, fictional campus. It printed `Ran 1 test in 23.596s … OK`, and in order:
  - **S0/S1.** The card was resolved; a correction was sealed and the card reopened. The holds read gave `[(c1, None, 'awaiting_confession', 1)]`.
  - **S2/S3.** A confession was authorized with an expiry 4 s out; no beat ran until it passed. The next beat sent nothing.
    - The item read `('pending', 0, 'approved', True)`: the expiry refusal counted nothing, and the notice stays `approved`.
    - The refusal read "EXPIRED … and has not been dispatched".
  - **S3b.** The holds read gave `correction_holds [(c1, one, 'awaiting_confession', 1)]`, with the confession in `in_flight`.
  - **S4.** A human's withdraw answered 200; the next beat reported `recalled: 1`. The correction still held `awaiting_confession`.
  - **S5.** Re-confessing `c1` answered **409**: "… has ALREADY been confessed".
  - **S6.** A second correction's confession flew once and was resolved (200).
  - **S7.** Three more beats: `returned 0`. The card stays `reopened_for_correction`, and the holds read is only `[(c1, one, 'awaiting_confession', 1)]`.
- **What the drive establishes.**
  - The expired, never-sent apology **is** a road into the state today (a freeze outlasting the expiry, or no beat before it; `dispatch.py:345-352`, `:421-425`).
  - `expire_due_notices` expires only `notice_active` (`lifecycle.py:466-500`), so nothing seals an honest end for an unsent apology.
  - The unit adds the machine-ended road beside it.
  - "An active card is not affected" is true: `holds.py:310-312`, and `correction_holds` governs only `reopened_for_correction`.
- **(a), (b) and (c) are real alternatives, and nothing of his is resolved by the plan.**
  - (b) as worded ("whose confession the machine ended") would not reach the expired road. On that road nobody is tasked at all, because E1 never runs for an item that is never ended (A7).
  - (c) states no cost beyond "a change to the correction law".

### 4. The hand's decisions (PR-182, PR-186)
- **`notice.send_ended` with one count.** Lawful.
  - Ruling 130 asks for the ending. The count is provisional under ruling 72, with a register row.
  - The fork to count re-validation refusals only is carried to him (E10 item 3).
- **The second reason word `send_ended`.** Lawful.
  - Ruling 154 requires ruling 131's task for the harmed person, and a task needs a reason. No incumbent word is true of an ended confession: 0094's three words mean a dead channel, a clock, and a suppression.
  - `never_sent` is `correction.py`'s return-hold word (`:188-190`) and would contradict an open task.
  - Ruling 131's hand reading makes the spelling the hand's and the sentence his.
  - The lexicon key stays `null` (PR-118's bound), and the digest line lets him strike it by one migration, which is ruling 151's selected shape.
  - It is one word with one meaning in two registries, which is not the hazard `lexicon.ts:29-34` warns of.
- **The mark "DRAFT, not locked" on the new Holds block.** Lawful.
  - `Holds.tsx` is unruled (`test_console_panel_sentences.py:200`).
  - `.console .exportnote` exists (`console-shell.css:251`).
  - The Ledger control is the precedent (`Ledger.tsx:363`; PR-177, PR-178).
- **No mark on `CaseRoom.tsx`.** The decision can stand.
  - Measured: the `Kicker` variant adds no string tooth 4 reads, while the mark string would turn tooth 4 red (`:1210`) unless a checker change is made under ruling 64.
  - Raw machine words on ruled surfaces are already this tree's lawful rendering of an unseated word: a `null` lexicon key renders raw on the Ledger headline and on Escalations' `channel_failed`, unmarked.
  - The hand's reading of ruling 154 prescribes exactly "the machine's own raw state".
  - Ruling 147's question was about new screens.
  - What does not stand as written: PR-186 departs from PR-181's own test ("adds, moves and words nothing") and PR-177's "every later operator-screen change carries it" without citing either (A11).
- **A design door that built neither component judges both.** Lawful (ruling 147; PR-177 (3)).

### 5. Can makers build asking nothing?
Not as written. What they would have to ask:
- the ending's staging order (A3);
- `?? []` (A2);
- journey 1's bound pin (A1);
- the elided correlation (A9);
- U1′'s fixtures under `tsc -b` (A10);
- the witnesses' literal-order wording and one σ label (A12);
- the section-map gaps: v4 §1.6 item 2, §2's "ordinary notices" seal bullet, §3's verifier bullet, and where `recovered.dead_letter_refused` is counted (A12).

The Errata does not resolve any of these.

## What a person sees
- **The harmed resident whose apology's send was ended.** Nothing is sent. A last-inch task opens under `send_ended`.
  - A human sees it on `/api/console/escalations`: the kicker "unreached", the reason raw, and the harm-correction fragment "a harm correction: this person is owed an apology", which is true.
  - They close it by the incumbent resolve, in their name.
  - The task is ordinary, never high-need (A6).
- **The on-call.** A page (only with a contact and a window seam), with the kind raw; its words are drafts for his seating.
  - The confession draft says "Withdraw the ended apology in the case room". No screen offers a withdraw (A8).
- **The operator in the case room.**
  - The kicker reads `approved · dead_letter · harm correction`.
  - Directly beneath, "Delivery honesty" still says **"Nothing has been dispatched for this notice yet."** (B1).
  - The triad shows who approved and when. No act is offered.
- **The operator on the Holds panel.**
  - A block marked "DRAFT, not locked" lists the notice under `send_ended`, and its row says it "is recalled in the case-room", which no screen offers (B1).
  - On an active card, the confession's own slot reads **"a notice is standing to these people … the record does not yet say these people were reached … end the notice below, and this row ends with it"**. None of that is true of this notice (B1).
  - After a withdraw, which is API-only, the slot offers the discharge. That is right.
- **A card reopened for correction.** It stays reopened for ever, as driven (§3).
- **An ordinary ended send.** It reads "awaiting signature", and Sign and Refuse are offered. This is true.

## BLOCKING

**B1. E4 does not deliver what ruling 154 committed to and what the plan's own §2 promises: after the build, two surfaces still read the ended confession as a send still to come, and the new Holds block points the operator at a recall no screen offers.** (a) The case room: `Delivery` renders the ratified "Nothing has been dispatched for this notice yet." whenever `n.deliveries.length === 0` (`CaseRoom.tsx:236-240`; row `delivery:none`, `test_console_panel_sentences.py:536`); the ended confession has zero delivery rows (E1's own premise), so the very card whose kicker E4 changes still says the send has not happened *yet*, and E7's CaseRoom witness asserts only the kicker. (b) The Holds panel: E4 makes `live` true for a slot on `send_ended` (`Holds.tsx:698-699`), so on an active card the confession's own unserved slot (`confession.py:516-521`) renders "obligation · a notice is standing to these people" and "a notice on this slot has not finished — the record does not yet say these people were reached, and it does not say they were not. There is nothing to excuse while a notice is standing: end the notice below, and this row ends with it" (`Holds.tsx:441-457`); for this notice the record does say its send ended before it left (`notice.send_ended`, which D3c seals), there is no end act below (`NoticeRow` offers none for `approved`, `:505-526`), and a withdraw does not end the row (the slot stays unserved: E4's own text; `test_statespec.py:339-346`; `lifecycle.py` `_SERVES`), and E7's Holds witness *asserts* the "standing" kicker. (c) The new block reuses `NoticeRow`'s meta "this one is not ended here — an approved notice is recalled in the case-room…" (`Holds.tsx:505-509`), which E4 calls "unchanged and true", but no web surface calls `POST /notices/{id}/withdraw` (`git grep "/withdraw" -- web/src` outside tests: only comments), and the case room renders its act panels only for `draft`/`pending_approval` (`CaseRoom.tsx:930-940`). So Read-first item 1, E4's heading and E6's replacement §2 bullet ("It never reads a dead confession as pending on any surface") are false of the design; the founder's selected text ("the console still reads 'signed, not yet sent' for it — I would fix that reading in the same unit") and the hand's recorded reading ("no surface reads a send that will never fly as pending — by the machine's own raw state") are not met on the case-room card itself; and an ordinary door judging the build against §2 would have to refuse it. **Cure (the hand's decision, not a maker's):** for a notice whose rail item is `dead_letter` (and `harm_correction`): (i) the case room's Delivery panel renders the machine's raw state, or nothing, in place of the ratified "yet" sentence, with the comparison hoisted above `return (` because tooth 4 reads a quoted comparison inside a rendered block as prose (measured: it reported `{n.deliveries.length === 0 && n.rail_state !== 'dead_letter' && (`); (ii) the Holds audience row for a `send_ended` slot renders a third state in the machine voice (for example the raw `send_ended`, no act, no English minted), never the live sentences; (iii) the block's row meta stops pointing at a case-room recall, or the unit adds the withdraw act to a screen (a new element: the mark and a design door under ruling 147); (iv) E7's two web cases assert the absence of each pending reading ("yet", "standing", "has not finished", "recalled in the case-room") for the ended confession and their presence, unchanged, for an ordinary approved notice; (v) Read-first 1, E4 and E6 are restated to what the build renders. Any words drafted for these are his to seat (SR-5).

## Advisory
- **A1. Journey 1, a bound file, pins the notices read's key set, and E4's `rail_state` turns it red.**
  - `NOTICE = [...11 keys...]` (`test_journey_1_member_reports.py:218-220`) is asserted as `sorted(draft) == NOTICE` (`:571`). The pydantic model always serializes the new key.
  - The file is bound at `tools/stranger_sources.json:17`, the pair's line.
  - Neither E8 nor E9 plans the move, and v4 U2's done ("journeys 1–5") cannot be met without it.
  - Cure, before any maker builds: U1′ moves `NOTICE`, and U3 re-binds line 17 under ruling 123's conditions, as for journey 3. Or carry the rail state on a read that nothing pins.
- **A2. E4's `data.send_ended ?? []` is refused by `test_console_lexicon`'s fallback census.**
  - The census scans every `??` on every console `.tsx`, Holds included. It requires the right-hand side to be a bare read, and the set of sites to equal `FALLBACK_SITES` (`test_console_lexicon.py:952-1029`). Measured: `?? []` is not a bare read.
  - Use the ride-back pattern already in `Holds.tsx` (`=== undefined || Array.isArray`, `?.length`).
  - In `CaseRoom.tsx`, keep the kicker's one `??` (`n.state`) and add none for `rail_state`.
- **A3. D3c's order contradicts itself.**
  - "Stage the ending first" disagrees with "`n` is the count `open_ended_send_tasks` returns. Staging takes it after step 2". `staging_seq` makes the order the chain's, and DL-5′ (5)/(13) require the ending first.
  - Cure, either of:
    - compute the set to open first, under the notice lock D1 already holds (the signed set, less resolved and open tasks on this notice); stage the ending with `n`; then insert and stage the openings; assert that the count equals the opened rows;
    - or drop `last_inch_tasks` from the payload.
- **A4. The named-resolution check and `ON CONFLICT` in `open_ended_send_tasks` are unreachable in this path, and E7's σ "drop the named-resolution check → (11)" is a wrong prediction.**
  - The opener runs once per ended item: D0 lists `pending` only, and no task on the confession can pre-exist because it has no rows and the sweep never reaches it. So (11) and (10) stay green under that σ.
  - Declare both as belts that no sabotage can reach, or drop the check.
- **A5. Isolate every candidate, not only `UnclassifiablePerson`.**
  - Any other error from the new joins (for example `r.ref::uuid` in `_high_need`, or `confession_reach`) aborts `dead_letter_refused` at that candidate every beat.
  - Because candidates run in `ORDER BY outbox_id`, every later candidate, ordinary sends included, is then never ended or paged, while the claim belt keeps it off the wire.
  - Catch per item any non-connection error, record it by id and count, and continue, as the sweep does per row.
- **A6. Every `send_ended` task is `high_need = false`.**
  - The confession's snapshot carries no computed need (`confession.py:186`; `people.py:79`), so a harmed person with a declared dependency is not paged by arm 3.
  - This is pre-existing for sent confessions, and "exactly as the sweep classifies" is true.
  - Say it in E1 and §1.12, and put it to the founder beside ruling 4's most-at-risk clause.
- **A7. Tell the founder that E10 item 4 (b) does not reach the expired-apology road.**
  - The expired, never-sent apology (driven) is never counted and never ended, so no last-inch task opens for its harmed person.
  - (b) as worded does not reach that road.
  - State both facts in item 4 so that his choice covers both roads.
- **A8. Stop pointing people at a withdraw in the case room, which no screen offers.**
  - Two new texts point there: the E3 confession page draft ("Withdraw the ended apology in the case room") and E4's `send_ended` field comment ("a human's withdraw in the case room releases it").
  - The withdraw exists only as `POST /api/console/notices/{id}/withdraw`.
  - Correct both texts, and name the screenless act in the ledger or digest.
- **A9. Spell E4's `NOT EXISTS` / `EXISTS` correlation, and align the kicker variant with the holds split.**
  - The correlation to write: `o.tenant_id = n.tenant_id AND o.payload_ref->>'notice_id' = n.notice_id::text`. Today only the approval-id equality correlates the confession arm.
  - The `Kicker` variant keys on `state` and `rail_state` without `harm_correction`. An ordinary notice freshly re-approved reads `approved · dead_letter` raw until the next beat re-arms it. Key it as the holds split does, or say so.
- **A10. U1′'s web fixtures break `npm run build` at U1′'s tip.**
  - `tsc -b` type-checks `src`, tests included (`web/tsconfig.json` `"include": ["src"]`; `"build": "tsc -b && vite build"`).
  - Fixtures carrying `send_ended` or `rail_state` on the typed `CardHolds` or `CardNotice` will fail the build there.
  - Say whether the fixtures cast, or whether U1′'s done accepts a red build.
- **A11. Record PR-186's no-mark decision against PR-177 and PR-181.**
  - Write it as an entry pointing back: it narrows PR-181's "words nothing" to "mints no sentence and adds no element".
  - Put the case-room kicker, and B1's case-room cure, in his weekly screenshot set, so that ruling 147's lock-or-strike reaches changes that carry no mark.
- **A12. Fix the witness wording and the section map.**
  - DL-5′ (13), DL-1 (10) and DL-2 (10) say "literals in order are …" but omit `notice.drafted`, which `compose.py:566` stages for every notice, confessions included. Write "in order, as a subsequence" (U11i's idiom).
  - The model witness's σ "effect set to PENDING_APPROVAL → (6)" reds `effect(s) == s`, not (6).
  - The σ "drop the `open_ended_send_tasks` call" reds (3) first.
  - Section map:
    - §1.6 item 2 (the first action, `CLOSED_LITERALS`, `REFINEMENT`) stands, extended by E2; E5 carries no model text;
    - v4 §2's "sealed (`notice.send_ended`, ordinary notices)" bullet and §3's verifier bullet are unmapped and contradict E2;
    - `recovered.dead_letter_refused` needs a home in `dead_letter_refused`'s return and in §1.2's key list.
- **A13. Correct the prose the ending makes false.** None of it is in E8 or §4.1 row 8:
  - `protect.py:199-227`: its inventory of production writers, and "That second edge has NO PRODUCTION CALLER today";
  - `dispatch.py:984-1003`: "an edge NO statespec Action carries" (the model gains one);
  - `escalation.py:38-42`.
- **A14. Mark the numbers in the canon digest line as provisional.** Write "three … thirty minutes" as ruling 72's provisional settings, as §1.11's own digest words do.

## Could not verify
- Every first red and σ outcome at r17, by a run. I ran no test module. They are judged by reading, except the model numbers (measured) and E10 item 4 (driven).
- Whether B1's cure on the case room meets ruling 147 without the mark. That is the design door's question.
- Whether the web suite is green at base. Not run.
- That the builder's model code equals my in-memory replica of v4's and E2's actions.
- The runtime projections for the class and shard 4.
- CI's Python 3.12 against the local interpreter.

## Closure
- **Container.** `spine-intake-test-pg-4688` was started and removed with `-v` by `db_util`; `docker ps -a | grep -c 4688` → 0.
- **Volumes.** 6 before, and no new volume after (`comm` → 0).
- **Processes.** None of mine alive. The one live `psql` belongs to another agent's container, `-4750`, which I did not touch.
- **Worktree.** `S/4688/wt` was clean (`status --porcelain` → 0 lines) and is removed (`worktree list | grep -c 4688` → 0).
- **Harness.** Refused nothing.
- **No network and no `gh`.** I touched no oracle container (`-1` … `-6`, `spine-scratch-pg`) and opened no walled path.
- **Written only under `S/4688/`:**
  - `explore_v4e1.py`, `canon_cell.py`, `imports.py`, `tooth4_probe.py`, `drive_e10.py`;
  - `drive_e10.log`, which carries one fictional 555-01xx number;
  - `volumes-before-5.txt`, `volumes-after-5.txt`.
- **Two slips, both without effect.**
  - My first `tooth4_probe.py` had a syntax error; I edited the line out and re-ran it.
  - An anchor-printing loop failed on zsh word splitting and printed nothing.

REFUSED
