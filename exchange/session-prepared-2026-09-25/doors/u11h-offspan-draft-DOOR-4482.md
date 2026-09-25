# DOOR 4482: U11h, the off-span draft refusal and the confession's hoisted read (`8f821b5d`)

**Checker:** worker 4482, Claude Opus 5.5. I built none of this, spawned no agents, and wrote nothing in the reviewed worktree.

**Ruling 89:** only a BEHAVIOUR or SECURITY finding blocks. Everything else here is advisory.

**Scratch evidence:** `scratchpad/doors/u11h-4482/`
- `logs/tip/` holds the 12 mandated modules and `logs/land/` the landing trio.
- `logs/sab/` holds every sabotage and the ceiling re-measure.
- `logs/probe_*.log` hold the probe runs.
- `probes/probe_u11h_4482.py` has 10 drives on the reviewed bytes. `probes/probe_land_4482.py` has 3 drives with U11e's real organ.
- The runners are `sabotage.py`, `run_mods.sh`, `run_sab.sh` and `run_w1.sh`.

**Departures from the brief, all deliberate:**
- **Where the sabotages ran.** The brief says both "read-only" and "re-drive S1 and S2 in place". I ran every mutation in a detached scratch worktree at `8f821b5d`, which has identical bytes. After each one I restored with `git checkout -- <path>`, and `git status --porcelain` was 0 every time (7 of 7).
- **One network call.** Item 6 said "fetch first", so I ran `git fetch origin` once. `origin/main` stayed at `1dbe9ab8`.
- **Git objects.** The cherry-picks and three `git write-tree` calls wrote unreferenced objects to the shared store. No ref moved.
- **Probes against the reviewed tree.** The tip probes ran with the reviewed worktree as cwd, under `PYTHONDONTWRITEBYTECODE=1 python3 -B`. They wrote nothing there (see "Tip pinned").

## Tip pinned

- **Start and end.** `git rev-parse HEAD` = `8f821b5d0714c9e8813f00af5cdcf59ba45f647c` on branch `claude/u11h-offspan-draft-4478`. `git status --porcelain` = 0 lines.
- **Ignored listing.** It was identical before and after: 3 `__pycache__` lines, `diff` rc 0.
- **Parent.** The one parent is `92bed13b`. `git diff --stat` shows 4 files, +270/−21, matching the brief: `console_api.py` 6, `compose.py` 38, `confession.py` 64, `test_lifecycle.py` 183. `worker.py` is untouched.

## Verdict in one paragraph

U11h does what it claims, and I found no BEHAVIOUR or SECURITY defect in its bytes.

- **O1 is closed.** I drove door 4471's §6(1) road with the real acts where they exist: the discharge route, the attestation route, and, on the combined bytes, U11e's real `worker._terminal` taking the card to `resolved`. `record_approval` then refuses by name, the notice stays `draft`, there is no approval row and no rail row, the real `_arm_approved` arms nothing, and the route answers 409.
- **Other bases.** The other three off-span bases (and a terminal at `guiding`) are refused the same way. `triaged` and `reopened_for_correction` are not, and U11g's frozen confession still approves.
- **The lock.** The read is under U11f's lock order, and I witnessed that twice, once with the real organ paused inside its own card lock.
- **A1 is closed for a card already off the span.** The console confession on `resolved_pending_proof` changes nothing, byte for byte. A card moved between the unlocked read and C1b's lock is still refused by C1b's belt, and C1b writes nothing. C1a's mint (one snapshot, one staged `impact.assessed`) is the residual the code already names.
- **A2 is closed.** The P6 shape is refused by the confession's own sentence.
- **`_arm_approved` has no window on the normal path.** Its belt is owed later, not now.
- **Tests and landing.** The 12 modules are green. S1, S2 and S3 are red exactly as reported. The landing order (main + U11h + U2h + U11e) is conflict-free in either U11h/U2h order, gives an identical tree both ways, and is green.

---

## 1 · The refusal, driven on my own database

