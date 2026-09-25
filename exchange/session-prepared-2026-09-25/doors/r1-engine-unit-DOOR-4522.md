# DOOR 4522: R-1, the engine unit (`commit_action` reads the real card; four movers ride it; `_arm_approved`'s card predicate)

Checker: worker 4522 (Claude Opus 5.5). I built none of this and spawned no agents. Ruling 89: only a BEHAVIOUR or SECURITY defect blocks; everything else is advisory. Written 2026-09-24T16:35Z (from `date -u`).

- **Where I worked.** My own worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4522`, detached at `64b004d7`. It is now removed (`git worktree list | grep -c door-4522` = 0). I never opened the maker's worktree `…/r1-4513`.
- **Scratch.** Everything I wrote is under `scratchpad/4522/`: `probes/probe_movers_4522.py`, `probes/probe_terminal_4522.py`, `sab_4522.py`, `run_mods.sh`, `run_sab.sh`, and `logs/` (`tip/`, `redfirst/`, `sab/`, `pick/`, `FINAL_probe_*_tip.log`, `probe_*_BASE*.log`).
- **Walls kept.** I opened no walled path. The only network call was `git fetch origin`. The scratch branch `scratch-door-4522` was local, and I deleted it (`git branch --list 'scratch*'` = 0). Container `spine-intake-test-pg-4522` is removed (`docker ps -a --filter …` = 0).
- **One departure, stated.** I first started all 123 test modules at the tip in one background loop. At 34 modules I stopped it (with `kill` on my own PIDs), because the charter says run only the checks the brief names. Those 34 were all `OK`, and 16 of them are outside the named set; I report them as run, with nothing claimed beyond that. After that I ran only the named set. I did not run `test_crucible_boot` or `test_landing_control`, which copy `boot.sh` and `land.sh` into throwaway repositories.

## 0. The commit pinned

- `git rev-parse origin/claude/r1-engine-unit-4513` → `64b004d749ec5965f425fcf8195988cd8a6dcd29`. At the end, `git ls-remote origin refs/heads/claude/r1-engine-unit-4513` → `64b004d749ec5965f425fcf8195988cd8a6dcd29	refs/heads/claude/r1-engine-unit-4513`. The pin held for the whole review.
- The parent is `b53a775a7a2ec37294ea3224e86bdde016fab549`, whose parent is `6a4ff229…`. It equals `origin/claude/base-r1-2026-09-24`.
- `git diff --stat b53a775a..64b004d7` → `15 files changed, 617 insertions(+), 383 deletions(-)`. `--name-status` gives 15 `M`, with nothing added or removed.
- `origin/main` has moved past the brief's `0b7ea982`. At my pick it was `74c5ea62`. N1d is on main as `16466783`, and its `git patch-id --stable` equals `9968470e`'s (`9b2311e0…` for both). So `git merge-base --is-ancestor 9968470e origin/main` returns rc 1 even though the content is on main (item 8).

## 1. The verdict in brief

**SAFE: no BEHAVIOUR or SECURITY defect found.**

- **The engine does what it claims.** Under the card lock it reads every axis from the rows, asks the model's own guard, and writes exactly the effect. On all four movers, every axis the effect does not move reads back unchanged, `overlay` and `implicated_refs` included. `prior_terminal` lands in the same statement as `base`. The guard reads the card as committed under the lock: every race I drove waited at the engine's `FOR NO KEY UPDATE`, then judged the committed row.
- **O1 is closed.** `record_approval` waits at its card lock while the real `_terminal` holds the engine's lock. It then refuses by OFF_SPAN; the rail is 0.
- **Two confessions seat two fresh slots.** The second waits at the engine lock. Two reopens serialize, and the second is refused with the reopen's own sentence.
- **The lock-strength change does open one window, measured.** A concurrent sweep holding only a foreign-key KEY SHARE (its task INSERT) no longer blocks the terminal:
  - at the base (`FOR UPDATE`) the terminal waited and then held the card at `guard`;
  - at the tip it resolved the card, and the sweep's escalation was then rolled back by 0115's CHECK.
- **That window is advisory, not blocking.** The tip's end state is a lawful linearization. The same end state is reachable at the base through the sweep's own select→`_open` gap, which I drove (T3c). It needs two worker processes on one campus (A1).
- **The console's `not-campus` 409s are the model's `early_not_campus` guard.** The overlay and escalation 409s keep their exact sentences. Two shapes the base let terminate now refuse: an open escalation task with the column clear (the base broke I5 there), and an owed audience.
- **The rest reproduces.** The explorer gives `7144 · 29492 · 45 (0 never fired)` GREEN on both commits. The red-first witnesses are red on the base. Twelve sabotages, 10 of the maker's and 2 of mine, each turn at least one module red. The pick onto current main is clean, the end-to-end set is green there, and `check_landing` is clean both ways.

## Item 1 · The engine's contract, driven — COVERED

**What I drove.** Real rows at the tip, from `scratchpad/4522/probes/probe_movers_4522.py` and `probe_terminal_4522.py`, in the final runs `logs/FINAL_probe_movers_tip.log` (`Ran 11 tests in 21.933s` · `OK`) and `logs/FINAL_probe_terminal_tip.log` (`Ran 8 tests in 23.314s` · `OK`).

**How I read back.** `world()` is my own read of the card row, its slots, its notices and its staged rows, and it does not use the engine's hydrator. `card_moved` lists only the scalar columns that changed. The axes the effect does not move were seeded at non-default values on purpose, so a default write would show: `overlay`, `resolve`, and `implicated_refs`.

**`complete_protect`, called directly on (active, in_progress, guiding, overlay handoff_confirmed, implicated_refs set, slot 0 served):**
```
PROBE| 1a complete_protect moved: True diff: {'card_moved': {'protect': ('guiding', 'protect_complete')}, 'slots': 'same', 'notice_states': 'same', 'staged_new': [], 'staged_gone': []}
PROBE| 1a refusal owed moved: False diff: {'card_moved': {}, ... 'staged_new': [], ...}
PROBE| 1a refusal no slot (belt) moved: False diff: {'card_moved': {}, ... 'staged_new': [], ...}
PROBE| 1b resolve_notice->complete_protect diff: {'card_moved': {'protect': ('guiding', 'protect_complete')}, 'slots': ([(0, 'unserved')], [(0, 'served')]), 'notice_states': ([('notice_active', 0)], [('notice_resolved', 0)]), 'staged_new': ['notice.resolved'], 'staged_gone': []}
```
The move is protect only, and it seals nothing (INTERNAL). The `EXISTS` belt (door 4450) holds a card with no slot. The only word staged is the ending's own `notice.resolved`.

**The confession's `audience_added`:**
```
PROBE| 1c confession on protect_complete diff: {'card_moved': {'protect': ('protect_complete', 'guiding')}, 'slots': ([(0, 'served')], [(0, 'served'), (1, 'unserved')]), 'notice_states': (..., [('notice_resolved', 0), ('approved', 1)]), 'staged_new': ['notice.approved', 'notice.drafted'], 'staged_gone': []}
PROBE| 1d confession on guiding (overlay engaged) diff: {'card_moved': {}, 'slots': ([(0, 'unserved')], [(0, 'unserved'), (1, 'unserved')]), ... 'staged_new': ['notice.approved', 'notice.drafted'], ...}
PROBE| 1d off-span C1b -> ValueError: card '570bebfb-…' is 'resolved_pending_proof' with its protect track at 'protect_complete': a confession seats a newly owed audience only while the card is active, … | mark echoed: False | diff: {'card_moved': {}, 'slots': 'same', 'notice_states': 'same', 'staged_new': [], 'staged_gone': []}
```
- 1c ran with resolve `work_done` and overlay `handoff_confirmed`. Only `protect` moved, one owed slot was seated, and there is no `impact.assessed` of its own (`rides=`).
- 1d shows a guiding card with an engaged overlay keeping every axis. The card moved off the span between the mint and C1b, and C1b writes nothing.

**The reopen, from all four REOPENABLE bases, with the unmoved axes at odd values:**
- `resolved` carried overlay `handoff_confirmed`.
- `resolved_pending_proof` carried overlay `engaged`.
- `closed_unverified` carried resolve `closed_unverified`.
- `closed_not_campus` carried resolve `owner_assigned` and protect `guiding`.
```
PROBE| 1e reopen from resolved -> reopened_for_correction resolved | diff: {'card_moved': {'base': ('resolved', 'reopened_for_correction'), 'prior_terminal': (None, 'resolved')}, 'slots': 'same', 'notice_states': 'same', 'staged_new': ['card.reopened'], 'staged_gone': []} | payload: [{'_actor': {'ref': 'dean-rivera', 'type': 'human'}, 'reason': 'harm found zq4522mark', 'prior_terminal': 'resolved'}]
PROBE| 1e reopen from resolved_pending_proof -> … 'card_moved': {'base': ('resolved_pending_proof', 'reopened_for_correction'), 'prior_terminal': (None, 'resolved_pending_proof')} …
PROBE| 1e reopen from closed_unverified -> … 'card_moved': {'base': ('closed_unverified', 'reopened_for_correction'), 'prior_terminal': (None, 'closed_unverified')} …
PROBE| 1e reopen from closed_not_campus -> … 'card_moved': {'base': ('closed_not_campus', 'reopened_for_correction'), 'prior_terminal': (None, 'closed_not_campus')} …
```
- `prior_terminal` lands with `base` in one UPDATE (`route/apply.py:388-411`; the WHERE asserts all five axes as read, `:402`). 0003's `prior_terminal_discipline` therefore passes where the old engine path was refused.
- The sabotage `reopen_axis` (writing `before.prior_terminal`) goes red with `CheckViolation … "prior_terminal_discipline"` (item 7).

**The terminal's `resolve_pending_proof` and `seal_proof`, through a real `worker.beat`:**
```
PROBE| T1 engaged card before ('active', 'verified_resolved', 'protect_complete', 'engaged', None, False, ['p4522-ref']) after ('resolved_pending_proof', 'verified_resolved', 'protect_complete', 'engaged', None, False, ['p4522-ref']) | staged new: []
PROBE| T1 control card before ('active', 'verified_resolved', 'protect_complete', 'handoff_confirmed', None, False, ['p4522-ref']) after ('resolved', 'verified_resolved', 'protect_complete', 'handoff_confirmed', None, False, ['p4522-ref']) | staged new: ['card.proof_finalized']
```
- The engaged overlay stays `engaged` on entry to pending. The model's entry guard has no overlay clause, and the card then holds at `guard`/`seal_proof`.
- The control moves only `base`, with exactly one `card.proof_finalized`.

**Does the guard read the hydrated card under the lock? Stale-snapshot races, each with a real second connection holding the row:**
```
PROBE| T2 sweep holds the row (task+axis, uncommitted); terminal: WAITING on Lock: SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards WHERE tenant_ | terminal -> {'resolved': 0, 'held': [{'card_id': '7b016e1f-…', 'layer': 'guard', 'detail': 'resolve_pending_proof'}]} | rows: {'card': ('active', 'verified_resolved', 'protect_complete', 'none', None, True, None), 'tasks(open,all)': (1, 1), …}
PROBE| 3b engine(complete_protect) holds; approval waited: True SELECT base, protect FROM spine.cards WHERE tenant_id = $1 AND card_id = $2 FOR NO KEY UPD | approval -> ValueError: card '9658686a-…' has completed its protect track — every audience it owes was served or discharged and nothing is in flight — so notice '0133bd66-… | mark echoed: False | card: protect_complete [(0, 'served')] [('notice_resolved', 0), ('draft', 0)]
PROBE| 3c approval holds; resolve_notice waited: True SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards WHE | approval -> str | resolve -> dict | card: guiding [(0, 'served')] [('notice_resolved', 0), ('approved', 0)]
```
- **3c is the E1b shape.** The approval committed while `complete_protect`'s engine waited. The engine then read the approved notice and did not complete, so the card stays `guiding`, which is I6.
- **3b is the reverse.** The engine completed while the approval waited, and the approval then met U11f's refusal.

**Verdict on item 1.** The engine writes exactly the effect and nothing more, on every mover. No default was written: `overlay`, `resolve`, `protect` and `implicated_refs` are unchanged wherever the effect does not move them.

## Item 2 · Every law each door drove, re-run — COVERED

**The module set.** The modules named in the ten door reports that still exist, plus `test_console_*`, plus item 5's six, plus the four modules this diff edits. No `test_protect_*` module exists: `ls packages/spine/tests | grep test_protect` is empty. Each module ran one per process, at 64b004d7, as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4522 python3 -B -m unittest -v`. Verbatim result lines (`logs/tip/SUMMARY.txt`):
```
test_console_holds | Ran 27 tests in 26.088s | OK
test_lifecycle | Ran 35 tests in 24.670s | OK
test_terminal_organ | Ran 10 tests in 21.524s | OK
test_confession | Ran 53 tests in 30.088s | OK
test_correction | Ran 7 tests in 21.146s | OK
test_route | Ran 30 tests in 58.587s | OK
test_triage_exits | Ran 36 tests in 18.482s | OK
test_overlay_release | Ran 8 tests in 19.906s | OK
test_tenancy_guard | Ran 11 tests in 19.951s | OK
test_worker_seams | Ran 13 tests in 19.863s | OK
test_living_loop | Ran 19 tests in 35.843s | OK
test_walk_join | Ran 1 test in 20.141s | OK
test_full_loop_rehearsal | Ran 1 test in 24.141s | OK
test_walking_skeleton | Ran 5 tests in 18.136s | OK
test_human_act_actor | Ran 10 tests in 21.215s | OK
test_stale_clock | Ran 23 tests in 21.688s | OK
test_verification | Ran 20 tests in 20.574s | OK
test_statespec | Ran 33 tests in 4.291s | OK
test_assignment | Ran 28 tests in 18.255s | OK
test_notify_compose | Ran 24 tests in 39.889s | OK
test_console_approve | Ran 12 tests in 22.576s | OK
test_suite_integrity | Ran 6 tests in 28.797s | OK
test_reassess | Ran 4 tests in 20.693s | OK
test_proof_verify | Ran 9 tests in 19.940s | OK
test_send_worker | Ran 20 tests in 22.337s | OK
test_proof_export | Ran 1 test in 19.073s | OK
test_console_reject | Ran 14 tests in 20.990s | OK
test_workorder | Ran 75 tests in 24.552s | OK
test_third_party_verifier | Ran 10 tests in 20.939s | OK
test_console_dispatch | Ran 23 tests in 22.166s | OK
test_proof_chain | Ran 2 tests in 21.321s | OK
test_console_text_boundary | Ran 8 tests in 22.774s | OK
test_console_route_guard | Ran 7 tests in 0.023s | OK
test_console_notices | Ran 16 tests in 22.261s | OK
test_console | Ran 55 tests in 19.355s | OK
test_console_design | Ran 20 tests in 0.133s | OK
test_console_escalations | Ran 20 tests in 22.536s | OK
test_console_freeze | Ran 15 tests in 22.085s | OK
test_console_instruction | Ran 12 tests in 20.753s | OK
test_console_ledger | Ran 9 tests in 21.155s | OK
test_console_lexicon | Ran 17 tests in 0.335s | OK
test_console_panel_sentences | Ran 16 tests in 0.107s | OK
test_console_posture | Ran 11 tests in 21.049s | OK
test_console_quarantine | Ran 25 tests in 26.519s | OK
```
- **What these 44 lines are.** These are the 44 named modules, all `OK`. There were no skips: `grep -l "skipped '"` over the logs = 0 files. The one "skipped" text match is a test name in `test_adapter_sources`.
- **The other 14 modules I ran.** Before I narrowed the run, 14 more tip modules ran, also all `OK`: access_matrix, adapter_sources, api, appeal_permanence, assignment_words, campus_window, cascade_cancel, cascade_wire, cascade, channel_suppressions, check_landing, check_record, client, consent_carveout. With them the total is **58 modules green and 0 red**.

