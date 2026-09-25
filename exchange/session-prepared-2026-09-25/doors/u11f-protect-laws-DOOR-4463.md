# DOOR 4463: U11f, the protect track's remaining laws (`4cf9788f`)

**Checker:** worker 4463, Claude Opus 5.5. I built none of this, spawned no agents and wrote nothing in the reviewed worktree.

**Ruling 89:** only a BEHAVIOUR or SECURITY finding blocks. Everything else here is advisory.

**Scratch evidence:** `scratchpad/doors/u11f-4463/` holds the logs, the probes, the sabotage driver and the regenerated table.

**Two departures from the brief, both deliberate:**

- **Where the sabotages ran.** The brief says "in place", but it also calls the reviewed worktree read-only, and other agents' worktrees were live on this repository. So I re-drove every sabotage in a detached scratch worktree at the same commit (`git worktree add --detach … 4cf9788f`). The bytes are identical to the tip. After each sabotage I restored with `git checkout -- <path>` and got `git status --porcelain` = 0 lines. I have since removed that worktree.
- **One network call.** Item 6 said "fetch first", so I ran `git fetch origin` once. That is the only network use, and it touched the git remote alone.

## Tip pinned

- **Start and end.** At both the start and the end, `git rev-parse HEAD` returned `4cf9788f4e95e9aa418dcb11ef8ca91799109c84` on branch `claude/u11f-protect-laws-4456`, and `git status --porcelain` was empty.
- **Ignored/untracked listing.** It is identical before and after: 218 lines, all `__pycache__`, checked with `diff`, rc 0. No `.pyc` file is newer than my start marker.
- **Parent.** The commit's one parent is `2d6009a8`. `git diff --stat 2d6009a8 4cf9788f` reports 16 files, +582/−32.
- **Test edits.** No test was weakened. The only removed lines in the six test files are:
  - a fixture tuple, which was extended;
  - struck docstring prose;
  - the one pin entry, `"notify/confession.py": (1, ())`, which moved to `(2, ("impact.expanded",))`.

## Verdict in one paragraph

The unit does what it claims, and I found no behaviour or security defect in its own code:

- A discharge or a recall that ends the last obligation completes the track.
- A rejection still never completes it.
- A resting draft on a completed track is refused with the store's `ValueError`, and the console turns that into a 409.
- A confession on a completed card reopens it to `guiding`. `impact.expanded` is sealed and folded with the naming human as actor, and I1 and I6 hold at every step through to re-completion.
- A human seat named `workorder.record_poll` no longer walks a card by releasing.

Every new statement is tenant-scoped. The approve and resolve orders are both lawful under a real two-connection race. The notice-first lock in `record_approval` is load-bearing: without it, approve and reject on one draft deadlock. The cherry-pick onto `origin/main` `98c1fdd5` is clean, and all four landing modules pass on the combined bytes.

**The model change.** It is one unparameterised action. It adds no state (7144 states at bound (1,1) and 23156 at (2,1), both unchanged), no literal and no migration. It is the minimal edge the presumption describes, and the table row describes itself. Two things should go into the founder's digest with it:

- Its reading of `impact.expanded` stretches canon's "beyond the rules".
- "Reversal is a revert of this commit" is coarser than it sounds. See advisories A3 and A4.

**The three findings outside the unit.** I confirmed all three:

- **(1) is the important one, and the brief's premise for it is false.** `issue_correction` does not reopen anything, and no production code writes `reopened_for_correction`. It gates U11e, not U11f.
- **(2) is real but has no caller.**
- **(3) is harmless.**

---

## 1 · The model change

**What changed** (`packages/spine/statespec/model.py:505-530`, `REFINEMENT` at `:809-811`):

| Aspect | What it is | Consistent with the model's conventions? |
|---|---|---|
| Name | `impact_expanded`, one unparameterised action placed right after `protect_complete` | Yes. It mirrors its literal, as `protect_complete` and `no_impact_determination` do. |
| Guard | `s.base is Base.ACTIVE and s.protect in {GUIDING, PROTECT_COMPLETE} and len(s.audiences) < max_audiences` | Yes. It is `notice_draft_aud{i}`'s own `protect in {…}` idiom. |
| The bound | The audience-count clause | It is disclosed as a model bound, like the F-6 note on `impact_estimated_`. |
| Effect | `_set(s, protect=GUIDING, audiences=s.audiences + (Aud.UNSERVED,))` | Yes. |
| Refinement | `REFINEMENT` → `("impact.expanded",)`, not `INTERNAL` | Yes. The literal is in `CLOSED_LITERALS` (`model.py:683`) and in 0002's sealed table (`db/migrations/0002_sealed_store.sql:51`). `TestRefinementMap` passes (both tests). |
| Source string | "(U11f; presumed ruling, SR-7)" | Yes. The comment above it names ruling 88 and the reversal. |

**Is `impact.expanded` the right literal?** Between the two candidates, yes. Against a third option, it is not the minimal choice.