**The road, per base**
- Source: the `probe_u11h_4482` run, `Ran 10 tests in 17.512s · OK`. Every step is a real act unless marked.
1. `_drafted(routed=True)` gives `('active', 'owner_assigned', 'guiding') ('guiding', ['unserved'])`, with the draft resting.
2. `POST /api/console/cards/{id}/audiences/0/discharge` gives `200 {… 'status': 'discharged', 'discharged_by': 'dean-rivera'}`, then `('protect_complete', ['discharged'])`.
3. Approving on `(active, protect_complete)` answers U11f's sentence, "`… has completed its protect track …`".
4. The resolve axis was **written** to `work_done`, because the work-order road needs routing this fixture card never took. A `claim.ratified` was staged exactly as `test_verification._card` stages it. Then the **real** `POST …/attest-verification` gave `200 {'resolve': 'verified_resolved', 'class': 'operator_attestation', …}`.
5. The organ's writes: its CAS verbatim, and for `resolved` `commit_action(…, "seal_proof", …, expect_base="resolved_pending_proof", expect_resolve="verified_resolved")` with a fabricated checkpoint (there is no organ at this tip). The card became `('resolved_pending_proof' | 'resolved', 'verified_resolved', 'protect_complete')`, and `_lawful` gave `[]`.
6. `record_approval`:
   `card '0b14f6dc-…' is 'resolved_pending_proof': it has left the live span, and nothing approves or dispatches a notice there (§5.9/§5.6: the notice machinery runs only while a card is active or reopened for correction), so notice 'ff34d332-…' rests as it is and is never approved toward dispatch`
   `resolved` gets the same sentence with `is 'resolved'`.
7. `worker._arm_approved (real, committed) armed 0 rail rows for this draft 0`, for both bases.
8. Approve route: `409` with the same sentence.
9. `world identical after store+worker+route: True | notice ('draft', None) | approvals 0 | rail 0`, for both bases. "World" means the card row text, the audience rows text, the notice rows text, the approval count, the snapshot count, every staged literal, and the rail count.

**With U11e's real organ, on the combined bytes**
- Source: `probe_land_4482`, `Ran 3 tests in 16.836s · OK`.
- **To `resolved`.** `r1 organ -> {'resolved': 1, 'held': []} | card ('resolved', 'verified_resolved', 'protect_complete')`. Then `record_approval -> card '…' is 'resolved': it has left the live span …`, and `_arm_approved armed 0 | rail for the draft 0 | route 409 | identical True | notice ('draft', None) | approvals 0`.
- **Authority switched off.** `r1b organ -> {'resolved': 0, 'held': [(True, 'anchor')]} | card ('resolved_pending_proof', …)`, refused the same way.

**Positive control.** A live draft on `(active, owner_assigned, guiding)` got `approve route -> 200 {… 'state': 'approved', 'approved_by': 'dean-rivera'}` and `rail rows 1`.

**The other bases.** Each was reached by the discharge route or at `guiding`, with the base written because no production writer exists. Every one answered: store "`is '<base>': it has left the live span`", route `409`, `identical True`, `notice draft`, `approvals 0`, `rail 0`, `mark echoed False`.
- `closed_unverified` `('closed_unverified', 'closed_unverified', 'protect_complete')`
- `closed_not_campus` `('closed_not_campus', 'owner_assigned', 'protect_complete')`
- `merged` `('merged', 'owner_assigned', 'protect_complete')`
- `closed_not_campus` at `guiding`. This shows OFF_SPAN does not depend on the track.

**Not refused by this rule.**
- `triaged ('triaged', 'none', 'none') -> APPROVED approved`.
- On a reopened card, the confession (C1b direct) gave `('approved', 0, True) ('reopened_for_correction', 'verified_resolved', 'protect_complete') ('protect_complete', ['served']) impact.expanded 0`. That is U11g's frozen path, unchanged. See A1 below for the other thing a reopen admits.

