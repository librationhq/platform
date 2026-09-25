# DOOR 4450: U11d, the protect track moves and `protect_complete` is decided over real rows (D-6)

Checker: worker 4450 (Claude Opus 5.5). I built none of this and spawned no agents. I wrote nothing in the worktree: every sabotage was restored with `git checkout -- <path>`, and `git status --porcelain` came back empty after each one and at the end.
Ruling 89 applies: only a BEHAVIOUR or SECURITY finding blocks. Everything else here is advisory.

## Tip pinned

- Branch `claude/u11d-protect-complete-4444` is at `5e44bab42bf3636c331165f1c67a7babf1ff0cd6`. `git rev-parse HEAD` returned that value at the start and again at the end.
- It is one commit over `d6693095`: `git merge-base --is-ancestor d6693095 5e44bab4` succeeded and `git rev-list --count` returned 1.
- Diff stat: `draft.py` +46, `lifecycle.py` +81, `test_console_holds.py` +170/−7, `test_lifecycle.py` +207/−8. `route/apply.py` is untouched.
- Main has moved to `95a4e2b8`, 6 commits ahead of `d6693095`. `git log d6693095..95a4e2b8 --` over the four unit files returns nothing. The only change under `packages/`/`db/` in that range is `packages/spine/tests/test_fictional_register.py`. A cherry-pick onto current main is file-disjoint.
- The 2026-09-24 landing-branch rule (cut from current main, then cherry-pick) still applies.

## Verdict in one paragraph

The unit's own code is correct against the statespec and needs no cure:

- The mover changes protect only from `(active, impact_assessing)`.
- The completion statement restates `protect_complete`'s guard over real rows. It adds one strengthening, `EXISTS`, which is equivalent on every state the model can reach.
- It seals nothing and forges no seal. Every statement and subquery carries its own tenant.
- The card lock does what it says (M7 turns the race witness red), and I found no deadlock path.
- The eight mandated modules are green. M1, M3 and M7 each fail the named witness.

What the landing does make reachable is stored states the model's invariants forbid:

- `protect_complete` with a live notice (I6), through `record_approval` (5b).
- `protect_complete` with an owed audience and a live notice (I1 and I6), through the ordinary confession path (5c).

Both come from adjacent code that never enforced those laws. Before this landing `protect_complete` was never written, so no store state could violate them. No person-facing or operator-facing act changes today:

- The approve and confession paths behave identically before and after.
- No production act reads `protect_complete`. `git grep` over `packages web` excluding tests and statespec finds no performer of `resolve_pending_proof`, `seal_proof`, `close_unverified` or `no_impact_determination`.
- The web console never renders the axis. `web/src/console/Storm.tsx:62` declares `protect: string` and nothing reads it.

So I rule these follow-ups, not blocks. They are a hard precondition on U11e, the terminal organ and the first consumer of `protect_complete`.

Two further gaps are missed completions, never false ones:

- The disclosed discharge leg (5a).
- An undisclosed leg I drove (A4): the last in-flight notice is recalled without serving, and nothing re-evaluates the law.

---

## 1 · Behaviour against the statespec

### 1.1 `complete_protect` against the model's guard

The model: `packages/spine/statespec/model.py:497-503`, where `protect_complete`'s guard is `s.base is ACTIVE and s.protect is GUIDING and obligations_met(s) and not live_notice(s)`. `obligations_met` is at `:152-154`: `all(a is not Aud.UNSERVED …)`. `live_notice` is at `:157-158`, and `NOTICE_IN_FLIGHT` at `:124` is `{approved, dispatching, notice_active}`.

The store: `packages/spine/notify/lifecycle.py:213-231`.