- **Canon for the two candidates:**
  - `db/migrations/0007_retention_and_residue.sql:59-62` says: *"an EXPANSION beyond the rules is equally a claim the operator ratifies (impact.expanded{by, reason}, §5.5/W6-6); only rule-computed additions ride the standing approval unratified."*
  - `ARCHITECTURE.md:431-432` (§5.5) says: *"An AI-proposed expansion beyond the rules is a claim the operator ratifies (`impact.expanded{by, reason}`)"*.
  - `:477` (§5.5, the living audience) reads *"Each delta seals as `impact.reassessed{delta, cause, ratified_by?}`"*.
  - `:1445` (§5.9 G-4) reads *"a harmed person OUTSIDE the frozen audience … may be added to `harmed_recipients[]` by operator-ratified `impact.expanded` operating in the reopened state"*.
  - So `reassessed` is the rules recomputing, and `expanded` is a human's claim. For a confession, `expanded` is the right one of the two.
- **The stretch.** Canon spends `expanded` on people outside the rules' set or the frozen audience. A confession's harmed people are usually people the harming notice already reached. The row's words, "people beyond the rules' set are owed", are true of the new obligation, not of the people.
- **The alternative the maker did not weigh.** The confession mint already stages `impact.assessed` for the confession's own snapshot (`criteria/people.py:1227-1231`, via `seal_assessment(..., harm_correction=True)`). The edge could ride that seal, exactly as `impact_estimated_` rides the ordinary assessment's (`draft.py::_estimate_and_guide` docstring). That needs no new seal, no `fold.py` seat, no pin move and no rehearsal-chain change. The maker's choice buys a human-attributed record `{by, reason}` of the new obligation. It is defensible. It is part of what the founder may reverse, and the digest should say which reading he is presuming (A4).
- **The payload band.**
  - 0002 registers `impact.expanded` with no band (`note NULL`, `0002:51`).
  - `event_staging.payload` is plain `jsonb` (`0002:156-163`).
  - The fold checks only the `_actor` shape and `HUMAN_ACT_LITERALS` membership (`store/fold.py:139-143`, and the refusal around `:330`).
  - Nothing in `proof/` validates payload keys per literal.
  - So the extra keys are admitted: `audience_ref` (the slot, as `protect.py` discloses) and `snapshot_id` (a reference). The only precedent is `notice.withdrawn`'s `from_state`. The keys are references, not person-data (D-022). `reason` is the correction's own sealed reason, so no new text is exposed.
  - **Driven (P1):** `fold {'sealed': 8, 'quarantined': 0} impact.expanded in events [('human', 'dean-rivera')] quarantined impact.expanded 0`.
  - 0007's `impact_deltas(kind='expanded')` gets no row. That is acceptable, because the confession audience is its own 0086 lineage, not a delta of the living audience. A reader who pairs the word with 0007 will find no row.

**The generated table is checked, and I reproduced it.** `test_statespec.TestGeneratedTable.test_table_current` (`test_statespec.py:441-450`) compares the committed file with `table.generate()`.

- `python3 -B -m packages.spine.statespec.table > scratch/TRANSITIONS.regen.md; diff … TRANSITIONS.generated.md` returned `IDENTICAL rc=0`.
- Tip counts: `(1, 1) states 7144 edges 29492 actions 45 impact_expanded fired 40 inv 0 comm 0 dead []`.
- Parent (`git archive 2d6009a8`): `parent (1,1): states 7144 edges 29452 actions 44`.
- The maker's numbers hold.

**`explore(2, 1)` does cover the edge.**

- Tip: `(2, 1) states 23156 edges 107668 actions 48 impact_expanded fired 1280 inv 0 comm 0 dead []`.
- Parent: `states 23156 edges 106388`. The difference is +1280 transitions, which is exactly the edge's firings, and zero new states.
- My tally of the edge's firings by source: 32 distinct shapes × 40. They include `('protect_complete', ('served',), (('notice_resolved', 0),))`, `('protect_complete', ('discharged',), …)` and every `('guiding', …)` shape.
- The maker's "40 firings" is the table's (1,1) count. At that bound the edge fires only from `('protect_complete', (), ())`, the zero-audience completion of `no_impact_determination`, and that completion has no production performer.

**Minimal and self-describing?**

- **Yes on minimality:** one action, one table row, and no new reachable state at either bound.
- **Yes, one screen describes it:** the row cites §5.5, says what moves, names I1 and I6, and names the presumption.
- **Two caveats for a founder reading that screen:**
  - The row's "Fires 40" comes entirely from a path nothing performs.
  - The table cannot see the guard's `GUIDING` half. My D8 (the guard narrowed to `PROTECT_COMPLETE`) left the table byte-identical. `TestConfessionReopens` caught it instead (A5).

## 2 · Behaviour of the six laws, driven

All of this ran on the reviewed bytes (`probe_u11f_4463.py` and `probe2_u11f_4463.py`, `Ran 9 tests … OK` and `Ran 4 tests … OK`). "Broken" means the stored card, hydrated with `prior_terminal`, checked against `explore.INVARIANTS`.

**(a) A discharge ending the last obligation completes the track** (`protect.py:234-238`; P4):