**Lock order and the read under the lock**
- **By bytes.** The diff changes no lock statement. At `compose.py:765-770`, inside `conn.transaction()` (`:755`), the notice row is locked `FOR NO KEY UPDATE` and then the card row. That is U11f's order, and the hunk shows both as context lines. `base, protect` is fetched at `:771` under both locks. OFF_SPAN is tested at `:772`, and U11f's refusal follows unchanged at `:782`.
- **Driven at the tip.** A second connection held the organ's transaction verbatim open (the card `FOR UPDATE`, plus the CAS):
  - `organ holds the card; approval waiting on a lock: True [('Lock', 'SELECT base, protect FROM spine.cards WHERE tenant_id = $1 AND card_id = $2 FOR NO KEY UPD')] | the notice row already locked by the approval: True`
  - After the commit: `… is 'resolved_pending_proof': it has left the live span …`, and the notice was `('draft', None)`.
- **Driven with the real organ (R2, combined bytes).** `_terminal` was paused inside `_real_state` after its `FOR UPDATE`:
  - `R2 organ paused inside its card lock; approval waited on: [('SELECT base, protect FROM spine.cards WHERE tenant_id = $1 AND card_id = $2 FOR ',)]`
  - Then `R2 approval -> ValueError: card '…' is 'resolved_pending_proof': it has left the live span …`, with notice `('draft', None)` and rail `0`.
  - The approval read the committed post-move row, not the stale one.

**Value-free.**
- **What the sentence carries:** `card_id` from the notice row, `base` from the card row, and `notice_id`, which the route passes as `str(uuid.UUID)`.
- **What it never carried back:** my approval reason carried `zq4482mark`. It came back in no store sentence and no route body (`mark echoed False` on every base). The approver's handle is absent too.

## 2 · The confession's hoisted read

**C1: pending-proof, through the console**
- The setup was completed, folded, `issue_correction` (the reason carrying the mark), folded, then `resolved_pending_proof`.
- The route answered `409 card '…' is 'resolved_pending_proof' with its protect track at 'protect_complete': a confession seats …`, and the detail contains `POST /cards/{id}/reopen`.
- `C1 world identical: True | snapshots 1 -> 1 | staged impact.assessed 1 -> 1 | mark echoed False`.

**P6: a terminal at `guiding`**
- **Through the console:** `409 card '…' is 'closed_not_campus' with its protect track at 'guiding': …`, and `world identical: True`.
- **C1b directly,** over a snapshot minted while the card was active: refused with the same sentence (it contains `reopen_for_correction`), `identical True`, `mark echoed False`.