| SQL clause | Model counterpart | Exact? |
|---|---|---|
| `c.base = %s` ← `before.base.value` (`'active'`) | `s.base is Base.ACTIVE` | yes |
| `c.protect = %s` ← `before.protect.value` (`'guiding'`) | `s.protect is Protect.GUIDING` | yes |
| `EXISTS (… spine.audiences a WHERE a.tenant_id=%s AND a.card_id=c.card_id)` | none. It strengthens the guard. | Stronger than the guard, equal on reachable states: `guide` (`:483-488`) needs `len(s.audiences) > 0`, so `guiding` always carries at least one audience in the model. Without it, `all()` over nothing is the vacuity. |
| `NOT EXISTS (… a.status = %s)` ← `_OWED = Aud.UNSERVED.value` (`:167`) | `obligations_met(s)` | yes. `status` is `NOT NULL CHECK IN ('unserved','served','discharged')` (0003), so there is no NULL hole. |
| `NOT EXISTS (… spine.notices n … n.state = ANY(%s))` ← `_IN_FLIGHT = sorted(NOTICE_IN_FLIGHT)` (`:168`) | `not live_notice(s)`, card-wide as in the model | yes. The store's state CHECK (0003) lists the model's nine `Notice` values exactly. |
| `SET protect = %s` ← `act.effect(before).protect` | `protect_complete`'s effect | yes. It is derived, not typed. |

I drove each clause against a fresh database (`probe_u11d_4450.py`, 46/46 as expected):

- **Every notice state (probe A).** One served audience plus one notice in each of the nine states. `approved`, `dispatching` and `notice_active` gave `(False, 'guiding')`. `draft`, `pending_approval`, `withdrawn`, `rejected`, `expired` and `notice_resolved` gave `(True, 'protect_complete')`. That is identical to the model guard, which the probe printed per state.
- **Audience combinations (probe B).** `()` → False, where the model's guard gives True (vacuous): this is the EXISTS strengthening. `('unserved',)` → False. `('served',)` → True. `('discharged',)` → True. `('served','unserved')` → False. `('discharged','unserved')` → False. `('served','discharged')` → True.
  - So the track cannot complete while any slot is still unserved, whatever the other slots are.
  - A discharged slot counts as met, exactly as in `obligations_met`.
- **Not twice, not from elsewhere (probes C and D).** A second evaluation returns `(False, 'protect_complete')`.
  - Protect ∈ {none, impact_assessing, impact_estimated, protect_complete} with the law met → False, unchanged.
  - Base ∈ {triaged, routing_exception, closed_not_campus, merged, reopened_for_correction} at `guiding` with the law met → False, unchanged.

### 1.2 The mover, `draft.py::_estimate_and_guide` (`packages/spine/notify/draft.py:144-181`)

- **The CAS.** `UPDATE spine.cards SET protect=%s WHERE tenant_id=%s AND card_id=%s AND base=%s AND protect=%s` with `('active','impact_assessing')` (`:176-181`). It can only fire from `(active, impact_assessing)`. The target is computed by the model's own `impact_estimated_{k}aud` then `guide` (`:171-175`; model `:464-488`). It records only the end state, which is fine because `guide` is INTERNAL (`model.py:735`).
- **Is k computed from real audience rows? No, not by counting.** k is a literal:
  - 0 when `recipient_count == 0` (`:99-101`);
  - 1 after the slot-0 `INSERT … ON CONFLICT DO NOTHING` (`:117-125`).
  
  The effect is equivalent, for two reasons. First, the orchestrator creates exactly one slot. Second, only k > 0 versus k = 0 changes the result, so `guiding` is written only after a real slot-0 row exists. Probe G shows `('guiding', ['unserved'])` after a real draft.
- **Re-run on a guiding card.** The axis does not move: probe G gives `guiding` after a second `assess_and_draft`. `assess_and_draft` itself is not a no-op. It seals a second snapshot and drafts a second notice, which is F4's already-named residual. A re-run on a `protect_complete` card also leaves the axis alone (probe G), though it drafts again.
- **Zero audiences.** The card rests at `impact_estimated`: this is the maker's test, and I confirmed it in the model. The only protect-axis action enabled at `(active, impact_estimated, audiences=())` is `['no_impact_determination']` (probe J; model `:489-495`).
  - That exit has **no production performer**. `git grep` finds only the docstring mention at `draft.py:150`.
  - So a zero-audience card rests there indefinitely (advisory A7).

### 1.3 The transaction gap