**Each door's named refusal, by class. "Mark echoed" means the operator reason or approval reason `zq4522mark` came back in the sentence.**

| Door | Named refusal | Result |
|---|---|---|
| 4450 | `complete_protect`'s ratified-slot belt | `False`, nothing written (1a) |
| 4463 (U11f) | Approval on a completed track | `ValueError` "…has completed its protect track…", mark echoed False (3b) |
| 4490 (U11f-b) | The confession stages no word of its own | `staged_new: ['notice.approved', 'notice.drafted']` (1c) |
| 4471 (U11g) | The reopen from merged, active or reopened | `ValueError` "card '…' is 'merged': §5.9 reopens for correction only from closed_not_campus · closed_unverified · resolved · resolved_pending_proof (a merged card reopens through its survivor, never here)", mark echoed False |
| 4471 (U11g) | The reopen on a missing card | `LookupError: no card '00000000-0000-4000-8000-00000000dead' is readable in this tenant` |
| 4471 (U11g) | The console's 401/422/404/409 | In `test_console_holds` (green) |
| 4482 (U11h) | OFF_SPAN approval | `ValueError` "…is 'resolved_pending_proof': it has left the live span…", mark echoed False (3e) |
| 4482 (U11h) | Off-span confession | `ValueError` (1d), mark echoed False |
| 4470, 4481, 4493 | The terminal's holds (`guard`/`resolve_pending_proof`, `guard`/`seal_proof`, `seal` in words, `timestamp`, `merkle`) | `test_terminal_organ` 10/10; T2, T5b |
| 4495 (U11j) | The A1 sentence and the A2 race | In `test_lifecycle` (green) |
| 4512 (N1d) | The refused beat keeps its counts | `test_worker_seams` 13/13 |