- `P4 after resolve ('guiding', ['served', 'unserved'])`
- `P4 after discharge ('protect_complete', ['served', 'discharged']) broken []`
- My S1 (the call replaced by `pass`) fails `test_the_DISCHARGE_that_ends_the_LAST_obligation_completes_the_track`.

**(b) A recall completes the track; a rejection never does** (`lifecycle.py:393-399`; P5):

- `P5 resolved n1, n2 approved ('guiding', ['served', 'discharged']) approved`
- `P5 after recall ('protect_complete', ['served', 'discharged']) broken []`
- `P5b after reject ('guiding', ['unserved'])`
- The two "never on rejection" witnesses (`test_REJECTING_every_draft_NEVER_completes_the_protect_track` and `test_a_REJECTED_draft_leaves_the_obligation_OWED_and_the_axis_GUIDING`) are unchanged in the diff and green.
- D2, my own sabotage (evaluate only on `_SERVES`), fails `test_a_RECALL_that_lands_the_LAST_notice_out_of_flight_completes_the_track`.

**(c) A resting draft on a completed card is refused** (`compose.py:735-759`; the route at `api/console_api.py:1736-1737`). I drove it through the TestClient (R1):

- `R1 approve route 409 card '…' has completed its protect track — every audience it owes was served or discharged and nothing is in flight | d2 draft approvals 1 -> 1 card ('protect_complete', ['served'])`
- Then `R1 reject route 200 card ('protect_complete', ['served'])`: disposal stays lawful.
- S3 (the refusal removed) makes this fail:
  - it fails `test_a_COMPLETED_track_REFUSES_to_approve_a_resting_draft`;
  - my route probe errors (`KeyError: 'detail'`, because the route answered 200);
  - my race probe then stores `('protect_complete', ['served'])` with d2 `approved`, `broken ['inv_guiding_holds']`.

**(d) The confession timeline** (P1, P2, R2):

- P1, step by step:
  - `P1 start ('protect_complete', ['served']) broken []`
  - then `P1 after confession ('guiding', ['served', 'unserved']) conf approved broken []`
  - then `P1 impact.expanded seals 1 keys ['_actor', 'audience_ref', 'by', 'reason', 'snapshot_id'] actor {'ref': 'dean-rivera', 'type': 'human'} audience_ref 1 snapshot_matches True`
  - then the fold line quoted in §1
  - then `P1 confession flying ('guiding', ['served', 'unserved']) broken []`
  - then `P1 confession resolved ('protect_complete', ['served', 'served']) broken []`
  - then a second confession on the re-completed card: `P1 second confession ('guiding', ['served', 'served', 'unserved']) broken [] impact.expanded count 2`.
