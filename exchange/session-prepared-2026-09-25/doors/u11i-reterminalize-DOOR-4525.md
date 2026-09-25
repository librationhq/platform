# DOOR 4525: U11i, the reopened card's return (the engine's fifth mover, through the X-11 proof gate)

*Written 2026-09-24T19:27Z (from `date -u`). Door 4525 made none of this unit. It spawned no agents. It wrote only under `scratchpad/4525/` and this file. Every run used `SPINE_TEST_WORKER=4525`, one module per process. The work was interrupted by a session limit and resumed. After the resume the worktree was still at `672b6e05` with porcelain 0 and no container running, and the remote tip was unchanged.*

## 0. The commit pinned

- **The unit.** `git rev-parse origin/claude/u11i-reterminalize-4523` gives `672b6e055936b6a93f2110d6d8f0547de672a72d`, both at the start and again after the resume. Its parent is `64b004d749ec5965f425fcf8195988cd8a6dcd29`.
- **Main.** `origin/main` = `2a52b6a9ca79782c3c930cbc2278f7b4e81d6197`, the same both times.
- **The diff reviewed.** Exactly `git diff 64b004d7..672b6e05`:
  - `--name-status`: three `M` (`packages/spine/worker.py`, `packages/spine/tests/test_living_loop.py`, `packages/spine/tests/test_terminal_organ.py`);
  - `--stat`: `3 files changed, 560 insertions(+), 83 deletions(-)`.
- **The worktree.** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4525`, detached at `672b6e05`. It was removed at the end (`git worktree remove` → `removed`), and the porcelain was 0 lines before removal.

## 1. The verdict in brief

**REFUSED, on one defect family with two driven shapes (B1, B2).** Both are behaviour defects, graded against canon's letter.

Canon's row for this move, ARCHITECTURE.md:1443, reads:

> *"every correction-notice terminal + confession-ordering guard satisfied → the card re-terminalizes"*

The confession-ordering guard has a terminal condition of its own, at ARCHITECTURE.md:1125-1130:

> *"each harmed recipient's correction reaches gateway-accepted-or-better, OR the unreached ladder exhausts to a named human who accepts the last-inch task"*

The unit returns the card once ANY confession tied to a sealed correction has its notice ended. It reads neither the harmed person's reach nor any other correction sealed in the same reopened stretch. I drove three returns of that kind:

1. **B1.** The harmed resident's confession `failed` at the carrier. Their last-inch task was open, and no named human had accepted it. A human resolved the confession notice, and the next beat returned the card to `resolved`. The standalone verifier reads that chain GREEN.
2. **B1, a second route.** The same return with no human act after the send: the sweeper expired the confession, and the same beat returned the card.
3. **B2.** A second harm correction naming a second resident was sealed and never confessed. The card still returned. The second confession was then refused 409 because the card was `resolved`.

The rest of the unit held up under my own runs:

- **The engine's contract is kept.** There is no change under `route/`, `statespec/`, `db/` or `evals/`; the explorer reads `7144 · 29492 · 45 (0 never fired)` GREEN at both commits; and `expect_base` refuses cards at `resolved`, `resolved_pending_proof` and `active`.
- **Red first reproduced exactly.** On `64b004d7`'s product bytes the journey is `FAILED (failures=1)` and the organ four are `FAILED (failures=3, errors=1)`.
- **Sabotages.** Seven were applied, and all seven go red.
- **Modules.** All 11 named modules are green.
- **The pick onto current `main`.** rc 0, the end-to-end set green, and `check_landing` clean on both ranges.
- **The test refactor.** D-7's assertions are preserved: 26 before and 26 after, with an identical multiset.

Ceiling 2, the read before the lock, is real. With two worker processes on one campus, the engine's lock does NOT close the stale read: I drove a second `card.reterminalized` sealed over a fresh reopen that had no confession. It is advisory (A1), because it rests on door 4522 A1's unestablished two-process premise.

## Item 1. The reach clause (ceiling 1), decided with canon open — COVERED (BLOCKING: B1, B2)

**What canon says, verbatim, with paths.**

- **The row, ARCHITECTURE.md:1443.** From `reopened_for_correction` to *"prior terminal"*: *"**the correction completes (cures W4A's missing exit row):** every correction-notice terminal + confession-ordering guard satisfied → the card re-terminalizes to the state it reopened from, sealed `card.reterminalized{from_correction}`"*.
- **The confession-ordering guard, ARCHITECTURE.md:1113-1133.**
  - *"The confession ordering is machinery, not culture"*.
  - *"(2) "reach the harmed" has a **terminal condition**: each harmed recipient's correction reaches gateway-accepted-or-better, OR the unreached ladder exhausts to a **named human who accepts the last-inch task** (the human accepting IS the terminal …)"*.
  - *"acceptance cannot become abandonment … the accepted last-inch task inherits its own stale-escalation clock"*.
- **Guard note G-4, ARCHITECTURE.md:1458.** From a terminal, *"a dispatched audience-of-record → a `harm_correction` reaches those `harmed_recipients[]` through the full confession machinery"*.
  - `GROUNDWORK.md` carries no `G-4`: `grep -n 'G-4' GROUNDWORK.md` printed nothing. The guard note lives in ARCHITECTURE.md.
- **The model's guard, `packages/spine/statespec/model.py` (`reterminalize`).** `s.base is REOPENED_FOR_CORRECTION and s.prior_terminal is not None and obligations_met(s) and not live_notice(s) and not s.stale_pending and (prior_terminal not in TERMINALS or overlay not live)`.
  - The model has no reach axis.
  - The engine's `stale_pending` reads `spine.cards.stale_pending OR` an open `spine.escalation_tasks` row (`route/apply.py:110-118`). It never reads `spine.restore_reach_tasks`, which is the last-inch table. So the model's guard does NOT exclude the case.
- **The covenant, `1_Vision.md:98` (§V).** *"we tell that person first, in plain words, before we explain ourselves to anyone else … Proof itself keeps this standard: *handled* is measured on the person served, never on the paperwork alone."* `1_Vision.md:36` (§II) reads *"… and proves, afterward, that it was handled."*

**Canon's condition is not open.** It says the return waits until each harmed person is reached, or until a named human has taken the last inch. The maker agrees: the `ponytail:` note at `worker.py:1269-1273` says the reach clause *"is not read here"*.

**The maker's reason for deferring is stale.** The note defers *"when the last inch of a confession has a terminal of its own"*. That terminal already exists:
- `restore_reach_tasks.resolved_by` / `resolved_reason`, closed by a named human (0095, founder ruling R4a, `POST /escalations/{task_id}/resolve`, `console_api.py:2024-2120`);
- the per-person reach tally, `notify/confession.py:1436` `confession_reach`.

**Driven: the case the maker names** (`scratchpad/4525/door_reach.py::Door.test_door_reach`, log `scratchpad/4525/logs/reach.log`).

The driver is the maker's own journey with one change: the confession's wire refuses the harmed resident's number, `FakeWire(refuse={EP[OKAFOR]})`. All data is the fixture's fictional data. Output, verbatim:

```
DOOR4525: card after F1a beat ('reopened_for_correction', 'verified_resolved', 'protect_complete')
DOOR4525: confession 200
DOOR4525: beat errors {} terminal {'resolved': 0, 'held': []} last_inch {'opened': 1, 'standing': 1, 'refused': 0}
DOOR4525: confession rows {'loop-okafor': ('failed', 'the carrier refused this number')}
DOOR4525: tasks after flight [('loop-okafor', 'channel_failed', False, True)]
DOOR4525: confession_reach harmed {'loop-okafor': 'failed'}
DOOR4525: human resolves the confession notice 200
DOOR4525: beat errors {} terminal {'resolved': 0, 'held': [], 'returned': 1} last_inch {'opened': 0, 'standing': 2, 'refused': 0}
DOOR4525: CARD AFTER ('resolved', 'verified_resolved', 'protect_complete', 'none', None)
DOOR4525: TASKS AFTER [('loop-okafor', 'channel_failed', False, True)]
DOOR4525: REACH AFTER {'loop-okafor': 'failed'}
DOOR4525: reterminalized payloads [{"checkpoint_id": "3c1892fd-…", "export_sha256": "c0d9d1c0…", "from_correction": ["1b65ce5b-…"], "prior_terminal": "resolved"}]
DOOR4525: escalations queue 200 [('loop-nadia', 'endpoint_suppressed'), ('loop-okafor', 'channel_failed')]
DOOR4525: verified chain on card (tail) ['card.proof_finalized', 'card.reopened', 'correction.issued', 'impact.assessed', 'notice.drafted', 'notice.approved', 'notice.dispatched', 'delivery.state_changed', 'delivery.state_changed', 'restore_reach.opened', 'notice.resolved', 'card.reterminalized']
Ran 1 test in 22.619s
OK
```

How to read that output:
- The task tuple is `(member_ref, reason, high_need, open)`, and the last column `True` means `resolved_at IS NULL`.
- `OK` means the driver ran to its end. It includes the maker's `_skeptic` helper: the standalone verifier in its own process, with the CA and head pinned, asserting `GREEN:` and `head pinned and reached`.
- So the verified proof reads GREEN over a `card.reterminalized` whose harmed resident was never reached, and whose last-inch task nobody had taken.

**Driven: the same return with no human act after the send** (`door_reach.py::DoorExpiry`, log `logs/reach_expiry.log`).

As a fixture step, the confession's human-set expiry was moved to `now() - 1 minute`. The worker's `lifecycle` organ expired it, and the SAME beat returned the card:

```
DOOR4525: beat errors {} lifecycle {'expired': 1} terminal {'resolved': 0, 'held': [], 'returned': 1} last_inch {'opened': 0, 'standing': 2, 'refused': 0}
DOOR4525: EXPIRY CARD AFTER ('resolved', None)
DOOR4525: EXPIRY chain tail [('card.reterminalized', None), ('notice.expired', None), ('restore_reach.opened', None), ('delivery.state_changed', None)]
DOOR4525: EXPIRY TASKS AFTER [('loop-okafor', 'channel_failed', False, True)]
```

(The second tuple column is `payload->'_actor'`. It prints `None` because the actor is not kept under that payload key. Only the literal order is read here.)

**What still reaches the person after the return.** The machinery that does not read the card's base keeps running:
- the `/escalations` queue (`console/escalation_read.py:158-167`, which filters on `resolved_at IS NULL` only) still lists `loop-okafor`;
- the high-need page arm (`paging.py:173-183`) does not read the card's base either.

So the person is not dropped from the queue. What the return does is seal the claim anyway, *"the correction completes"* (`card.reterminalized{from_correction}`, GREEN to a skeptic), and put the card back at `resolved`. That is measured on the paperwork, the notice's end, and not on the person served. Canon's row and the covenant's §V sentence both forbid it. Graded by canon: **B1**.

**Driven: F4b, which the maker left argued and not driven** (`door_reach.py::DoorF4b`, log `logs/f4b.log`).

The first confession was served (resolved by a named human). A second harm correction naming a second fictional resident (`loop-tam`) was then sealed while the card was still reopened. On the next beat:

```
DOOR4525: SECOND correction (TAM) while reopened 200 {"staged":true,"harm_correction":true,"issued_by":"dean-rivera"}
DOOR4525: beat errors {} terminal {'resolved': 0, 'held': [], 'returned': 1}
DOOR4525: F4b card base ('resolved', 'verified_resolved', 'protect_complete')
DOOR4525: confession of the SECOND correction after the return 409 {"detail":"card '96450e30-…' is 'resolved' with its protect track at 'protect_complete': a confession seats a newly owed audience only while the card is active … The route is reopen_for_correction (POST /cards/{id}/reopen …) … Nothing was written — no slot, no seal, no approval"}
DOOR4525: reterminalized from_correction [['e72edf44-ccd6-4630-b671-421ff05879ee']]
```

- The card returned with a sealed `harm_correction` whose harmed resident had no confession at all.
- The return's `from_correction` names only the first correction.
- The second resident's confession is refused until a named human reopens again.

Canon's guard is ordered by *"a correction classed `harm_correction{harmed_recipients[]}`"*, and it is not satisfied for that correction. It is graded separately (**B2**) because it has a different predicate: a cure that reads reach over the served confession's harmed set alone would still miss a correction that has no confession yet.

## Item 2. Ceiling 2: the read before the engine's lock — COVERED (advisory A1)

This was driven with two connections and a pause inside the organ. `worker._corrected` was patched to call the real read and then act on a second connection before returning (`scratchpad/4525/door_lock.py`, log `logs/lock.log`).

**L1: a second confession approved on a SECOND connection between the read and the commit.** The engine's lock and the model's guard close this:

```
DOOR4525: L1 A read {'d3c730f6-…': ['ab68f62d-…']}
DOOR4525: L1 B approved a second confession
DOOR4525: L1 terminal {'resolved': 0, 'held': [{'card_id': 'd3c730f6-…', 'layer': 'guard', 'detail': 'reterminalize'}]} errors {}
DOOR4525: L1 base reopened_for_correction
DOOR4525: L1 staged reterminalized []
```

**L2: a second worker process returns the card, and then a named human re-reopens it, inside worker A's window.** The engine's lock does NOT close this. A returns the card again on its stale read, pointing at the first correction, over a reopen that no confession followed:

```
DOOR4525: L2 A read (worker A, paused) {'d9bef631-…': ['367c8991-…']}
DOOR4525: L2 worker B terminal {'resolved': 0, 'held': [], 'returned': 1} base resolved
DOOR4525: L2 human re-reopened; base reopened_for_correction
DOOR4525: L2 worker A terminal {'resolved': 0, 'held': [], 'returned': 1}
DOOR4525: L2 base after A resolved
DOOR4525: L2 chain (folded, staged) (['understand.pipeline_completed', 'card.reopened', 'notice.resolved', 'card.reterminalized', 'card.reopened', 'card.reterminalized'], …)
```

- Both staged `card.reterminalized` payloads carry `from_correction: ["367c8991-…"]`.
- The model's guard passes on the fresh reopen: nothing in flight and every slot served.
- The chain condition (a confession ended after the LATEST reopen) was read before the lock, and nothing re-reads it under the lock.

**L3: the control, with ONE worker.** Return, then a human re-reopens, then a beat: the card correctly stays reopened.

```
DOOR4525: L3 first {'resolved': 0, 'held': [], 'returned': 1} resolved
DOOR4525: L3 after re-reopen {'resolved': 0, 'held': []} reopened_for_correction
```

**Answer to the brief's question.** The two-process premise IS needed. The engine's lock protects the model-guard half (L1), not the chain half (L2).
- Within one worker, one beat moves each card at most once (`returning` is a dict keyed by card), and only this organ ends a reopened stretch. The stale window therefore needs a second returning process on the same campus.
- That premise is the one door 4522 A1 calls unestablished. This is advisory (A1). It stays advisory only while one-worker-per-campus holds.

## Item 3. The journey, driven by me — COVERED

- **The maker's journey, green on `672b6e05`, alone** (`logs/journey_green.log`): `Ran 1 test in 21.149s` · `OK`. It asserts the verifier's `GREEN:`, `head pinned and reached`, and the chain order on this card as a subsequence of the verified export: `card.proof_finalized → card.reopened → correction.issued → notice.approved → notice.dispatched → notice.resolved → card.reterminalized`.
- **The actors are asserted:**
  - `card.reopened` (human, `dean-rivera`);
  - `correction.issued` (human, `dean-rivera`);
  - `card.reterminalized` (`system_job`, `worker.terminal`).
- **The sealed word's fields, read by my own driver** (item 1's run): the payload carries `checkpoint_id`, `export_sha256` (64 hex), `from_correction` (the `correction.issued` id) and `prior_terminal: "resolved"`.
  - `SELECT count(*) FROM spine.checkpoints WHERE checkpoint_id = <that id>` → `1`.
  - `_checkpoint_over` (`worker.py:1197-1242`) names only a checkpoint whose root is the card's current root and whose token verifies against the pin.
- **The axes after the return equal the model's effect** (`base = prior_terminal, prior_terminal = None`, every other axis as read): `('resolved', 'verified_resolved', 'protect_complete', 'none', None)` for `(base, resolve, protect, overlay, prior_terminal)`.
  - The return to `resolved_pending_proof` is witnessed by the organ's F7c test (below, and green in item 6).

## Item 4. The engine's contract kept — COVERED

- **No engine or model change.** `git diff --stat 64b004d7..672b6e05 -- packages/spine/route packages/spine/statespec db evals` printed nothing. The whole diff is three `M` rows, none under `route/` or `statespec/`.
- **The mover goes through the engine.** `worker.py:1427-1435` calls `commit_action(conn, tenant_id, card_id, action, lambda card: {...}, **expect)`, with `expect = {"expect_base": "reopened_for_correction"}` for the return (`:1409-1414`). The diff adds no `UPDATE spine.cards`.
- **The explorer, reproduced at both commits** (`python3 -B -m packages.spine.statespec.explore`):

```
statespec: 7144 reachable states · 29492 transitions · 45 actions (0 never fired)
statespec: GREEN — every reachable state lawful, every diamond commutes
```

  - The output is identical at `64b004d7` (checked out, run, and `672b6e05` restored; porcelain 0).
- **`expect_base` refuses a card that is not reopened** (`door_lock.py::test_L4`, log `logs/l4.log`). Nothing moves and nothing is staged:

```
DOOR4525: L4 resolved refused: 'reterminalize' expected the card in 'reopened_for_correction' and found 'resolved': something else has moved it, …
DOOR4525: L4 resolved base now resolved words staged 0
DOOR4525: L4 resolved_pending_proof refused: … found 'resolved_pending_proof' …
DOOR4525: L4 resolved_pending_proof base now resolved_pending_proof words staged 0
DOOR4525: L4 active refused: … found 'active' …
DOOR4525: L4 active base now active words staged 0
```

## Item 5. The four small witnesses and the sabotages — COVERED

**Red first on `64b004d7`'s product bytes.** The method: `git checkout 64b004d7 -- packages/spine/worker.py`, run the unit's test bytes, then `git checkout HEAD -- packages/spine/worker.py`. The porcelain was 0 afterwards.

```
journey:  FAIL … test_a_REOPENED_card_RETURNS… AssertionError: {'resolved': 0, 'held': []} != {'resolved': 0, 'held': [], 'returned': 1}
          Ran 1 test in 23.160s · FAILED (failures=1)