- **What the sentences carry.** Each carries the card's id, which the caller passes, and the card's own base and track. None carried the caller's reason or actor. This matches the base sentences.
- **The engine's new refusal.** `_guard_and_effect` (`apply.py:121-153`) builds its sentence only from the card as read.

## Item 3 · The lock-strength change — COVERED (one window found, measured; advisory A1)

The terminal now locks through the engine's `_real_state`, `FOR NO KEY UPDATE` (`apply.py:95`). The base used `FOR UPDATE` in `worker._real_state`. I drove every race below on real rows with a second connection. "Waited" is read from `pg_stat_activity.wait_event_type = 'Lock'`.

**(a) O1: `record_approval` against the real `_terminal` holding the engine's lock inside `resolve_pending_proof`** (Lifecycle fixture: a real assessed draft, slot 0 discharged by the real act):
```
PROBE| 3e terminal holds the lock (inside resolve_pending_proof); approval waited on: SELECT base, protect FROM spine.cards WHERE tenant_id = $1 AND card_id = $2 FOR NO KEY UPD | approval -> ValueError: card 'f15a5d56-…' is 'resolved_pending_proof': it has left the live span, and nothing approves or dispatches a notice there … | mark echoed: False | this card's holds: [] | diff: {'card_moved': {'base': ('active', 'resolved')}, 'slots': 'same', 'notice_states': 'same', 'staged_new': ['card.proof_finalized'], 'staged_gone': []}
PROBE| 3e rail rows for the draft: 0 | would arm now: 0
```
- O1 is closed. NO KEY UPDATE conflicts with NO KEY UPDATE, so the approval waits and then reads the committed move.
- A superseded probe, T4 in `probe_terminal_4522.py`, used a hand-made draft with no assessment. It was refused before any lock, so it is not evidence; 3e replaces it.