**A card moved between the unlocked read and C1b's lock**
- I wrapped `mint_correction_audience` so that the organ's CAS lands after C1a and before C1b: `the organ's CAS between C1a and C1b moved 1`.
- The route answered `409` with the confession's sentence, and:
  `RACE counts before -> after: snapshots 1 -> 2 | staged impact.assessed 1 -> 2 | impact.expanded 0 -> 0 | notices 1 -> 1 | approvals 1 -> 1 | audiences 1 -> 1 | rail 0 -> 0`
- So C1b writes nothing: no slot, no seal, no notice, no approval, no rail row. C1a's mint stays, one snapshot and one staged `impact.assessed`. That is the residual `confession.py:1367-1371` names ("that one orphans honestly"). The brief's "nothing written" holds for C1b, not for C1a.

**Why the unlocked read admits nothing C1b would miss**
- Both sites call `_refuse_off_span` (`confession.py:1662-1683`).
- C1b reads under the card lock (`:449-451`), and its CAS requires `base = 'active'` (`:531-534`). Any off-span base at lock time therefore misses the CAS and meets the same predicate:
  - `resolved_pending_proof` always carries `protect_complete` (0003's I3 CHECK);
  - the terminals are caught by the TERMINALS clause;
  - `reopened_for_correction` takes the frozen branch, which is lawful;
  - no model edge takes an active card to a pre-routing base.

**U11g's frozen path, through the console**
- `reopen route -> 200 {… 'base': 'reopened_for_correction', 'prior_terminal': 'resolved', …}`
- `frozen confession route -> 200 {… 'state': 'approved', …}`
- `frozen: notice ('approved', 0, True) | audiences unchanged True | protect ('protect_complete', ['served']) | impact.expanded 0 | armed 1`. The last is C1c's own arming.

## 3 · `_arm_approved`, judged: no window on the normal path, and the belt is owed later

**The code, read**
- `_arm_approved` (`worker.py:670-751` on `main`) arms every `n.state = 'approved'` (`:743`) with `NOT n.harm_correction` (`:744`) that is not already on the rail. It reads no card.
- `record_approval` is the only writer of `approved`. `compose.py:802` is the sole `SET state = 'approved'` in non-test spine; `lifecycle.py`'s `_ACTS` target only withdrawn, rejected, expired and notice_resolved.
- U11e's organ (`701a7d00` `worker.py:1167-1214`):
  - It selects only `(active | resolved_pending_proof, verified_resolved, protect_complete)` (`:1193-1197`).
  - It locks the card `FOR UPDATE` (`:1153-1155`) and hydrates `holds.in_flight` (`holds.py:196-203`; approved, dispatching and notice_active per `model.py:124`).
  - `resolve_pending_proof` requires `not live_notice(s)` (`model.py:297-303`).

**The four cases**
1. **An approval committed before the organ's lock.** It was made on a card not at `protect_complete`, because U11f refuses that. While the notice is `approved`, `complete_protect`'s CAS (`lifecycle.py:214-234`, `NOT EXISTS` in flight) cannot complete the track, so the organ never selects the card.
   - Driven (R3): `approved on (active, verified_resolved, guiding): organ did not select it [] | … armed now 1 rail 1`. It was armed while active, which is lawful.
   - Forced to `protect_complete` beside the approved notice (a shape no store mover writes), the organ's own guard holds: `[{'card_id': '…', 'layer': 'guard', 'detail': 'resolve_pending_proof'}] | card ('active', …)`.
2. **An approval racing the move.** It serializes on the card row and refuses by OFF_SPAN (R2 above).
3. **After the move.** Nothing can approve an ordinary notice. A confession is never armed here (`NOT n.harm_correction`).
4. **Within one beat.** Dispatch, which arms, runs before the terminal organ (`701a7d00` `worker.py:1340`, `:1352`), and the organ's guard sees whatever dispatch armed.

**Verdict:** the maker's argument holds. Nothing reaches `_arm_approved` as an ordinary `approved` notice on an off-span card. The card predicate is defence in depth, and it is owed when a second writer of `approved` appears, or with door 4471's A3 engine unit (advisory A5). It is not BEHAVIOUR now.

## 4 · Security and tenancy

**New or changed SQL, each with its own tenant**
1. `confession.py:1373-1375`: `SELECT base, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s`, with 2 parameters, after `assert_session_tenant` (`:1208`). This is the only new non-test statement.
2. `record_approval`'s card read (`compose.py:768-770`) is U11f's statement, unchanged. Only the Python reading its row changed.
3. Tests: 11 new statements, each carrying `tenant_id = %s`, at `test_lifecycle.py:1081, 1090, 1093, 1140, 1154, 1157, 1161, 1178, 1190, 1223, 1240`.

**No f-string SQL.** The f-strings on added lines sit only in the two `ValueError` sentences (`compose.py:774-781`, `confession.py:1675-1683`). The `{id}` in "POST /cards/{id}/reopen" is in a non-f fragment.

**⌁ and ⚑.** `git diff 92bed13b 8f821b5d | grep '^[-+]' | grep -c '[⌁⚑]'` = **0**.

**Fixtures.** The numbers are `+15550160` to `+15550164` (555-01xx). No email address was added. My probes used `+1555016x`, `+1555017x` and `+1555018x`, the seeded seat, and fictional refs.

**No security finding.**

## 5 · Tests, verbatim

These ran from the reviewed worktree root as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4482 python3 -B -m unittest -v packages.spine.tests.<m>`, one module per process, on `spine-intake-test-pg-4482` at port 9983. There were no skips: the only "skip" matches are test names.

