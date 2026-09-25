*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# MAKER 4513 — R-1, the engine unit: `commit_action` reads the real card, and the four hand-rolled movers ride it

*Section 1 was written at 2026-09-24T14:31Z, before any product code changed (tip `b53a775a`, `git status --porcelain` empty). The later sections were added as the work ran.*

## 1 · Failure modes, enumerated before the code

### The engine (`route/apply.py::commit_action`)

- **E1 — the guard runs on something other than the real card under the lock.**
  - E1a: it runs on a fiction. Today every axis but `base` (and `resolve` when `expect_resolve` is passed) is a default, so `terminals_unblocked`'s four clauses pass vacuously. `protect_complete`, `resolve_pending_proof` and `audience_added` are refused outright, which is why four movers bypass the engine.
  - E1b: it runs on a stale snapshot. The rows are read before the lock, or the lock is released before the write commits. That includes a refusal raised inside the engine's own savepoint: a savepoint rollback releases the card lock the caller's transaction relied on, so a second evaluator can read a first evaluator's uncommitted notice ending as still live.
- **E2 — an axis the effect moves is left unwritten.** Examples: `prior_terminal` (0003 then refuses the reopen), a slot `audience_added` appends, `protect`, `base`.
- **E3 — a value that is not the effect on the real card overwrites an axis the effect does not move.** Examples: `resolve`/`protect` reset to the fiction's `none` on a reopen, `resolve` on `protect_complete`, and the engine's documented `early_not_campus` foot-gun.
- **E4 — an effect moves an axis the engine cannot write, and the engine applies it halfway.** Examples: the notice sub-object, an existing slot's status (0003's `discharge_is_sealed` needs a reason and a name), and `stale_pending`'s waiting-task half. The result would be a seal with no move, or a move of one axis only.
- **E5 — a refusal is lost or changes class.** Examples:
  - a missing or cross-tenant card: a `ValueError` naming `None` for the legacy callers, a `LookupError` at the reopen;
  - a wrong expectation: "expected … found …";
  - a failing guard: "forbids …";
  - the console's 409 sentences for the two CHECK-backed holds (overlay, escalation);
  - a caller's value echoed into a sentence.
- **E6 — a sealed word is staged twice or not at all.** The engine must stage `REFINEMENT`'s word exactly once for each committed move and nothing for an INTERNAL action. A word the model says the move *rides* (`audience_added` → the mint's `impact.assessed`) must not be staged a second time.
- **E7 — the store and the seal come apart.** The card moves with no seal, or the seal lands with no move: an UPDATE that misses after the seal is staged, or a staging failure after the UPDATE.
- **E8 — 0003's CHECK refuses a legal move.** `prior_terminal` has to land in the same statement as `base`.
- **E9 — the model's audience bound refuses a lawful move on a real card with more slots than the explorer's bound.** `audience_added`'s `len(audiences) < max_audiences` with the default `max_audiences=1` is the case.
- **E10 — two movers race.**
  - (a) Discharge against approve on one slot (U11j).
  - (b) Two evaluators ending a card's last two obligations (D-6's lock).
  - (c) The terminal's compare-and-swap against a reopen or a confession.
  - (d) Two confessions deriving one slot index.

### Per mover

- **`complete_protect`** (door 4450, door 4463):
  - the law is judged over real rows;
  - the `EXISTS` strengthening stays: a `guiding` card with no slot never completes;
  - it never completes on a disposal;
  - it returns whether the card moved and seals nothing;
  - the lock serializes evaluators;
  - it moves only `(active, guiding)`.
- **`resolve_pending_proof`** (door 4470; U11e-b/c):
  - it moves only `(active, verified_resolved, protect_complete)`;
  - each clause holds its card as `{"layer": "guard", "detail": "resolve_pending_proof"}`, including an open task with the column clear;
  - it seals nothing;
  - `seal_proof` keeps its hold order: the guard first, then `_checkpoint_over`'s `_Unsealable` at `seal`.