**(b) A notice INSERT (FK KEY SHARE) held open while the terminal runs:**
```
tip : PROBE| T3b draft notice INSERT open (KEY SHARE), terminal: did not wait (finished) | card while B open: ('resolved', …) | B: B committed | terminal -> {'resolved': 1, 'held': []} | final rows: {… 'notices': ['draft']}
base: PROBE| T3b draft notice INSERT open (KEY SHARE), terminal: WAITING on Lock: SELECT base, resolve, protect, stale_pending FROM spine.cards … | B: B committed | terminal -> {'resolved': 1, 'held': []} | final rows: {'card': ('resolved', …), … 'notices': ['draft']}
```
The end state is identical: a resting draft is not in flight, so the model resolves over it. Only the wait differs.

**(c) The window: the sweep's `_open` shape.** `escalation.py:323` INSERTs the task first (KEY SHARE via the FK), and `:340` UPDATEs the card afterwards. I held the INSERT open while the terminal ran:
```
tip : PROBE| T3 sweep's task INSERT open (KEY SHARE), terminal: did not wait (finished) | card while B open: ('resolved', 'verified_resolved', 'protect_complete', 'none', None, False, None) | B's axis write: B refused: CheckViolation: new row for relation "cards" violates check constraint "stale_blocks_terminals" … | terminal -> {'resolved': 1, 'held': []} | final rows: {… 'tasks(open,all)': (0, 0), 'staged': ['understand.pipeline_completed', 'card.proof_finalized'] …}
base: PROBE| T3 sweep's task INSERT open (KEY SHARE), terminal: WAITING on Lock: SELECT base, resolve, protect, stale_pending FROM spine.cards … | B's axis write: B committed | terminal -> {'resolved': 0, 'held': [{… 'layer': 'guard', 'detail': 'resolve_pending_proof'}]} | final rows: {'card': ('active', …, True, None), 'tasks(open,all)': (1, 1) …}
```
- So a window is opened. At the tip the terminal wins, and the escalation being opened is rolled back by 0115's CHECK.
- Is the tip's end state new? No. I ran with no concurrency at all, the sweep's own select→`_open` gap (the terminal runs to the end, then `escalation._open` runs as the sweep would), and it gives the identical end state on **both** commits:
```
base: PROBE| T3c terminal -> {'resolved': 1, 'held': []} | then _open -> CheckViolation: new row for relation "cards" violates check constraint "stale_blocks_terminals" | rows: {'card': ('resolved', …), 'tasks(open,all)': (0, 0), …}
tip : PROBE| T3c terminal -> {'resolved': 1, 'held': []} | then _open -> CheckViolation: … "stale_blocks_terminals" | rows: {'card': ('resolved', …), 'tasks(open,all)': (0, 0), …}
```
- **Why this is advisory, not blocking.**
  - In the model, `notice_stale` and `resolve_pending_proof` are both enabled at the gate, and each disables the other. Either order is a lawful linearization. The tip's result is "terminal first", and no invariant is broken: I5 is backed by 0115's CHECK.
  - The race needs a second worker process on the same campus. The worker's header says "One tenant, one connection", with organs run sequentially, and I found no per-tenant singleton lock (`grep pg_advisory` hits only `confession.py` and `pipeline.py`).
  - See A1.