**What a crash leaves.** Seal and move are separate transactions. `seal_assessment` commits under `conn.transaction()` (`criteria/people.py`, the `with conn.transaction()` at the end of `seal_assessment`), and the worker's connections are autocommit (`worker.py:327`). There are in fact four transactions:

1. T1: the seal.
2. T2: the slot-0 INSERT.
3. T3: the move.
4. T4: `compose_notice`.

A crash between T1 and T3 leaves a sealed card at `(active, impact_assessing)`. Probe I simulated it with `_assess` alone: `('impact_assessing', (1 snapshot, 1 impact.assessed))`. A crash between T2 and T3 also leaves an owed slot-0 row on that card.

**Does a re-run heal it?** Yes, if someone re-runs: probe I gave `('guiding', (2, 2), notice drafted)`. The cost is F4's: a second snapshot and a second `impact.assessed`. But nothing re-runs it:

- Organ 1 selects `base IN ('received','understanding')` (`worker.py:~408`).
- Organ 6 selects `base = 'triaged'` (`worker.py:882-885`).
- No recovery organ exists for this gap.

**Is the `ponytail:` comment honest?** Yes about the state it leaves (`draft.py:168-170`). It understates in two ways:

- It cites "walk.py's own residual" as precedent. That residual has an automated narrow recovery (`worker._recover_sealed_strand`; `walk.py` docstring of `_advance_to_triaged`). This one has none.
- It says "two transactions"; there are four.

The crash window is the same one F6 already names in `assess_and_draft` (`:114-116`). The landing does not widen it. Advisory A6.

## 2 · The lock and the race

**The actual order.** In `_end_notice` for resolve/expire the order is:

1. The notice row (`UPDATE spine.notices`, `lifecycle.py:254-259`).
2. The queued delivery rows (`:320-329`).
3. The notice's audience row (`:380-389`).
4. The card row (`SELECT … FOR NO KEY UPDATE`, `:211-212`), then the card `UPDATE` (`:213-231`).

So the card lock comes last, not before the notice/audience UPDATE. Within `complete_protect` it precedes only the card's own UPDATE.

**Who else locks the card, and do they then lock a notice or audience?** From `grep -rn "FOR UPDATE|FOR NO KEY UPDATE|FOR SHARE|UPDATE spine.cards"` over `packages/spine` (non-test), the card lockers are:

- `verification.py:219` (FOR UPDATE, then `commit_action`)
- `workorder/store.py:452` (FOR UPDATE)
- `triage/ratify.py:274` (FOR UPDATE)
- `assign/store.py:110-121,421` (FOR SHARE/UPDATE)
- `api/app.py:327` (FOR UPDATE OF c, then an overlay UPDATE)
- `escalation.py:336,380`, `route/apply.py:235`, `walk.py:218`, `triage/release.py:49`, and `understand/pipeline.py:1515,1963,2059`

None of these files writes `spine.notices` or `spine.audiences`. I grepped each file.

**Do the notice and audience writers lock the card?** No. The writers are:

- `compose.py:744`
- `send.py:602,976`
- `reassess.py:200`
- `confession.py:446,486,1270`
- `protect.py:131`
- `console_api.py:1960`

None of these locks or updates `spine.cards`: under `notify/`, only `draft.py` and `lifecycle.py` name `spine.cards`. FK checks from INSERTs into audiences, notices or event_staging take `FOR KEY SHARE` on the card, which does not conflict with `FOR NO KEY UPDATE`.

**Result: no lock cycle, so no deadlock.** The only new cost is a wait. `_end_notice` may wait for a `FOR UPDATE` card holder (attest, assign, work order, ratify, deflection) while it holds its notice, delivery and audience row locks. None of those holders asks for those rows. The same analysis holds after the A3 cure: discharge would lock audience then card, in the same order.

**Does the barrier test really race?**