- P2 (a guiding card): `P2 after ('guiding', ['unserved', 'unserved']) broken [] impact.expanded 1`. The slot is appended and the axis does not move.
- R2 (the production route, from correction to fold to `/confessions`): `R2 confession route 200 …` then `R2 card ('guiding', ['served', 'unserved']) impact.expanded [('dean-rivera', {'ref': 'dean-rivera', 'type': 'human'}, '1')]`. The actor is the correction's sealed human.
- **Sabotages:**
  - S4a (the move neutralised) → `ERROR: test_a_CONFESSION_REOPENS…`, with `ValueError: card '…' has completed its protect track`. With A2 standing, a missing reopen refuses the confession outright; it does not silently break I1.
  - D4b (the seal neutralised) → fails `test_a_CONFESSION_REOPENS…` and the rehearsal's `test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`.
  - D9 (the model's effect no longer sets `GUIDING`) → 4 statespec failures, including `test_no_invariant_violations` and `test_table_current`, plus 2 `test_lifecycle` errors. The store's target really is derived from the model's effect: under D9, a confession on a guiding card wrote `protect_complete` and was then refused.

**(e) The actor type at the ack** (`assign/store.py:476-496`; AckProbe):

| Close before the ack | Tracks after the ack |
|---|---|
| Human seat `'workorder.record_poll'`, cause `released` | `('active', 'acknowledged', 'impact_assessing')` |
| Same seat, cause `cancelled` | `('active', 'acknowledged', …)` |
| Same seat, cause `done` | `('active', 'work_done', …)` |
| `'dean-rivera'`, cause `released` / `done` | `acknowledged` / `work_done` |
| Machine close, cause `released` / `done` | `acknowledged` / `work_done` |
| Their close (`record_poll`, `system_job`) | `('active', 'work_done', 'impact_assessing')` |

S5 (the type predicate dropped) fails `test_a_HUMAN_seat_named_like_the_POLL_cannot_walk_the_card_with_a_RELEASE`.

**(f) The `draft.py` comment is true** (`draft.py:168-182`). There are four transactions on an autocommit connection:

1. the seal, `seal_assessment`'s `with conn.transaction()` (`criteria/people.py:1190`);
2. the slot-0 INSERT, a single autocommit statement (`draft.py:117-122`);
3. the move (`:187-192`);
4. `compose_notice`'s transaction (`compose.py:481`).

`worker.py::_recover_sealed_strand` (`:428-452`) recovers only the `understanding` strand. Nothing recovers this one, which is exactly what the comment says. The comment states the slot-row strand, the absence of any recovery, and the heal by re-run correctly.

**Should the seal fire on every confession slot, or only when the edge fires?** On a `guiding` card the model's edge does fire: the guard holds, protect stays put and the audience is appended. So sealing its refinement literal there is honest.

The maker's one-line `if cur.rowcount == 1` would change nothing on `guiding`. The UPDATE `SET protect='guiding' WHERE protect = ANY('{guiding,protect_complete}')` matches that row, so rowcount is 1. It would change only the off-span case. There it would hide the seal while leaving the owed slot, which is the actual defect (P3; §7). So I do not recommend the rowcount gate. The cure is to refuse the confession off the span (A1). After that, every seal corresponds to a fired edge.

## 3 · Locks and races

**Every row lock on `spine.cards`, `spine.notices` and `spine.audiences` in `packages/spine` (non-test)**, from grepping `FOR UPDATE|FOR NO KEY UPDATE|FOR SHARE` and `UPDATE/INSERT spine.(cards|notices|audiences)`:

| Writer | Lock order |
|---|---|
| `compose.py::record_approval` (write txn) | notice N (`:744-746`) → card C (`:747-749`) → new approval row → N (its own) |
| `confession.py::compose_and_approve_confession` | C (`:439-441`) → new audience row → C update (its own) → staging → new notice N′ (compose_notice) → N′ (its own) → nested `record_approval`: N′ (its own), C (its own) |
| `lifecycle.py::_end_notice` (every ending since U11f) | N → queued delivery rows → N's audience A (serving ends only) → C (`complete_protect`, `:214-215`) |
| `protect.py::discharge_audience` | A (`:131-141`) → C (`complete_protect`) |
| `draft.py::_estimate_and_guide` | C alone |
| `verification.py:219`, `workorder/store.py:474, 759`, `triage/ratify.py:274`, `assign/store.py:110-121,424`, `api/app.py:327`, `escalation.py`, `walk.py`, `route/apply.py`, `triage/release.py`, `understand/pipeline.py` | C only. None of these files writes a notice or audience row; `escalation.py:156-175` only reads notices. |
| Notice/audience writers that never take C: `send.py:602,976`, `reassess.py:200`, `console_api.py:1973`, `confession.py:1326`, `compose.py:533` | — |

**Result: no cycle.** Every transaction that holds C afterwards touches only its own rows or new ones. Every transaction that waits for C holds only a notice, delivery or audience row that no C-holder ever requests. The FK checks take `FOR KEY SHARE`, which is compatible with `FOR NO KEY UPDATE`. `event_staging` has no card FK (`0002:156-163`). `expire_due_notices` ends one notice per transaction (`lifecycle.py` around `:502-512`).

**Driven: approve against resolve on one card** (`Interleave`). A gate connection held the card row, both acts queued behind it, then the gate committed:

- **Resolve queued first:**
  - `I-resolve do_resolve queued at a lock: True`, `do_approve queued at a lock: True`
  - `result {'resolve': 'ok', 'approve': "ValueError: card '…' has completed its protect track …"} card ('protect_complete', ['served']) d2 draft approvals 1 broken []`
- **Approve queued first:** `result {'approve': 'ok', 'resolve': 'ok'} card ('guiding', ['served']) d2 approved approvals 2 broken []`
- Both orders are lawful.

**Driven: approve against reject on one draft** (`probe3`). The approval was paused inside its write transaction, after its locks.

- **At the tip:** `{'approve': 'ok', 'reject': "ValueError: notice '…' cannot be rejectd: it is 'approved' …"}`. The reject waited on the notice. There was no deadlock.
- **With the notice-first lock removed (D6):** `{'reject': 'DeadlockDetected: deadlock detected\nDETAIL:  Process 956 waits for ShareLock on transaction 913; blocked by process 955.', 'approve': 'ok'}`.
- So the maker's notice-then-card order is required now that every ending takes the card lock (A4). The suite does not witness it: D6 leaves `test_lifecycle` at `Ran 25 … OK` and `test_console_approve` at `Ran 12 … OK` (A5).

## 4 · Security and tenancy

**Every new or changed statement carries its own tenant and uses `%s` parameters:**

1. `compose.py:744-746`: `SELECT 1 FROM spine.notices WHERE tenant_id = %s AND notice_id = %s FOR NO KEY UPDATE`.
2. `compose.py:747-749`: `SELECT base, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR NO KEY UPDATE`. `card_id` comes from the notice read, which was itself tenant-filtered.
3. `confession.py:439-441`: `SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR NO KEY UPDATE`.
4. `confession.py:489-493`: `UPDATE spine.cards SET protect = %s WHERE tenant_id = %s AND card_id = %s AND base = %s AND protect = ANY(%s)`, with 5 placeholders and 5 parameters.
5. `confession.py:494-504`: `INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, 'impact.expanded', %s)`, with 3 and 3. A foreign `card_id` cannot reach it: the slot INSERT before it fails on 0004's `(tenant_id, card_id)` FK and rolls the whole act back.
6. `assign/store.py:477-484`: only the projection gained `payload->'_actor'->>'type'`. The WHERE clause (`tenant_id = %s AND card_id = %s …`) is unchanged.
7. `complete_protect`'s lock, CAS and three subqueries, each `tenant_id = %s`. The unit reaches them from two new call sites (`protect.py:238`, `lifecycle.py:399`); the statements themselves are unchanged since door 4450.

**Session tenant.** `assert_session_tenant` runs before the new statements on the same connection (`confession.py:433`, and `record_approval`'s read block).

**No SQL is built with f-strings.** I scanned all 582 added lines; the only new f-strings are the `ValueError` sentences.

**The seal cannot be forged without a human.** `impact.expanded` is in `HUMAN_ACT_LITERALS` (`fold.py:143`), so the fold quarantines a missing actor or a blank human reference. Under ruling P-5 it still seals a producer's explicit `system_job` declaration faithfully. The only producer always writes `{"type": "human", "ref": approver_ref}`, and a blank approver or reason is refused by `record_approval` inside the same outer transaction, which rolls the staged row back.

**INTERNAL transitions seal nothing.** `protect_complete` stays INTERNAL, and neither new `complete_protect` call site stages anything. The refusal raises before any INSERT.

**Fixtures.** The added phone numbers are `+15550183` to `+15550186` (555-01xx). There is no `@` outside decorators. The seats (`dean-rivera`, `ops-lead`, "Poll-Named Seat") are fictional. My probes used `+1555017x`, `+1555018x` and the same seeded seats.

**No security finding.**

## 5 · Tests, verbatim

These ran from the reviewed worktree root with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4463 python3 -B -m unittest -v packages.spine.tests.<m>`, one module per process, on container `spine-intake-test-pg-4463` at port 9964. There were no skips (the only "skip" match is a test name).

| Module | Result |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.518s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 24.480s` · `OK` |
| `test_statespec` | `Ran 33 tests in 3.219s` · `OK` |
| `test_human_act_actor` | `Ran 10 tests in 16.233s` · `OK` |
| `test_lifecycle` | `Ran 25 tests in 16.624s` · `OK` |
| `test_console_holds` | `Ran 25 tests in 20.073s` · `OK` |
| `test_confession` | `Ran 53 tests in 22.127s` · `OK` |
| `test_notify_compose` | `Ran 23 tests in 32.059s` · `OK` |
| `test_assignment` | `Ran 28 tests in 15.790s` · `OK` |
| `test_workorder` | `Ran 75 tests in 18.966s` · `OK` |
| `test_console_dispatch` | `Ran 22 tests in 17.111s` · `OK` |
| `test_console_approve` | `Ran 12 tests in 16.484s` · `OK` |
| `test_walk_join` | `Ran 1 test in 15.567s` · `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 17.276s` · `OK` |
| `test_living_loop` (run last) | `Ran 18 tests in 25.364s` · `OK` |

**Sabotages.** Each was an exact single-match replacement (`sabotage.py`). The logs label my own as S2, S4b, S6, S8 and S9; this report calls them D2, D4b, D6, D8 and D9 so they are not confused with the maker's numbering.

| # | Mutant | Verbatim result |
|---|---|---|
| **S1** | `protect.py:238` call → `pass` | `test_console_holds` `FAILED (failures=1)`: `test_the_DISCHARGE_that_ends_the_LAST_obligation_completes_the_track`. `test_lifecycle` OK. |
| **S3** | the `(active, protect_complete)` test → `if False:` | `test_lifecycle` `FAILED (failures=1)`: `test_a_COMPLETED_track_REFUSES_to_approve_a_resting_draft`. `test_console_holds` OK. The race probe fails. The route probe errors. |
| **S4a** | the confession's UPDATE gains `AND false` | `test_lifecycle` `FAILED (errors=1)`: `test_a_CONFESSION_REOPENS_a_completed_track_and_the_stored_card_stays_lawful`. `test_full_loop_rehearsal` OK and `test_confession` OK: their confessions are on cards that were not completed. |
| **S5** | `and sealed[2] == "system_job"` dropped | `test_workorder` `FAILED (failures=1)`: `test_a_HUMAN_seat_named_like_the_POLL_cannot_walk_the_card_with_a_RELEASE`. `test_assignment` OK. |
| D2 | `complete_protect` only `if to_state in _SERVES` | `test_console_holds` `FAILED (failures=1)`: `test_a_RECALL_that_lands_the_LAST_notice_out_of_flight_completes_the_track` |
| D4b | the `impact.expanded` INSERT neutralised | `test_lifecycle` FAILED (`…CONFESSION_REOPENS…`). `test_full_loop_rehearsal` FAILED (`test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`). `test_human_act_actor` OK, because an AST count cannot see a dead INSERT. |
| D6 | `record_approval`'s notice lock removed | `test_lifecycle` OK and `test_console_approve` OK: **unwitnessed**. `probe3` FAILED with `DeadlockDetected`. |
| D8 | guard narrowed to `PROTECT_COMPLETE` | `test_statespec` `FAILED (failures=2)`: `test_on_a_GUIDING_track…` and `test_the_edge_runs_only_on_the_LIVE_track…`. `test_table_current` passes, because the table is byte-identical. |
| D9 | effect keeps protect | `test_statespec` `FAILED (failures=4)`. `test_lifecycle` `FAILED (errors=2)`. |
| A5(i) | door 4450's S1: the mover's `AND protect = %s` → `AND %s::text IS NOT NULL` | `test_lifecycle` `FAILED (failures=1)`: `test_re_running_the_ASSESSMENT_on_a_COMPLETED_card_leaves_the_axis` |
| A5(ii) | door 4450's S2: `AND c.base = %s AND c.protect = %s` → typed no-ops | `test_console_holds` `FAILED (failures=3)`: all three subtests of `test_a_SERVING_end_moves_ONLY_an_ACTIVE_GUIDING_card` |

The two holes door 4450 left open (its S1 and S2) are now witnessed. My first A5 attempt used an untyped `%s IS NOT NULL`. That gave `IndeterminateDatatype` on 22 tests and proved nothing. I discarded it (`logs/a5/`) and redid it with casts (`logs/a5b/`).

After every sabotage, `git checkout -- <path>` left `git status --porcelain` at 0 lines (9 of 9, plus both A5 runs).

**Container.**

- `docker ps -a --filter name=spine-intake-test-pg-4463` listed nothing after the landing run. `docker rm -f -v` returned rc 0.
- The later A5 runs left `spine-intake-test-pg-4463 | Up 27 seconds`. `docker rm -f -v spine-intake-test-pg-4463` then printed the name and returned rc 0.
- The filter now lists 0 containers.
- I touched no other container.

## 6 · Landing

- `git fetch origin` moved `origin/main` to `98c1fdd5`. That is 4 commits past `73e6c527` (U2e and N1 plus their doors) and it carries `73e6c527`.
- `git diff --name-only 2d6009a8 origin/main -- <the 16 unit files>` is empty, so the change is file-disjoint.
- In a scratch worktree at `98c1fdd5`, `git cherry-pick --no-commit 4cf9788f` returned rc 0 with **no conflict**: 16 files staged, `582 insertions(+), 32 deletions(-)`.
- The combined tree differs from the tip only by main's own files (`api/app.py`, `worker.py`, the oidc, sms and worker-seams tests, one docstring line in `test_console_dispatch.py`). None of them touch notify, protect or statespec.
- On the combined bytes:

| Module | Result |
|---|---|
| `test_statespec` | `Ran 33 tests in 3.389s` · `OK` |
| `test_lifecycle` | `Ran 25 tests in 17.440s` · `OK` |
| `test_console_holds` | `Ran 25 tests in 20.093s` · `OK` |
| `test_living_loop` | `Ran 18 tests in 25.269s` · `OK` |

- Afterwards I ran `cherry-pick --quit`, `reset --hard` and `git worktree remove --force`. `git worktree list` shows none of mine.

## 7 · The three findings outside the unit

### (1) A confession off the live span: confirmed, and the brief's premise is wrong

**Driven (P3):**

- At pending-proof: `resolved_pending_proof protect_complete ['served', 'unserved'] conf approved broken ['inv_discharge_law'] impact.expanded 1`.
- At a reopened card: `reopened_for_correction protect_complete ['served', 'unserved'] conf approved broken ['inv_discharge_law'] impact.expanded 1`.
- The model disables the edge in both states: `P3 model impact_expanded at pending-proof/reopened: False False`.

**`issue_correction` does not reopen.** It only stages `correction.issued` (`notify/correction.py:31-97`). Outside `statespec/` and the tests, `git grep` finds no production writer of `reopened_for_correction` or `card.reopened` anywhere in `packages` or `web/src`; the only hits are lexicon keys. `resolved_pending_proof` has no writer yet either; U11e is the first.

**The correction path exists in canon and in the model, but not in the store.**

- The §5.9 row at `ARCHITECTURE.md:1429` runs `resolved`/`resolved_pending_proof`/`closed_unverified`/`closed_not_campus` → `reopened_for_correction`, where *"a fresh notice lifecycle opens on the (frozen) sealed audience-of-record"*.
- The model agrees: `REOPENABLE` (`model.py:57-60`) and `reopen_for_correction`.
- On a TERMINAL card the mint already refuses: `P3c resolved: mint refused: card '…' is 'resolved', a §5.9 TERMINAL …` (`criteria/people.py:223-265`).

**What is engineering here:**

- Harm found at pending-proof is already ruled: reopen first. So the confession must not seat an owed slot on a card that has left `active`.
- The smallest honest shape is one branch in `compose_and_approve_confession`, right after its CAS. If `rowcount == 0` and the card reads `protect_complete`, raise a `ValueError` naming `reopen_for_correction` as the route. The whole act rolls back: no slot, no seal, no approval.
- That refuses exactly the I1-breaking states. It leaves `test_confession`'s `triaged` fixtures alone (their cards never reach `protect_complete`).
- It also discharges the pending-proof half of the maker's disclosure that `record_approval` approves where the model forbids it.

**What is genuinely open:** what a confession in `reopened_for_correction` should store.

- Canon's row says the correction notice rides the frozen audience-of-record, which means no new owed slot.
- G-4 lets `impact.expanded` add outsiders to `harmed_recipients[]`.
- The store always seats a fresh owed slot.
- The reopened card keeps `protect_complete`, because I3 needs it for the return to `resolved`. I1 is unconditional.
- The orchestrator can settle this as engineering by reading canon literally (no owed slot in the reopened state). Only if an owed slot is wanted there does it become the founder's question, because I1 would then have to be scoped.

**Does it block U11e?** It blocks U11e, not U11f. U11e makes pending-proof reachable. The guard, or the reopen performer, must land before or with it. And since the mint refuses terminal cards, harm found after `resolved` cannot be confessed at all until something performs `reopen_for_correction`. G-4 says *"the machine must be able to run the confession then"*.

### (2) `reassess_notice` leaves flight without evaluating the law: confirmed

- **Driven (P6):**
  - `P6 before reassess ('guiding', ['served']) approved`
  - then `P6 reassess invalidated n2 pending_approval card ('guiding', ['served']) broken []`
  - then `P6 hand evaluation completes: True ('protect_complete', ['served'])`
  - then `P6 re-approval after completion refused: card '…' has completed its protect track`.
- **Where the cure goes:** one `complete_protect(cur, tenant_id=tenant_id, card_id=card_id)` inside `reassess_notice`'s `with conn.transaction()` block, right after its approved → pending_approval CAS (`reassess.py:196-208`). The lock order there, notice then card, matches the rest.
- **Consequence to state in that unit's brief:** once a retouched notice's audience has already ended, it can no longer be re-approved. That is the model's `_prog`.
- **Owner:** whichever unit wires Q-19's production caller. There is none today (`escalation.py:35`, `protect.py:203`). It is a missed completion only, and it is not blocking.

### (3) Drafting on a completed card: harmless, with a little noise

- The re-run only happens in tests (F4). The worker calls `assess_and_draft` once per freshly routed card (`worker.py:610, 961`).
- The draft sits outside the model: `P8 … model notice_draft_aud0 enabled there: False`, because a draft needs an UNSERVED audience in ACTIVE.
- It is harmless: A2 refuses its approval with a sentence that tells the operator to withdraw or reject it (R1), and disposal works (R1 reject 200).
- Resting drafts on completed cards are reachable in production by deliberate console acts (door 4450's four-act shape). There, `escalation.py:156-175`'s approval clock will eventually page on a draft whose only lawful answer is disposal. That is minor operator noise.

## 8 · The maker's claims

| Claim | Held? |
|---|---|
| A3: discharge calls `complete_protect` after the staging INSERT, same transaction, audience then card, no import cycle | **Held.** `protect.py:79,238`; `lifecycle.py` imports only reasons, statespec.model and tenancy; P4; S1. |
| A4: every ending evaluates; the two rejection witnesses are unchanged and green | **Held.** `lifecycle.py:393-399`; P5; D2; the diff shows no change to those tests. |
| A2: notice lock then card lock, `ValueError` on `(active, protect_complete)`, route turns it into 409; no production path moves draft → pending_approval | **Held.** R1 (409 through the TestClient); S3. The only production writer of `pending_approval` is `reassess.py:200` (approved → pending_approval, no caller). |
| A1 model: one action; guard, effect and bound as stated; `REFINEMENT` to `impact.expanded`; table 7144 / 29452→29492 / 44→45 / fires 40; `explore(2,1)` test | **Held**, all counts reproduced. The "40" is the (1,1) artefact explained in §1. |
| The confession locks the card first, seats the slot, runs a CAS from the guard to the effect, and seals `{audience_ref, snapshot_id, by, reason}` with a human actor | **Held.** P1, P2, R2; S4a, D4b, D9. |
| Follow-ons: `fold.py` seat; pin confession.py 1→2; SEALED_CHAIN 47→48 | **Held.** `fold.py:139-143`. The AST sum of `SEALED_CHAIN` is 47 at the parent and 48 at the tip. The test pin changed data only, not its checking code (the same class door 4449 judged ordinary). |
| 4449 A1: the ack reads `_actor.type`; their close = `record_poll` AND `system_job`; a human walks only on `done` | **Held.** The AckProbe table; S5. |
| A6: `draft.py` prose accurate; UPDATE not moved | **Held** (§2 f). |
| A5 witnesses for door 4450's S1 and S2 | **Held.** A5(i) and A5(ii) now fail. |
| Sabotages S1–S6 each red on the named witness | **Held for S1, S3, S4a and S5**, which I re-drove. I was not given S2 or S6 and did not reproduce them; my D2 and D6 are my own. |
| 42 modules / 1056 tests OK | **Not verified as a total.** The 15 modules I ran are all OK. |
| The three outside findings | **All three held.** One correction to the premise the brief attached to (1) (§7). |

---

## BLOCKING findings

**None.** I found no behaviour defect in the unit's own code and no security finding.

## Advisory, with the follow-up units I recommend

1. **A1 — the off-span confession guard (gate: before U11e).**
   - Add one branch after the confession's CAS: a miss plus `protect_complete` means refuse, naming `reopen_for_correction`.
   - Add one witness from P3's shape.
   - In the same unit or before it, give `reopen_for_correction` a performer. Until one exists, harm found after `resolved` cannot be confessed (the mint refuses terminal cards) and harm found at pending-proof has nowhere lawful to go.
2. **A2 — the store's shape for a confession in `reopened_for_correction`.** The recommended default is canon's letter: a notice on the frozen audience-of-record with no owed slot, so I1 stays unconditional. G-4's outsiders get their own edge later. This goes to the founder only if an owed slot is wanted there.
3. **A3 — the reversal path of the presumed ruling.**
   - "Reversal is a revert of this commit" (in `model.py` and the commit message) would also revert A2, A3, A4, A5, A6 and door 4449's A1, which are engineering cures, not presumptions.
   - Reverting only the A1 hunks while A2 stands would make **every** confession on a completed card refuse. S4a and D9 show `ValueError … has completed its protect track`.
   - So a reversal needs a replacement answer, not a bare revert. The digest must say so. The cleaner landing is to put the A1 hunks in their own commit. Recommended as a landing note, not a cure.
4. **A4 — the literal and its surface.**
   - Put the `impact.expanded` reading to the founder along with the presumption (§1): canon's "beyond the rules" against a confession to people already in the audience-of-record, and the smaller alternative of riding the mint's own `impact.assessed`.
   - `web/src/console/lexicon.ts:193` has `'event:impact.expanded': null`. So every confession now shows a raw machine word in the card ledger until he gives it a sentence (the A35 sheet).
5. **A5 — witness gaps.**
   - (i) Seat `probe3`'s approve-against-reject race as a witness: D6's deadlock is invisible to the suite.
   - (ii) The one-screen table cannot see the guard's `GUIDING` half at bound (1,1) (D8 left it byte-identical). Either say so in the source string or generate the table at (2,1).
6. **A6 — finding (2).** Add one `complete_protect` call in `reassess_notice`'s write transaction, carried by whichever unit wires Q-19's caller.
7. **A7 — prose and derivation notes.**
   - The approve route's docstring (`console_api.py:1689-1699`) lists its 409 causes without the new one.
   - The confession works out `live` by probing the guard with a zero-audience fiction, and works out `reopened` from a single source state. That is correct only while the effect's protect value is constant and the guard's only other clause is the model bound. A `ponytail:` note should name that ceiling (the default-axes-fiction class door 4450 named for `commit_action`).
   - `escalation.py`'s approval clock should say "dispose" for drafts on a completed track (finding 3).

**For the founder's digest (SR-7 — the presumed ruling, in one paragraph).** A confession now reopens a completed protect track. The model gains one edge, `impact_expanded`: on an active card whose track is `guiding` or `protect_complete`, it appends one owed audience and returns protect to `guiding`. The store performs that edge inside the confession's own transaction and seals `impact.expanded{audience_ref, snapshot_id, by, reason}` in the naming human's name. Without it, the ordinary confession timeline stored a "complete" track over an owed audience and a live notice (I1 and I6 broken). With it, every step I drove is lawful. Three things belong beside it:

- (i) Canon gives `impact.expanded` to people beyond the rules' set, and a confession's harmed are usually people the harming notice already reached. The smaller alternative was to ride the mint's own `impact.assessed`, with no new seal.
- (ii) Reversing the presumption is not a bare revert. The commit also carries five non-presumed cures. And with A2 standing, removing the reopen alone would refuse every confession on a completed card.
- (iii) One conditional question may follow from A2: whether a confession on a reopened card should be a new owed obligation, which would require scoping I1. My recommendation is no: follow canon's frozen audience-of-record and give G-4's outsiders their own edge.

## Could not verify

- **The maker's full run and its S2 and S6.** I did not have the maker's "42 modules / 1056 tests" run or its S2 and S6 definitions. I ran the 15 modules the brief names and my own D2, D4b, D6, D8 and D9.
- **Deadlock freedom** rests on reading every writer (§3) plus two driven interleavings. I did no stress run, and I tested no isolation level other than READ COMMITTED; every connection in the tree is autocommit at the default.
- **A real send** across the wire. I stopped at approval and at the route's 200.
- **A confession racing a completion** under two connections. §3 establishes it by reading only: the CAS's from-set holds both `guiding` and `protect_complete`, so either order ends lawful.
- **Walled and not opened:** `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`. I was given no vault path and read none. I did not run the full oracle, `land.sh`, `boot.sh`, `test_fictional_register.py` or `test_landing_control`.

## Cost

- **Agents:** one agent (this door, Opus 5.5) and no sub-agents.
- **Database work:** about 52 test processes, all on `spine-intake-test-pg-4463`, which is now removed:
  - 15 mandated modules;
  - 3 probe files (14 probe tests);
  - 9 sabotages (19 module runs and 3 probe runs);
  - 4 landing modules;
  - 8 A5 runs, 4 of them discarded.
- **Tokens:** about 0.4 M by the harness counter.
- **Two scratch worktrees** (the tip, and the landing on `origin/main`), created and removed.

SAFE