**(d) A reopen while the terminal moves, both orders:**
```
PROBE| T5a seal holds the lock; reopen: WAITING on Lock: SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards WHERE tenant_ | terminal -> {'resolved': 1, 'held': []} | reopen -> {… 'base': 'reopened_for_correction', 'prior_terminal': 'resolved', …} | rows: {'card': ('reopened_for_correction', 'verified_resolved', 'protect_complete', 'none', 'resolved', False, None), … 'staged': [… 'card.proof_finalized', 'card.reopened'] …}
PROBE| T5b reopen holds the lock; terminal: WAITING on Lock: SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards WHERE tenant_ | reopen -> {… 'prior_terminal': 'resolved_pending_proof', …} | terminal -> {'resolved': 0, 'held': [{… 'layer': 'guard', 'detail': 'seal_proof'}]} | rows: {'card': ('reopened_for_correction', …, 'resolved_pending_proof', False, None), … 'staged': ['understand.pipeline_completed', 'card.reopened'] …}
```
Both serialize at the engine lock, and each leaves a lawful I7 row. No `card.proof_finalized` lands on the reopened card.

**(e) Two confessions picking one slot.** A's C1b was paused at its last statement: the freeze re-read, after the engine seated slot 1, the notice was composed and the bind guard passed, with the lock still held. B then minted and ran C1b on a second connection:
```
PROBE| 3a two confessions: A-> str  | B-> str  | B waited on a lock: True SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards WHE | slots: [(0, 'served'), (1, 'unserved'), (2, 'unserved')] | notices: [('notice_resolved', 0), ('approved', 1), ('approved', 2)] | protect: guiding
```
- My first shape minted both snapshots before either C1b ran (`logs/probe_movers_tip.log`). There, A was refused by the confession's own bind guard ("a newer snapshot IN THIS LINEAGE"), and B seated slot 1: `[(0,'served'),(1,'unserved')]`. There were no duplicate slots in either shape.
- Two reopens: the second waited, then `ValueError: card '8e4e7568-…' is 'reopened_for_correction': §5.9 reopens …`, with `card.reopened staged: 1` (3d).

## Item 4 · The behaviour change — COVERED

**The model.** `packages/spine/statespec/model.py:272-279`: `early_not_campus` requires `s.base in {RECEIVED, UNDERSTANDING, TRIAGE_REVIEW, TRIAGED} and terminals_unblocked(s)`. At `:161-172`, `terminals_unblocked` requires overlay not live, `obligations_met`, `not live_notice` and `not stale_pending`. So a 409 on an owed audience or a live notice is exactly the model's guard.