| Module | Result |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.197s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 24.945s` · `OK` |
| `test_notify_compose` | `Ran 24 tests in 31.998s` · `OK` |
| `test_console_approve` | `Ran 12 tests in 16.238s` · `OK` |
| `test_confession` | `Ran 53 tests in 21.900s` · `OK` |
| `test_lifecycle` | `Ran 31 tests in 17.434s` · `OK` |
| `test_console_holds` | `Ran 27 tests in 20.339s` · `OK` |
| `test_console_reject` | `Ran 14 tests in 17.325s` · `OK` |
| `test_reassess` | `Ran 4 tests in 15.942s` · `OK` |
| `test_verification` | `Ran 19 tests in 16.949s` · `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 16.893s` · `OK` |
| `test_living_loop` (last) | `Ran 18 tests in 25.301s` · `OK` |

**Sabotages.** Each is an exact single-match replacement (`sabotage.py`).

| # | Mutant | Verbatim result |
|---|---|---|
| **S1** | `if base in OFF_SPAN:` → `if False:` | `test_lifecycle` `Ran 31 tests in 17.281s` · `FAILED (failures=1)`: `test_a_RESTING_draft_on_a_card_that_has_LEFT_the_live_span_is_REFUSED`, `AssertionError: Tuples differ: ('approved', 1) != ('draft', 0)` |
| **S2** | The hoisted read moved below the mint | `test_lifecycle` `Ran 31 tests in 18.297s` · `FAILED (failures=1)`: `test_a_CONFESSION_refused_OFF_the_live_span_seals_NOTHING_first`, `Tuples differ: ((2, 2), …) != ((1, 1), …)`, i.e. one orphan snapshot and one staged `impact.assessed` |
| S3 (maker's) | The terminals clause dropped | `test_lifecycle` `Ran 31 tests in 18.428s` · `FAILED (failures=1)`: the P6 witness, `"is 'closed_not_campus' with its protect track at 'guiding'" not found in "card '…' is 'closed_not_campus': it has left the live span, …"` |
| D1 (mine) | OFF_SPAN loses `RESOLVED_PENDING_PROOF` | `test_lifecycle` `Ran 31 tests in 17.202s` · `FAILED (failures=1)`: `('approved', 1) != ('draft', 0)` |
| D2 (mine) | `record_approval`'s card read loses `FOR NO KEY UPDATE` | `test_lifecycle` `Ran 31 … OK`, `test_notify_compose` `Ran 24 … OK`, `test_console_approve` `Ran 12 … OK`. **The suite is green.** Only my race probe is red (`Ran 1 test in 21.760s` · `FAILED (failures=1)`: `approval waiting on a lock: False []`, and it answered U11f's sentence from the pre-move row). See A3. |
| D5 (mine) | The confession predicate loses its complete-track clause | `test_lifecycle` `Ran 31 tests in 17.157s` · `FAILED (failures=2)`: U11g's off-span witness and the orphan witness now meet `record_approval`'s O1 sentence, with no route named |
| W1 | The ponytail's ceiling, re-measured: `if base not in ('active', 'reopened_for_correction'):` | `test_lifecycle` `FAILED (errors=14)`, `test_confession` `FAILED (errors=52)`, `test_notify_compose` `FAILED (failures=1, errors=9)`, `test_console_approve` `FAILED (failures=7)`. That is **83**, exactly door 4471's count. |

**Container.**
- `docker ps -a --filter name=spine-intake-test-pg-4482` listed `spine-intake-test-pg-4482 | Up 54 seconds`.
- `docker rm -f -v spine-intake-test-pg-4482` printed the name, rc 0.
- The filter now lists 0. I touched no other container.

## 6 · Landing

**Fetch and what is off main.**
- `origin/main` is `1dbe9ab8`, unchanged by the fetch.
- `git cherry -v origin/main` shows exactly one commit off `main` on each branch: `8f821b5d` (U11h), `a2acd700` (U2h), `701a7d00` (U11e).
- U11g is on `main` as `58181190`, with the same patch-id as `92bed13b` (`b6304a84…`).

**The picks,** in scratch worktrees at `origin/main`:

| Order | Picks | Result | Tree |
|---|---|---|---|
| A | U11h | rc 0; auto-merged `console_api.py` and `test_lifecycle.py`; 4 files, +270/−21 | `5186663d` |
| A | then U2h | rc 0; auto-merged `console_api.py`, `assign/store.py` and `test_console_dispatch.py`; 9 files | `ed726cda` |
| B | U2h, then U11h | rc 0 both | `ed726cda`, **identical to A** |
| A | then U11e | rc 0; auto-merged `test_living_loop.py`; 12 files, +939/−46 | `7208319b` |

**On the combined bytes** (one module per process):
- `test_lifecycle` `Ran 31 tests in 17.524s` · `OK`
- `test_terminal_organ` `Ran 2 tests in 16.449s` · `OK`
- `test_living_loop` `Ran 19 tests in 27.037s` · `OK`
- My organ probe: `Ran 3 tests in 16.836s` · `OK`
- My tip probes re-run on these bytes: `Ran 10 tests in 17.607s` · `OK`, with every line identical in shape to the tip's.

**Cleanup.** Worktree B was reset and removed. Worktree A got `cherry-pick --quit` and `reset --hard`, then was removed. The sabotage worktree (porcelain 0) was removed.

## 7 · The maker's claims

| Claim | Held? |
|---|---|
| `OFF_SPAN = TERMINALS \| {resolved_pending_proof}`, read off the model | **Held.** `compose.py:117-118`. |
| Refused under U11f's locks (notice, then card, `FOR NO KEY UPDATE`) with its own sentence; U11f's refusal follows unchanged | **Held.** `:765-791`; R2 and the tip race; the sentence as quoted. |
| The ponytail: the literal set turns 83 tests red | **Held, re-measured at this tip:** 14 + 52 + 10 + 7 = 83. |
| One helper and one predicate; C1b on `rowcount == 0`; C1c's unlocked read above the mint, C1b as the belt; the sentence names the route | **Held.** `confession.py:535-548`, `:1366-1376`, `:1662-1683`; S2, D5, and the race drive. |
| The approve route's docstring 409 list | **Held.** `console_api.py:1704-1709`. |
| `test_lifecycle` 28 → 31, with the three witnesses as described | **Held.** `Ran 31`; each is red under its sabotage. |
| Twelve modules OK | **Held.** All 12 of mine. |
| S1, S2, S3 red as reported | **Held,** verbatim above. |
| `worker.py` untouched, and `_arm_approved` no longer a second wall | **Held.** §3, driven. |
| Commit message: "a refused attempt leaves no orphan" | **Held except the move-between race.** There, one snapshot and one staged `impact.assessed` stay (measured). The code comment says so; the commit message is broader (A6). |
| "It names the belt predicate" | **Not verified.** It is in neither the commit nor the tree. I judged it on the merits (§3). |
| The confession route's docstring | **Gap confirmed** (A7). |

---

## BLOCKING findings

**None.** I found no BEHAVIOUR or SECURITY defect in U11h's bytes. O1, the finding that gates U11e, is closed on the normal path, with U11e's real organ driving it.

## Advisory

- **A1: a reopen re-admits O1's harm (a founder/model question).**
  - **Driven.** On the O1 road to `resolved`, the draft rests and its slot is discharged by a named human. After `reopen_for_correction`, `record_approval` on that stale ordinary draft gave `APPROVED approved rail rows 1 ('protect_complete', ['discharged'])`. It is armed toward the audience a named human discharged.
  - **Why it is model-lawful.** `_has` admits `reopened_for_correction` (`model.py:564-571`), `notice_draft_aud{i}` drafts on the frozen audience "regardless of served status", no invariant breaks, and the brief pins reopened as not refused.
  - **Why it still needs asking.** Canon's reopen row speaks of a fresh correction lifecycle, and a pre-terminal ordinary draft is not one of those.
  - **The question:** on a reopened card, may an ordinary draft that rested through the terminal be approved, or only the correction's notices? If only the correction's, the model edge is to refuse `reopened_for_correction and not harm_correction`.
  - It becomes reachable once U11e lands.
- **A2: outside the unit and pre-existing: discharge racing approve on one slot.**
  - **Driven (P9).** The approval was paused after both of its locks. The discharge's audience CAS passed, because its in-flight check reads the statement's snapshot. It then waited at `complete_protect`'s card lock:
    `{'discharge_waited_on': [('SELECT 1 FROM spine.cards WHERE tenant_id = $1 AND card_id = $2 FOR NO KEY UPDAT',)], 'approve': 'APPROVED', 'discharge': 'DISCHARGED'} | notice approved | audiences ('guiding', ['discharged']) | rail rows 1`
  - **What that means.** On an active card, a notice is approved and armed toward an audience whose sealed discharge says it will never be told.
  - **Scope.** The state is model-lawful (`_lawful` passed). It needs two humans on one slot inside one approval's transaction. It is not U11h's bytes.
  - **Candidate cure.** `discharge_audience` takes the card lock before its CAS. Check the lock order against `_end_notice` (audience, then card) first.
- **A3: a witness gap.** The OFF_SPAN read-under-lock is correct and driven twice, but D2 (the card lock dropped) leaves the suite green. Carry R2's shape into `test_terminal_organ` once U11e lands: the real organ paused inside `_real_state`, and the approval waits and then refuses with OFF_SPAN's sentence.
- **A4: what triggers the ceiling.** The gap between OFF_SPAN and the model's set is the five pre-routing bases. The model's `reopen_verdict_error` (reopened → `triaged`, `model.py:341-349`) would carry a resting draft onto `triaged`, where it approves and arms. Close the ceiling (fixtures routed, door 4471 W1) before that performer lands (door 4471 A4).
- **A5: `_arm_approved`'s card predicate.** It is owed with the first second writer of `approved`, or with the engine unit (door 4471 A3). It is not owed now (§3).
- **A6: the A1 residual, worded.** The move-between race leaves one snapshot and one staged `impact.assessed`, and C1b writes nothing (measured). The code names this honestly; the commit message does not. No code action is needed.
- **A7: docs.**
  - The confession route's 409 list (`console_api.py:2578-2580`) names only "a card that has left `active` with its protect track complete (U11g …)". It should add a §5.9 terminal whatever its track, and say that the refusal now lands above C1a.
  - The brief's note is right that this is advisory only.
- **A8: small, by reading, not driven.** `base, protect = cur.fetchone()` (`compose.py:771`) raises `TypeError` on an unreadable card row, where the old `==` let `None` pass. It is unreachable (the notice's FK chain and the tenant-scoped notice read). Before, the approvals FK refused the same case, so it was a 500 either way. No action.

## Could not verify

- **The maker's own statement of the belt predicate.** It is not in the commit or the tree.
- **The resolve road from `owner_assigned` to `work_done`.** It was written, not walked, because the work-order road needs routing the fixture card never took. The attestation itself ran through its real route.
- **The organ's `seal_proof` at the tip.** It ran through the engine with a fabricated checkpoint. On the combined bytes, the real organ ran end to end under a local test authority.
- **A real wire, deadlock freedom, and stress.** I did not use a real wire. I did not check deadlock freedom beyond the four interleavings I drove:
  - approve against the organ, twice;
  - a confession against the organ's move;
  - discharge against approve.

  Every connection was at READ COMMITTED, and I did no stress run.
- **Walled and not opened:** `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`. No vault path was given and none was read. I did not run the full oracle, `land.sh`, `boot.sh` or `test_fictional_register.py`.

## Cost

- **Agents:** one (this door, Opus 5.5). No sub-agents.
- **Database work:** 33 test processes, all on `spine-intake-test-pg-4482`, which is now removed:
  - 12 mandated modules;
  - 3 landing modules;
  - 5 probe runs (one was a probe binding bug in my code, fixed and re-run);
  - 13 sabotage and ceiling runs.
- **Scratch worktrees:** three (landing A, landing B, sabotage), all removed.
- **Tokens:** about 0.33 M by the harness counter.

SAFE