- Two threads, each with its own `psycopg.connect(db_util.DSN, autocommit=True)`, and a real `threading.Barrier(2, timeout=3)` (`test_console_holds.py`, `test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track`).
- The patch wraps the module global that `_end_notice` resolves at call time, so it takes effect.
- With M7 (lock removed) the witness goes red: `AssertionError: 'guiding' != 'protect_complete' : two acts ended the last two obligations at once and the track stranded at guiding, law met`. So both evaluations genuinely happened before either commit.
- With the lock, the second evaluator blocks inside the lock and the barrier breaks at 3 s (swallowed). That is the serialized case, and it is green.
- One nuance: the red direction depends on timing. If thread 2 took more than 3 s to reach its evaluation, a lock-less build could pass. The green direction is deterministic.

## 3 · Security and tenancy

**Every statement carries its own `tenant_id = %s`:**

- The mover: `UPDATE spine.cards … WHERE tenant_id = %s …` (`draft.py:178-181`). The session tenant was asserted earlier on the same connection by `_assess` (`draft.py:194`).
- The lock: `SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR NO KEY UPDATE` (`lifecycle.py:211-212`).
- The CAS: `UPDATE spine.cards c … WHERE c.tenant_id = %s` (`:214-215`). Its three subqueries use `a.tenant_id = %s` (`:219-220`), `a.tenant_id = %s` (`:222-224`) and `n.tenant_id = %s` (`:226-228`).
- The placeholders and the tuple agree: 10 and 10, in order (`:229-231`).
- `complete_protect` runs inside `_end_notice`'s transaction after `assert_session_tenant` (`:250`). `card_id` comes from the tenant-filtered notice CAS's `RETURNING`.

**Probe E.**

- `complete_protect(tenant_id=T2)` on a T1 card → `False`, and the card is untouched.
- Planting T2 rows against a T1 card is refused by the store itself: `ForeignKeyViolation … audiences_tenant_card_fkey` (0004:26). So the subquery filters are a belt on top of a real FK.

**The rest:**

- No f-string SQL. The one f-string in the diff is the action-name key `f"impact_estimated_{audiences}aud"` (`draft.py:173`).
- Nothing writes outside `spine.cards.protect`: both UPDATEs set only `protect`.
- No seal is forged. Neither function INSERTs into `event_staging`. `guide` and `protect_complete` are in `INTERNAL_ACTIONS` (`model.py:735-736`). The move rides `impact.assessed` (`REFINEMENT["impact_estimated_"]`, `:784`), which the test asserts as the only staged word (`['impact.assessed','notice.approved','notice.drafted']`).
- Fixtures: the added lines' phone numbers are `+15550180`, `+15550181`, `+15550182` and `+15550190`, all 555-01xx. There are no emails. The names are fictional handles and places.

**No security finding.**

## 4 · Tests: verbatim results

These ran from the worktree root with `SPINE_TEST_WORKER=4450` (container `spine-intake-test-pg-4450`, port 9951), `PYTHONDONTWRITEBYTECODE=1`, one module per process. Logs are in `scratchpad/doors/u11d-4450-logs/`.