**The inverted test's own message, at the base** (`git show b53a775a:packages/spine/tests/test_console_holds.py`): "GOOD NEWS AND A SURPRISE: the store now refuses a terminal over an unserved audience or a live notice. If a 0124 added those CHECKs, this assertion is the one to invert — deliberately, with the migration, and `Holds.tsx`'s four holds become four enforced holds rather than two".
- The message anticipated the inversion arriving with a migration.
- R-1 inverts it by the statespec's guard instead, with no CHECK added. That is a looser reading of the message, but its docstring calls the 200 "THE VACUITY … the loudest thing this arc found", and the new verdict is the model's own.

**Driven through the console at both commits** (`POST /api/console/cards/{id}/not-campus`, signed in, the reason carrying `zq4522mark`):

| Card shape (all `triage_review`) | Base | Tip |
|---|---|---|
| overlay engaged | 409 `_OVERLAY_REFUSAL` | 409, the same sentence |
| stale column + open task | 409 escalation sentence | 409, the same sentence |
| open task, column clear | **200 → `closed_not_campus`** with an open escalation (I5 broken at the base) | **409**, the escalation sentence |
| owed audience only | **200 → `closed_not_campus`** | **409** "the statespec forbids 'early_not_campus' from 'triage_review' (resolve 'none', protect 'none') — the card still holds 1 audience(s) still owed" |
| clean control | 200 | 200 |

The mark was echoed on none of them (`logs/probe_4a_BASE.log`, `logs/FINAL_probe_movers_tip.log`).

**Does any caller rely on the old ordering?**
- Every caller of `dispose_not_campus` and `ratify` in non-test code is a console route. Each catches `(ValueError, psycopg.errors.IntegrityError)` and returns 409 (`console_api.py:1136`, `:1238`).
- `_a_refusal` maps `holds` "overlay" and "escalation" to the old sentences (`:963`, `:965`). `ActionRefused` is a `ValueError`.
- Only the test pinned `CheckViolation`, and `test_overlay_release` now pins both walls (green).
- **Can it strand a production card?** The worker drafts only after routing (`worker.py:638`, `:1002`, both after an `Assignment`), and nothing returns a card to a triage base. So a production triage-base card cannot carry a slot or a notice today, and the new 409s strand no production card.

## Item 5 · The tenant assertion in the engine — COVERED

- **What the engine asserts.** `commit_action` calls `assert_session_tenant(cur, tenant_id)` (`apply.py:306`) before it reads. At `tenancy.py:78-123` that function refuses by `ValueError` when `spine.current_tenant()` is unreadable, NULL, or not the named tenant.
- **Every production connection sets the tenant:**
  - the worker, `worker.py:366-369`;
  - the console's `_conn`, `console_api.py:333-353`;
  - the intake worker, `intake/worker.py:192-195`;
  - `app.py` sets it per route. None of its routes reach the engine: `grep` shows it imports no engine-driving act.
- **No other callers.** `grep` over `tools scripts evals crucible packages`, excluding tests, finds no other caller of the engine-driving acts.
- **The six named modules**, verbatim above: `test_tenancy_guard` 11 OK · `test_worker_seams` 13 OK · `test_living_loop` 19 OK · `test_walk_join` 1 OK · `test_full_loop_rehearsal` 1 OK · `test_walking_skeleton` 5 OK.
- **The one test edit this forced.** `test_triage_exits`'s racers now seat `app.tenant_id` on their raw connections. On the base product code with the tip tests it is `test_triage_exits | Ran 36 tests in 24.001s | OK` (`logs/redfirst/`), which shows the edit weakens nothing.

## Item 6 · The explorer — COVERED

```
== tip 64b004d7 (worktree)
statespec: 7144 reachable states · 29492 transitions · 45 actions (0 never fired)
statespec: GREEN — every reachable state lawful, every diamond commutes
rc=0
== base b53a775a (git archive of packages/spine/statespec)
statespec: 7144 reachable states · 29492 transitions · 45 actions (0 never fired)
statespec: GREEN — every reachable state lawful, every diamond commutes
rc=0
```
`git diff --stat b53a775a 64b004d7 -- packages/spine/statespec` is empty.

## Item 7 · Red-first and sabotages — COVERED

**Red-first.** The tip tests ran over the base's 10 product files (`git checkout b53a775a -- <10 files>`), and I restored them afterwards. `git status --porcelain` = 0:
```
test_route…test_the_ENGINE_refuses_WHOLE_an_effect_it_cannot_write | Ran 1 test in 20.046s | FAILED (failures=2)   AssertionError: ValueError not raised
test_lifecycle…test_an_APPROVED_notice_on_a_card_OFF_the_live_span_is_never_ARMED | Ran 1 test in 22.032s | FAILED (failures=5)   AssertionError: 1 != 0 : an approved ordinary notice on a 'resolved_pending_proof' card was put on the rail toward the wire
test_console_holds…test_TWO_OF_THE_FOUR_HOLDS_… | Ran 1 test in 21.926s | FAILED (failures=1)   AssertionError: 200 != 409 : the engine let a card reach a terminal over an OWED audience and a LIVE notice — the vacuity is back
test_overlay_release…test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE | Ran 1 test in 18.357s | FAILED (errors=1)
```

