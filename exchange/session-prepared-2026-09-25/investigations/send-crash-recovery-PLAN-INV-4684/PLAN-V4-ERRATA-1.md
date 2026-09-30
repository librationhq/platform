*Saved by the orchestrator from investigator 4684 (Errata 1 to the send-crash plan v4, ruling 154)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 6 of 6 in that transcript.*

# ERRATA 1 TO PLAN v4: send-crash recovery under the founder's ruling 154 (a confession whose send is ended keeps the law, and a human goes to the person). Investigator 4684, report-only.

## How to read this

- **Status.** This is a standalone document. A maker reads it beside plan v4 (`exchange/session-prepared-2026-09-25/investigations/send-crash-recovery-PLAN-INV-4684/PLAN-V4.md` in C).
- **Precedence.** Where this errata and v4 differ, **this errata governs**.
- **Anchors.** Every anchor is at r17 `fc7782e36257ec80994bf163e0258a5015ae37c5`.
- **Section map** (v4 section → what this errata does to it):

| v4 section | Effect of this errata |
|---|---|
| §1.5, confession bullet ("A confession gets no D3 and no event") | **replaced** by E2 and E1 |
| §1.5, payload keys | **replaced** by E2 (`ended_approval_id`, `to_state`) |
| §1.6 items 2, 3, 5, 6 and 7 (model, generated table, lexicon, DESIGN, canon cell) | **replaced** by E5 |
| §1.7, "Confession:" bullet | **extended** by E1 (the confession law is kept unchanged) |
| §1.8, page facts | **extended** by E3 |
| §1.9 | **extended**: a second new reason word, E1 |
| §1.10, case-room bullet | **replaced** by E4 |
| §1.12 | **extended** by E4 (what holds the card) and E1 (an unclassifiable harmed set) |
| §2, the confession bullet and the "mints three words" bullet | **replaced** by E6 |
| §3, operator bullets and "Ruling 147 does not attach" | **replaced** by E4 |
| §4.1 rows 1, 2, 5, 7, 9, 10, 11, 13 and 14 | **amended**, and rows 18–22 **added**, by E8 |
| §4.2, the cell and its digest | **replaced** by E5 |
| §5.3 DL-1's key set, DL-5, the model witness | **amended or replaced**, and two web witnesses **added**, by E7 |
| §5.4 | **amended** by E7 |
| §7 | **replaced** by E10 |
| §8 | **amended** by E9 |
| §9 | **extended** by E11 |

## Read first

**1. Ruling 154's commitments can all be met by this unit without touching the confession law.** They are:
- a new apology needs a new correction (the law as it stands);
- the page says so;
- a last-inch task opens for each harmed person;
- no surface reads the dead confession as pending.

**2. One consequence of keeping the law falls on a card reopened for correction. It is the founder's to choose (§7 item 4).**
- `correction_holds` holds a reopened card's return on every harm correction that has no confession whose *honest end* is sealed (`notice.resolved` or `notice.expired`; `correction.py:341-378`, `:406-408`).
- A confession whose send was ended stays `approved`, and it is never dispatched, so it can never be resolved or expire. A withdraw is not an honest end.
- Re-confessing the same correction is refused while any of its confessions is armed or not approved (`confession.py:1321`).
- **So the ended confession's correction holds `awaiting_confession` for ever, and the card never returns to its terminal, even after a new correction's confession flies and ends honestly.**
- The same state is reachable today by an expired, never-sent apology. This unit adds a second road into it. It does not create the class.
- An active card is not affected: `correction_holds` governs only `reopened_for_correction` (`holds.py:310-312`).

**3. Two bytes-level findings shape the design.**
- **`outcome_unknown` is not true of an ended confession.** Its meaning is that a send left and its answer never came back, and the ended confession's send never left. No existing reason word is true of it: `unreached_timeout` says a clock ran out; `channel_failed` says a channel is dead; `endpoint_suppressed` says the endpoint is suppressed. By the founder's own precedent (0094, quoted in ruling 131) **a second new reason word is owed** (E1).
- **`CaseRoom.tsx` is a ruled surface.** Its rendered strings must each equal a ratified fragment (`test_console_panel_sentences.py`, tooth 4 at `:1210`, with `CaseRoom.tsx` at `:137`). `Holds.tsx` is unruled (`:200-204`).
  - So ruling 147's mark, "DRAFT, not locked", can be added to `Holds.tsx` as the Ledger control's was.
  - On `CaseRoom.tsx` the mark is a string the census refuses. **That is the hand's decision, not the founder's** (E4).