| Module | Result |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.288s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 22.767s` / `OK` |
| `test_lifecycle` | `Ran 21 tests in 16.272s` / `OK` (17 → 21 confirmed) |
| `test_console_holds` | `Ran 22 tests in 19.827s` / `OK` (19 → 22 confirmed) |
| `test_notify_compose` | `Ran 23 tests in 30.867s` / `OK` |
| `test_walk_join` | `Ran 1 test in 15.609s` / `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 16.508s` / `OK` |
| `test_living_loop` (last) | `Ran 18 tests in 24.637s` / `OK` |

No skips in any log.

**Breadth, my own choice:** modules that drive `assess_and_draft`, confessions or approvals on the moved axis.

| Module | Result |
|---|---|
| `test_walking_skeleton` | `Ran 5 tests in 16.338s` OK |
| `test_confession` | `Ran 53 tests in 22.269s` OK |
| `test_reassess` | `Ran 4 tests in 15.913s` OK |
| `test_correction` | `Ran 7 tests in 15.620s` OK |
| `test_console_reject` | `Ran 14 tests in 17.047s` OK |
| `test_console_approve` | `Ran 12 tests in 16.347s` OK |
| `test_verification` | `Ran 19 tests in 16.418s` OK |
| `test_console_notices` | `Ran 16 tests in 16.273s` OK |
| `test_proof_chain` | `Ran 2 tests in 15.597s` OK |

**Sabotages re-driven in place.** Each was an exact single-match replacement, then `git checkout -- packages/spine/notify/<file>.py`, then `git status --porcelain` → `''` every time.

- **M1: `_SERVES` widened** to `{"notice_resolved","expired","rejected","withdrawn"}`.
  - `test_lifecycle`: `Ran 21 tests` `FAILED (failures=1)`. The failure is `FAIL: test_REJECTING_every_draft_NEVER_completes_the_protect_track` with `AssertionError: Tuples differ: ('protect_complete', ['served']) != ('guiding', ['unserved'])`.
  - `test_console_holds`: `Ran 22 tests` `FAILED (failures=1)`. The failure is `FAIL: test_a_REJECTED_draft_leaves_the_obligation_OWED_and_the_axis_GUIDING` with `'protect_complete' != 'guiding' : FX-1 RE-MINTED: a refused draft completed the protect track over people nobody told`.
  - The right witnesses fail.
- **M3: the completion hook off** (the `complete_protect(...)` call in `_end_notice` replaced by `pass`).
  - `test_lifecycle` `FAILED (failures=2)`: `test_REJECTING_every_draft_NEVER_completes_the_protect_track` (its anchor) and `test_a_RESOLVED_notice_marks_its_audience_SERVED_and_the_card_reaches_protect_complete`. Both give `('guiding', ['served']) != ('protect_complete', ['served'])`.
  - `test_console_holds` `FAILED (failures=2)`: `test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track` and `test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete`. Both give `'guiding' != 'protect_complete'`.
  - The right witnesses fail.
- **M7: the card lock removed.**
  - `test_console_holds` `FAILED (failures=1)`: `test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track`, `'guiding' != 'protect_complete'`.
  - `test_lifecycle` `Ran 21 tests` `OK`, which is expected: it has no race witness.
  - The right witness fails.

**My own clause sabotages,** probing witness strength:

- S3, `EXISTS` neutralized → `FAIL: test_NEITHER_path_completes_protect_VACUOUSLY`.
- S4, the in-flight `NOT EXISTS` neutralized → `FAIL: test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete`.
- S5, the unserved `NOT EXISTS` neutralized → `FAIL: test_REJECTING_every_draft_NEVER_completes_the_protect_track` (the by-hand leg).
- **S1, the mover's `AND protect = %s` neutralized → both modules OK. Not witnessed.**
- **S2, completion's `AND c.base = %s AND c.protect = %s` neutralized → both modules OK. Not witnessed.**

S3, S4 and S5 kill the same witnesses as the maker's m5, m6 and m2 logs. The code is right: probes C and G drive exactly those clauses. The gap is in the witnesses (advisory A5).

**Container.** `docker ps -a --filter name=spine-intake-test-pg-4450` → `spine-intake-test-pg-4450 | Up About a minute | 0.0.0.0:9951->5432/tcp`. Then `docker rm -f -v spine-intake-test-pg-4450` → rc 0. After that the filter lists 0 containers.

**Worktree at the end:** HEAD `5e44bab4…`, `git status --porcelain` empty, and 0 `.pyc` files newer than my first log.

## 5 · What the maker left, judged

**(a) The discharge leg is unwired. CONFIRMED.**

- Probe F: a card with slots `[served, unserved]`. `discharge_audience` on the last one gives `('guiding', ['served','discharged'])`. The same card evaluated by hand gives `(True, 'protect_complete')`. So the law was met and nothing evaluated it.
- It is reachable today. `draft.py`'s own docstring path is one way: `NoLawfulTemplate` after the mover leaves a guiding card with an owed slot, which a human discharges, and the card strands at `guiding`.
- **The one-import, one-call cure:** in `packages/spine/protect.py`, add `from packages.spine.notify.lifecycle import complete_protect`. Then call `complete_protect(cur, tenant_id=tenant_id, card_id=card_id)` inside the same `with conn.cursor() as cur:` block, right after the `protect.obligation_discharged` staging INSERT (`protect.py:219-232`) and before the transaction closes (`:233`).
  - There is no import cycle: `lifecycle.py` imports only `reasons`, `statespec.model` and `tenancy`.
  - The lock order stays audience then card, the same as `_end_notice`.
- The strand is a missed completion. The card stays conservatively at `guiding` and nothing false is claimed. Advisory A3.

**(b) `record_approval` does not enforce "a completed track cannot advance a draft". CONFIRMED.**

- **The drive (probe G, real code):**
  1. A routed card is drafted and reaches `guiding`.
  2. Notice 1 is approved and flown.
  3. F4's re-run drafts notice 2 on slot 0.
  4. Resolving notice 1 gives `('protect_complete', 'draft')`.
  5. The model forbids advancing that draft: submit/approve actions enabled from that state = `[]` (door F-3's `_prog`, `model.py:547-556`).
  6. `record_approval(n2)` succeeds anyway, giving `('protect_complete', 'approved')`. The stored state violates I6: `inv_guiding_holds(...)` → `False` (`explore.py:68-73`).
  7. The worker's `_arm_approved` then puts it on the rail: an outbox `notice.dispatch` row names it (`worker.py:653-733` arms every approved non-harm-correction notice with no card filter).
  8. Neither `send.py` nor `dispatch.py` ever reads `spine.cards` (grep).
  
  So yes, it can be approved and reach the wire.
- **Is the behaviour new? The act is not; the state is.**
  - `record_approval` (`compose.py:558-760`) never read the card, and the rail never read it, before or after this landing.
  - What is new is that the card can now say `protect_complete` when this happens. Before the landing, `_prog`'s precondition was unreachable in the store, so I6 could not be violated there.
- **How reachable in production:**
  - F4's re-run is test-only; no organ re-runs `assess_and_draft` on an active card.
  - I found one production shape. A slot's draft is left resting and the slot is discharged, which is allowed because a draft is not in flight. A confession on another slot then flies and is resolved. `_end_notice` completes the track, because the draft does not block. The operator then approves the old draft. That is four deliberate console acts.
- **Judgement: follow-up, not a block under ruling 89.**
  - It changes no person-facing behaviour. The same human act sends the same notice as before.
  - The landing's own acts are lawful when they run.
  - No production act consumes `protect_complete`.
  - The cure belongs in `compose.py`, outside the unit's allowlist, and it is entangled with (c).
- **It MUST be cured before U11e.** A stricter reading of "behaviour" that counts stored-state integrity would make it block. I name that reading so the orchestrator can overrule me. Advisory A2.

**(c) A confession after completion adds a slot without reopening the track. CONFIRMED on the real confession path.**

- **The drive (probe H):**
  1. A routed card is drafted, approved, flown and resolved, giving `('protect_complete', ['served'])`.
  2. `mint_correction_audience` and `compose_and_approve_confession` run. This is the same pair `POST /cards/{id}/confessions` → `authorize_confession_send` drives, `console_api.py:2515`.
  3. The result is `('protect_complete', ['served','unserved'], 'approved')`. The model predicates give `(inv_discharge_law, inv_guiding_holds)` → `(False, False)`, so I1 (FX-1's own invariant) and I6 are both violated in stored state.
  4. `confession.py` never touches `spine.cards` (grep).
- **This is the ordinary confession timeline, not a contrived one.** The harm is usually found after the harming notice's lifecycle has ended, which is exactly when the card now reads `protect_complete`.
- **Where the model needs an edge.** Audiences are set only by `impact_estimated_{k}aud`, which is guarded on `impact_assessing` (`model.py:464-482`). Probe H: no enabled action from `(active, protect_complete, [served])` grows the audience tuple (`[]`).
  - The model needs an audience-addition action, guarded on `base ACTIVE` and protect ∈ {`guiding`, `protect_complete`}. Its effect appends one `UNSERVED` audience and sets protect to `guiding`. It would refine to a closed-table word the model already carries: `impact.expanded` or `impact.reassessed` (`model.py` `CLOSED_LITERALS`).
  - `compose_and_approve_confession` must then perform that move in its own transaction, under the same card lock.
- The same judgement as (b): follow-up, a precondition for U11e, and the more important of the two. Advisory A1.

**(d) The acceptance map is stale. CONFIRMED, advisory.**

- `evidence/maps/acceptance-2026-09-24.md:87` says "the protect track is never moved out of `impact_assessing` (… `guide`/`protect_complete`/`resolve_pending_proof`/`seal_proof` have 0 callers outside `statespec/`)". After this landing protect moves, and `guide`/`protect_complete` are performed by the two SQL compare-and-swaps (by effect, not by name).
- Also: `evidence/maps/skeleton-critical-path-2026-09-24.md:923-940` (D-6 (ii)) names the discharge half, which is not delivered. Advisory A8.

## 6 · The maker's claims

| Claim | Held? |
|---|---|
| Eight modules OK | **Held.** Verbatim lines in §4. |
| M1–M7 each failed the right witness | **Held for M1, M3 and M7,** which I re-drove (§4). M2, M4, M5 and M6 were not re-driven. My S5, S3 and S4 reproduce the kills the maker's m2, m5 and m6 logs record. |
| `commit_action`'s fiction reads protect `none` and refuses `protect_complete` outright | **Held.** `route/apply.py:59-72` builds `CardState(base=…)`, and the guard needs `GUIDING`. It is pinned by `test_NEITHER_path_completes_protect_VACUOUSLY` (`assertIn("forbids", …)`). |
| The mover rides `impact.assessed`, seals nothing, and moves only from `(active, impact_assessing)` | **Held** (§1.2, §3, probes G and I). The protect clause is unwitnessed (S1). |
| Zero audiences rest at `impact_estimated` | **Held.** Its only exit has no performer (A7). |
| `complete_protect`: ≥1 audience, none unserved, none in flight, seals nothing | **Held** (probes A–D; S3, S4, S5). |
| Only resolve/expire run it; never reject/withdraw | **Held** (`lifecycle.py:380-394`; M1). This choice also leaves A4. |
| The card lock closes the two-last-obligations race | **Held** (M7; a real race). |
| The discharge leg is unwired | **Held** (probe F). |
| `record_approval` does not enforce the completed-track law | **Held** (probe G). |
| "`cards.protect` MOVES now … two writers … besides the two named above" (test header) | **Held.** The protect writers are `walk.py:218`, `route/apply.py:235`, `draft.py:178` and `lifecycle.py:214`. |
| "Each [witness] was driven red by a sabotage of the code it guards" | **Held as worded.** It does not mean every guard has a witness (S1 and S2). |

Beyond those, the `ponytail:` in `complete_protect` (`lifecycle.py:198-202`) names only the discharge strand. It is true but incomplete: A4 is a second strand, and its own "(or sweep `guiding` cards from a worker organ)" alternative would cover both.

---

## BLOCKING findings

**None.** I found no behaviour finding in the unit's own code and no security finding.

## Advisory findings, with recommended follow-up units

- **A1 (5c, the most important).** On the ordinary confession path, the stored `protect_complete` goes stale: an owed slot and a live notice under a "complete" track, violating I1 and I6.
  - **Unit:** add the statespec audience-addition action described in (c), with its explorer and test rows, and have `compose_and_approve_confession` move the card back to `guiding` in its transaction under the card lock.
  - **Gate:** before U11e.
- **A2 (5b).** `record_approval` must refuse a draft on an `(active, protect_complete)` card, which is `_prog`. It should read the card under the same `FOR NO KEY UPDATE` lock so that approve and complete cannot race: probe G's approval could otherwise commit behind a completion that read the draft.
  - **Unit:** the same as A1. The confession's own approval needs A1's reopen first.
  - **Gate:** before U11e.
- **A3 (5a).** Wire the discharge leg with one import and one call (the exact place is in 5a).
  - **Unit:** small, and in `protect.py`'s allowlist.
- **A4 (undisclosed; probe K, `probe_k_4450.py`).** The law can also become true when the last in-flight blocker leaves flight without serving: `withdraw_from_approved_notice` (approved → withdrawn), or `reassess_notice` (approved → pending_approval, which has no production caller). No evaluator runs then.
  - **Probe K:** slots `[unserved→served, discharged]`. Resolve one notice while an approved one is still in flight, giving `('guiding', ['served','discharged'])`. Recall the approved notice, giving `('guiding', …)`. Evaluate by hand, giving `True`.
  - **Production shape (it survives A3):** a slot is discharged while its draft rests; that draft is approved anyway (`record_approval` never reads audience status); the other slot's notice is resolved; then the approved one is recalled.
  - **Cure:** run `complete_protect` in `_end_notice` for every act. The CAS carries the whole law, so an evaluation after a disposal can never complete on a disposal, and M1's witnesses stay green. Alternatively, add the maker's own suggested sweep organ.
  - It is a missed completion only.
- **A5 (witness gaps, S1 and S2).** Add two witnesses:
  - (i) re-run `assess_and_draft` on a `protect_complete` card and assert the axis is unchanged. Without the mover's protect clause, such a re-run would regress the card to `guiding`.
  - (ii) run a serving end on a card with the law met at `(active, impact_assessing)`, at `(triaged, none)` and at `reopened_for_correction`, and assert protect is unchanged.
  
  The real code is right (probes C and G). Only the pins are missing.
- **A6 (prose).** Make the `draft.py:168-170` `ponytail:` accurate:
  - there are four transactions, not two;
  - a T2–T3 crash also leaves an owed slot row;
  - there is **no** automated recovery, unlike walk.py's residual, which has `_recover_sealed_strand`;
  - a re-run heals the axis at F4's cost.
  
  Or move the UPDATE into the seal's transaction as it suggests.
- **A7 (zero-audience rest).** `no_impact_determination` has no performer, so zero-audience cards never complete their track. It refines to `impact.assessed`, which the assessment already sealed, so the performer's seal needs a decision.
  - **Unit:** an operator door with that decision attached.
- **A8 (records).** Update `acceptance-2026-09-24.md:87` and note D-6 (ii)'s discharge half as owed, at the next records landing.
- **A9 (base).** Re-cut onto `95a4e2b8` per the landing-branch rule. It is file-disjoint.
- **A10 (nit).** The `lifecycle.py` header says `complete_protect` is "the first that ACTS on" `audiences.status`. `protect.py`'s discharge CAS and `_end_notice`'s own served UPDATE already act on that predicate. `complete_protect` is the first to move another object (the card) on it.

## Could not verify

- M2, M4, M5 and M6 as the maker wrote them. I did not re-drive them; I drove my own S1–S5 instead. I read the maker's logs only as claims.
- A real send across the wire for probe G's approved draft. I stopped at the worker arming it (the outbox row) and at the code-read that `send.py` and `dispatch.py` never read `spine.cards`.
- 5(b)'s four-act production shape end to end through the console routes. I drove it at the library level, and the confession half through the real `mint_correction_audience` + `compose_and_approve_confession`.
- Any isolation level other than READ COMMITTED. Every connection in the tree is autocommit at the default. Under REPEATABLE READ, the second evaluator after the lock would read a stale snapshot. I found no such connection, so I did not probe it.
- Deadlock freedom rests on reading every writer, not on a stress run.
- Walled and not opened: `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`. I received no vault path and read none. I did not run the full oracle, `land.sh`, `boot.sh` or `test_fictional_register.py`.

## Cost

- One agent (this door, Opus 5.5). No sub-agents.
- Database work: 8 mandated modules, 9 breadth modules, 16 sabotage module runs (M1, M3, M7 and S1–S5, two modules each) and 2 probe scripts. That is about 35 container lifecycles and about 13 minutes of test wall time, all on `spine-intake-test-pg-4450`, which is now removed.
- Tokens: about 0.35 M by the harness counter.
- Artifacts are in `scratchpad/doors/u11d-4450-logs/`: the module logs, `summary.txt`, the `M*/S*` diffs, logs and summaries, `probe_u11d_4450.py`, `probe.log` and `probe_k_4450.py`.

SAFE