**Sabotages.** Each is one exact replacement in my worktree (`sab_4522.py`, with diffs in `logs/sab/<name>/diff.patch`). After each I restored with `git checkout -- packages/spine`: `porcelain lines: 0` all 12 times.
```
cp_guard | test_console_holds | Ran 27 tests in 23.747s | FAILED (failures=7)   'protect_complete' != 'guiding'
cp_guard | test_lifecycle | Ran 35 tests in 26.641s | FAILED (failures=4)
cp_axis | test_console_holds | Ran 27 tests in 25.723s | FAILED (failures=4)   'guiding' != 'protect_complete'
reopen_guard | test_console_holds | Ran 27 tests in 28.050s | FAILED (errors=1)   CheckViolation … "cards_prior_terminal_check"
reopen_axis | test_console_holds | Ran 27 tests in 26.231s | FAILED (errors=1)   CheckViolation … "prior_terminal_discipline"
rpp_guard | test_terminal_organ | Ran 10 tests in 21.652s | FAILED (failures=2)
rpp_axis | test_terminal_organ | Ran 10 tests in 23.053s | FAILED (failures=9)   0 != 1
aa_guard | test_lifecycle | Ran 35 tests in 23.849s | FAILED (failures=3, errors=1)   CheckViolation … "resolved_requires_verified"
aa_axis | test_lifecycle | Ran 35 tests in 24.869s | FAILED (failures=2)   ('guiding', ['served']) != ('guiding', ['served', 'unserved'])
arm_pred | test_lifecycle | Ran 35 tests in 24.715s | FAILED (failures=5)
engine_raise_inside | test_console_holds | Ran 27 tests in 23.039s | FAILED (failures=1)   'guiding' != 'protect_complete'
D1_no_lock (mine: the engine's FOR NO KEY UPDATE dropped) | test_console_holds FAILED (failures=1) | test_lifecycle OK | test_terminal_organ OK
D2_overlay_default (mine: overlay written as 'none' on every engine write) | test_terminal_organ FAILED (failures=1) | test_overlay_release FAILED (failures=1) | test_console_holds OK
```
- **How the brief's minimum is met.** It asked for a guard bypass and an axis left unwritten on two different movers. I did both on all four movers: complete_protect, reopen, resolve_pending_proof and audience_added. I also ran the rail predicate, the maker's raise-inside sabotage, and two of my own.
- **What D1 shows.** The engine's lock is witnessed in the suite only by the timing-bound LAST_TWO race (A3).

## Item 8 · The pick onto current main — COVERED