## Basis

- **Tips.**
  - Product: r17 `fc7782e3` in W2's object store (`git -C W2 rev-parse claude/r17-integration` gives `fc7782e3…`), read with `git show`/`git grep`.
  - Records: C `822cd0bb` for ruling 154, verbatim; C HEAD is now `6be19d3e`.
- **Read:**
  - v4, whole;
  - ruling 154 and the hand's reading of it;
  - `confession.py` (`confession_reach:1436-1580`, the guard `:1306-1347`, the slot `:505-521`);
  - `correction.py:169-474`;
  - `holds.py`, whole in its classes and `read_holds`;
  - `notice_read.py:242-306`;
  - `CaseRoom.tsx:83-145`;
  - `Holds.tsx:125-150`, `:432-529`, `:605-717`;
  - `escalation_read.py:170-216`;
  - `restore_reach.py:584-800`;
  - `test_console_panel_sentences.py:1-230`.
- **Computed, not run.** The canon-leg parse of `test_assignment_words.py:87-118` was run in `python3` over `git show fc7782e3:ARCHITECTURE.md`, with the revised cell substituted (E5). **No test, container or database was run. Every first red and sabotage outcome is predicted.**
- **No worktree:** `git worktree list | grep -c 4684` gives 0.
- **Clock:** 2026-09-30, 17:44–17:54 IST (`date`).
- **Effort:** extra-high, as defined.

---

## E1. A human goes to each harmed person (ruling 154, with ruling 131's task)

**Why nothing opens today.**
- The ended confession has zero delivery rows.
- `derive_unreached` groups delivery rows (`restore_reach.py:439-462`), so the sweep never sees these people.
- `confession_reach` would report each of them `no_delivery_record` (`confession.py:1443`, `:1567-1578`).