organ 4:  FAIL  …CONFESSION_served_BEFORE_the_REOPEN…   AssertionError: {'resolved': 0, 'held': []} != {'resolved': 0, 'held': [], 'returned': 1}
          FAIL  …SECOND_CONFESSION…EXPORT_WINDOW…        AssertionError: {'res[15 chars]d': []} != {'res[15 chars]d': [{'card_id': '75db110f-…'…}]}
          FAIL  …PENDING_PROOF_returns_THERE…            AssertionError: {'resolved': 0, 'held': []} != {'resolved': 0, 'held': [], 'returned': 1}
          ERROR …FLIPPED_BYTE_holds_a_RETURNING…         ValueError: not enough values to unpack (expected 1, got 0)
          Ran 4 tests in 21.742s · FAILED (failures=3, errors=1)
```

- Green on `672b6e05`: the journey `Ran 1 test in 21.149s · OK`, and the organ four `Ran 4 tests in 21.611s · OK`.

**The sabotages.** Seven were run, each an exact single-match replacement applied by `scratchpad/4525/sab.py`, with its diff kept at `scratchpad/4525/logs/sab/<σ>/diff.patch`. Each ran `test_terminal_organ` and then `test_living_loop`, one per process, and was reverted with `git checkout --`. The porcelain was 0 after every σ.

| σ | Change (file) | test_terminal_organ | test_living_loop | First red sentence |
|---|---|---|---|---|
| S1 | `e.seq > (SELECT max(r.seq)…` → `(SELECT 0 * max(r.seq)…` (worker) | `Ran 14 … FAILED (failures=1)` | `Ran 20 … OK` | `{'resolved': 0, 'held': [], 'returned': 1} != {'resolved': 0, 'held': []}` (F1b) |
| S3 **guard bypassed** | `if act.guard(before) and …` → `if (act.guard(before) or action_name == "reterminalize") and …` (route/apply.py) | `Ran 14 … FAILED (failures=1)` | `Ran 20 … OK` | `{… 'returned': 1} != {… [{'card_id': …}]}` (F4a) |
| S4 **word unsealed** | the return's expectations + `"rides": "card.reterminalized"` (worker) | `Ran 14 … FAILED (errors=2)` | `Ran 20 … FAILED (errors=1)` | `ValueError: not enough values to unpack (expected 1, got 0)` |
| S5 **axis overwritten** | `_write`'s `after.overlay.value` → `"handoff_confirmed"` for `reterminalize` (route/apply.py) | `Ran 14 … OK` | `Ran 20 … FAILED (failures=1)` | `('resolved', …, 'handoff_confirmed', None) != ('resolved', …, 'none', None)` |
| S6 | `if not verdict.ok:` → `if not verdict.ok and action != "reterminalize":` (worker) | `Ran 14 … FAILED (errors=1)` | `Ran 20 … OK` | `ValueError: not enough values to unpack` (F7a: it returned over RED) |
| S10 | `"prior_terminal": card.prior_terminal.value` → `"resolved"` (worker) | `Ran 14 … FAILED (failures=1)` | `Ran 20 … OK` | `'resolved' != 'resolved_pending_proof'` (F7c) |
| S2 | the served literals + `'notice.dispatched'` (worker) | `Ran 14 … OK` | `Ran 20 … FAILED (failures=2)` | the journey at F1c: `{'res…d': [{'card_id': …}]} != {'res…d': []}` |

All seven go red. S1, S3, S6 and S10 are caught only by their small organ witness, with the journey green, so those four witnesses have signal under the doctrine's definition.

**The S2 cascade: is any red a shared-tenant artefact?** Under S2 I ran each `test_living_loop` witness ALONE (fresh container, one test per process):

```
S2 test_a_REOPENED_card_RETURNS_… (alone) | FAIL … | Ran 1 test in 20.613s | FAILED (failures=1)
S2 test_the_LOOP_ENDS_AT_RESOLVED_… (alone) | Ran 1 test in 21.621s | OK
```

- **D-7's red in the whole-module run is an artefact.** The journey's failed card is left on tenant T1 with a live confession, and it holds D-7's exact-output assertion. D-7 alone is green.
- **The journey's red is genuine.** It is red alone.
- **No other red is an artefact:**
  - S1, S3, S6 and S10 redden only `test_terminal_organ`, where each leg has its own tenant;
  - S4's and S5's journey red is at the return itself (no word; the overlay row), and D-7 stayed green in those module runs.

## Item 6. Modules — COVERED

Every module passed at `672b6e05`, one module per process. The column `skipped` is the count of `skipped '` lines in the log.

```
test_terminal_organ | rc=0 | Ran 14 tests in 23.376s | OK | skipped=0
test_living_loop | rc=0 | Ran 20 tests in 35.044s | OK | skipped=0
test_walk_join | rc=0 | Ran 1 test in 19.169s | OK | skipped=0
test_full_loop_rehearsal | rc=0 | Ran 1 test in 19.712s | OK | skipped=0
test_walking_skeleton | rc=0 | Ran 5 tests in 20.468s | OK | skipped=0
test_correction | rc=0 | Ran 7 tests in 21.209s | OK | skipped=0
test_confession | rc=0 | Ran 53 tests in 29.559s | OK | skipped=0
test_console_holds | rc=0 | Ran 27 tests in 24.956s | OK | skipped=0
test_worker_seams | rc=0 | Ran 13 tests in 21.786s | OK | skipped=0
test_tenancy_guard | rc=0 | Ran 11 tests in 19.427s | OK | skipped=0
test_suite_integrity | rc=0 | Ran 6 tests in 28.396s | OK | skipped=0
```

## Item 7. The pick onto current main — COVERED

**The pick.**
- The local branch was named `door-4525-scratch` rather than the brief's `scratch`, so that no other worker's branch in the shared repository could collide with it.
- `git checkout -b door-4525-scratch origin/main && git cherry-pick 672b6e05` → `cherry-pick rc=0`, which made the local commit `12cf5005`.
- `git diff --quiet 672b6e05 HEAD --` over the three files → rc 0, so the files are byte-identical to the unit.
- The branch was deleted with `git branch -D door-4525-scratch` (`Deleted branch door-4525-scratch (was 12cf5005)`) and never pushed.

**The end-to-end set on the picked tree:**

```
test_living_loop | rc=0 | Ran 20 tests in 37.493s | OK | skipped=0
test_terminal_organ | rc=0 | Ran 14 tests in 25.167s | OK | skipped=0
test_walk_join | rc=0 | Ran 1 test in 21.005s | OK | skipped=0
test_full_loop_rehearsal | rc=0 | Ran 1 test in 20.654s | OK | skipped=0
test_walking_skeleton | rc=0 | Ran 5 tests in 19.547s | OK | skipped=0
```

**`python3 evals/check_landing.py --base origin/main --head HEAD`** on the scratch branch, rc 0. The output was identical in shape to the unit's below; its trailer line reads `· 12cf500 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3`.

**`python3 evals/check_landing.py --base 64b004d7 --head 672b6e05`**, rc 0:

```
check_landing: base 64b004d7  head 672b6e05  1 commit(s)  3 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 672b6e0 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 560 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

**The rest of the item:**
- **The founder's marks.** Deleted lines (`^-` excluding `^---`): **83**. Of those, lines carrying ⌁ or ⚑: **0**. Added lines carrying either: **0**.
- **The sealed set.** `tools/session.py`'s `SEALED` has 12 entries. Its intersection with the three changed paths is `[]`.
- **Person data.** An added-line scan for `@` or phone-shaped digits found only two `@staticmethod` lines and four fixture tenant UUIDs (`…0000000000f1`–`f4`). The fixtures otherwise use the existing fictional `loop-okafor`, `+15550152` and `dean-rivera`.
- **The three trailers** (`git interpret-trailers --parse`):

```
Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
```

## Item 8. Lean and the test refactor — COVERED

**No assertion was dropped.** `scratchpad/4525/asserts.py` compared assertion calls by AST. An assertion call here is an `ast.Call` whose attribute starts with `assert`, unparsed, with `self._tuple_of(` normalized to `tuple_of(`. The two sides were D-7 at `64b004d7`, and D-7 plus the five helpers (`_authority`, `_tuple_of`, `_to_the_gate`, `_one_authority`, `_skeptic`) at `672b6e05`:

```
old D-7 assertion calls: 26 new D-7 + helpers: 26
in old, missing from new: 0
in new, not in old: 0
```

D-7 is green alone and in the module (item 6).

**The `"returned"` key.**
- The key is present only when non-zero (`worker.py:1448-1449`).
- It is not a hidden NON-zero. It is set before `_seal`, so a refused post-seal fold (`_Partial(out, …)`) still carries it, which is N1d's rule kept.
- It is a hidden ZERO, though. `"resolved": 0` is always reported, while a zero return is omitted, so `{"resolved": 0, "held": []}` cannot say whether the return leg ran. Advisory (A3).

**Lean.** The product diff is +97 −13 in one file, with one new read (`_corrected`) and one generalized loop. No new abstraction, file or dependency was added.

## BLOCKING

**B1. The card returns to its terminal before canon's confession-ordering guard is satisfied: an unreached harmed person with an open, unaccepted last-inch task does not hold the return (BEHAVIOUR, against ARCHITECTURE.md:1443 + :1125-1130 and `1_Vision.md:98`).** `_corrected` (`worker.py:1245-1294`) lists a reopened card once any confession tied to a sealed correction has its notice ended (`notice.resolved` or `notice.expired`) after the latest `card.reopened`. It reads neither `confession_reach` (per-person `reached`) nor the confession's `restore_reach_tasks`. The model's guard does not cover the gap: the engine's escalation axis reads `spine.escalation_tasks`, not `spine.restore_reach_tasks` (`route/apply.py:110-118`). Driven on the unit's bytes with the fixture's fictional resident: the confession's delivery was `failed`, `confession_reach` read `{'loop-okafor': 'failed'}`, and the task `('loop-okafor', 'channel_failed', False, True)` was open. A human resolved the confession notice, and the next beat returned `{'resolved': 0, 'held': [], 'returned': 1}`. The card read `('resolved', 'verified_resolved', 'protect_complete', 'none', None)` and the standalone verifier read the chain GREEN. By the sweeper's expiry, with no human act after the send, the return happened in the very beat that expired the confession. The person stays in the `/escalations` queue, so nothing drops them from the machinery. But the sealed, verifier-GREEN `card.reterminalized{from_correction}` says the correction completed on the paperwork (the notice's end), not on the person served. That is what canon's row and §V's *"handled is measured on the person served"* forbid. The maker names the gap as a `ponytail:` ceiling, but its deferral condition (*"when the last inch of a confession has a terminal of its own"*) is already met by 0095's named-human resolve (R4a) and `confession_reach`. For whoever cures this, not commissioned by me:
- canon's word is *"accepts"* the last-inch task, while the code has only *resolve by a name*, which is stronger. Whether reading `resolved_by` is the right bar is a canon question to name, not a door's;
- `restore_reach.py`'s `_ENDING_MARKS` treats a harmed person's row withdrawn `": never sent"` at the notice's end as obligation-ended, with no task. A reach-reading cure must neither deadlock on that person nor pass over them silently. I did not drive that shape.

**B2. A second harm correction sealed in the same reopened stretch and never confessed does not hold the return (BEHAVIOUR, against ARCHITECTURE.md:1443 and :1116, the maker's F4b).** `_corrected` keys on "a confession served after the latest reopen", not on "every harm correction sealed since the latest reopen, confessed and served". Driven: the first confession was served, then a second `correction.issued` naming `loop-tam` was sealed (`200 {"staged":true,"harm_correction":true,…}`). One beat later the card returned (`'returned': 1`, base `resolved`) with `from_correction` naming only the first correction. The second resident's confession was then refused `409 … card '…' is 'resolved' … The route is reopen_for_correction`. So a harmed resident whom a named human has sealed as harmed has not been told, and the card reads `resolved` on the strength of a different correction. This is kept separate from B1 because a cure reading reach over the SERVED confession's harmed set alone would not close it. Here the second correction has no confession, and so no harmed set to read.

## Advisory

- **A1. Ceiling 2 is load-bearing: with two worker processes on one campus, the engine's lock does not close `_corrected`'s stale read.**
  - Driven (item 2, L2): worker B returned the card, and a named human re-reopened it. Worker A, paused after its read, then committed a second `card.reterminalized` pointing at the first correction, over a reopen that no confession followed.
  - L1 shows the engine's guard does close the in-flight-confession half. L3 shows one worker is correct.
  - It rests on the same unestablished one-worker-per-campus premise as door 4522 A1. Its cure options are that door's, or the maker's own: re-read under the card lock in a caller transaction around `commit_action`.
  - It becomes blocking the day a second worker process may run on a campus.
- **A2. The shared-tenant cascade in `test_living_loop` is real and measured.**
  - Under S2, D-7 goes red in the module run and green alone. The journey's leftover reopened card, carrying a live confession, holds D-7's exact output.
  - No witness's red in my seven sabotages depends on it (item 5). It will confuse the next reader of a red module run, and it is a fixture property the maker also named.
- **A3. `"returned"` is omitted at zero while `"resolved"` is always reported.**
  - A beat line cannot say whether the return leg ran at all. The count is never hidden when non-zero, and it survives `_Partial`.
  - Reporting `"returned": 0` always would match `resolved`, at the cost of editing the existing exact-equality assertions.
- **A4. No witness asserts the return's `checkpoint_id`.**
  - The journey asserts `export_sha256`, `from_correction` and `prior_terminal`, and the organ tests assert `from_correction` and `prior_terminal`. The id's presence and existence were confirmed only by my driver (item 3).
  - It is shared with `seal_proof`'s payload lambda, so a shared-path sabotage is caught by D-7. A return-only omission would not be.
- **A5. `_corrected` joins `spine.events` on `payload->>'notice_id'`, and no index covers that expression (the maker's own disclosure).**
  - The read runs on every beat over the whole tenant. I did not measure the plan.

## Could not verify

- **Whether any surface reminds an operator of a sealed harm correction that was never confessed** (B2's second resident) after the card has returned. I did not search the console for such a queue.
- **The `": never sent"` shape.** A harmed person whose held row is withdrawn at the confession's end gets no last-inch task (`restore_reach.py` `_ENDING_MARKS`). I read this from the code and did not drive it.
- **Returns to `closed_unverified` and `closed_not_campus`, and the overlay clause at the organ.** I did not drive them. The return to `resolved_pending_proof` is covered by the F7c organ witness.
- **Beyond the brief's named set.** The maker's other 15 modules and the multi-hunk "returns before the pending selection" sabotage were not re-run by me.
- **The expiry variant moved the notice's expiry by a direct fixture `UPDATE`** (`now() - 1 minute`) instead of waiting two days of wall clock. The worker's own `lifecycle` organ then expired it (`{'expired': 1}`).
- **Housekeeping.** One container `spine-intake-test-pg-4525` was found still present at the end, and I did not establish which run left it. I removed it (`docker rm -f -v` rc 0; count afterwards 0).

Cost: this worker only, about 0.21 M tokens (the context consumed, read from the harness's remaining-token counter). Delegated: nothing (a door spawns no agents).

REFUSED

## Re-check (99bdd4c5)

*Appended 2026-09-24T22:28Z (from `date -u`). The first report above stands unedited. This section records each finding's new state at the cure. Door 4525 again made none of it and spawned no agents.*

### R0. The commit pinned

- **The branch.** After `git fetch origin`, `origin/claude/u11i-reterminalize-4523` = `99bdd4c593d214809ae8ba256a534f905b99a543`. Its parent is `672b6e05`, and that commit's parent is `64b004d7`.
- **The cure.** `git diff --name-status 672b6e05..99bdd4c5` has 1 `A` (`db/migrations/0125_the_return_reads_a_notices_seals_by_its_id.sql`) and 6 `M` (`console/holds.py`, `notify/correction.py`, `worker.py`, `tests/test_living_loop.py`, `tests/test_terminal_organ.py`, `tests/test_worker_seams.py`), with `626 insertions(+), 146 deletions(-)`. The unit as a whole, `64b004d7..99bdd4c5`, is `1055 insertions(+), 98 deletions(-)`.
- **Main moved during the re-check.** `origin/main` was `7cebfb2d` at the pick, having been `2a52b6a9` at the first fetch. M-3 landed in between, adding `ARCHITECTURE_MAP.md` and its drift guard `test_archmap`.
- **The worktree.** My own worktree, `door-4525`, was re-added at `99bdd4c5` and removed at the end (`removed`). Its porcelain was 0 before removal.
- **Leftovers.** There is no branch `door-4525*` and no container `spine-intake-test-pg-4525`: the count after the run is 0.
- **Fixtures.** Every drive below uses my own fixtures and my own printed reads (`scratchpad/4525/door_recheck.py`, `door_recheck_organ.py`, `door_lock.py`). None of them uses the maker's assertions. They are route-level on the living loop's fictional campus (`loop-okafor`, `loop-tam`), plus organ-level tenants `…d451`–`d454` with member refs `d45-<hex>`.

### R1. The first round's findings, their state now

| Finding | State at 99bdd4c5 | Evidence (below) |
|---|---|---|
| B1 (an unreached harmed person, last inch open) | **CURED** | D1, D2 |
| B2 (a second harm correction after the reopen, unconfessed) | **CURED** for corrections sealed AFTER the latest reopen; **NOT cured** for one sealed BEFORE it, see **B3** | D3, D4 |
| A1 (the read before the lock, two workers) | unchanged, and still advisory. The maker's own `ponytail:` now cites my L2 | D9 |
| A2 (shared-tenant cascade) | claimed cured by renaming the journey to sort after D-7. Not re-driven by me | — |
| A3 (`returned` hidden at zero) | **CURED** | D7 |
| A4 (the return's `checkpoint_id` unwitnessed) | **CURED** | D8 |
| A5 (no index on `payload->>'notice_id'`) | **CURED** as migration 0125. The number is provisional under SR-3 | D10 |

### R2. The drives, verbatim (each driver ran in its own process; the lines are abridged only where they repeat)

**D1. B1 through the routes** (`door_recheck.RC.test_r1_B1`, log `scratchpad/4525/logs/rc_test_r1_B1.log`, `Ran 1 test … OK`).

The steps were: reopen → correction naming `loop-okafor` → confession → the carrier refuses her number → a named human resolves the confession → beats → the named human resolves her last-inch task on `POST /api/console/escalations/{id}/resolve` → a beat.

```
rows [('loop-okafor', 'sms', 'failed', 'the carrier refused this number')] tasks [('8130234d-…', 'loop-okafor', 'channel_failed', True)]
human resolves confession 901e13d9 200
beat … terminal {'resolved': 0, 'returned': 0, 'held': []}
HOLDS[B1: confession ended, harmed unreached, task open] http 200 base reopened_for_correction correction_holds [{"correction_event_id": "42b04cb2-…", "notice_id": "901e13d9-…", "reason": "last_inch_open", "people": 1}] | organ_would_return False | C12_consistent True
person-data in holds read? False False
beat … terminal {'resolved': 0, 'returned': 0, 'held': []}      (the second beat still holds)
human resolves the last-inch task 200
HOLDS[after the human's resolve, before the beat] … correction_holds [] | organ_would_return True | C12_consistent True
beat … terminal {'resolved': 0, 'returned': 1, 'held': []} last_inch {'opened': 1, …}
base after ('resolved', 'verified_resolved', 'protect_complete') tasks now [('8130234d-…', 'loop-okafor', 'channel_failed', False), ('97e1325f-…', 'loop-okafor', 'channel_failed', True)]
reterminalized [{"checkpoint_id": "dd6d500c-…", "export_sha256": "c13c14ca…", "prior_terminal": "resolved", "from_correction": ["42b04cb2-…"]}]
checkpoint row 1
skeptic GREEN; tail [… 'restore_reach.opened', 'notice.resolved', 'restore_reach.resolved', 'restore_reach.opened', 'card.reterminalized']
```

- The unreached harmed resident HOLDS the return. The named human's resolve releases it. The HTTP read carries neither her ref nor her number.
- The maker's P1 is visible here: the sweep re-opened a task for her in the same beat as the return (A7).

**D2. C2, the sweeper ends the confession** (`RC.test_r2_C2`). The confession's human-set expiry was moved to `now() - 1 minute` as a fixture step, the same method as the first round.

```
beat … lifecycle {'expired': 1} terminal {'resolved': 0, 'returned': 0, 'held': []}
HOLDS[C2: expired by the sweeper, task open] … "reason": "last_inch_open", "people": 1 … | organ_would_return False | C12_consistent True
base (next beat) ('reopened_for_correction', 'verified_resolved', 'protect_complete')
```

**D3. B2: a second correction after the first is served and reached** (`RC.test_r3_B2`).

```
correction naming loop-tam 200 …   (after confession 1 was resolved; loop-okafor 'gateway_accepted')
HOLDS[B2: c1 served+reached, c2 unconfessed] … [{"correction_event_id": "4739d38c-…", "notice_id": null, "reason": "awaiting_confession", "people": 1}] | organ_would_return False | C12_consistent True
HOLDS[c2 in flight] … "reason": "awaiting_confession" … organ_would_return False
beat … terminal {'resolved': 0, 'returned': 1, 'held': []}      (after confession 2 was resolved)
from_correction [['2cb24e8e-…', '4739d38c-…']]   (= [c1, c2])
```

**D4. A harm correction sealed BEFORE the reopen, never confessed** (`RC.test_r4_pre_reopen`, log `logs/rc_test_r4_pre_reopen.log`, `Ran 1 test … OK`).

The card is `resolved`. The harm is found after it closed, and a named human seals correction `c0` naming `loop-tam` on the resolved card: the corrections route has no base check, and it answered 200. That human then reopens the card. A second correction `c1` naming `loop-okafor` is sealed after the reopen, and it is confessed, served and reached.

```
correction naming loop-tam 200 {"staged":true,"harm_correction":true,…}   (on the RESOLVED card)
reopen 200
HOLDS[reopened; c0 (pre-reopen) unconfessed] … [{"correction_event_id": null, "notice_id": null, "reason": "awaiting_confession", "people": 0}]
correction naming loop-okafor 200 …
beat … terminal {'resolved': 0, 'returned': 1, 'held': []}          (after c1's confession was resolved)
R4 base ('resolved', 'verified_resolved', 'protect_complete') from_correction [['547bfc58-…']] c0 524bfc1c-… c1 547bfc58-…
confessions ever minted for c0 0
confession 409 {"detail":"card '…' is 'resolved' with its protect track at 'protect_complete': a confession seats a newly owed audience only while the card is active …"}
```

- The card returned. The sealed return names only `c1`.
- `c0`'s harmed resident was never confessed to, and after the return the confession for `c0` is refused.
- While the card was reopened, the card's read never named `c0`: it showed `(null, awaiting_confession, 0)`.
- **This is B3.**

**D5. The never-sent shape, read over HTTP** (`RC6.test_r6_never_sent_http`).

The card, the reopen and the correction went through the routes. The confession's one queued row is my own fixture: through the routes a confession is never held or staggered, so no route produces a queued row. The confession was ended by the real named-human route.

```
rows [('loop-okafor', 'sms', 'endpoint_suppressed', 'notice resolved: never sent — closing the apology before it ')]
tasks [] base ('reopened_for_correction', 'verified_resolved', 'protect_complete')
HOLDS[never_sent via HTTP] http 200 … [{"correction_event_id": "c64b3cd0-…", "notice_id": "e6e3a247-…", "reason": "never_sent", "people": 1}] | organ_would_return False | C12_consistent True
person-data in the HTTP read? False False reason text? False
```

The organ-level twin (`RO.test_o2_never_sent`), through the real `lifecycle.resolve_notice`, gives the same result: `O2 tasks 0`, `terminal {'resolved': 0, 'returned': 0, 'held': []}`, `[('never_sent', 1)]`, and `member ref in read? False`.

**D6. C7: an unreadable harmed set holds, three ways, plus a readable control** (`RO.test_o1_C7_unreadable_variants`). The three unreadable fixtures are an approval that binds no snapshot, a snapshot with empty traces, and a trace whose ref resolves to no membership.

```
O1 terminal {'resolved': 0, 'returned': 1, 'held': []}
[no_snapshot]  card ('reopened_for_correction', …) correction_holds [('reach_unreadable', 0)] organ_would_return False C12 True
[empty_traces] card ('reopened_for_correction', …) correction_holds [('reach_unreadable', 0)] organ_would_return False C12 True
[dangling_ref] card ('reopened_for_correction', …) correction_holds [('reach_unreadable', 0)] organ_would_return False C12 True
[ok]           card ('resolved', 'verified_resolved', 'protect_complete', 'none', None) correction_holds [] …
```

**D6b. The returns to the closed bases, and the overlay clause** (`RO.test_o3_closed_bases_and_overlay`).

```
O3 terminal {"resolved": 0, "returned": 3, "held": [{… "layer": "guard", "detail": "reterminalize"}, {… "guard" …}]}
[cu]  card ('closed_unverified', 'closed_unverified', 'protect_complete', 'none', None)
[cnc] card ('closed_not_campus', 'work_done', 'protect_complete', 'none', None)
[cnc+overlay]      card ('reopened_for_correction', …, 'engaged', 'closed_not_campus')      held at guard
[rpp+overlay]      card ('resolved_pending_proof', …, 'engaged', None)                      returned beneath the overlay
[resolved+overlay] card ('reopened_for_correction', …, 'contact_attempted', 'resolved')     held at guard
O3 words: cu → 'closed_unverified', cnc → 'closed_not_campus', rpp+overlay → 'resolved_pending_proof', each carrying checkpoint_id
```

**C12: one function, never two stories.** I compared the organ's decision, `card ∈ worker._corrected(...)`, with the HTTP or `read_holds` answer, `base = reopened_for_correction and correction_holds == []`. They were consistent in all 23 states I read (D1: 7, D2: 1, D3: 2, D4: 2, D5: 1, D6: 4, D6b: 5); `C12_consistent False` was never printed. Where `correction_holds` is empty but the engine holds the card (a live overlay), that hold shows on the same read's overlay clause.

**D7. A3 on every path** (`RO.test_o4_A3_every_path`):

```
O4 empty campus (early return) {'resolved': 0, 'returned': 0, 'held': []}
O4 held reopened only (early return) {'resolved': 0, 'returned': 0, 'held': []}
O4 RED verdict path {'resolved': 0, 'returned': 0, 'held': [(True, 'timestamp')]}
```

**D8. A4.** The journey asserts that the return's `checkpoint_id` is a checkpoint over this card (`test_living_loop.py:2793-2800`, `"the return names no checkpoint over this card"`). My sabotage T17 (D11) makes it red.

**D9. A1 re-driven at the cure** (`door_lock.py`, log `logs/lock_cure.log`):
- L1, a second confession in the window: `held … 'layer': 'guard', 'detail': 'reterminalize'`.
- L2, a second worker returns the card and a human re-reopens it: `L2 worker A terminal {'resolved': 0, 'returned': 1, 'held': []}` and `L2 base after A resolved`. Two `card.reterminalized`, the second over a reopen with no confession.
- L3, one worker: `after re-reopen {'resolved': 0, 'returned': 0, 'held': []} reopened_for_correction`.
- Unchanged, as the maker says.

**D10. A5, migration 0125.**
- Conventions: a header saying why and what it is not, `BEGIN; … COMMIT;`, a `COMMENT ON INDEX`, and the self-record `INSERT INTO spine.schema_migrations … ('0125', …)`, the same as `0124`'s tail.
- `test_migrations`: `Ran 10 tests in 0.372s | OK`.
- Numbering. `0124` is the last migration on both `99bdd4c5`'s base and current `origin/main` `7cebfb2d`, so 0125 is free on `main` today. SR-3 still numbers it at landing.
- I did not run `db/apply_harness.py`.

**D11. Sabotages at the cure** (`scratchpad/4525/sab2.py`). Each is one exact single-match hunk, run against `test_terminal_organ` and `test_living_loop`, then reverted. The porcelain was 0 after each.

| σ | Hunk | test_terminal_organ | test_living_loop | First red |
|---|---|---|---|---|
| T11 reach bypassed | `_reach_holds`: `unreached = sorted(…)` → `unreached = []` | `FAILED (failures=1)` | `FAILED (failures=1)` | `{'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}` (the journey at B1; the never-sent leg) |
| T12 named ignored | `if correction not in served]` → `if False]` | `OK` | `FAILED (failures=1)` | the journey returns early: `'returned': 1` |
| T13 never-sent passed over | `reason = "never_sent" if …` → `continue` | `FAILED (failures=1)` | `OK` | never-sent leg: `'returned': 1` |
| T16 `returned` hidden at zero | the main `out = {…}` omits `returned` at 0 | `FAILED (failures=8, errors=1)` | `FAILED (failures=2)` | `KeyError: 'returned'`, exact-output diffs |
| T17 checkpoint dropped | `"checkpoint_id": None if action == "reterminalize" else _checkpoint_over(` | `OK` | `FAILED (failures=1)` | `0 != 1 : the return names no checkpoint over this card` |

**D12. The cure's red first, reproduced.** I reverted `worker.py`, `notify/correction.py` and `console/holds.py` to `672b6e05` over the final tests, ran them, and restored the files (porcelain 0):
- the journey: `Ran 1 test in 19.138s` · `FAILED (failures=1)`, first at `{'resolved': 1, 'held': []} != {'resolved': 1, 'returned': 0, 'held': []}`;
- `test_terminal_organ`: `Ran 17 tests in 22.716s` · `FAILED (failures=11, errors=1)`. The unreadable and never-sent legs are among the failures. The maker's §9.5 account matches.

**D13. No assertion was dropped.** By the same AST comparison as item 8, from `64b004d7` to `99bdd4c5`, every assertion call that disappeared has a counterpart with `'returned': 0` inserted (or `tuple_of` moved into its helper):
- `test_terminal_organ`: 8 gone, 8 counterparts;
- `test_living_loop`: 2 gone, 2 counterparts;
- `test_worker_seams`: 2 gone, 2 counterparts.

Each read `counterpart yes`.

**D14. The modules at 99bdd4c5, one per process, `SPINE_TEST_WORKER=4525`, 0 `skipped '`.** The E\* set is the 25 modules of `INV-4507` §3b's table (`scratchpad/investigations/testing-inventory-INV-4507.md:364-392`):

```
test_api | Ran 23 tests in 45.361s | OK            test_health_seam | Ran 31 tests in 20.968s | OK
test_cascade_cancel | Ran 22 tests in 21.466s | OK test_intake_interstitial | Ran 4 tests in 19.994s | OK
test_console_approve | Ran 12 tests in 20.106s | OK test_lifecycle | Ran 35 tests in 25.107s | OK
test_console_dispatch | Ran 23 tests in 24.015s | OK test_living_loop | Ran 20 tests in 42.313s | OK
test_console_escalations | Ran 20 tests in 21.390s | OK test_notice_page | Ran 18 tests in 24.728s | OK
test_console_freeze | Ran 15 tests in 21.627s | OK test_reason_visible | Ran 22 tests in 42.299s | OK
test_console_holds | Ran 27 tests in 24.791s | OK test_session | Ran 18 tests in 19.217s | OK
test_console_instruction | Ran 12 tests in 20.763s | OK test_session_oidc | Ran 40 tests in 43.253s | OK
test_console_ledger | Ran 9 tests in 20.474s | OK test_stale_clock | Ran 23 tests in 20.526s | OK
test_console_quarantine | Ran 25 tests in 24.005s | OK test_third_party_verifier | Ran 10 tests in 21.733s | OK
test_console_reject | Ran 14 tests in 20.667s | OK test_triage_exits | Ran 36 tests in 22.286s | OK
test_console_text_boundary | Ran 8 tests in 21.687s | OK test_verification | Ran 20 tests in 21.642s | OK
test_full_loop_rehearsal | Ran 1 test in 21.487s | OK
```

Beyond E\*, the touched and driving modules:

```
test_migrations | Ran 10 tests in 0.372s | OK       test_suite_integrity | Ran 6 tests in 28.093s | OK
test_terminal_organ | Ran 17 tests in 24.586s | OK  test_walk_join | Ran 1 test in 19.801s | OK
test_worker_seams | Ran 13 tests in 22.202s | OK    test_walking_skeleton | Ran 5 tests in 19.227s | OK
test_correction | Ran 7 tests in 20.274s | OK      test_statespec | Ran 33 tests in 3.484s | OK
test_confession | Ran 53 tests in 30.067s | OK     test_route | Ran 30 tests in 56.036s | OK
test_restore_reach | Ran 16 tests in 20.756s | OK  test_console | Ran 55 tests in 20.113s | OK
test_tenancy_guard | Ran 11 tests in 20.726s | OK  test_human_act_actor | Ran 10 tests in 20.979s | OK
```

That is 25 E\* modules and 14 more: 39 modules green and 0 red.

**D15. The pick onto current main.**
- **The pick.** `git checkout -b door-4525-scratch2 origin/main` (`7cebfb2d`), then `git cherry-pick 672b6e05 99bdd4c5` → `cherry-pick rc=0` (local `7669cf20`, `b849dc18`). All 7 files are byte-identical to the branch (`identical rc=0` ×7). The branch was deleted and never pushed.
- **`check_landing --base origin/main --head HEAD`:** rc 0 with `✓ all five checks clean`, 2 commits, 7 paths, `person-data: ✓ clean over 1055 added line(s)`, and the trailers `b849dc1` and `7669cf2`, each declaring `unattended · ruling 89 …`.
- **`check_landing --base 64b004d7 --head 99bdd4c5`:** rc 0, `✓ all five checks clean`.
- **The end-to-end set on the pick:** `test_migrations`, `test_living_loop` (20), `test_terminal_organ` (17), `test_walk_join`, `test_full_loop_rehearsal`, `test_walking_skeleton`, `test_console_holds` (27), `test_worker_seams` (13) and `test_suite_integrity` are all `OK`.
- **But `test_archmap` is RED on the pick:** `Ran 9 tests in 3.789s | FAILED (failures=1)`, with `ARCHITECTURE_MAP.md differs from the tree at line 15: committed: **88 modules · 391 public symbols** generated: **88 modules · 393 public symbols** regenerate: python3 tools/archmap.py > ARCHITECTURE_MAP.md`.
  - A regeneration into scratch differs from the committed map ONLY by the unit's own additions:
    - `393 public symbols`;
    - `class CorrectionHold`, and `CardHolds`' longer first line;
    - `def correction_holds`;
    - `125 migrations`;
    - the `0125_…` row.
  - Main moved after the branch was cut, so this is not the maker's defect. It is a landing step (A8).
- **The rest of the landing checks.**
  - Marks: 146 deleted lines in the cure, and 98 in `64b004d7..99bdd4c5`, carry ⌁/⚑ **0** times; the cure's added lines carry them **0** times.
  - The sealed set: intersection `[]` (12 sealed entries, 7 changed paths).
  - Person-data: added lines matching `@x`, 7+ digits or `555` are only three fixture tenant UUIDs.
  - Trailers on `99bdd4c5`: `Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3`, `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, `Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc`.

### R3. The maker's two engineering readings (§9.3), against the bytes

- **(i) "Resolved by a named human" is the bar, not canon's "accepts".**
  - The code reads `bool_or(resolved_at IS NOT NULL)` per harmed person on the ended confession (`notify/correction.py::_reach_holds`).
  - The only product writer of `resolved_at` is `notify/restore_reach.py::resolve_restore_reach_task`. It refuses a resolver without a visible character, and its one caller (`console_api.py:2119`) passes the session's witnessed operator. 0095's CHECK makes `resolved_at` imply a non-blank `resolved_by`.
  - So the code does what §9.3 says. It is STRONGER than canon's *"accepts the last-inch task"* (ARCHITECTURE.md:1127), because a closed walk is more than an accepted one. It weakens no promise.
- **(ii) ANY resolved task closes a person's reach.**
  - The code is `walked.get(member)` over `bool_or`, so it does what §9.3 says. D1 shows why: after the human's resolve, the sweep opened a second OPEN task for the same person on the same ended confession, and the return proceeded over it.
  - Canon's terminal is the named human's act (*"the human accepting IS the terminal"*). The human's resolve is a claim about the PERSON ("reached by phone"), not about a channel, so reading it per person weakens no promise that canon states.
  - One caveat: 0091's own comment calls a task re-opened after a resolve *"a new fact"*, and the code cannot tell P1's re-derivation of the same `failed` row from a genuinely new one. It is recorded as a presumed ruling for the hand, as the maker asks, not as a defect.

### R4. My earlier could-not-verify items, now

| Item | Now |
|---|---|
| A surface reminding an operator of an unconfessed sealed correction | Partly. While the card is reopened, `GET /cards/{id}/holds` names every correction sealed AFTER the reopen (D3). It does NOT name one sealed before it (D4: `(null, awaiting_confession, 0)`), and nothing names either after a return. The console panel `web/src/console/Holds.tsx` does not read `correction_holds`: `grep` finds no `correction_holds`, and its calm sentence at `:610-633` keys on the four old clauses only (A9). |
| The `": never sent"` shape | **Driven** (D5, over HTTP): the return HOLDS with `never_sent`, 1, and no person-data. What that person is owed stays the founder's question, which the maker names. |
| Returns to `closed_unverified` / `closed_not_campus`, and the overlay clause | **Driven** (D6b). |
| Modules beyond the brief's set | **Run**: the E\* 25 and 14 more (D14). |
| The expiry by fixture `UPDATE` | The same method again (D2). The lifecycle organ itself expired the notice (`{'expired': 1}`). |
| The leftover container | None this time: the count is 0 after the run. |

### BLOCKING at 99bdd4c5

**B3. A harm correction sealed BEFORE the latest reopen, which is canon's own trigger for the reopen, and never confessed, does not hold the return (BEHAVIOUR, against ARCHITECTURE.md:1442-1443; B2's residual).**
- **The rule.** `correction_holds` builds its `named` set from `correction.issued` events at `seq > max(seq of card.reopened)` only (`notify/correction.py`, the second query).
- **Canon.** ARCHITECTURE.md:1442 names the reopen's cause as *"a `harm_correction` … on a terminal card reopens it"*, and :1443 returns the card only when *"every correction-notice terminal + confession-ordering guard satisfied"*.
- **The product allows the natural order.** The corrections route seals a harm correction on a `resolved` card (200, with no base check). The confession route would confess that correction once the card is reopened, since it checks the card's base and not the correction's position.
- **Driven (D4).** Correction `c0` naming `loop-tam` was sealed on the resolved card, then the card was reopened. A second correction `c1` naming `loop-okafor` was confessed, served and reached, and the card returned: `'returned': 1`, base `resolved`, `from_correction` = `[c1]` only.
  - `c0` had 0 confessions ever minted, and its confession is refused 409 after the return.
  - While the card was reopened, its own read showed `(null, awaiting_confession, 0)` and never named `c0`.
  - So a resident whom a named human sealed as harmed is never told, and the proof chain reads a verified return.
- **For whoever cures this (not commissioned by me).** `named` could be every harm correction on the card with no confession whose honest end is sealed. The existing "at least one confession ended since the latest reopen" rule would keep F1b's guard. Whether a correction confessed in an earlier stretch counts is settled by 0087's one-confession-per-correction.

### Advisory at 99bdd4c5

- **A6. A harm correction staged inside the beat's window, with ONE worker, is invisible to the return.**
  - `issue_correction` only stages `correction.issued`, and `correction_holds` reads folded `spine.events`.
  - Driven (`RC.test_r5_staged_window`): a named human's correction naming `loop-tam` was posted after the chain organ's fold and before `_corrected`'s read. The card returned in that beat. The chain's newest rows read `card.reterminalized` ← `correction.issued ["loop-tam"]` ← `notice.resolved`, and `from_correction` names only the first correction.
  - The outcome is the same as a correction posted a moment AFTER the return (a correction on a resolved card, whose confession then asks for a reopen), so it adds no person-risk beyond B3 once B3 is cured. The residue is a verified chain whose order contradicts the rule.
  - Reading staged `correction.issued` rows too, or re-reading `correction_holds` under the card lock in a caller transaction, would close it.
- **A7. The maker's P1 is confirmed.** In the same beat as D1's return, the last-inch sweep re-opened an OPEN task for `loop-okafor` on the ended confession (`last_inch {'opened': 1}`; tasks `[(…, False), (…, True)]`), right after a named human had closed hers.
  - The `/escalations` queue therefore shows a person a human reports reached.
  - The behaviour belongs to `notify/restore_reach.py` and is outside the unit. The unit's reading (ii) depends on it.
- **A8. The landing must regenerate `ARCHITECTURE_MAP.md`.**
  - On current `main` (`7cebfb2d`), `test_archmap::test_the_committed_map_is_the_tree` is RED on the pick (D15).
  - The regeneration's diff is exactly the unit's additions: +2 public symbols, `CorrectionHold`, `correction_holds`, and migration 0125.
  - The gate would refuse the landing without it. It is a mechanical step: `python3 tools/archmap.py > ARCHITECTURE_MAP.md`, re-run after SR-3 renumbers the migration, if it does.
- **A9. The console panel still shows the calm sentence on a reopened card held by a correction.**
  - The sentence is `"Nothing holds this card open — …"` (`web/src/console/Holds.tsx:610-633`, ⚑). The panel reads four clauses and not `correction_holds`. The maker names this and leaves it for a founder-worded web unit.
  - A seat reading only the console sees a false calm while a harmed person holds the return. The API read is correct.
- **A10. Holds that nothing in the machine can clear.**
  - The maker names `never_sent` as un-clearable until the founder rules.
  - By reading, `unreached` (no task) is un-clearable too for a harmed person whose rows `derive_unreached` never turns into a task: `declaration_revoked` (`restore_reach.py`'s `_OBLIGATION_ENDED`) or `no_delivery_record`. Its word says *"the clock or the machine is still running"*, which would then be untrue.
  - I did not drive it. The direction is conservative: the card waits and no one is dropped.

### Could not verify at 99bdd4c5

- A2's cure (the cascade gone) was not re-driven by me. T16 reddened D-7 on its own `returned: 0` key, which is not a cascade.
- The never-sent shape was driven with a fixture-made queued row (D5). The routes never hold a confession row.
- `db/apply_harness.py` (the oracle's `db-apply` row) and the planner's use of index 0125 were not run.
- A6 was driven by patching `worker._corrected` to post the correction just before its read. That is the window's latest point, not a timing measured on a live campus.

Cost: this worker only, about 0.37 M tokens across both rounds (about 0.21 M first, about 0.16 M for this re-check), read from the harness's remaining-token counter. Delegated: nothing.

REFUSED

## Second re-check (7a0c070a)

*Appended 2026-09-25T02:35Z (from `date -u`). Before writing I read my report back whole: 658 lines, sha256 `12b1cba8857c1221…`, restored after the machine reboot. The sections above stand unedited. My scratch drivers were gone, so I re-created them as `scratchpad/4525/door_rc3.py` (route level), `door_rco3.py` (organ level, my own fixtures: tenants `…d461`–`d463`, member refs `d46-<hex>`), and `sab3.py`. I made none of the unit and spawned no agents.*

### S0. The commit pinned

- **The unit.** After `git fetch origin`, `origin/claude/u11i-reterminalize-4523` = `7a0c070a344ba4e729450a866199803083f11a35`, with parent `99bdd4c5`. The unit is `672b6e05` + `99bdd4c5` + `7a0c070a`, on `64b004d7`.
- **Main.** `origin/main` = `d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8`.
- **The second cure.** `git diff --stat 99bdd4c5..7a0c070a`: 5 files, `233 insertions(+), 47 deletions(-)`, all `M`: `notify/correction.py`, `console/holds.py`, `worker.py`, `tests/test_living_loop.py` and `tests/test_terminal_organ.py`.
- **The worktree.** `door-4525` was re-added at `7a0c070a` and removed at the end (`removed`, porcelain 0 before).
- **Leftovers.** No `door-4525*` branch is left. My runs left `spine-intake-test-pg-4525` up at the end. I removed it (`docker rm -f -v` rc 0; count afterwards 0) and touched no other container.

### S1. Every finding, its state at 7a0c070a

| Finding | State | Evidence |
|---|---|---|
| B1 (unreached harmed person, last inch open) | CURED, and stays cured | E4, E5 |
| B2 (a second correction after the reopen) | CURED, and stays cured | E1 (c1 is sealed after the reopen) |
| B3 (a correction sealed BEFORE the reopen, never confessed) | **CURED** | E1, E2 |
| B4 (new; present since 99bdd4c5): a confession that ENDED before the latest reopen, whose harmed person is unreached, does not hold the return | **OPEN, BLOCKING** | E7 |
| A1 (two-process window) | unchanged, advisory | not re-driven. The code under the read did not change the lock story. |
| A3 (`returned` at zero) | cured, and stays cured | E8 |
| A4 (the return's checkpoint) | cured, and stays cured | E4 (`checkpoint row 1`). The journey's assertion is still at `test_living_loop.py:2796`. |
| A5 (index 0125) | cured, and stays cured | E10 |
| A6 (a correction staged inside the beat's window) | **CURED** | E3 |
| A7 (the sweep re-opens a task after a named human's resolve) | unchanged. It is outside the unit; seen again in E4 (`last_inch {'opened': 1}` in the return beat) | E4 |
| A8 (`ARCHITECTURE_MAP.md` on the pick) | unchanged. RED on the pick, and a landing step | E11 |
| A9 (the console's calm sentence) | unchanged, deferred by the maker to the seating batch | — |
| A10 (an untaskable person read as `unreached`) | **CURED** | E6 |
| C12 (organ and read, one function) | kept | 18 states read, all consistent (E1–E7) |

### S2. The drives, verbatim (one process each; abridged only where a line repeats)

**E1. B3 in canon's natural order, with B2's second correction** (`door_rc3.RC.test_b3_natural_order`, log `logs/rc3_test_b3_natural_order.log`, `Ran 1 test … OK`).

The steps: the card is `resolved`. A named human seals `c0` naming `loop-tam` on the resolved card, then reopens it. `c1` naming `loop-okafor` is sealed after the reopen, then confessed, served and reached. Only then is `c0` confessed and ended.

```
HOLDS[reopened; c0 sealed on the resolved card, unconfessed] http 200 base reopened_for_correction [('74a1940c', None, 'awaiting_confession', 1)] | organ_would_return False | C12 True
HOLDS[c0 and c1 both unconfessed] … [('74a1940c', None, 'awaiting_confession', 1), ('a927873c', None, 'awaiting_confession', 1)] | organ_would_return False | C12 True
beat … terminal {'resolved': 0, 'returned': 0, 'held': []}          (c1's confession resolved by a named human)
HOLDS[c1 served and reached, c0 never confessed] … [('74a1940c', None, 'awaiting_confession', 1)] | organ_would_return False | C12 True
HOLDS[c0 in flight] … [('74a1940c', 'd699e1c5', 'awaiting_confession', 1)] …
beat … terminal {'resolved': 0, 'returned': 1, 'held': []}          (c0's confession resolved)
base ('resolved', 'verified_resolved', 'protect_complete') from_correction [['a927873c-…', '74a1940c-…']]
```

My first re-check's D4 shape now HOLDS: `c0` is named on the card's own read. The card returns only once `c0` is confessed and ended, and the sealed word names both corrections.

**E2. Confessed and ended in an EARLIER stretch releases (0087 across stretches)** (`RC.test_b3_across_stretches`).

```
stretch 1 base ('resolved', 'verified_resolved', 'protect_complete')        (c1 confessed, ended, reached; returned)
HOLDS[stretch 2 opened: c1 confessed+ended in stretch 1, nothing ended since] … [(None, None, 'awaiting_confession', 0)] …
HOLDS[stretch 2: c2 unconfessed] … [('1541dec2', None, 'awaiting_confession', 1)] …
beat … terminal {'resolved': 0, 'returned': 1, 'held': []}
stretch 2 base ('resolved', …) from_correction per return [['beb39f1e-…'], ['1541dec2-…']]
```

`c1` is not held again in stretch 2. The F1b rule (at least one confession ended since the latest reopen) still holds a reopen that nobody has confessed on.

**E3. A6: a correction posted after the chain organ's fold and before the return's read, with one worker** (`RC.test_a6_staged_window`). `worker._corrected` was patched to post the correction through the route just before its real read, the same shape as my first re-check's A6.

```
correction naming loop-tam 200
beat … terminal {'resolved': 0, 'returned': 0, 'held': []}
the organ's read that beat {}
HOLDS[the same beat, after it (the correction still staged?)] … [(None, None, 'correction_not_sealed', 1)] | organ_would_return False | C12 True
beat … terminal {'resolved': 0, 'returned': 0, 'held': []}
HOLDS[the next beat folded it] … [('d1a0d577', None, 'awaiting_confession', 1)] …
```

That beat holds the card as `correction_not_sealed`, and the next fold turns the hold into `awaiting_confession` with the correction's own id. At `99bdd4c5` the same drive returned the card.

**E4. B1 regress** (`RC.test_b1_regress`). The confession's wire refuses `loop-okafor`, and a named human resolves the confession:

```
HOLDS[B1 unreached, task open] … [('132cf1fd', 'a20000ef', 'last_inch_open', 1)] | organ_would_return False | C12 True
person-data in read? False False
human resolves last-inch task 200
beat … terminal {'resolved': 0, 'returned': 1, 'held': []} last_inch {'opened': 1, …}
word [{"checkpoint_id": "363d3259-…", "export_sha256": "9ad80f1c…", "prior_terminal": "resolved", "from_correction": ["132cf1fd-…"]}]
checkpoint row 1
skeptic GREEN; tail ['restore_reach.opened', 'notice.resolved', 'restore_reach.resolved', 'restore_reach.opened', 'card.reterminalized']
```

**E5. C2 regress: the sweeper ends the confession** (`RC.test_c2_regress`).

```
beat … lifecycle {'expired': 1} terminal {'resolved': 0, 'returned': 0, 'held': []}
HOLDS[C2 expired, task open] … [('9b5d9ab4', 'c276b3ac', 'last_inch_open', 1)] | organ_would_return False | C12 True
```

**E6. A10 and every reach word, at the organ, with my own fixtures** (`door_rco3.RO.test_o_a10_and_the_reach_words`, log `logs/rco3.log`).

Six cards, each reopened, each with ONE confession ended after the reopen by the real `lifecycle.resolve_notice`. The harmed member's rows differ per card. A sweep beat ran, then a terminal beat.

```
DOOR4525: A10 sweep beat last_inch {'opened': 1, 'standing': 0, 'refused': 0} errors {}
DOOR4525: A10 terminal {'resolved': 0, 'returned': 1, 'held': []} errors {}
[revoked]         (sms endpoint_suppressed 'declaration_revoked')  holds [('no_last_inch', 1)]  tasks(open, all) (0, 0)  C12 True
[no_row]          (no delivery row)                                holds [('no_last_inch', 1)]  tasks (0, 0)           C12 True
[live_dispatched] (sms 'dispatched', accepted now: clock running)  holds [('unreached', 1)]     tasks (0, 0)           C12 True
[queued]          (withdrawn at the end: ': never sent')           holds [('never_sent', 1)]    tasks (0, 0)           C12 True
[failed]          (sms 'failed')                                   holds [('last_inch_open', 1)] tasks (1, 1)          C12 True
[reached]         (sms 'gateway_accepted')                         card ('resolved', None), holds []                  C12 True
```

(The row descriptions in parentheses are my fixture's shapes, added here. Each `member-in-read` printed `False`.)

The untaskable person holds as `no_last_inch`, the person with a live channel still reads `unreached`, and the never-sent and last-inch words are unchanged.

**E7. A confession that ENDED BEFORE the latest reopen, its harmed resident unreached, does not hold the return** (`RO.test_o_c7_regress_and_prior_ended_reach`, same log).

The steps:
- On one card, a confession is ended by the real `resolve_notice`, with its harmed member's row `failed`, BEFORE `card.reopened` is staged. This is the active-time confession shape, door 4471 P7.
- Then comes the reopen, then a second confession ended after it, reached.
- The real last-inch sweep opens a task for the first one's harmed member.

```
PE tasks on the pre-reopen confession (open, all) (1, 1)
C7/PE terminal {'resolved': 0, 'returned': 1, 'held': []}
[C7 no snapshot] card ('reopened_for_correction', 'resolved') holds [('reach_unreadable', 0)] organ_would_return False C12 True
[pre-reopen confession, harmed unreached] card ('resolved', None) holds [] organ_would_return False C12 True
PE tasks after (open, all) (1, 1)
```

The card returned while a harmed resident of a confession on it was unreached, with an OPEN last-inch task and no named human on it. The C7 regress (an approval binding no snapshot) still holds as `reach_unreadable`. **This is B4.**

**E8. A3 regress** (`RO.test_o_a3_regress`): `A3 empty campus {'resolved': 0, 'returned': 0, 'held': []}` and `A3 held-only campus {'resolved': 0, 'returned': 0, 'held': []}`.

**E9. Sabotages of the second cure** (`scratchpad/4525/sab3.py`). Each is one exact single-match hunk in `notify/correction.py`, run on `test_terminal_organ` and `test_living_loop`, then reverted. The porcelain was 0 after each.

| σ | Hunk | test_terminal_organ | test_living_loop | First red |
|---|---|---|---|---|
| U1 (B3) | `named` narrowed back: `AND e.seq > 0 + <reopened>` | `Ran 20 … FAILED (failures=1)` | `Ran 20 … FAILED (failures=1)` | organ: `{'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}`; journey: `[(None, None, 'awaiting_confession', 0)] != [('66a4248e-…', None, 'awaiting_confession', 1)]` |
| U2 (A6) | the staged read gets `AND false` | `Ran 20 … FAILED (failures=1)` | `Ran 20 … OK` | `…STAGED_after_the_FOLD…`: `{… 'returned': 1 …} != {… 'returned': 0 …}` |
| U3 (A10) | `no_last_inch` for a revoked declaration → `unreached` | `Ran 20 … FAILED (failures=1)` | `Ran 20 … OK` | `[('0d3885a1-…', 'unreached', 1)] != [('0d3885a1-…', 'no_last_inch', 1)]` |

- **Red first, reproduced.** I reverted `notify/correction.py`, `console/holds.py` and `worker.py` to `99bdd4c5` over the final tests, ran them, and restored the files (porcelain 0). The three new organ witnesses give `Ran 3 tests in 16.054s` · `FAILED (failures=3)`:
  - `{'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}` twice;
  - `[(…, 'unreached', 1)] != [(…, 'no_last_inch', 1)]` once.
- This matches the maker's §10.4.

**E10. The engine, the model and A5.**
- `git diff --quiet 64b004d7 7a0c070a -- packages/spine/statespec packages/spine/route` → rc 0, so the explorer's model is untouched.
- Migration 0125 is unchanged since `99bdd4c5`: `git diff --quiet 99bdd4c5 7a0c070a -- db/migrations` → rc 0, sha256 `06b4ebe2bd4a570b…`.
- `test_migrations` is OK (E12). `main` (`d68cc7ad`) still ends at 0124.

**E11. The pick onto current main.**
- **The pick.** `git checkout -b door-4525-scratch3 origin/main` (`d68cc7ad`), then `git cherry-pick 672b6e05 99bdd4c5 7a0c070a` → `cherry-pick rc=0` (local `8fed04ad`, `ee31cc19`, `950ff117`). All 7 files are byte-identical to `7a0c070a` (`identical rc=0` ×7). The branch was deleted and never pushed.
- **`check_landing --base origin/main --head HEAD`:** rc 0, `✓ all five checks clean`, 3 commits, 7 paths. `person-data: ✓ clean over 1241 added line(s)`. The trailers are `950ff11`, `ee31cc1` and `8fed04a`, each declaring `unattended · ruling 89 · …`.
- **`--base 64b004d7 --head 7a0c070a`:** rc 0.
- **The end-to-end set on the pick:** `test_migrations`, `test_terminal_organ` (20), `test_living_loop` (20), `test_walk_join`, `test_full_loop_rehearsal`, `test_walking_skeleton`, `test_console_holds` (27), `test_worker_seams` (13) and `test_suite_integrity` are all `OK`.
- **`test_archmap` is still RED on the pick** (`Ran 9 tests in 3.720s | FAILED (failures=1)`). A regeneration differs only by the unit's own additions: `391 → 393 public symbols`, `CardHolds`' line, `class CorrectionHold`, `def correction_holds`, `124 → 125 migrations`, and the `0125_…` row. That is A8, a landing step.
- **The rest.**
  - Marks: the second cure's 47 deleted lines carry ⌁/⚑ 0 times, and its added lines 0 times.
  - The trailers on `7a0c070a`: `Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3`, `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, `Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc`.

**E12. The modules at 7a0c070a, one per process, `SPINE_TEST_WORKER=4525`, 0 logs carrying `skipped '`.** The E\* set is the 25 modules of INV-4507 §3b; each is `rc=0 … OK`:

```
test_api 23 · test_cascade_cancel 22 · test_console_approve 12 · test_console_dispatch 23 · test_console_escalations 20 ·
test_console_freeze 15 · test_console_holds 27 · test_console_instruction 12 · test_console_ledger 9 · test_console_quarantine 25 ·
test_console_reject 14 · test_console_text_boundary 8 · test_full_loop_rehearsal 1 · test_health_seam 31 · test_intake_interstitial 4 ·
test_lifecycle 35 · test_living_loop 20 · test_notice_page 18 · test_reason_visible 22 · test_session 18 · test_session_oidc 40 ·
test_stale_clock 23 · test_third_party_verifier 10 · test_triage_exits 36 · test_verification 20
```

Beyond E\*, each `OK`: `test_migrations 10`, `test_terminal_organ 20`, `test_worker_seams 13`, `test_correction 7`, `test_confession 53`, `test_restore_reach 16`, `test_tenancy_guard 11`, `test_suite_integrity 6`, `test_walk_join 1`, `test_walking_skeleton 5`, `test_statespec 33`, `test_route 30`, `test_console 55` and `test_human_act_actor 10`.

That is 39 modules green and 0 red. The numbers are each module's `Ran N tests`. Full lines are in `scratchpad/4525/logs/mods3/summary.txt`.

### S3. Recorded, not judged: the maker's second promise question (§10.3, §10.8)

The maker asks, for the founder's digest, what a harmed person is owed whom nothing in the machine will ever task. That covers three shapes:
- a confession row withdrawn unsent (`never_sent`, the first question);
- every row withdrawn by their own `declaration_revoked`;
- no delivery row at all (`no_last_inch`).

As built, the return HOLDS on all three and decides nothing (ruling 100): in E6 the card stays `reopened_for_correction`. I record the question here and do not judge it.

### BLOCKING at 7a0c070a

**B4. A confession that ended BEFORE the latest reopen, whose harmed person is unreached and whose last-inch task no named human has taken, does not hold the return (BEHAVIOUR, against ARCHITECTURE.md:1443 and :1125-1130; B1's own condition, applied to a confession sealed earlier on the same card).**
- **The code.** `correction_holds` reads reach (`_reach_holds`) only for the confessions in `ended`, which are those whose `notice.resolved|expired` is sealed at `seq > max(seq of card.reopened)` (`notify/correction.py`, the first query; §10.3's own line *"ended = … sealed at seq > reopened … (F1b)"*). The worker's docstring states the same scope: *"every harmed person of every confession that ended since it"*.
- **Canon.** Row 1443 requires *"every correction-notice terminal + confession-ordering guard satisfied"*. The guard's terminal is per `harm_correction`: *"each harmed recipient's correction reaches gateway-accepted-or-better, OR … a named human who accepts the last-inch task"*.
- **The maker's own rule.** The second cure already reads *"EVERY harm correction on the card"* for whether a confession exists (B3). It does not read that confession's reach once the confession ended before the reopen.
- **Driven (E7), organ level, my own fixtures.**
  - A confession ended by the real `resolve_notice` before `card.reopened`, its harmed member `failed`, and the real sweep opened a task: `(1, 1)` open/all.
  - After the reopen, a second confession ended, reached.
  - The card returned: `{'resolved': 0, 'returned': 1, 'held': []}`, base `resolved`, holds `[]`, with the task still open `(1, 1)`.
- **A product path to it.** A confession may fly on an `active` card (`confession.py::_refuse_off_span` admits `active`, which is door 4471 P7's shape). The card's first terminal does not read reach: the engine's escalation axis reads `spine.escalation_tasks`, not `restore_reach_tasks`, and that is outside this unit. A later reopen for a new harm then returns the card over the earlier harmed person.
- **Why F1b does not cover it.** F1b's rule, "a confession served before the reopen is history", decides whether the reopen's own confession has flown. It does not say that an earlier confession's unreached people stop counting.
- **The other reading, named.** The unreached state was already accepted by the card's first terminal (outside the unit), and the return restores that base without naming the earlier correction in `from_correction`. If the hand reads canon's row as scoped to the stretch's own corrections, this becomes advisory. I grade by canon's letter and by consistency with B3's "every harm correction on the card".
- **I missed this in my first re-check.** The same scoping was already present at `99bdd4c5` (§9.3's `ended … at seq > reopened`), and my re-check did not drive it. It is disclosed here, not presented as new to the second cure.
- **Not driven by me.** The route-level walk (an active-time confession flown and ended before the card's first terminal) was not driven; the organ drive is the evidence.
- **For whoever cures this (not commissioned by me).** Read `_reach_holds` over every confession on the card whose honest end is sealed, at any time. Keep "at least one ended since the latest reopen" for F1b.

### Advisory at 7a0c070a

- **A11. A staged correction the fold QUARANTINES holds nothing.**
  - `store/fold.py` marks a quarantined staging row `folded` ("so it blocks nothing"). Such a row is then neither `correction_not_sealed` nor a sealed `correction.issued`, and so it is not in `named`.
  - This is consistent with the record, because a quarantined correction never sealed. It is visible on the quarantine surface, and `quarantine.readmitted` is its path back.
  - I read this and did not drive it. It is named so the next reader does not assume the staged read covers it.

### Could not verify at 7a0c070a

- The route-level shape of B4 (an active-time confession, then the card's first terminal, then a reopen) was not driven. E7 drove it at the organ level with the real `resolve_notice` and the real sweep.
- A1, A2, A3's RED-verdict path and A4's sabotage were not re-driven this round. The engine, the organ's commit path and the journey's assertion are unchanged since my first re-check, which drove them.
- `db/apply_harness.py` and the planner's use of index 0125 were not run, as before.
- The E\* grain is module-level. I did not re-derive INV-4507's 171 E\* tests one by one.

Cost: this worker only, about 0.44 M tokens across all three rounds (about 0.06 M for this second re-check), read from the harness's remaining-token counter. Delegated: nothing.

REFUSED

## Third re-check (27eca118)

*Appended 2026-09-25T04:12Z (from `date -u`). Before writing I read my report back: 875 lines, sha256 `ce45bd3115988287…`, last line `REFUSED`. The sections above stand unedited. My scratch drivers from the second re-check were still present, and this round's are `scratchpad/4525/door_rc4.py` (route level), `door_rco4.py` (organ level, my own fixtures: tenants `…d471`–`d477`, member refs `d46-<hex>`), and `sab4.py`. I made none of the unit and spawned no agents.*

### T0. The commit pinned

- **The unit.** After `git fetch origin`, `origin/claude/u11i-reterminalize-4523` = `27eca118375bbe919526745b97b7cb6b652eabcb`, with parent `4d29ac6b`, whose parent is `7a0c070a`. The unit is five commits on `64b004d7`: `672b6e05`, `99bdd4c5`, `7a0c070a`, `4d29ac6b` and `27eca118`.
- **Main.** `origin/main` = `fc6859d8c74b04472e630a1965b47e11c77f19cc` at the pick, having moved from `d68cc7ad`. The move touched only `fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/` and `exchange/`, and `main` still ends at migration 0124.
- **The third cure.** `git diff --stat 7a0c070a..27eca118`: 3 files, `211 insertions(+), 28 deletions(-)`, all `M`: `notify/correction.py`, `worker.py` (a docstring) and `tests/test_terminal_organ.py`.
- **Unchanged.** `git diff --quiet 64b004d7 27eca118 -- packages/spine/statespec packages/spine/route` → rc 0, and `git diff --quiet 7a0c070a 27eca118 -- db/migrations` → rc 0.
- **The worktree.** `door-4525` was re-added at `27eca118` and removed at the end (`removed`, porcelain 0 before).
- **Leftovers.** No `door-4525*` branch is left. No container `spine-intake-test-pg-4525` is left (count 0 after `docker rm -f -v` of my own name). I touched no other container.

### T1. Every finding, its state at 27eca118

| Finding | State | Evidence |
|---|---|---|
| B1 (an unreached harmed person, last inch open) | cured, and stays cured | G9 |
| B2 (a second correction after the reopen) | cured, and stays cured | G7 |
| B3 (a correction sealed before the reopen, never confessed) | cured, and stays cured | G7 |
| **B4** (a confession ended BEFORE the latest reopen, its harmed person unreached) | **CURED**, in all four variants | G1–G4 |
| A1 (the two-process window) | unchanged, advisory. The `ponytail:` still names it. | — |
| A3, A4, A5 | cured, and stay cured | G6, G9, T0 |
| A6 (a correction staged inside the window) | cured, and stays cured | G8 |
| A7 (the sweep re-opens a task after a named human's resolve) | unchanged, outside the unit. It is seen again in G2 and G9, and it does NOT deadlock the return. | G2 |
| A8 (`ARCHITECTURE_MAP.md` on the pick) | unchanged: a landing step | G11 |
| A9 (the console's calm sentence) | unchanged, deferred by the maker | — |
| A10 (the untaskable person) | cured, and stays cured | G6 |
| A11 (a quarantined correction held nothing) | **CURED**, together with the maker's A11b (a malformed harmed list raised) | G5 |
| C12 (organ and read, one function) | kept: 28 states read, all consistent | G1–G9 |
| The first commit's laws (F1a, F1b, F1c, F4a, F7a, F7c) | hold | G6, G7 |

### T2. The drives, verbatim (one process each; abridged only where a line repeats)

**G1. B4 as the E7 shape, released by a named human** (`door_rco4.RO.test_b4_prior_ended_then_released`, log `logs/rco4.log`).

The steps: a confession is ended by the real `resolve_notice` BEFORE `card.reopened`, with its harmed row `failed`. The real sweep opens the task. After the reopen, a second confession ends, reached. Then the real `resolve_restore_reach_task` runs as the named human `dean-rivera`.

```
B4 terminal {'resolved': 0, 'returned': 0, 'held': []} errors {}
[B4 earlier confession unreached, task open] card ('reopened_for_correction', 'resolved') holds [('last_inch_open', 1)] organ_would_return False C12 True
B4 after the named human's resolve: terminal {'resolved': 0, 'returned': 1, 'held': []}
[B4 released] card ('resolved', None) holds [] …
B4 from_correction [(['e1fb550a-…'],)] == [the stretch's own] ['e1fb550a-…']
```

**G2. B4, variant (a): a confession ENDED WHILE THE CARD WAS ACTIVE, through the routes** (`door_rc4.RC.test_b4a_active_time`). This is the product path my second re-check could not drive.

The steps:
1. A correction naming `loop-okafor` is sealed on the ACTIVE card and confessed. The carrier refuses her number, the task opens, and a named human resolves the confession.
2. The card's FIRST terminal resolves it.
3. A second correction naming `loop-tam` is sealed on the resolved card, and the card is reopened. That correction is confessed, served and reached.

```
at the gate ('active', 'verified_resolved', 'protect_complete')
tasks on n0 [('62491bed-…', 'loop-okafor', 'channel_failed', True)]
beat … terminal {'resolved': 1, 'returned': 0, 'held': []}          (the first terminal)
after the first terminal ('resolved', 'verified_resolved', 'protect_complete') tasks on n0 [(…, 'loop-okafor', 'channel_failed', True)]
beat … terminal {'resolved': 0, 'returned': 0, 'held': []}          (after c1's confession ended)
HOLDS[B4a: c1 served+reached; n0 (active-time) harmed unreached, task open] http 200 base reopened_for_correction [('57f9e568', 'e04260a9', 'last_inch_open', 1)] | organ_would_return False | C12 True
human resolves n0's last-inch task 200
beat … terminal {'resolved': 0, 'returned': 1, 'held': []}
base ('resolved', …) from_correction [['bc8d3190-…']] c0 57f9e568 c1 bc8d3190
```

The return now HOLDS on the active-time confession's unreached resident, and a named human's walk releases it. `from_correction` names only the stretch's own correction (E-c).

The card's FIRST terminal resolved it with that resident unreached and her task open. That is outside this unit (A13).

**G3. B4, variant (b): a confession ended in an EARLIER REOPENED STRETCH, with A7's re-opened task present** (`RC.test_b4b_earlier_stretch`).

```
HOLDS[stretch 1: unreached, task open] … [('45d668f4', '0819c5c3', 'last_inch_open', 1)] …
beat … terminal {'resolved': 0, 'returned': 1, 'held': []} last_inch {'opened': 1, …}      (after the named human's resolve)
stretch 1 base ('resolved', …) tasks n1 [('channel_failed', False), ('channel_failed', True)]
beat … terminal {'resolved': 0, 'returned': 1, 'held': []}      (stretch 2: c2 confessed, reached, ended)
stretch 2 base ('resolved', …) from_correction per return [['45d668f4-…'], ['3d901189-…']] tasks n1 [('channel_failed', False), ('channel_failed', True)]
```

There is no deadlock. Under §9.3(ii), stretch 1's walked task still closes the resident's reach in stretch 2, although A7 re-opened a task for her.

**G4. B4, variant (c): an UNTIED confession composed through the LIBRARY, not the route** (`RC.test_b4c_untied_library`).

The confession came from `mint_correction_audience`, then `compose_and_approve_confession`, with no `correction_event_id`. It was then armed by C1c's own two statements, the expiry and the outbox row. Its wire refuses the resident. A tied correction in the same stretch is served and reached.

```
untied notice (correction_event_id, state) (None, 'approved')
beat … terminal {'resolved': 0, 'returned': 0, 'held': []}
HOLDS[B4c: tied c1 served+reached; untied notice's harmed unreached, task open] … [(None, '11415abe', 'last_inch_open', 1)] | organ_would_return False | C12 True
```

The organ twin (`RO.test_b4c_untied_organ`) gives `[('last_inch_open', 1)]`. An untied confession ALONE, though reached, does not satisfy F1b: `[('awaiting_confession', 0)]` (E-b, which requires the tie).

**G5. B4, variants (d) and (e): corrections the record cannot read** (`RO.test_d_quarantined_and_malformed`). Five cards, each reopened with a tied confession served and reached, plus one staged `correction.issued` each:

```
Q fold beat: chain {'sealed': 19, 'quarantined': 1, 'anchored': 5, 'anchoring': 'on'} … errors {}
Q terminal {'resolved': 0, 'returned': 1, 'held': []} errors {}
[quarantined (no _actor)]  card ('reopened_for_correction', 'resolved') holds [('correction_unreadable', 0)] … C12 True
[harmed a string]          card ('reopened_for_correction', 'resolved') holds [('correction_unreadable', 0)] … C12 True
[harmed missing]           card ('reopened_for_correction', 'resolved') holds [('correction_unreadable', 0)] … C12 True
[harmed an object]         card ('reopened_for_correction', 'resolved') holds [('correction_unreadable', 0)] … C12 True
[non-harm (empty list)]    card ('resolved', None) holds [] … C12 True
```

Nothing raises (`errors {}`), and the four unreadable shapes hold. The one return is the non-harm card, whose empty list obliges no confession.

**G6. The first commit's laws, and A10/A3, at the organ** (`RO.test_f_first_commit_laws`, `RO.test_f4a_f7a`, `RO.test_a10_regress`).

```
[F1b served before the reopen only] card ('reopened_for_correction', 'resolved') holds [('awaiting_confession', 0)] …
[F7c returned to pending proof] card ('resolved_pending_proof', None) holds [] …
F7c next beat terminal {'resolved': 1, 'returned': 0, 'held': []}
F7c chain order ['card.reterminalized', 'card.proof_finalized'] base resolved
F4a terminal {'resolved': 0, 'returned': 0, 'held': [{'card_id': '03a01f51-…', 'layer': 'guard', 'detail': 'reterminalize'}]} base reopened_for_correction
F7a terminal {'resolved': 0, 'returned': 0, 'held': [(True, 'timestamp')]} base reopened_for_correction
[revoked] holds [('no_last_inch', 1)] · [no_row] [('no_last_inch', 1)] · [live_dispatched] [('unreached', 1)] ·
[queued] [('never_sent', 1)] · [failed] [('last_inch_open', 1)] · [reached] card ('resolved', None) holds []   (each C12 True)
DOOR4525: A3 held-only (early return) {'resolved': 0, 'returned': 0, 'held': []}
```

**G7. B2 + B3 through the routes, with F1a and F1c** (`RC.test_rg_b3_b2`).

```
HOLDS[F1a/B3: reopened, c0 pre-reopen unconfessed] … [('24eb656d', None, 'awaiting_confession', 1)] …
HOLDS[F1c: c1 in flight] … [('24eb656d', None, 'awaiting_confession', 1), ('f96fe3de', 'f4a4365c', 'awaiting_confession', 1)] …
HOLDS[B3: c1 done, c0 never confessed] … [('24eb656d', None, 'awaiting_confession', 1)] …
beat … terminal {'resolved': 0, 'returned': 1, 'held': []}      (after c0's confession ended)
base ('resolved', …) from_correction [['f96fe3de-…', '24eb656d-…']]
```

**G8. A6 through the routes** (`RC.test_rg_a6`): `HOLDS[A6 same beat] … [(None, None, 'correction_not_sealed', 1)]`, then `HOLDS[A6 next beat] … [('06b4f33f', None, 'awaiting_confession', 1)]`. Both are `organ_would_return False | C12 True`.

**G9. B1 through the routes, with A4** (`RC.test_rg_b1`).

```
HOLDS[B1 unreached, task open] … [('b12f2421', 'e5326bfb', 'last_inch_open', 1)] …
person-data in read? False False
human resolves task 200
beat … terminal {'resolved': 0, 'returned': 1, 'held': []} last_inch {'opened': 1, …}
word keys ['checkpoint_id', 'export_sha256', 'from_correction', 'prior_terminal']
checkpoint row 1
skeptic GREEN; tail ['notice.resolved', 'restore_reach.resolved', 'restore_reach.opened', 'card.reterminalized']
```

**G10. Red first, and the sabotages.**
- **Red first.** I reverted `notify/correction.py` and `worker.py` to `7a0c070a` over the final tests, ran the three new witnesses, and restored the files (porcelain 0). Result: `Ran 3 tests in 18.045s` · `FAILED (failures=3)`:
  - the B4 witness: `{'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}`;
  - the A11/A11b witness: `{'terminal': 'InvalidParameterValue: cannot get array length of a scalar'} != {}`. The organ itself raised for the campus;
  - the E-d witness: `{… 'returned': 1 …} != {… 'returned': 0 …}`.

  This matches §11.5.
- **Three sabotages of my own** (`sab4.py`). Each is one hunk in `notify/correction.py`, run on `test_terminal_organ` and `test_living_loop`, then reverted (porcelain 0):

  | σ | Hunk | test_terminal_organ | test_living_loop |
  |---|---|---|---|
  | V1 (B4) | reach loop over `[x for x in ended if x[2] > reopened]` | `FAILED (failures=1)`, the B4 witness: `{… 'returned': 1 …} != {… 'returned': 0 …}` | `OK` |
  | V2 (A11) | quarantined count `* 0` | `FAILED (failures=1)`: `Lists differ: [('771bdab7-…', …)] != [(None, 'correction_unreadable', 0), …]` | `OK` |
  | V3 (E-d) | `ended` re-tied (`AND n.correction_event_id IS NOT NULL`) | `FAILED (failures=1)`, the untied witness: `{… 'returned': 1 …} != {… 'returned': 0 …}` | `OK` |

  Each is caught only by its organ witness. My V1 keeps untied confessions that ended since the reopen, so it reddens one witness, not the maker's two (S23).

**G11. The pick onto current main.**
- **The pick.** `git checkout -b door-4525-scratch4 origin/main` (`fc6859d8`), then `git cherry-pick 672b6e05 99bdd4c5 7a0c070a 4d29ac6b 27eca118` → `cherry-pick rc=0` (local `67bdfe90`…`ffbdd5f2`). The identical-files count is 7 of 7. The branch was deleted and never pushed.
- **`check_landing --base origin/main --head HEAD`:** rc 0, `✓ all five checks clean`, 5 commits, 7 paths:
  - `sealed set: ✓ none of the 12 sealed paths touched`;
  - `person-data: ✓ clean over 1424 added line(s)`;
  - 5 trailers, each `unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3`.
- **`--base 64b004d7 --head 27eca118`:** rc 0.
- **The end-to-end set on the pick:** `test_migrations` 10, `test_terminal_organ` 23, `test_living_loop` 20, `test_walk_join` 1, `test_full_loop_rehearsal` 1, `test_walking_skeleton` 5, `test_console_holds` 27, `test_worker_seams` 13, `test_suite_integrity` 6 and `test_intake` 18 are all `OK`.
- **`test_archmap` is RED on the pick** (`Ran 9 tests in 3.801s | FAILED (failures=1)`). A regeneration differs only by the unit's own additions: `391 → 393 public symbols`, `CardHolds`, `CorrectionHold`, `correction_holds`, `124 → 125 migrations`, and the `0125_…` row. That is A8, a landing step.
- **The rest.** The third cure's 28 deleted lines carry ⌁/⚑ 0 times, and its added lines 0 times. The trailers on `4d29ac6b` and `27eca118` each lead with `Landing-Basis: unattended · ruling 89 · …`.

**G12. The modules at 27eca118, one per process, `SPINE_TEST_WORKER=4525`, 0 logs carrying `skipped '`** (`logs/mods4/summary.txt`). The E\* set is the 25 modules of INV-4507 §3b; each is `rc=0 … OK`:

```
test_api 23 · test_cascade_cancel 22 · test_console_approve 12 · test_console_dispatch 23 · test_console_escalations 20 ·
test_console_freeze 15 · test_console_holds 27 · test_console_instruction 12 · test_console_ledger 9 · test_console_quarantine 25 ·
test_console_reject 14 · test_console_text_boundary 8 · test_full_loop_rehearsal 1 · test_health_seam 31 · test_intake_interstitial 4 ·
test_lifecycle 35 · test_living_loop 20 · test_notice_page 18 · test_reason_visible 22 · test_session 18 · test_session_oidc 40 ·
test_stale_clock 23 · test_third_party_verifier 10 · test_triage_exits 36 · test_verification 20
```

Beyond E\*, each `OK`: `test_migrations 10`, `test_terminal_organ 23`, `test_worker_seams 13`, `test_correction 7`, `test_confession 53`, `test_restore_reach 16`, `test_tenancy_guard 11`, `test_suite_integrity 6`, `test_walk_join 1`, `test_walking_skeleton 5`, `test_statespec 33`, `test_route 30`, `test_console 55`, `test_human_act_actor 10` and `test_intake 18`.

That is 40 modules green and 0 red. The numbers are each module's `Ran N tests`.

### T3. The maker's stretch-bound readings (§11.1), judged against canon

- **E-a (the reach guard): now stretch-blind, which is correct by canon.** Row 1443's guard terminal (:1125-1130) is per harm correction and per harmed person. G1–G4 show the guard reads every ended confession, tied or not.
- **E-b (F1b's positive condition, "a TIED confession ended since the latest reopen"): stretch-bound, and consistent with canon.**
  - Row 1442 reopens *"into a correction-only state"* for a harm correction or material error, and row 1443's return is *"the correction completes"*. A stretch in which nothing completed has not completed its correction.
  - It is load-bearing for F1a: in G7, `c0` holds from the first read. In the reopen-first order, `named` is empty until the correction is sealed.
  - Its cost is a hold, never a pass:
    - a reopen with nothing new confessed stays `(None, None, 'awaiting_confession', 0)`;
    - an untied confession alone does not satisfy it (G4).
  - It weakens no promise.
- **E-c (`from_correction` names only the stretch's own ended, tied corrections): consistent with canon's word, and no promise rides on it.**
  - Canon names the field (`card.reterminalized{from_correction}`, "the correction completes") but not its scope.
  - The earlier confessions whose reach now guards the return keep their own sealed ends on the chain: `notice.resolved`, and in G2 `restore_reach.resolved` sealed before `card.reterminalized`.
  - Naming them would claim that this reopen corrected them.
  - It is witnessed: the maker's S26, and my G1/G2 `from_correction == [the stretch's own]`.
- **§9.3's readings (i) and (ii) are unchanged, and I recorded them in my first re-check.** G3 shows (ii) is what keeps A7's re-opened task from deadlocking a later stretch.

### T4. Recorded, not judged: the promise question, now in four shapes (§10.3, §11.4, §11.9)

The maker asks, for the founder's digest, what is owed to a harmed person whom the machine will never reach or task:
- `never_sent`: their confession row was withdrawn unsent;
- `no_last_inch`: their own revoked declaration withdrew every row, or they have no delivery row at all;
- `correction_unreadable`: the correction that named them cannot be read. It was quarantined by the fold, which no act re-stages today (`readmit_quarantined` refuses event-shaped rows), or it carries a malformed harmed list.

The return HOLDS on all four and decides nothing (ruling 100): in G5 and G6 these cards stay `reopened_for_correction`. I record the question here and do not judge it.

### BLOCKING at 27eca118

**None.**

### Advisory at 27eca118

- **A12. `correction_unreadable` and the other un-clearable holds are permanent until the founder rules or a new act exists.**
  - The holds are `never_sent`, `no_last_inch` and `correction_unreadable`. A card held on one of them stays `reopened_for_correction`, visible on its read.
  - That is the conservative direction, and the maker names it.
  - The console panel does not show any of them yet (A9).
- **A13. The card's FIRST terminal does not read confession reach, which is outside this unit.**
  - Driven in G2: an active-time confession's harmed resident was unreached with her task open, and `resolve_pending_proof` → `seal_proof` still resolved the card (`terminal {'resolved': 1, …}`).
  - The engine's escalation axis reads `spine.escalation_tasks`, not `spine.restore_reach_tasks`.
  - This unit's return now holds on that resident (B4). Whether the first terminal should also hold is a canon question for the hand: canon ties the confession-ordering guard's terminal to row 1443 explicitly, and not to rows 1444–1445.
- **A1, A7, A8 and A9 stand as recorded above.**
  - A8 is mechanical and must be done at landing: `python3 tools/archmap.py > ARCHITECTURE_MAP.md`, after SR-3 numbers the migration.

### Could not verify at 27eca118

- **The quarantine and malformed shapes were driven with staged rows** that I made (G5). Through the routes, `issue_correction` always writes a list and an actor, so no route produces them.
- **Not run:** `db/apply_harness.py` and the planner's use of index 0125, as before.
- **Not re-driven this round:** A1 (the two-process window). The organ's commit path and the engine are unchanged since my drive.
- **The E\* grain is module-level.** I did not re-derive the 171 tests one by one.

Cost: this worker only, about 0.50 M tokens across all four rounds (about 0.05 M for this third re-check), read from the harness's remaining-token counter. Delegated: nothing.

SAFE
