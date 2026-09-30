*Saved by the orchestrator from door 4688 (the send-crash plan's Amendment 1, judged at r17)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 4 of 4 in that transcript.*

# DOOR 4688 — plan v3 for send-crash recovery as amended by PLAN-V3-AMENDMENT-1 (rulings 130, 131), judged against r17 at `8255e63d`

## Basis

- **Records checkout C is at `bc045753`.** From it I read:
  - `PLAN-V3-AMENDMENT-1.md`, whole (72,527 bytes, 818 lines by `wc`);
  - `PLAN-V3.md` §1.1–§1.6;
  - PR-152 (`PRESUMED_RULINGS.md:1622-1630`).
- **Rulings file.** Rulings 130, 131, 147 and the correction at the foot of `exchange/RULINGS_2026-09-30.md`, read at `origin/main` `aec4670b` via `git -C W2 show`.
- **Bytes judged.** Everything was read from W2's object store at `8255e63d9639cc98abae8853d6a7fb926fc97ed4` (`git show` / `git grep <sha>`), and at `1be34465` and `55a1000c` for comparison.
  - I created no worktree. Reading settled every question I had.
  - `git -C W2 worktree list` shows no worktree of mine.
- **W2 itself** is at `5d5a58eb`. Neither `aec4670b` nor `8255e63d` is its ancestor (`merge-base --is-ancestor` → 1, twice). I judged at `8255e63d`, as the brief directs.
- **What changed between the plan's anchor and r17:**
  - `git diff --stat aec4670b 8255e63d` names 27 files.
  - The same command from `1be34465` to `8255e63d`, over this unit's paths, names 9 files: `0127`, `api/app.py`, `api/console_api.py`, `console/holds.py`, `escalation.py`, `notify/freeze.py`, `notify/templates.py`, `test_governed_handoff.py`, `worker.py`.
  - Unchanged, so every anchor the plan takes in them holds: `dispatch.py`, `send.py`, `compose.py`, `reassess.py`, `lifecycle.py`, `restore_reach.py`, `correction.py`, `confession.py`, `locking.py`, `paging.py`, `dispatch_read.py`, `escalation_read.py`, `db/apply_harness.py`, `test_send_deferral.py`, `test_paging.py`, `test_restore_reach.py`, `test_schema_immutability.py`, `test_console_lexicon.py`, `test_living_loop.py`, `test_third_party_verifier.py`, journey 3, `Escalations.tsx`, `Dispatch.tsx`.
- **I ran nothing and started no container.** Every conclusion below rests on reading. Where PostgreSQL's semantics carry weight — a later statement's new snapshot, a skip on a held row — I rely on my own earlier drives, `drive_b1.log` and `drive_b1_amend.log`.
- **Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.

## Findings

**1. Anchors at `8255e63d`.** Anchors in unchanged files hold. In the changed files they moved as follows:

| Plan's anchor | At r17 |
|---|---|
| `console_api.py` `_conn` `:341` | `:351` |
| `/quarantine` `:691` | `:701` |
| notices read `:962` | `:972` |
| withdraw `:1607` | `:1617` |
| approve `:1765` | `:1775` |
| reject `:1861` | `:1871` |
| page ack `:2849` | `:2859` |
| `worker.py` `_pending_items`' pending filter `:828` | `:842` |
| `_dispatch` `:833` | `:847` |
| `_Partial` `:1210` | `:1232` |
| `beat` `:1646` | `:1694` |
| organs `:1714…1788` | `:1762…1836` |
| page-organ gate `:1788-1791` | `:1836-1839` |

- The organ order is unchanged: emergency_handoff, understanding, lifecycle, dispatch, last_inch, chain, terminal, ratified, workorder, stale, page.
- **0127's page-subject CHECK** was last defined at `:1881-1883`; at r17 it is at `:1897-1898`, still four kinds. `0127:178` is unchanged.
- **`lexicon.ts`.** The header runs `:36-67`; "3 of 3" is at `:78`; the reason keys run `:405-418`. The pair already moved the counts to "118 keys · 26 with a sentence · 92 `null`" (`:67`). So the plan's target 118/26/92 is r17's starting point, and this unit's target is **119/26/93**.
- **`DESIGN.md`.** §11-A35 (`:930`) already reads "NINETY-TWO" after the pair, so this unit takes it to NINETY-THREE. §11-A20 (`:914`) must be re-derived by the test.
- **`test_migrations`.** The stripped ALWAYS anchor is **106** at r17 (`:1729-1731`; the pair moved it 104 → 106), so this unit moves it to **107**.
- **`test_tenant_coherence`.** The governed-FK pin is **53**, not the plan's 50.
- **Migration number.** The pair's migration holds 0128 (`db/migrations/0128_the_reporter_is_asked.sql`). This unit's migration, its `ALLOWED_WEAKENINGS` key and its probe name take the next free number at integration: 0129 if nothing else lands first.
- **`test_governed_handoff.py`** `:3141`, `:3168` and `:3187` are unchanged. `:3203` reads one key only.
- **`escalation.py`** `:38-42` and `:155-191`, and **`freeze.py`** `:43-59` (the `set_freeze` no-op refusal), are unchanged. The pair's hunks in those files come after these lines.
- **Journey 3** hashes to `6a16e7bf…` at r17 (`shasum -a 256`), equal to `stranger_sources.json:19`. The pair re-bound line 17 (journey 1), so this unit's one-line re-binding does not collide with it.

**2. Where the pair's bytes meet this design.**

- **`_dispatch`.** At r17 it sends the ride-back asks after `release_deferred`, in its own catch, and adds `ride_back` to the report only when non-zero (worker.py diff `@@ -868 +882`). v3 §1.2's replacement code predates this (A3).
  - The same organ now carries a second wire call, `adapter.send` at `ride_back.py:636`. It is single-winner by its own card+ask lock (`:394-405`) and its `AND state = 'sending'` compare-and-swap (`:652-658`).
  - It is not this unit's, but the bypass door's census of every path to a wire must name it.
- **The pair's other organs.** Its lifecycle housekeeping (`_expire`) and its terminal close (`closable`) touch neither the outbox nor delivery rows.
- **The approval table is shared, but nothing crosses.** The ask route writes its own `spine.approvals` rows (`ride_back.py:541-549`). Every statement of this unit reaches `approvals` only through a notice's `approval_id` or the item's `dead_letter_approval_id`: `_DEAD_LETTER_DUE`, the guard, arm 4, and the read's `dead_lettered`. So an ask's approval can neither satisfy the dead-letter guard nor be ended by it.
- **`askable` does not move.** The ask gate needs `protect = 'protect_complete'` (`ride_back.py:252-253`). D3's `complete_protect` cannot complete a track whose slot is unserved.
- **Page lane and escalation.** The pair changed neither `paging.py` nor the page-subject CHECK. `escalation.open_task` is an extraction (`escalation.py:314-341`), and the draft arm at `:159-191` is unchanged.
- **`freeze.py`.** The pair's change is the extraction of `send_frozen` (`:108-122`). **D16 does not change `freeze.py`**: its cure is `dispatch.py::_release`, and it reads the version columns, not `send_frozen`.
- **Census anchors, from this unit's migration:**
  - ENABLE ALWAYS: 106 → 107. The guard's one literal statement counts, because the count is `ENABLE\s+ALWAYS\s+TRIGGER` over comment-stripped text (`test_migrations.py:1730`).
  - RLS: 64 → 64. No new table.
  - Governed FKs: 53 → 53.
  - RI triggers: 456 → 456. No foreign key.
  - Surfaces: 85 → 85. No new relation.
  - No census pins the outbox's columns (grep of `pg_attribute`, `information_schema.columns` and `pg_trigger` users).
  - **`KNOWN_WIDENINGS` (`test_migrations.py:1428-1452`) is an instrument the plan does not list.** Two entries are owed (A2).

**3. The witnesses, at r17.**

- **The ten committed at `55a1000c`.**
  - `test_send_deferral.py` and journey 3 are unchanged between `1be34465` and `8255e63d`, so the witness commit and U1′'s journey-3 edit apply cleanly on r17.
  - Everything they borrow is at the same lines at r17: `CutCCursor` `:283`, `cutc_watch` `:328`, `GovernedHandoffCutCConcurrency._until` `:736`, and the living loop's helpers.
  - By reading, the pair's additions are inert on a campus with no approved ride-back ask. `send_due` finds nothing due. `housekeep`'s errors ride under `lifecycle.ride_back`, never in `errors`. The only pair test that reads the dispatch report asserts the unconfigured case (`test_verification.py:2814`).
  - So maker 4702's ten first reds should stand on r17. **They were measured on `1be34465` and must be re-taken there (A6).**
- **The six new witnesses.**
  - DL-1 (3), DL-2 (1), DL-3 (2), DL-4 (1), DL-5 (1) and FC (1), and journey 3's `2 != 3` at `:349`, all hold by reading. Every product path they exercise is unchanged at r17.
  - **DL-2 and DL-4 cannot be built as written (A4).** Their "three stall cycles" claim an item that `_approved_notice` (`55a1000c:616-621`) never arms, so `self._item(notice)[0]` is `None` and `claim_for_send` raises.
  - **DL-1's assertion (7)** counts every `spine.pages` row, and arm 3 would add pages for any open high-need task on the shared campus (A5).
  - **FC's three legs are sound.** 0068's trigger bumps the version on every UPDATE of `send_policy` and `tenant_send_freeze` (`0068:32-50`). A campus's first freeze INSERTs version 1 (`0067:40`) against a pinned 0 (`dispatch.py:420`).

**4. D13's edge.**

- **(a) A stale approval cannot fly, by reading.**
  - A due item is refused at the claim, by the belt on `claim_for_send`.
  - A dead item leaves `dead_letter` only through the store guard's one shape: a fresh approval of an ordinary, approved notice newer than the dead letter.
  - D3 detaches A, so `current_epoch` refuses it outright (`dispatch.py:353-361`).
  - `record_approval` always inserts a new approval (`compose.py:850-858`).
  - The rearm pins B at the next claim, and the fence's approval leg compares B.
  - **No path — drain, reaper, `resume_send`, `release_deferred`, `_arm_approved` (0097), or a direct `run_send` — reaches A.**
- **(b) It cannot re-send to anyone already reached.** `_DEAD_LETTER_DUE` requires `dn.state = 'approved'`, and rows mint only when a notice leaves `approved` (`send.py:650-727`; the only writer of `'approved'` is `compose.py:860`, from `draft`/`pending_approval`). A dead-lettered notice has zero rows, so nobody was reached, and a fresh approval re-derives the newest audience.
- **(c) Surfaces that read "approved" for a dead item: two.**
  - **The confession (by design; A7).** It stays `approved` under A, so it reads "signed, not yet sent" (`lexicon.ts:337`), appears in the holds read's `in_flight` list (`holds.py` via `NOTICE_IN_FLIGHT`), and is held by 0126.
  - **The sealed record, for ordinary notices.** D3's move stages nothing, so the chain keeps A as the notice's last word: see B1.
  - For an ordinary notice the case room reads `pending_approval`, "awaiting signature" (`:348`), which is true.
- **Deadlocks.** By reading, the dead-letter transaction cannot deadlock.
  - Card → notice is the parent order everywhere: `lock_notice_parent`, `record_approval`, `_end_notice`, `reassess`, `ride_back._lock` and `approve`.
  - A claimant and D1 never share a notice, because 0097 allows one item per notice and D1 takes only `pending` items.
  - D2's wait is on single autocommit claims.
  - **D1 can still wait on a peer frozen while holding the card**, not only on "short human-act transactions" (A10).

**5. The freeze window.**

- **The cure makes "a freeze ends no send" true, by reading.**
  - A freeze or a cap refused at the claim writes nothing (`dispatch.py:722` before `:725`).
  - Between claim and fence, `_HELD_SINCE_CLAIM` sees the version move on each of the three switches, so `_release` does not count.
  - A freeze after the fence cannot strand an item. `_move`'s freeze legs leave rows `queued` under a `dispatching` notice, which is never a strand (`send.py:236-241`). So a freeze never feeds a reset.
- **Witnesses.**
  - FC holds the claim-to-fence window: the tenant freeze at `WIRE_ENTRY`, the cap, and the global freeze at `FENCE`, with a fourth assertion that nothing is ended.
  - The claim-time half holds by construction. No witness asserts its count; journey 4's frozen beat asserts `pending` only (A11).

**6. What a person sees.**

- §7's sentence for `reason:outcome_unknown` and both page texts are marked "DRAFT, not seated". They are carried in no code, and the lexicon key is `null`, so the word renders raw (`Escalations.tsx:343`, unchanged). Nothing is rendered as seated.
- The `rail` read is API-only (F-3).
- **The plan never cites ruling 147** (A9). By its own paths no operator screen is new or changed: only lexicon data and raw words through unchanged components. So ruling 147's design door and its "DRAFT, not locked" mark do not attach, but the plan should say so.

**7. Not foreseen by the plan.**
- The second wire path now inside `_dispatch` (finding 2).
- Crash reaps counting toward ending a send (A8).

## BLOCKING

**B1. D13 returns a named human's approved notice to the fresh-approval gate without an event, so the sealed record goes on reading the ended approval.** D3 runs reassess's compare-and-swap (`approved → pending_approval`, `approval_id = NULL`; `reassess.py:327-331`) and `complete_protect` inside the dead-letter transaction, and stages nothing: §1.7 D3, and §2 "The re-touch itself is unsealed". The precedent it copies seals `impact.reassessed` (`reassess.py:359`), naming the notice and its classification, inside the same transaction as that same compare-and-swap. §5.7's law reads: "a domain-state mutation and its proof-event staging row commit in ONE PostgreSQL transaction … so no crash schedule can advance a card, notice, or projection without its foldable event" (`ARCHITECTURE.md:891-894`). The tree's one stated exception is `_activate`, and it rests on two things: the statespec gives `notice_active` no literal, and activation is the computed consequence of sealed events (`send.py:34-40`, "A door may refuse this reading"). D3's edge is in no statespec Action (`dispatch.py:993-998`) and follows no sealed event. The reaps the plan cites as precedent move rail rows, not a card, notice or projection. The consequence is concrete. The chain shows `notice.approved` (A); then, when a human acts, either `notice.approved` (B) or `notice.rejected`, with nothing sealed between. That is a sequence the model's own edges forbid, since approve and reject leave `draft`/`pending_approval` only (`model.py:616`, `:626`; `lifecycle.py:142`). The one sealed trace of the ending is the page's `page.sent`. It exists only on a campus with a window seam and an on-call contact (`worker.py:1836-1839` at r17; `paging.py:155-162`), it lands a beat later, and it carries no notice move. Ruling 130's selection promises the machine ends the send "visibly, never silently"; on a campus without that page, the proof of the ending is silent. **The cure is a decision, not the maker's.** The options:
- stage an honest record in D3's own transaction. The candidate the tree already holds is 0002's `notice.updated` (`0002:58`), which has no producer and sits on the statespec's closed literal list (`model.py:719`). Reusing it for this meaning is either the hand's, under the vocabulary door's prefer-reuse precedent (`lifecycle.py:396`), or his;
- put a new literal to him;
- take D13's second option: no notice move, so no event is owed, at the cost the plan names.

Whichever is taken, DL-1's skeptic leg should assert that the record carries the ending.

## Advisory

- **A1. Re-anchor on r17 before the build** (finding 1).
  - `console_api` shifts +10 lines.
  - The `worker.py` lines and the organ lines are as listed in finding 1.
  - 0127's page-subject CHECK is now at `:1897-1898`.
  - The lexicon target is 119/26/93, the "(3 of 3)" anchor is `:78`, and the reason keys run `:405-418`.
  - DESIGN.md §11-A35 goes to NINETY-THREE, and §11-A20 is re-derived.
  - The ALWAYS anchor goes 106 → 107; the governed-FK pin is 53.
  - The migration takes the next free number after 0128, and so do its `ALLOWED_WEAKENINGS` key and its `probe_<n>` name.
- **A2. Add two `KNOWN_WIDENINGS` entries** (`test_migrations.py:1428-1452`), each beside its `ALLOWED_WEAKENINGS` entry, as the set's own comment requires:
  - `("<n>", "spine.pages.subject_kind", "0127", ("send_dead_letter",))`;
  - `("<n>", "spine.restore_reach_tasks.reason", "0094", ("outcome_unknown",))`.
- **A3. Merge `_dispatch` with the pair's.**
  - Keep the ride-back ask's send after the release, in its own catch, with its conditional `ride_back` key inside the report that `_Partial` carries.
  - Order: recovery → arm → drain → release → the ask's send.
  - Name `ride_back._send_one`'s wire call in the bypass door's census.
- **A4. Arm the item before DL-2's and DL-4's stall cycles.** Use `worker._arm_approved(self.conn, tenant_id=loop.T1)`, `test_terminal_organ`'s precedent. A beat with a wire would also send it.
- **A5. Scope DL-1's assertion (7)** to `subject_kind = 'send_dead_letter'`.
- **A6. Re-take every first red, and U1′'s `test_stranger` baseline, on r17.** Maker 4702's reds are from `1be34465`. By reading they should stand, but the done-condition is a run line on the tip the unit builds on.
- **A7. Name the dead confession's surfaces in the founder's confession fork.** Until a human withdraws it, the kicker reads "signed, not yet sent" (`lexicon.ts:337`) and the holds read lists it `in_flight`, although it will never fly on that approval.
- **A8. Crash reaps count toward ending a send.** Both the claimed-arm reset and an executed-strand reset count, even when the cause is a worker's death rather than a refusal. Ruling 130's question is "refused again and again at re-validation". Say so in the provisional count's register row and in the digest, or count re-validation refusals only.
- **A9. State that ruling 147 does not attach, and why.** No operator screen is new or changed. F-3's screen, when built, owes the design door and the mark.
- **A10. Widen D1's ceiling statement.** D1 waits on any transaction that holds the card: route/apply, assign, `ride_back`'s card `FOR UPDATE` across `_send_one`'s first transaction, human acts. A frozen holder stalls the beat (E-26), not only short human acts as §1.7 says.
- **A11. Correct and extend on the freeze window.**
  - PR-152's sentence and the coordinator's framing put D16 in the release path of `freeze.py`; it is in `dispatch.py::_release`.
  - FC could add a claim-time leg: a beat under a live campus freeze leaves `attempt_count` unchanged. Nothing asserts that count today.

## Could not verify

- **Every first red and sabotage at r17.** I ran nothing: no container and no worktree. That includes the ten committed witnesses on r17.
- **Whether reusing `notice.updated` for the ending is the hand's or the founder's** (B1).
- **The approval-escalation clock minutes**, and so exactly when a re-touched notice is escalated.
- **The pair's `verification.py` and `app.py`** beyond the hunks read.
- **Pair tests asserting whole beat dictionaries.** Grep found only `test_verification.py:2814` (the unconfigured dispatch case); I did not read every pair test.
- **The suite image's minor version**, against the 18.6 my earlier drives used.

## Closure

- **No container, no worktree.** I started no container (`spine-intake-test-pg-4688` absent; nothing to remove; no volume created) and created no worktree. No process of mine is alive. I touched none of the oracle's containers, `-1` … `-6` or `spine-scratch-pg`.
- **One slip, disclosed.** I issued a `git -C W2 fetch --dry-run`, a network-touching read. It printed nothing and wrote nothing. Every other command was a read of immutable commits or of the records checkout.
- **Nothing written this round**, anywhere, including my scratch directory.

REFUSED