- **The confession's `audience_added`** (doors 4463, 4471, 4490, 4482):
  - on `(active, guiding | protect_complete)` it seats one owed slot and returns the track to `guiding`, in C1b's transaction under the card lock;
  - it stages no word of its own (it rides C1a's `impact.assessed`, bound by the bind guard);
  - on a reopened card the frozen path seats no slot and leaves `protect` untouched;
  - off the live span it is refused with `_refuse_off_span`'s sentence and writes nothing;
  - the fixture shapes the suite depends on (pre-routing bases) keep today's behaviour.
- **`reopen_for_correction`** (door 4471):
  - it moves only from `REOPENABLE`;
  - its own sentence names the four bases and the merged-survivor route;
  - a card this tenant cannot read is a `LookupError`;
  - `base` and `prior_terminal` are written, and `resolve`/`protect` are kept;
  - `card.reopened{prior_terminal, reason}` is sealed with the named human as actor;
  - two reopens serialize.
- **`_arm_approved`** (door 4482 A5): the belt is missing, so an ordinary `approved` notice on a card off the live span is armed.

### Which failure modes already have a witness, and where a new one is owed

- **E1a:** no witness at the base. It is owed through the console, end to end: `test_console_holds::test_TWO_OF_THE_FOUR_HOLDS_…` pins the vacuity as a 200, and its own docstring asks for that assertion to be inverted the day the store refuses.
- **E1b:** `test_console_holds::test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track` once `complete_protect` rides the engine.
- **E2, E3, E8:** the reopen witnesses (`test_console_holds`, `test_lifecycle`) and the confession-reopens witness.
- **E4:** no witness. One is owed.
- **E5:** `test_triage_exits` and `test_stale_clock` (409 plus "overlay"/"escalation"); the reopen door test (404/409); `test_verification`.
- **E6:** `test_lifecycle`'s CONFESSION_REOPENS staged-words check; the rehearsal's `SEALED_CHAIN`; `test_human_act_actor`.
- **E7:** `test_route`'s two atomicity legs; the living loop's `card.proof_finalized`.
- **E9:** CONFESSION_REOPENS on a `[served]` card.
- **E10 (a) and (b):** U11j's and D-6's race witnesses. (c) and (d): argued from the one lock (§4).
- **`_arm_approved`:** a witness is owed.

---

## 0 · Result

- **Base.** `origin/claude/base-r1-2026-09-24` at `b53a775a7a2ec37294ea3224e86bdde016fab549`. I verified it after `git fetch origin`.
- **Branch.** `claude/r1-engine-unit-4513`, in the worktree `~/Work/.libration-platform-worktrees/r1-4513`.
- **Commit.** One: `64b004d749ec5965f425fcf8195988cd8a6dcd29`, pushed.
  - `git ls-remote origin refs/heads/claude/r1-engine-unit-4513` prints `64b004d749ec5965f425fcf8195988cd8a6dcd29	refs/heads/claude/r1-engine-unit-4513`.
  - No pull request was opened.
- **Disclosed: one local amend before the push.** The first commit, `0ea7ce63`, was never pushed. It had no blank line before the trailer block, so `git log --format=%(trailers)` printed nothing and `check_landing` would have refused it. I amended the message only (the trees are identical) before the push. The trailers are the three the brief names, exactly, with no blank line between them.
- **In one paragraph.** `commit_action` now reads the real card under its lock and asks the model's own guard of it. It writes every axis the effect moves, `prior_terminal` included. It refuses an effect it cannot write, whole. It raises a refusal only after its own savepoint has closed.
  - The four hand-rolled movers now ride it: `complete_protect`, the terminal's `resolve_pending_proof`, the confession's `audience_added` and `reopen_for_correction`.
  - `_arm_approved` now reads the card (door 4482 A5).
  - Every door-driven law I could find a witness for stays green.
  - 54 modules are green on the pushed bytes, the end-to-end four among them.
  - The explorer is unchanged: 7144 states, 45 actions.
  - There is no model word and no migration.
- **Behaviour change, deliberate:** `early_not_campus` (the console's `not-campus`) now also refuses a card with an owed audience or a live notice. One pinned test had asked in its own words to be inverted on that day, and it is inverted (§5).

## 2 · The engine's contract (`packages/spine/route/apply.py`)

```python
class ActionRefused(ValueError):        # .state = the card as read (None: no row); .holds = gate clauses
def _real_state(cur, tenant_id, card_id) -> CardState | None
    # card row FOR NO KEY UPDATE first; then ALL slots (by audience_idx), ALL notices
    # (slot POSITION), stale = column OR an open escalation task — each its own statement
def _guard_and_effect(action_name, before, belt=None)   # actions() sized to the card
def commit_action(conn, tenant_id, card_id, action_name, payload,
                  expect_base=None, implicated_refs=None, literal=None,
                  expect_resolve=None, belt=None, rides=None) -> CardState
    with conn.transaction():                      # a savepoint inside a caller's
        assert_session_tenant(cur, tenant_id)     # it reads sets now (tenancy guard)
        before = _real_state(...)                 # None / expect_* miss -> ActionRefused
        after  = _guard_and_effect(...)           # guard (and belt) on THE REAL CARD
        _added_slots(before, after)               # notices / slot status / stale moved -> ValueError, nothing written
        literal = _seal_word(action, literal, rides)   # INTERNAL -> None; rides -> None (word already staged)
        payload = payload(before) if callable(payload)  # evaluated only after the guard
        UPDATE spine.cards SET base, resolve, protect, overlay, prior_terminal
          WHERE <all five = as read>              # one statement: I7 sees base and origin move together
        INSERT spine.audiences ... MAX+1          # per appended owed slot
        INSERT spine.event_staging (literal)      # exactly REFINEMENT's word, once
    raise refused   # AFTER the savepoint closed, so the caller's transaction keeps the card lock
```

- **The same tables the explorer walks.** `_action(name, max_audiences, max_notices)` looks the action up in `actions()`. The bounds are sized to the real card (the number of slots plus one, the number of notices plus one), so the explorer's model bound never refuses a lawful move on a real card (E9).
- **No parallel rule.** `belt=` is the one store-side strengthening a door drove: `complete_protect`'s `EXISTS`, per door 4450, "stronger than the guard, equal on reachable states".
- **Deleted from the engine:** the default-axes fiction; the `expect_resolve` protect-clobber mode, together with the refusal of a protect-moving effect in that mode; and the "the DATABASE is its guard" contract.

## 3 · Each mover's migration, and the laws it keeps

The removed line ranges below are at the base.

**`notify/lifecycle.py::complete_protect`**
- Removed: the model probe, card lock and three-subquery compare-and-swap (L206–235, 30 lines), and `_OWED`/`_IN_FLIGHT` (L164–168).
- Now: a five-line `try: commit_action(cur.connection, …, "protect_complete", None, belt=lambda s: len(s.audiences) > 0) except ActionRefused: return False`.
- Laws kept, with their witnesses:
  - it completes only `(active, guiding)`: `test_console_holds::test_a_SERVING_end_moves_ONLY_an_ACTIVE_GUIDING_card`;
  - a ratified slot must exist: `test_lifecycle::test_NEITHER_path_completes_protect_VACUOUSLY`;
  - it never completes on a rejection: `test_REJECTING_every_draft_NEVER_completes_the_protect_track`, `test_a_REJECTED_draft_leaves_the_obligation_OWED_and_the_axis_GUIDING`;
  - a discharge or a recall completes: `test_the_DISCHARGE_that_ends_the_LAST_obligation_completes_the_track`, `test_a_RECALL_that_lands_the_LAST_notice_out_of_flight_completes_the_track`;
  - the lock serializes evaluators: `test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track`;
  - it seals nothing: INTERNAL.

**`worker.py::_terminal`, the `resolve_pending_proof` leg**
- Removed: `_real_state` (L1181–1199, 19 lines), the hand compare-and-swap (L1314–1325, 12 lines), and the seal leg's pre-guard (L1351–1356, 6 lines). The `read_holds` and model imports went with them.
- Now: `commit_action(…, "resolve_pending_proof", None, expect_base="active", expect_resolve="verified_resolved")`, and `except ActionRefused` becomes `{"layer": "guard", "detail": "resolve_pending_proof"}`.
- `seal_proof` passes its payload as a function, so `_checkpoint_over` runs only after the guard. The hold order is kept: `guard` first, then `seal`.
- The lock strength is FOR NO KEY UPDATE; it was FOR UPDATE (§9).
- Laws kept: `test_terminal_organ` (all 10 tests); `test_EVERY_CLAUSE_the_guards_read_OFF_THE_ROWS_holds_its_card` covers an open task with the column clear; `test_an_OPEN_CLOCK…`; `test_a_ROOT_no_checkpoint_over_VERIFIES_HOLDS_at_seal_IN_WORDS`; and `test_living_loop`'s ending.

**`notify/confession.py`, C1b's `audience_added`**
- Removed:
  - the probe-the-guard-per-protect-value derivation and the hand compare-and-swap (its `ponytail:` asked for exactly this cure);
  - the `(base, protect)` lock read;
  - the `MAX+1`/`-= 1` arithmetic.
- Now: `commit_action(…, "audience_added", None, rides="impact.assessed")`. The engine seats the owed slot and returns the track to `guiding`, and stages nothing: the word is the mint's, per U11f-b.
- On `ActionRefused`:
  - a reopened card takes the frozen path: no slot, `protect` untouched;
  - otherwise `_refuse_off_span` raises its own sentence;
  - otherwise the pre-routing fixture shape keeps today's hand-seated slot with no move (§8).
- The slot is then read under the lock with `COALESCE(MAX(audience_idx), -1)`.
- Laws kept: `test_lifecycle`'s `…CONFESSION_REOPENS…` (staged words exactly `['impact.assessed','notice.approved','notice.drafted']`), `…on_a_GUIDING_track…`, `…OFF_the_live_span_is_REFUSED_and_ROUTED_to_reopen`, `…on_a_REOPENED_card_rides_the_FROZEN_audience`, `…on_a_TERMINAL_whose_track_is_OPEN_is_REFUSED`, `…refused_OFF_the_live_span_seals_NOTHING_first`; `test_confession` (53); `test_full_loop_rehearsal`.

**`notify/correction.py::reopen_for_correction`**
- Removed: the hand lock read, guard, UPDATE and staging INSERT (L138–172, 35 lines).
- Now: `commit_action(…, "reopen_for_correction", lambda before: {"prior_terminal": before.base.value, "reason": …, "_actor": {"type": "human", …}})`.
  - `ActionRefused` with no state becomes the same `LookupError` as before.
  - Otherwise it becomes the same `ValueError` sentence, naming the four bases and the merged-survivor route.
  - `resolve` and `protect` are written back as read.
- Laws kept: `test_console_holds::test_the_REOPEN_door_reopens_a_RESOLVED_card_in_the_SESSIONS_name` and `…refuses_401_422_404_FLAT_409_writing_nothing`; `test_lifecycle`'s reopen shapes; `test_human_act_actor` (the pin stays `(2, …)`).

**`worker.py::_arm_approved` (door 4482 A5)**
- It now joins `spine.cards` and arms only when `c.base <> ALL(OFF_SPAN)`, which is `compose.py`'s own set.
- New witness: `test_lifecycle::test_an_APPROVED_notice_on_a_card_OFF_the_live_span_is_never_ARMED`.

## 4 · Witnesses: red first, then green

- **`test_route::test_the_ENGINE_refuses_WHOLE_an_effect_it_cannot_write`** (new; E4).
  - On the base: `Ran 1 test in 15.075s` · `FAILED (failures=2)`, `AssertionError: ValueError not raised` (stale_escalate). The fiction wrote `('active','none','none')` over `('active','owner_assigned','guiding')` and staged `report.stale_escalated`.
  - Green: `Ran 1 test in 15.353s` · `OK`.
- **`test_lifecycle::test_an_APPROVED_notice_on_a_card_OFF_the_live_span_is_never_ARMED`** (new; A5).
  - On the base: `Ran 1 test in 15.446s` · `FAILED (failures=5)`, `AssertionError: 1 != 0 : an approved ordinary notice on a 'resolved_pending_proof' card was put on the rail toward the wire` (and the same for the other four bases).
  - Green: `Ran 1 test in 15.933s` · `OK`.
- **`test_console_holds::test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`** (inverted; E1a).
  - On the base: `Ran 1 test in 15.486s` · `FAILED (failures=1)`, `AssertionError: 200 != 409 : the engine let a card reach a terminal over an OWED audience and a LIVE notice — the vacuity is back`.
  - Green: `Ran 1 test in 15.886s` · `OK`.
- **The same witnesses on the final test bytes with the cure reverted.** I ran `git checkout b53a775a --` over the 10 product files, then the tests, then `git checkout HEAD -- packages/spine`; `git status --porcelain` was 0 afterwards.
  - engine witness: `Ran 1 test in 19.258s` · `FAILED (failures=2)`
  - arming witness: `Ran 1 test in 17.845s` · `FAILED (failures=5)`
  - holds witness: `Ran 1 test in 18.318s` · `FAILED (failures=1)`
  - `test_overlay_release::test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE`: `Ran 1 test in 18.077s` · `FAILED (errors=1)`, `psycopg.errors.CheckViolation: … "overlay_blocks_terminals"`.
  - `test_triage_exits::…CONCURRENT…` (a fixture change only): `Ran 1 test in 18.823s` · `OK`.

**Final run on the pushed bytes** (`64b004d7`): one module per process, `SPINE_TEST_WORKER=4513`, `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v`. There were no skips; the only "skipped" match is a test name in `test_pipeline`.

```
test_tenancy_guard | Ran 11 tests in 19.375s | OK
test_suite_integrity | Ran 6 tests in 28.119s | OK
test_statespec | Ran 33 tests in 3.467s | OK
test_route | Ran 30 tests in 55.256s | OK
test_lifecycle | Ran 35 tests in 21.400s | OK
test_console_holds | Ran 27 tests in 24.472s | OK
test_terminal_organ | Ran 10 tests in 22.397s | OK
test_confession | Ran 53 tests in 30.352s | OK
test_correction | Ran 7 tests in 20.781s | OK
test_notify_compose | Ran 24 tests in 40.821s | OK
test_reassess | Ran 4 tests in 20.406s | OK
test_human_act_actor | Ran 10 tests in 22.622s | OK
test_triage_exits | Ran 36 tests in 20.688s | OK
test_triage | Ran 19 tests in 19.326s | OK
test_overlay_release | Ran 8 tests in 19.781s | OK
test_stale_clock | Ran 23 tests in 22.904s | OK
test_verification | Ran 20 tests in 24.435s | OK
test_assignment | Ran 28 tests in 22.002s | OK
test_workorder | Ran 75 tests in 24.674s | OK
test_worker_seams | Ran 13 tests in 23.519s | OK
test_send_worker | Ran 20 tests in 24.801s | OK
test_q34_q35 | Ran 3 tests in 18.270s | OK
test_notify_dispatch | Ran 17 tests in 22.389s | OK
test_console_approve | Ran 12 tests in 21.804s | OK
test_console_design | Ran 20 tests in 0.130s | OK
test_console_dispatch | Ran 23 tests in 20.542s | OK
test_console_escalations | Ran 20 tests in 20.738s | OK
test_console_freeze | Ran 15 tests in 22.356s | OK
test_console_instruction | Ran 12 tests in 21.300s | OK
test_console_ledger | Ran 9 tests in 20.959s | OK
test_console_lexicon | Ran 17 tests in 0.332s | OK
test_console_notices | Ran 16 tests in 22.356s | OK
test_console_panel_sentences | Ran 16 tests in 0.105s | OK
test_console_posture | Ran 11 tests in 20.219s | OK
test_console_quarantine | Ran 25 tests in 23.871s | OK
test_console_reject | Ran 14 tests in 20.868s | OK
test_console_route_guard | Ran 7 tests in 0.023s | OK
test_console_text_boundary | Ran 8 tests in 22.614s | OK
test_console | Ran 55 tests in 18.323s | OK
test_cascade_wire | Ran 12 tests in 20.614s | OK
test_epoch_hold | Ran 10 tests in 60.511s | OK
test_health_seam | Ran 31 tests in 22.464s | OK
test_paging | Ran 12 tests in 18.360s | OK
test_pipeline | Ran 83 tests in 77.015s | OK
test_walk_front | Ran 5 tests in 19.435s | OK
test_model_routing | Ran 17 tests in 42.321s | OK
test_notice_templates | Ran 47 tests in 117.937s | OK
test_reason_visible | Ran 22 tests in 43.609s | OK
test_prompts | Ran 42 tests in 39.959s | OK
test_route_properties | Ran 26 tests in 23.952s | OK
test_walking_skeleton | Ran 5 tests in 18.024s | OK
test_walk_join | Ran 1 test in 21.893s | OK
test_full_loop_rehearsal | Ran 1 test in 21.637s | OK
test_living_loop | Ran 19 tests in 33.923s | OK
```

- **What the module set is.** It covers every module that imports or drives the touched code (a `grep` over the tests), plus the `test_console_*` family and the four end-to-end modules. No `test_protect_*` or `test_reopen*` module exists in the tree; those laws live in `test_lifecycle` and `test_console_holds`.
- **Container.** After the run, `docker ps -a --filter name=spine-intake-test-pg-4513` lists 0 containers.

**The explorer** (`python3 -B -m packages.spine.statespec.explore`, verbatim):

```
statespec: 7144 reachable states · 29492 transitions · 45 actions (0 never fired)
statespec: GREEN — every reachable state lawful, every diamond commutes
```

`git diff --quiet b53a775a -- packages/spine/statespec` shows it untouched, and `test_statespec` is `Ran 33 tests … OK`.

## 5 · Sabotages

Each sabotage was a single exact replacement (`scratchpad/4513/sabotage.py`, diffs in `logs/sab/<name>/diff.patch`), applied to the committed tree. After each one I restored with `git checkout -- packages/spine`, and `git status --porcelain` was 0 lines every time (13 of 13).

| Sabotage | Module → verbatim result | First failure |
|---|---|---|
| `complete_protect` guard bypassed | `test_console_holds` `Ran 27 tests in 22.904s` · `FAILED (failures=7)`; `test_lifecycle` `Ran 35 tests in 21.411s` · `FAILED (failures=4)` | `AssertionError: 'protect_complete' != 'guiding'` (RECALL, REJECTED, SERVING-end…); `test_NEITHER_path_completes_protect_VACUOUSLY` |
| `complete_protect` axis unwritten | `test_console_holds` `Ran 27 tests in 24.422s` · `FAILED (failures=4)` | `'guiding' != 'protect_complete'` (DISCHARGE, RECALL, LAST_TWO) |
| `resolve_pending_proof` guard bypassed | `test_terminal_organ` `Ran 10 tests in 22.507s` · `FAILED (failures=2)` | EVERY_CLAUSE and OPEN_CLOCK: held at `seal_proof` instead of `resolve_pending_proof` |
| `resolve_pending_proof` axis unwritten | `test_terminal_organ` `Ran 10 tests in 21.150s` · `FAILED (failures=9)` | `'active' != 'resolved_pending_proof'`, `0 != 1` |
| `audience_added` guard bypassed | `test_lifecycle` `Ran 35 tests in 22.062s` · `FAILED (failures=3, errors=1)` | `CheckViolation … "resolved_requires_verified"` (off-span); FROZEN and TERMINAL witnesses fail |
| `audience_added` slot unwritten | `test_lifecycle` `Ran 35 tests in 25.381s` · `FAILED (failures=2)` | `('guiding', ['served']) != ('guiding', ['served', 'unserved'])` |
| reopen guard bypassed | `test_console_holds` `Ran 27 tests in 24.823s` · `FAILED (errors=1)` | `CheckViolation … "cards_prior_terminal_check"` (…REOPEN_door_refuses…) |
| reopen `prior_terminal` unwritten | `test_console_holds` `Ran 27 tests in 24.746s` · `FAILED (errors=1)` | `CheckViolation … "prior_terminal_discipline"` (…REOPEN_door_reopens…) |
| `_arm_approved` card predicate dropped | `test_lifecycle` `Ran 35 tests in 22.061s` · `FAILED (failures=5)` | `1 != 0 : an approved ordinary notice on a 'resolved_pending_proof' card was put on the rail…` |
| engine: refusal raised INSIDE its savepoint (lock released; E1b) | `test_console_holds` `Ran 27 tests in 20.420s` · `FAILED (failures=1)`; `test_lifecycle` `Ran 35 tests in 21.979s` · `OK` | `test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track`: `'guiding' != 'protect_complete'` |
| engine: guard asked of a fiction again (E1a) | `test_console_holds` `Ran 27 tests in 25.196s` · `FAILED (failures=7)` | `test_TWO_OF_THE_FOUR…`, `test_THE_LOOP_CLOSES`, RECALL… |
| engine: half-apply refusal off (E4) | `test_route` `Ran 30 tests in 55.556s` · `FAILED (failures=1, errors=1)` | `ValueError not raised` (stale_escalate); `KeyError` (discharge_audience_0) |
| confession: `rides=` dropped, so the word is staged twice (E6) | `test_lifecycle` `Ran 35 tests in 22.380s` · `FAILED (failures=1)` | CONFESSION_REOPENS staged words: a second `impact.assessed` |

Three notes on the table:
- **One sabotage failed to apply at first.** `engine_raise_inside` was aimed at the class name before its rename, so its first application failed. The tree was untouched; I corrected the anchor and re-ran it. That is the row above.
- **One read is compound.** Under the fiction sabotage, `_added_slots` also refuses, because the fiction's empty slots differ from the real ones. That is still red, for two reasons at once.
- **E1b is timing-bound.** The LAST_TWO race is a real two-connection race, and door 4450 noted that its red direction is timing-bound. It went red here on the first run.

## 6 · Files: +/−, and the blob's sha256 (first 16 hex) at `64b004d7`

| File | + | − | sha256 |
|---|---|---|---|
| packages/spine/route/apply.py | 275 | 122 | 0bfd1c908fae178e |
| packages/spine/notify/confession.py | 74 | 103 | 1ec4c31af1223de9 |
| packages/spine/notify/correction.py | 26 | 35 | 71cb86dde2de552a |
| packages/spine/notify/lifecycle.py | 27 | 49 | 17caee40a7731f1b |
| packages/spine/worker.py | 49 | 56 | f037d8548c01633a |
| packages/spine/api/console_api.py | 13 | 2 | 275a4f8ac9f8f306 |
| packages/spine/triage/ratify.py | 7 | 0 | b5df818a4ebab9b5 |
| packages/spine/triage/release.py | 5 | 1 | 56bc74e3fd2b54e7 |
| packages/spine/escalation.py | 5 | 1 | bf65735495c78ae7 |
| packages/spine/notify/compose.py | 2 | 1 | 0166ab18ec259534 |
| packages/spine/tests/test_route.py | 43 | 0 | f6a8c732b3d32686 |
| packages/spine/tests/test_lifecycle.py | 38 | 1 | d9922a9770e5b992 |
| packages/spine/tests/test_console_holds.py | 31 | 10 | 65beebbb02a3947c |
| packages/spine/tests/test_overlay_release.py | 17 | 2 | 9c8add0576a2f0df |
| packages/spine/tests/test_triage_exits.py | 5 | 0 | aec447d4f0475a46 |

- **Totals** (`git diff --stat b53a775a..HEAD`): `15 files changed, 617 insertions(+), 383 deletions(-)`. No file was added or removed.
- **Nothing in these areas was touched:** no migration, no sealed-set file, and nothing under `statespec/` or `evals/`.
- **The founder's marks:** `git diff b53a775a HEAD | grep '^[-+]' | grep -c '[⌁⚑]'` = 0.
- **`python3 evals/check_landing.py --base b53a775a --head HEAD`**, verbatim:

```
check_landing: base b53a775a  head HEAD  1 commit(s)  15 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 64b004d declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 617 added line(s) in 15 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

- **Fixtures.** The one new number is `+15550165` (555-01xx). No email address was added.

## 7 · Beyond the brief (each forced by the unit, and named)

- **Three existing tests changed; none was weakened.**
  - (i) `test_console_holds::test_TWO_OF_THE_FOUR…`: the 200 is inverted to 409, and the test now pins that the refusal names the owed audience and the live notice, that nothing seals, and that the operator's reason is not echoed. The name is kept so the record shows one witness changing its verdict. Its assertion message had asked for exactly this inversion.
  - (ii) `test_overlay_release::test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE`: the first refusal is now the statespec's `ValueError` naming the overlay, where it was the CHECK's `CheckViolation`. So the test pins that, and it ALSO drives 0003's `overlay_blocks_terminals` with a write that skips the engine, so the store's wall stays witnessed. That is two walls where there was one.
  - (iii) `test_triage_exits`'s concurrent-ratification racers now seat `app.tenant_id` on their raw connections, as every production connection does (`console_api._conn`). The engine now calls `assert_session_tenant`.
- **The engine asserts the session tenant.** `test_tenancy_guard::test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD` refused the engine once it read slots and notices as sets. I called the guard rather than add an EXEMPT entry, because adding an exemption would be a checker change.
- **`console_api._a_refusal` reads `ActionRefused.holds`.** The overlay and escalation 409s keep their exact operator sentences now that the guard refuses before the CHECK: `test_triage_exits` "overlay", `test_stale_clock` "escalation".
- **Dated prose notes, where a docstring now misstates the engine:** `triage/ratify.py`, `console_api.py` (the not-campus route), `notify/lifecycle.py` (header), `notify/compose.py` (one phrase), `escalation.py`, `triage/release.py`. Nothing was deleted; old words are kept or struck.
- **The rename.** The engine's refusal class is `ActionRefused`, not `Refused`: `worker.py` already imports `workorder.contract.Refused` (a namedtuple), and the first cut's `except Refused` in the worker raised `TypeError`, as measured in the first run.

## 8 · Not done, and why

- **Two `ponytail:` ceilings, named in the code.**
  - (a) `_arm_approved` refuses `OFF_SPAN`, not the model's full set `active | reopened_for_correction`. The suite arms notices on `triaged` fixture cards (door 4471 W1's 83-test ceiling).
  - (b) The confession still seats a slot by hand, with no move, on a card before the track opens. The 53 `test_confession` fixtures sit on `triaged` cards.
  - Both are lifted when the fixtures route their cards.
- **Movers outside the brief's four are not migrated:** `draft.py::_estimate_and_guide`'s compare-and-swap, `protect.py::discharge_audience`'s slot compare-and-swap, `record_approval`, `triage/release.py`'s overlay compare-and-swap, and `escalation.py`'s stale writes. The engine refuses the last two kinds whole, by E4, so they keep their own writers.
- **No new race witness** for E10(c), the terminal against a reopen or a confession, or for E10(d), two confessions deriving one slot. Every mover now takes the one engine lock. The engine's lock discipline is witnessed by LAST_TWO (the E1b sabotage turns it red) and by U11j's two race witnesses (green). This argument is not a driven proof of (c) or (d).
- **Stale prose I left, to keep test edits minimal:**
  - `test_lifecycle::test_NEITHER_path_completes_protect_VACUOUSLY`'s docstring still credits the fiction, though its assertions hold for the real reason now;
  - `test_console_holds::test_the_WHOLE_ARC…`'s comment calls the overlay wall "the STORE's";
  - `test_terminal_organ` docstrings name `worker._real_state`, which is gone;
  - `commit_action`'s kept paragraph still says "44 declared actions".
- **Door 4471's A4 performers are not built.** The engine can carry `reterminalize` and `reopen_verdict_error` now, because it writes `prior_terminal`, but no performer exists.

## 9 · Problems outside the unit, for the orchestrator

- **The not-campus behaviour change is operator-visible.** A card with an owed audience or a live notice now answers 409 (the engine's sentence names both) where it answered 200. That is the model's D-059 law, and it closes the "loudest thing this arc found" (`test_console_holds`). The console's Holds surface may want its own words for those two refusals; today they speak the engine's sentence.
- **The terminal's lock strength moved** from FOR UPDATE to FOR NO KEY UPDATE, the strength every other mover and the engine take. Card-FK inserts, such as a new draft, no longer wait on the terminal. Approvals still do: NO KEY UPDATE conflicts with NO KEY UPDATE. This was not driven under contention beyond the suite.
- **The check-then-write under the card lock replaces `complete_protect`'s single-statement compare-and-swap.** It is equivalent only because every writer that puts a notice in flight or seats a slot takes the card lock first. I found `record_approval`, the confession and `discharge_audience` doing so. `draft.py` seats slot 0 without the lock, but only on `impact_assessing`, before `guiding` can exist. It also relies on READ COMMITTED, the server default, as door 4495 A2 measured for U11j.

## 10 · Revert

`git revert 64b004d749ec5965f425fcf8195988cd8a6dcd29`, on whatever branch it lands. It is one commit with no migration.

Cost: this worker only, about 0.52 M tokens.