**The opening.** It happens in the ending's own transaction: v4's D1–D2, then the confession branch, D3c (E2).
- A new function `restore_reach.open_ended_send_tasks(cur, *, tenant_id, notice_id, card_id, member_refs) -> int`:
  - It runs inside the caller's transaction and opens none of its own.
  - `high = _high_need(cur, tenant_id, notice_id, set(member_refs))` (`restore_reach.py:584`), exactly as the sweep classifies a confession's people.
  - Per member, in sorted order:
    - the named-resolution check (`:764-770`'s statement): a person a named human already closed on this notice is skipped;
    - `INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id, member_ref, reason, high_need) VALUES (…, 'send_ended', m in high) ON CONFLICT (tenant_id, notice_id, member_ref) WHERE resolved_at IS NULL DO NOTHING RETURNING task_id` (the opener's own statement, `:771-779`);
    - for a row returned, stage `restore_reach.opened` with the sweep's exact payload: `task_id, notice_id, member_ref, reason, high_need, _actor {system_job, notify.restore_reach}` (`:782-797`).
  - It returns the count opened.
- **Who is tasked.** `member_refs` = `confession_reach(conn, tenant_id=…, notice_id=q)["harmed"]`: the set the named human signed, read from the approval's bound snapshot, never from the rows (`confession.py:1536-1559`). This is the same set `_reach_holds` reads.
  - `confession_reach` uses `conn.cursor()` and no transaction of its own, so it runs inside the ending's transaction.
  - It needs A bound, and the confession keeps A.
  - `dispatch.py` imports it from `notify.confession`. The first import level shows no cycle: `confession.py:56-64` imports `criteria.people`, `compose`, `freeze`, `reasons`, `route.apply`, `statespec.model` and `tenancy`, and none of those imports `dispatch` (`git show` of each).
- **The reason word.**
  - First choice: **`send_ended`** — "the send to them was ended before it left; the machine will not send it on this approval". It is the same fact the literal `notice.send_ended` records, spelled the same in another registry. The lexicon's warning about one word in two registries (`lexicon.ts:29-34`) is about one word with two meanings, and this word has one.
  - Second choice: `ended_unsent`.
  - Refused: `never_sent`. It is already `correction.py`'s return-hold word, meaning "withdrawn unsent … and no last-inch task" (`:188-190`), which would contradict an open task.
- **Idempotent.**
  - D2's compare-and-swap is single-winner, so the ending, and with it the opening, happens once.
  - 0091's partial unique index and the named-resolution check make a re-run open nothing.
  - The sweep never re-opens these people: they have no rows.
  - A person a named human closed stays closed (G-J3-e's rule).
- **Refusal isolation (the sweep's P2-2 law, one notice over).** If `_high_need` raises `UnclassifiablePerson` (a ValueError), this item's transaction rolls back and the other candidates continue.
  - Nothing is ended, sealed or tasked for it.
  - The belt on `claim_for_send` keeps it off the wire, because it is still due.
  - The step adds `recovered.dead_letter_refused += 1`, and to `trouble`: `dead_letter: notice <id>: <n> person(s) the sealed traces cannot classify`. That is a notice and a count, never a person (ruling C3-4's log law).
  - It stays loud every beat until the record is repaired. This is a named ceiling.
- **What the human sees.**
  - `GET /api/console/escalations` lists each harmed person with `reason: "send_ended"` (raw until seated, `Escalations.tsx:343`), `high_need`, `notice_harm_correction: true` ("a HARMED person owed a confession", `escalation_read.py:205-214`) and `notice_state: "approved"`, under the unchanged kicker "unreached", which is true (`Escalations.tsx:324`).
  - They close it by the incumbent `POST /api/console/escalations/{task_id}/resolve` (`console_api.py:2128`), with their name and how they reached the person, sealing `restore_reach.resolved`.
- **No apology words reach anyone not entitled to them.**
  - The escalation row carries no body (`escalation_read.Escalation`, `:170-215`).
  - The page carries neither a person nor words (E3).
  - The confession's words stay in the case room's notices read, which names no resident (the Q-13 posture).
  - The only read joining a person to the words is the gated export, which is unchanged.
- **Only confessions are tasked.** An ordinary ended send returns to the approval gate, and its audience is reached by the fresh approval's send (v4 §1.7).

## E2. The ending is sealed for a confession too (B1; PR-182; ruling 154)

**D3c — the confession branch** (replaces v4 §1.5's "A confession gets no D3 and no event"). It runs in the same transaction, after D2, when `locked.harm_correction`:
1. **Stage the ending first**, so the chain reads the ending before the people:
   ```python
   cur.execute("INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
               "VALUES (%s, %s, 'notice.send_ended', %s)",
               (tenant_id, locked.card_id, json.dumps({
                   "notice_id": notice_id, "from_state": "approved", "to_state": "approved",
                   "ended_approval_id": str(A), "outbox_id": item,
                   "counted_failures": attempt_count,
                   "approved_at": approved_at.isoformat(), "ended_at": dead_lettered_at.isoformat(),
                   "count_threshold": REFUSED_AFTER_ATTEMPTS,
                   "min_age_seconds": DEAD_LETTER_MIN_AGE_SECONDS,
                   "correction_event_id": correction_event_id,      # from confession_reach
                   "last_inch_tasks": n,
                   "_actor": {"type": "system_job", "ref": "notify.dispatch"}})))
   ```
   `n` is the count `open_ended_send_tasks` returns. Staging takes it after step 2, still in the same transaction; `staging_seq` keeps the order as staged (0096; `fold.py:266-279`).
2. `open_ended_send_tasks(…)` (E1).
3. **No compare-and-swap on the notice and no `complete_protect`.** The notice does not leave flight. The confession law is untouched (`reassess.py:68-84`; `confession.py:1321-1347`).

**Ordinary-notice payload** (replaces v4 §1.5 D3 step 2's keys):
- `superseded_approval_id` becomes **`ended_approval_id`**, one name for both branches;
- `"to_state": "pending_approval"` is added.

**The model's second edge** (`statespec/model.py`, after `notice_send_ended_{j}`):
```python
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
- `REFINEMENT` gains `"notice_send_ended_kept_": ("notice.send_ended",)`. Both prefixes map to the one literal, so prefix overlap cannot choose wrong. `notice_withdraw_` and `notice_withdraw_approved_` already share `notice.withdrawn` the same way.
- Self-loops are lawful in this model: `operator_ratify`'s `TRIAGED → TRIAGED`, `model.py:809-821`.
- The explorer's invariants and diamonds hold by reading. The state does not change, so I1–I7 hold. An overlay move leaves `_has`'s guard and the identity effect confluent.

**The chain against the model.** For a confession:
1. `notice.approved` (A) — C1b's approval;
2. **`notice.send_ended`** (`to_state: approved`) — `notice_send_ended_kept_0`;
3. `restore_reach.opened` × n — ledger-scoped, with no REFINEMENT row, like `report.received`;
4. `page.sent` — where a contact and a window exist;
5. then human acts: `restore_reach.resolved` per person, and `notice.withdrawn` (`notice_withdraw_approved_0`, `approved → withdrawn`, `:643-657`).

**A skeptic reads, in order: the apology's send ended, a human sent to each person, each person reached by a named hand.**

## E3. The page's words for an ended confession

- Arm 4 already pages a confession: `DEAD_LETTER_AWAITING`'s second arm is `harm_correction AND state='approved' AND approval_id = dead_letter_approval_id` (v4 §1.8).
- **Confirmed and extended.** `extra` gains `"harm_correction": <bool>` (not person data), so the words can be chosen by the page's own facts. `PAGE_FACTS` gains the key.
- **Draft words for a confession, DRAFT and not seated** (this replaces v4 §7's confession page text):
  > *"An apology to people our guidance harmed was ended before it went out: it failed {count} counted times since it was approved at {approved_at}, and it will not go out on that approval. The law confesses a correction once, so a new apology needs a new correction. A last-inch task is open for each person it was meant for, so that a named human reaches them. Withdraw the ended apology in the case room."*

## E4. No surface reads the dead confession as pending; what holds the card

**What the store says.**
- The notice stays `approved`, as the law requires.
- The store's gates keep counting it live: 0126's stored terminal holds (`approved`, `dispatching`, `notice_active`); `protect.py`'s discharge compare-and-swap; the model's `NOTICE_IN_FLIGHT` (`model.py:124`).
- To exclude it there would let the store refuse *less* than the model. **So the card stays held while the dead confession is `approved`.** Only the reads change, and they name the hold truthfully.

**The reads.**
- **`console/notice_read.py`.**
  - `CardNotice` gains `rail_state: str | None`: the raw `spine.outbox.state` of the notice's `notice.dispatch` item, or `None`.
  - `_NOTICES` (`:294-306`) gains `LEFT JOIN spine.outbox o ON o.tenant_id = n.tenant_id AND o.side_effect_type = 'notice.dispatch' AND o.payload_ref->>'notice_id' = n.notice_id::text`. 0097 allows one item per notice, so there is no fan-out.
- **`console/holds.py`.** `in_flight` (`:293-299`) gains `AND NOT EXISTS (… spine.outbox o … <DEAD_LETTER_AWAITING>)`, with the notice aliased `n`.
  - A new list, `CardHolds.send_ended: list[NoticeHold] = []`, is the complement within `NOTICE_IN_FLIGHT`.
  - **The two lists' union is exactly the store's clause, so no hold is hidden.**
  - The docstrings say this. The `send_ended` field comment: "an approved notice whose send the machine ended (rulings 130, 154): it holds the card, as the store counts it in flight, and it will never fly on this approval; a human's withdraw in the case room releases it".

**The components.**
- **`CaseRoom.tsx`, `Kicker` (`:134-145`).**
  - When `n.state === 'approved' && n.rail_state === 'dead_letter'`, `parts` starts with `n.state, n.rail_state` (raw), instead of `sentence('notice_state:approved')` (`lexicon.ts:337`, "signed, not yet sent"). The kicker then reads `approved · dead_letter · harm correction` through the existing `parts.join(' · ')`.
  - **No new string literal is rendered. No sentence is minted.**
  - `CardNotice`'s TypeScript type (`:83`) gains `rail_state?: string | null`.
- **`Holds.tsx`.** `CardHolds` gains `send_ended?: NoticeHold[]`, read as `?? []`. The shape guard (`:613-619`) admits it undefined or an array.
  - The audience rows' `live` (`:698-699`) becomes true for a slot on `in_flight` **or** `send_ended`. The store refuses a discharge while the confession is approved, so no act is offered that the store would refuse.
  - `clear` (`:640-650`) also requires `send_ended` empty, so the calm never speaks over it.
  - A new block after the in-flight block renders each row with the incumbent `NoticeRow`, whose kicker text becomes a prop:
    - `send_ended`, in the machine voice, for these rows;
    - the header `${n} · send_ended`;
    - the mark `<p className="exportnote">DRAFT, not locked</p>` as the block's first child (the Ledger control's precedent, PR-177/PR-178, existing tokens only).
  - `NoticeRow`'s meta sentence for an approved notice is unchanged and true: "an approved notice is recalled in the case-room".

**Ruling 147 attaches to both components** (each words or adds a rendered element; PR-181's test: "adds, moves and words nothing").
- A design door that built neither judges both.
- **The mark:**
  - **on `Holds.tsx`: yes.** It is an unruled surface (`test_console_panel_sentences.py:200-204`), and tooth 4 does not scan it.
  - **on `CaseRoom.tsx`: the hand decides.** The string "DRAFT, not locked" is in no A43/A44 row for that surface, and tooth 4 (`:1210`) would go red.
  - My first recommendation: a checker change under ruling 64 admitting ruling 147's exact mark string on every surface, with a third cite shape naming ruling 147, register-entered.
  - My second: no mark on `CaseRoom.tsx`. The changed kicker renders only machine values through a ratified slot, and the design door still judges it.

**What holds the card, truthfully named, and what releases it** (extends v4 §1.12).
- **While approved:** the store's in-flight clause. The holds read and panel name it `send_ended`; the case room names it `approved · dead_letter`. **Release:** a human withdraws it (`POST …/notices/{id}/withdraw`, `console_api.py:1617`, sealing `notice.withdrawn` in their name).
- **Then, on an active card:** the confession seated its own audience slot (`confession.py:516-521`), and a withdraw does not serve it (`test_statespec.py:339-346`). The unserved slot holds the card (the discharge law), named in `unserved`.
  - **Release:** a named human's discharge (`…/audiences/{idx}/discharge`), sealed `protect.obligation_discharged` with their reason — for instance, that each harmed person was reached by hand.
  - The last-inch tasks gate no terminal, because `terminals_unblocked`'s clauses are overlay, obligations, in-flight and open escalations (`holds.py:7-18`), so resolving them releases nothing by itself. **Nothing here makes the card quietly closable: every release is a named human's sealed act.**
- **On a reopened card:** the return is held by the old correction for ever (Read first, item 2; §7 item 4).

**A ceiling, named.** `LateDisposition.tsx`'s pending facts line counts `data.holds.in_flight.length` (`test_console_panel_sentences.py:221`). It will not count a `send_ended` hold. Its own "Clearing these is not readiness" stands, and the surface is unlanded and docketed (PR-30).

## E5. The homes that move (replaces the numbers in v4 §1.6 items 3, 5 and 6, and §4.2's cell)

**`TRANSITIONS.generated.md`.** Predicted by reading:
- 7144 states, unchanged;
- **30,620 transitions** (+292 +292). Both new edges carry the guard of `notice_withdraw_approved_0`, which fires 292 (`:55`);
- **48 actions.**
- The generator's printed numbers go in the commit.

**Lexicon (`lexicon.ts`).**
- Three `null` keys: `event:notice.send_ended`, `reason:outcome_unknown` and `reason:send_ended`. The reason keys go in alphabetical order among `:405-418`.
- The header is re-counted by its own rule: **121 keys · 26 with a sentence · 95 `null`**; `event` 9 of **94**; "eighty-four" becomes **eighty-five**; the reason axis becomes **3 of 5**, and only `notice_state` stays total.

**`DESIGN.md`** (list and counts only, PR-118's bound, `9133c95e`'s form).
- §11-A20: `TOTAL over 121 words`; `… 94 · … · \`restore_reach_tasks.reason\` 5, **126 in all**`; `it is 94 event literals and 126 words in all`; `95 still wait`.
- §11-A35: **"NINETY-FIVE …"**; the clause "0127's three governed-handoff words, 0128's `verification.negative` and 01NN's `notice.send_ended`, `outcome_unknown` and `send_ended`."; `TOTAL over **121 words** (the six registries' 126, minus the five raw ones)`.
- The list gains `event:notice.send_ended`, `reason:outcome_unknown` and `reason:send_ended`.
- Every number is re-derived by the maker from `test_console_lexicon`'s functions.

**The migration (01NN).**
- `restore_reach_tasks_reason_check` gains two arms, `outcome_unknown` and **`send_ended`**. The second is commented: `-- rulings 130 and 154 (2026-09-30): the machine ended a confession's send before it left; a new correction is needed, and a named human goes to the person`.
- The reason COMMENT names five facts.
- The literal's note covers both branches and the payload keys of E2.

**`test_migrations`.**
- `KNOWN_WIDENINGS`' reason entry becomes `("01NN", "spine.restore_reach_tasks.reason", "0094", ("outcome_unknown", "send_ended"))`.
- The rest of v4 row 13 is unchanged.

**`db/apply_harness.py`.** Both new reason words land on a real task row, and `seemed_quiet` still refuses.

**Canon's cell** (replaces v4 §4.2's text and digest).
- It replaces the same one line, `ARCHITECTURE.md:997` (70 bytes, sha256 `4cbbd4b2…a9bd`).
- **The replacement is 807 bytes with its newline, sha256 `10c4f7d03c509bc4bcaa2b5f90c8e2ba3642e7109fdd6d629431b78683f2ff2d`:**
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
- **Parse, computed:** canon goes from 93 to 94 words and adds exactly `notice.send_ended`. The gloss holds no `)` and no `·`.
- If the migration is not numbered 0129, the builder re-computes the bytes and the digest.
- **Canon enumerates no reason word and no page kind** (grep at `fc7782e3`: 0 hits), so `send_ended` as a reason has no cell.

**Digest lines** (replace v4 §4.2's):
> "New word in canon's closed table: `notice.send_ended` — the machine ended an approved notice's send after three counted failures to go out over at least thirty minutes; an ordinary notice waits for a fresh signature, and an apology stays signed but dead, needs a new correction, and a named human is sent to each person it was for. Rulings 130 and 154; enacted under 151; strike it and it is renamed by one migration."

> "`outcome_unknown` — the last-inch reason for a person nobody can say was reached; ruling 131; its sentence waits for you."

> "`send_ended` — the last-inch reason for a person whose apology's send was ended before it left; rulings 130 and 154; its sentence waits for you."

> "`send_dead_letter` — the page kind for an ended send; ruling 130."

## E6. §2, replaced bullets

- **Never re-touches or re-arms a confession.** It seals the confession's ending (`notice.send_ended`, `to_state: approved`) and, in the same transaction, sends a named human to each harmed person (`restore_reach.opened`, reason `send_ended`), under rulings 130, 131 and 154.
- **Mints four words:** the literal, two reason words and the page kind.
  - It seals `notice.send_ended`, `page.sent` and `restore_reach.opened`.
  - It never reads a dead confession as pending on any surface.

## E7. Witnesses (amends v4 §5)

**DL-1's key set** (`SEND_ENDED_KEYS`) becomes `{notice_id, from_state, to_state, ended_approval_id, outbox_id, counted_failures, approved_at, ended_at, count_threshold, min_age_seconds}`.
- Assertion (10) reads `ended_approval_id` A and `to_state` `pending_approval`.
- DL-2 (10) reads the same keys.
- `PAGE_FACTS` gains `harm_correction`.

**DL-5 is REPLACED by:** `packages.spine.tests.test_send_deferral.SendCrashRecovery.test_DL_5_an_ENDED_CONFESSION_keeps_its_approval_SEALS_its_end_and_SENDS_a_HUMAN_to_each_harmed_person`

- **Failure modes:**
  - the machine re-touches or re-arms a confession;
  - its ending is unsealed;
  - no human is sent;
  - a surface reads it as pending;
  - the task leaks the apology's words;
  - a second task or seal on a re-run.
- **Construction** (v4's DL-5 recipe):
  - an ordinary notice sent by `_beat(wire=loop.FakeWire())`;
  - `_correct(card, notice)` (harmed: Okafor), `_beat()`, `q = _confess(card)`;
  - arm is by the route; three stall cycles on q's item;
  - `DEAD_LETTER_MIN_AGE_SECONDS` patched to 0;
  - `sign, ca, ca_path = self._authority()`;
  - an on-call contact inserted, deleted in cleanup;
  - b1 = `worker.beat(self.conn, tenant_id=loop.T1, adapter=loop.FakeWire(), window_at=lambda _: "business_hours", sign=sign, now=loop.NOW)`;
  - the confession's body read beforehand from `GET …/cards/{card}/notices` (`words.body`).
- **Assertions:**
  1. **q's item `('dead_letter', 3)`**;
  2. q reads `('approved', A)`;
  3. exactly one staged `notice.send_ended` for q, with `to_state` `approved`, `ended_approval_id` A, `correction_event_id` the correction, `last_inch_tasks` 1;
  4. `GET /api/console/escalations` lists Okafor for q with `reason: "send_ended"` and `notice_harm_correction: true`, and the escalations JSON does not contain the confession's body;
  5. one staged `restore_reach.opened` for Okafor on q, reason `send_ended`, staged after the ending;
  6. `GET …/cards/{card}/notices`: q's `rail_state` is `dead_letter`;
  7. `GET …/cards/{card}/holds`: q is in `send_ended` and not in `in_flight`;
  8. exactly one `spine.pages` row with `subject_kind = 'send_dead_letter'` and `subject_id` A, whose `page.sent` carries `harm_correction: true`;
  9. the approve route on q answers 409, and the SQL write refuses, naming `outbox_dead_letter_guard`;
  10. b2 opens no second task and stages no second ending;
  11. the resolve route on Okafor's task answers 200, and b3 opens nothing;
  12. withdraw q answers 200; then the holds read has q in neither list, and the rail read omits q;
  13. `_one_authority(sign)`; `_skeptic(card, ca_path)` is GREEN, and q's literals in order are `notice.approved`, **`notice.send_ended`**, `restore_reach.opened`, `restore_reach.resolved`, `notice.withdrawn`, with `page.sent` present for A.
- **First red on base (predicted):** (1). On base, b1 sends q, giving `('executed', 3)`. A FAIL.
- **σs** (one hunk each):
  - apply D3's re-touch to confessions → (2);
  - drop D3c's staging → (3) and (13);
  - drop the `open_ended_send_tasks` call → (4) and (5);
  - drop `rail_state` from `_NOTICES` → (6);
  - drop the `NOT EXISTS` from `in_flight` → (7);
  - drop the named-resolution check → (11).
- **About 20 s**, against v4's 8 s.

**The model witness is EXTENDED:** `test_statespec.TestSendEndedEdge.…` also asserts:
- (6) `notice_send_ended_kept_0` is in `names`;
- its guard is true only at approved;
- `effect(s) == s`;
- `REFINEMENT["notice_send_ended_kept_"] == ("notice.send_ended",)`.
- σ: the effect set to `PENDING_APPROVAL` → (6).

**New web witnesses (vitest, U1′, red first):**
- **`web/src/console/CaseRoom.test.tsx` — "an ENDED confession reads the machine's raw state, never 'signed, not yet sent'".**
  - Fixture: a notice `{state: 'approved', rail_state: 'dead_letter', harm_correction: true}` beside an ordinary approved notice with `rail_state: 'executed'`.
  - Expected: the first kicker's text is `approved · dead_letter · harm correction` and does not contain "signed, not yet sent"; the second still reads "signed, not yet sent".
  - First red: the first kicker reads "signed, not yet sent", so a `not.toContain` FAILs.
  - σ: drop the variant.
- **`web/src/console/Holds.test.tsx` — "an ENDED send is its own block, never 'in flight', its slot stays live, and the calm never speaks".**
  - Fixture: `send_ended: [{notice_id, audience_idx: 0, state: 'approved'}]`, `in_flight: []`, `unserved: [{audience_idx: 0, status: 'unserved'}]`.
  - Expected: no "in flight" text; a block containing `send_ended` and "DRAFT, not locked"; slot 0 reads "obligation · a notice is standing to these people" and offers no "Hold to discharge the obligation"; the calm sentence is absent.
  - First red: no `send_ended` text. A FAIL.
  - σs: `live` from `in_flight` only → the discharge act appears; `clear` without `send_ended` → the calm renders.

**Runtime** (amends v4 §5.4): the class is about 162–222 s and shard 4 about 712–777 s, against the 1,800 s bound. The two web cases run in the web gate, in seconds. A projection, not measured.

## E8. Paths (amends and adds to v4 §4.1)

| # | Path | Change |
|---|---|---|
| 1 | migration 01NN | the reason CHECK gains `send_ended` too; the literal's note covers both branches |
| 2 | `notify/dispatch.py` | D3c; `ended_approval_id`/`to_state`; per-item `UnclassifiablePerson` isolation; `recovered.dead_letter_refused`; the import of `confession_reach` |
| 5 | `paging.py` | arm 4's `extra` gains `harm_correction` |
| 7 | `notify/restore_reach.py` | `open_ended_send_tasks`; prose naming the fifth reason |
| 9 | `statespec/model.py`, `TRANSITIONS.generated.md` | `notice_send_ended_kept_{j}` and its `REFINEMENT` key; regenerated |
| 10, 11 | `lexicon.ts`, `DESIGN.md` | E5's counts |
| 13, 14 | `test_migrations.py`, `apply_harness.py` | E5 |
| 18 | `console/notice_read.py` | `CardNotice.rail_state`; the `LEFT JOIN` |
| 19 | `console/holds.py` | the `in_flight`/`send_ended` split; `CardHolds.send_ended`; docstrings |
| 20 | `web/src/console/CaseRoom.tsx` | the type; `Kicker`'s variant (no new literal) |
| 21 | `web/src/console/Holds.tsx` | the type, guard, `live`, `clear`; the block with the mark |
| 22 | `escalation_read.py:192-195` | prose: five reason words |

## E9. The cut (amends v4 §8)

- **U1′ (maker 4702)** adds DL-5′ (replacing DL-5), the model witness's kept-edge legs and the two web cases.
  - **Done** adds: the two web cases FAIL at their named expectations in `npm --prefix web test`, and the rest of the web suite is green.
- **U2 (the builder)** builds E1–E5 and E8.
  - **Done** adds: the web gate; `test_console_panel_sentences` green (the `CaseRoom.tsx` change adds no literal; the mark lands only on `Holds.tsx` unless the hand rules otherwise, E4); `test_human_act_actor` green (no module gains a `"human"` constant; `open_ended_send_tasks` stages `system_job`).
- **The ordinary door's cell check** reads the cell against **rulings 130, 154 and 151** and against the store: canon equals the store both ways, and the gloss is true of D3, D3c, E1, the payloads and both model edges.
- **The bypass door's census** is unchanged. E1 adds no wire call.
- **A design door (ruling 147)** that built neither component judges `CaseRoom.tsx`'s kicker variant and `Holds.tsx`'s block with its mark. Its report is carried by the landing.
- **U3 (the hand)** adds:
  - the digest lines of E5;
  - the `CaseRoom.tsx` mark decision (E4), and its register entry if the census changes;
  - §7 item 4 to the founder.

## E10. §7 after the ruling (replaces v4 §7)

**The confession fork is ruled (154) and leaves this list. What remains his:**

1. **Words to seat** (SR-5, all DRAFT and not seated; the keys stay `null`):
   - `reason:outcome_unknown` (v4's draft);
   - **`reason:send_ended`:**
     > *"the send to them was ended before it left, and the apology will not go out on that approval — a named human goes to them."*
   - `event:notice.send_ended` (v4's draft);
   - the ordinary page (v4's draft);
   - the confession page (E3).
2. **The provisional numbers** (ruling 72): v4 §1.11's four, with its drafted register row and digest words.
3. **The count fork (A8),** as in v4 §7 item 3: (a) one count, first; (b) re-validation refusals only, second.
4. **Keeping the confession law, on a card reopened for correction (Read first, item 2).** The ended confession's correction holds the return for ever. His choice:
   - **(a) Accept it.** The card stays reopened, and its holds read says `awaiting_confession` for the old correction. Cost: the card never returns to its terminal.
   - **(b) A correction whose confession the machine ended is complete when every harmed person's last-inch task is resolved by a named human.** This is canon's own "the human accepting IS the terminal" (`correction.py:273`, citing ARCHITECTURE.md:1125-1130), applied to this correction. It changes `correction_holds`' rule, the one read both the terminal organ and the console use. It would be its own unit, with canon's text for §5.9's return row brought to him in exact words (ruling 95).
   - **(c) A new correction supersedes the old one by name.** A change to the correction law.
   - **Recommendation:** (b) first, because it is ruling 154's own "a human goes", made the correction's end; (a) second.
5. **F-3,** the screen for the rail read: unruled. It stays API-only.

## E11. Could not verify (adds to v4 §9)

1. That a withdrawn confession's own slot stays `unserved` on an active card. This rests on `confession.py:516-521`, the model's `test_statespec.py:339-346` and `holds.py`, not on a drive.
2. That `test_console_panel_sentences`' tooth 4 ignores `CaseRoom.tsx`'s comparison literals in the `Kicker` body, as it does the incumbent `n.urgency === 'urgent'`.
3. That no deeper import makes `dispatch.py → notify.confession` a cycle. Only the first level was checked.
4. The model's 48 actions and 30,620 transitions. Predicted by reading.
5. That `_high_need` classifies every confession snapshot this campus seals. It is the sweep's own use; `UnclassifiablePerson` is isolated per item.
6. The reopened-card consequence, argued from `correction.py:341-378`, `:406-408` and `confession.py:1321`, not driven.

## Closure

- **Written:** nothing, in any tree.
- **Commands:** every command was a read of immutable commits (`git show`, `git grep`, `git log`, `git diff --stat`, `rev-parse`), or `python3`/`shasum` over their text.
- **Not done:** no worktree, no container, no network, no `gh`.
- **Walls:** no walled path and no vault path. Fictional data only.
- **This message is the whole Errata 1 to plan v4.**