```
git fetch origin → origin/main 74c5ea627ef629f2c4908c049133380ec2c8199b
git checkout -q -b scratch-door-4522 origin/main && git cherry-pick 9968470e 64b004d7 → rc=1: "The previous cherry-pick is now empty, possibly due to conflict resolution." (N1d is on main as 16466783, same patch-id 9b2311e0…)
git cherry-pick --skip → [scratch-door-4522 d76e51be] … 15 files changed, 617 insertions(+), 383 deletions(-)   rc=0
```
- **No overlap with main.** Main changed none of the 15 files between `b53a775a` and `74c5ea62`: `git diff --stat b53a775a origin/main -- <15 files>` is empty.
- **The end-to-end set, plus the unit's own modules, on the picked bytes** (`logs/pick/SUMMARY.txt`):
```
test_walking_skeleton | Ran 5 tests in 18.807s | OK
test_walk_join | Ran 1 test in 21.600s | OK
test_full_loop_rehearsal | Ran 1 test in 23.534s | OK
test_living_loop | Ran 19 tests in 40.297s | OK
test_worker_seams | Ran 13 tests in 22.390s | OK
test_console_holds | Ran 27 tests in 26.411s | OK
test_lifecycle | Ran 35 tests in 24.102s | OK
test_terminal_organ | Ran 10 tests in 24.733s | OK
test_route | Ran 30 tests in 62.210s | OK
```
- **`check_landing`, both ways.** It gives the same five ✓ from `--base origin/main --head HEAD` on the scratch branch (d76e51b) and from `--base b53a775a --head 64b004d7`, which I re-run after checking out 64b004d7:
```
check_landing: base b53a775a  head 64b004d7  1 commit(s)  15 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 64b004d declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 617 added line(s) in 15 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean   rc=0
```
- **The marks rule.** 383 `-` lines were checked. `git diff b53a775a 64b004d7 | grep '^-' | grep -v '^---' | wc -l` = 383, and of those `grep -c '[⌁⚑]'` = **0**. On `+` lines it is also 0. Per file, the mark counts at base and tip are equal: console_api 5/5, compose 1/1, test_triage_exits 1/1, ratify 2/2, worker 1/1, the rest 0/0.
- **No sealed-set file.** No path in the diff matches `tools/session.py:108-121`'s SEALED list, `evals/statespec_shards.py` included; my grep returned rc 1.
- **No person data.** The only number added is `+15550165`, which is in the 555-01xx range. No `@` was added.
- **The three trailers**, contiguous with no blank line between them: `Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3`, `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, `Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc` (`git interpret-trailers --parse`).

## Item 9 · Lean — COVERED

**The hand-rolled code is gone, checked at the tip:**
- `grep -c "_OWED\|_IN_FLIGHT" notify/lifecycle.py` = 0.
- `worker.py` has no `def _real_state` and no `read_holds`; its only `_action(` matches are the two `commit_action(` calls.
- `grep -c "actions()\|CardState(" notify/confession.py` = 0, so the probe-per-protect derivation is gone.
- `correction.py`'s only `event_staging` INSERT is `issue_correction`'s own, at `:99`. The reopen's hand UPDATE and INSERT are gone.

**The split of the 617 added lines.** Much of it is prose, kept as struck text in the campaign's append-only style. `apply.py` is +275/−122, and its code is new: `ActionRefused`, `_real_state`, `_guard_and_effect`, `_seal_word`, `_added_slots` and `_write`. The movers shrank: confession 74/103, lifecycle 27/49, correction 26/35, worker 49/56.

**What remains hand-rolled, and why:**
- the confession's pre-routing slot INSERT, a named `ponytail:` because the fixtures sit on `triaged`;
- `_arm_approved`'s `OFF_SPAN` SQL predicate, a named ceiling;
- movers the brief left out of scope: `draft.py::_estimate_and_guide`, `protect.py::discharge_audience`'s slot CAS, `record_approval`, `release.py`'s overlay CAS, and `escalation.py`. The engine refuses the last two kinds whole, by E4 (`apply.py:371-385`).

**Each new abstraction has a caller:**
- `ActionRefused.state` is read by the confession and the reopen, and `.holds` by `_a_refusal`;
- `belt=` has one user and keeps door 4450's `EXISTS`;
- `rides=` has one user, is checked against `REFINEMENT`, and prevents the second seal (the `aa_rides` shape);
- a callable `payload` has two users, the reopen and `seal_proof`.

**The one leftover.** `_guard_and_effect` still accepts a bare base string, which only `test_route` uses (A5).

## BLOCKING

**None.**

## Advisory

- **A1. The terminal's lock went from `FOR UPDATE` to `FOR NO KEY UPDATE`, which opens one measured window against the sweep.**
  - `escalation.py::_open` INSERTs the task first (`:323`, a FK KEY SHARE) and writes the card after (`:340`). With that INSERT open, the tip's terminal no longer waits and resolves the card. The sweep's escalation is then rolled back by 0115's `stale_blocks_terminals` and surfaces as an organ `CheckViolation`. At the base the terminal waited and held the card at `guard` (T3, item 3c).
  - The same end state is reachable at the base through the sweep's own select→`_open` gap (T3c, both commits). It is a lawful "terminal first" linearization, and it needs two worker processes on one campus.
  - Cure options:
    - restore `FOR UPDATE` for the terminal's legs, for example a `lock=` on the engine;
    - have `_open` take the card lock before its INSERT;
    - make one-worker-per-campus mechanical with a per-tenant advisory lease.
- **A2. `web/src/console/Holds.tsx:61-69` is now a false builder note.**
  - It still says "TWO OF THESE FOUR HOLDS ARE ADVISORY AT THE WRITE … the DATABASE is the only enforcement layer". R-1 makes all four enforced at the engine, and the file is not in the diff.
  - Similar stale prose:
    - `apply.py:283` "44 declared actions" (the model has 45);
    - the `test_terminal_organ` docstrings naming `worker._real_state`;
    - `test_lifecycle::test_NEITHER_path…`'s docstring.
  - The maker disclosed all of these except the Holds.tsx note.
- **A3. The engine's lock discipline has one timing-bound witness in the suite.**
  - My sabotage D1 (the engine's `FOR NO KEY UPDATE` removed) turns only `test_console_holds` red (1 failure, LAST_TWO). `test_lifecycle` and `test_terminal_organ` stay green.
  - The E10(c)/(d) races are unwitnessed in the suite. I drove them here (3a, 3d, 3e, T2, T5a/T5b), all assert "waited on a Lock".
  - A deterministic witness of that shape would pin the lock; the probe files in `scratchpad/4522/probes/` are one.
- **A4. The console's new 409s for an owed audience or a live notice speak the engine's internal sentence.**
  - Example: "the statespec forbids 'early_not_campus' from 'triage_review' (resolve 'none', protect 'none') — the card still holds 1 audience(s) still owed".
  - The overlay and escalation sentences stay operator words. The Holds lane's sentences are unratified and the founder's; the maker flagged the same point.
- **A5. `_guard_and_effect` (`apply.py:130`) keeps a production branch that turns a bare base string into a base-only card, for `test_route`'s direct calls only.**
  - It is harmless, since no production caller passes a string. It is the one residue of the default-axes fiction the unit retires.

## Could not verify

- **Two things I did not run.** The 65 test modules outside the brief's named set that were not in my first 34 (for example `test_pipeline`, `test_route_properties`, `test_walk_front`, `test_notice_templates`), and the full oracle. The oracle is on the never-line; the modules are outside the named checks. The maker reports its 54 green; I did not reproduce the ones outside my set.
- **What the race drives prove.** They fix one interleaving each, forced by a pause and a `pg_stat_activity` wait check. They are not an exhaustive schedule search. A1's window is established; that no other window exists is not established.
- **A1's two-process premise.** I did not establish whether production ever runs two worker processes on one campus. That is an orchestrator fact outside this tree.

Cost: this worker only, about 340 k tokens (0.34 M); no agents spawned.

SAFE
