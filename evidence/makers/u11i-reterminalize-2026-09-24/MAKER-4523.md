*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4523 — U11i, the reterminalize performer: a reopened card returns after its correction resolves (the engine's fifth mover)

*Section 1 was written at 2026-09-24T16:53Z (from `date -u`), before any product or test byte changed (worktree at `64b004d7`, `git status --porcelain` empty). Later sections were added as the work ran.*

## 1 · Failure modes, enumerated before the code

The model's edge (`statespec/model.py:329-340`): guard `base is reopened_for_correction and prior_terminal is not None and obligations_met and not live_notice and not stale_pending and (prior_terminal not in TERMINALS or overlay not live)`; effect `base = prior_terminal, prior_terminal = None`, every other axis kept; word `card.reterminalized` (REFINEMENT). Canon's row (ARCHITECTURE.md:1443): "the correction completes: every correction-notice terminal + confession-ordering guard satisfied → the card re-terminalizes to the state it reopened from, sealed `card.reterminalized{from_correction}`"; X-11 (ARCHITECTURE.md:1519-1525): each `card.reterminalized` requires the per-card proof export verifier-valid before the terminal commits.

One fact shapes most of the list: **the model's guard is already true the instant a card is reopened** (every slot ended served or discharged at the terminal, nothing in flight; `test_statespec::test_pending_proof_reopens_merged_does_not` walks `reopen_for_correction → reterminalize` directly). So a performer that asked only the model would bounce every reopened card straight back before anyone confessed anything.

- **F1 — the return performed while the correction's notice is live or unsent.**
  - F1a (unsent): the card returns on the first beat after the reopen, before a confession exists — the model guard alone permits it (above).
  - F1b (unsent, subtler): a confession served BEFORE the reopen (an active-time confession, door 4471 P7's shape) is read as "the correction served", so the card returns without the reopened stretch's own confession ever flying.
  - F1c (live): the confession approved, dispatching or active — the return must wait for its honest end (notice_resolved or expired).
- **F2 — a return on a card that was never reopened.** A `resolved` (or any) card with a served confession in its history is "returned" — base rewritten, a `card.reterminalized` with no `card.reopened` before it.
- **F3 — a return that overwrites axes the effect does not move.** `resolve`, `protect`, `overlay` or `implicated_refs` written with anything but the value read under the lock (0003's I3 would then refuse a return to `resolved`, or a terminal would carry a default track); `prior_terminal` left set (I7 refuses) or the base chosen by anything but `prior_terminal`.
- **F4 — a return racing a second confession or a second correction on the same card.**
  - F4a: a second confession approved between the organ's selection and its write (the export and verify take seconds): the card returns over a notice in flight — I5 broken, a live notice on a terminal.
  - F4b: a second correction sealed but not yet confessed when the card returns: its confession must then be refused by name and route to a fresh reopen, never seat a slot or fly on the terminal card.
- **F5 — the word without the move, or the move without the word.** `card.reterminalized` staged and the card still reopened (or refused later by a CHECK), or the base moved and no word — the store and the chain disagree.
- **F6 — a return that hides the correction's own human record.** The return's seal claims the correcting human as its actor (a machine act dressed as a person's), or names nothing a reader can tie back to the correction (`correction.issued`, sealed by the named human) — or the fold quarantines the word (a human-act literal with a machine actor).
- **F7 — the proof gate receiving the word out of order.**
  - F7a: the return committed over an export that did not verify GREEN, or naming a checkpoint that does not verify against the pin (X-11 skipped).
  - F7b: the word lands in the chain before the acts it returns from (the reopen, the confession's end) — the chain must read `card.reopened` … `notice.resolved` … `card.reterminalized`.
  - F7c: a return to `resolved_pending_proof` sealed `card.proof_finalized` in the same beat over a checkpoint that does not cover the `card.reterminalized` just staged.
- **F8 — a refusal sentence carrying a caller's value.** A hold or refusal echoing the correction's or the reopen's human reason, or any operator text, into the beat's output.

### Where each is to be witnessed (planned before the code)

- F1a, F1c, F3 (on `resolved`), F5, F6, F7b: the end-to-end journey in `test_living_loop` (report → … → `resolved` → reopen → correction → confession on the wire → resolved by a named human → the beat returns the card → the route's export verified by the standalone verifier in its own process, the order read from the verified bytes).
- F1b: a small witness in `test_terminal_organ` (a served confession older than the reopen does not return the card; one served after it does).
- F4a: a small witness in `test_terminal_organ` (a second confession approved inside the export window holds the card at `guard`).
- F7a: a small witness in `test_terminal_organ` (a flipped byte holds the reopened card at `timestamp`; nothing staged).
- F2: the SQL selects only `reopened_for_correction`, and the engine's `expect_base` and model guard refuse anything else; whether a separate witness is owed is decided by sabotage (a σ that no test reddens is reported, not decorated).
- F4b: U11h's existing off-span refusal of the confession (C1c above C1a, C1b under the lock) is the behaviour after a return; argued, and named if not driven.
- F7c: by construction (the returns run after the pending leg's selection), argued, and named if not driven.
- F8: the performer has no caller input; the hold names only the card id, the layer and the action.

---

## 0 · Result

- **Base.** `64b004d749ec5965f425fcf8195988cd8a6dcd29`. I verified it after `git fetch`: `git rev-parse origin/claude/r1-engine-unit-4513` = `64b004d7…`.
  - R-1 has since landed on `main` as `1ff71846`, with the same patch-id (`abde9ef333c7…`).
  - `origin/main` was at `2a52b6a9` when I checked. `git diff --quiet 64b004d7 origin/main --` over my three files gives rc 0, so all three are byte-identical on `main`.
- **Branch and commit.** Branch `claude/u11i-reterminalize-4523`, worktree `~/Work/.libration-platform-worktrees/u11i-4523`. One commit, `672b6e055936b6a93f2110d6d8f0547de672a72d`, pushed.
  - `git ls-remote origin refs/heads/claude/u11i-reterminalize-4523` → `672b6e055936b6a93f2110d6d8f0547de672a72d	refs/heads/claude/u11i-reterminalize-4523`.
  - No pull request.
- **In one paragraph.** The terminal organ (`worker.py::_terminal`) now returns a reopened card to the base it left once its correction has completed. It does this as the engine's fifth mover:
  - it calls `commit_action(…, "reterminalize", …, expect_base="reopened_for_correction")`;
  - it uses the same export, the same GREEN verdict and the same checkpoint check as `seal_proof`;
  - it seals `card.reterminalized{from_correction, prior_terminal, checkpoint_id, export_sha256}` as `system_job`/`worker.terminal`.
  - "Completed" is a store fact the statespec cannot supply. A confession tied to a sealed correction must have its honest end (`notice.resolved` or `notice.expired`) sealed AFTER the card's latest `card.reopened` (`_corrected`).
  - There is no model word, no migration and no engine change. The explorer's counts are unchanged.

## 2 · Who performs the return, and why

**The worker's beat (the terminal organ), not a console act.** The sources:
- **The model.** Its `reterminalize` source reads *"the correction completes → the card re-terminalizes to the state it reopened from"* (`model.py:331-335`). That is a condition with no actor, the same shape as `seal_proof`, which the organ already performs.
- **Canon's row.** ARCHITECTURE.md:1443 reads *"every correction-notice terminal + confession-ordering guard satisfied → the card re-terminalizes …, sealed `card.reterminalized{from_correction}`"*.
- **X-11.** ARCHITECTURE.md:1519-1525 makes *"each `card.reterminalized`"* a commit that needs the export verifier-valid first. The signer and the pinned authority that gate needs live only in the organ.
- **Door 4471 A4** says the same: *"through the X-11 proof gate, which is U11e's organ"*.

**When: the beat after the confession's honest end is sealed.** The statespec's guard is true the instant a card is reopened, so the organ reads the chain to know that the correction has actually been served. That end is either:
- a named human's `resolve` of the confession notice; or
- the sweeper's `expire` on the clock a human set.

**`reopen_verdict_error` is not required by `reterminalize`'s guard, and I did not build it.**
- The guard reads `base`, `prior_terminal`, `obligations_met`, `live_notice`, `stale_pending` and `overlay`. None of these is the verdict-error edge.
- Because the organ returns only a card with a served confession, a reopen that has no confession never auto-returns. That is G-4's reporter-facing branch (no dispatched audience). Such a card stays `reopened_for_correction` until the founder's Monday decision builds that branch. So the beat can never pre-empt a human's verdict-error choice.

## 3 · The mover's contract (short code)

`packages/spine/worker.py` at `672b6e05`:

```python
def _corrected(conn, *, tenant_id) -> dict[card_id, [correction_event_id, ...]]      # :1245
    SELECT c.card_id, n.correction_event_id FROM spine.cards c
      JOIN spine.notices n ON n.tenant_id = %s AND n.card_id = c.card_id
           AND n.harm_correction AND n.correction_event_id IS NOT NULL
      JOIN spine.events e ON e.tenant_id = %s AND e.card_id = c.card_id
           AND e.literal IN ('notice.resolved','notice.expired')
           AND e.payload->>'notice_id' = n.notice_id::text
     WHERE c.tenant_id = %s AND c.base = 'reopened_for_correction'
       AND e.seq > (SELECT max(r.seq) FROM spine.events r
                    WHERE r.tenant_id = %s AND r.card_id = c.card_id
                      AND r.literal = 'card.reopened')

_terminal(...):                                                                      # :1297
    pending   = [the resolve_pending_proof leg, unchanged]
    returning = _corrected(conn, tenant_id)                                          # :1389
    if not pending and not returning: return {"resolved": 0, "held": held}
    verdict   = verify_export(export of the tenant)            # one export, one GREEN verdict for both
    moves = [(c, "seal_proof", {}, expect pending/verified) for c in pending]
          + [(c, "reterminalize",
              {"from_correction": ids, "prior_terminal": card.prior_terminal},
              expect_base="reopened_for_correction") for c, ids in returning]        # :1405
    for each move: verdict not ok  -> held at the verdict's layer
                   commit_action(conn, t, c, action,
                                 lambda card: {**words(card),
                                               "checkpoint_id": _checkpoint_over(...),
                                               "export_sha256": ..., _actor worker.terminal},
                                 **expect)
                   ActionRefused -> held {"layer": "guard", "detail": action}
                   _Unsealable   -> held {"layer": "seal", ...}
    out = {"resolved": n, "held": held} (+ "returned": n only when > 0)              # :1449
    if resolved or returned: _seal(...)      # fold and anchor the new words this beat
```

- **The engine is unchanged.** `commit_action` locks the card, reads every axis and asks the statespec's own `reterminalize` guard of it.
  - The effect it writes is `base = prior_terminal`, `prior_terminal = NULL`, with `resolve`, `protect`, `overlay` and `implicated_refs` written back as read, in one statement.
  - It stages the word, and it names the checkpoint only after the guard passes.
- **Ordering.** The returns come AFTER the pending leg's selection. So a card returned to `resolved_pending_proof` seals its proof on the next beat, over a checkpoint that already covers its `card.reterminalized`.
- **The one output change.** `out["terminal"]` gains a `"returned"` key only when it is non-zero, as `"unverified"` already did. Every existing exact-equality assertion on the organ's output still holds.

## 4 · Witnesses: red first, then green

**The primary verdict (end to end).** `test_living_loop::test_a_REOPENED_card_RETURNS_once_its_CONFESSION_is_SERVED_and_a_SKEPTIC_VERIFIES_both_words`. The journey:
1. D-7's walk to `resolved`, over the terminal organ.
2. `POST /cards/{id}/reopen`, then `POST /cards/{id}/corrections` naming one resident.
3. A beat WITH the authority. It gives exactly `{"resolved": 0, "held": []}` and the card stays reopened (F1a).
4. `POST /cards/{id}/confessions`, then a beat that puts it on the wire. The card is still reopened, and the output is exactly `{"resolved": 0, "held": []}` (F1c).
5. `POST /notices/{id}/resolve` by the named human, then a beat: `{"resolved": 0, "held": [], "returned": 1}`.
6. The card row reads `('resolved', 'verified_resolved', 'protect_complete', 'none', None)` (F3).
7. There is one `card.reterminalized`, carrying `from_correction == [the correction.issued event id]` and `prior_terminal == 'resolved'` (F5, F6).
8. The next beat does not re-read the card as returning.
9. The route's export is verified by the standalone verifier in its own process, with the CA and head pinned: GREEN and "head pinned and reached".
10. The verified chain on this card reads, in order: `card.proof_finalized` → `card.reopened` → `correction.issued` → `notice.approved` → `notice.dispatched` → `notice.resolved` → `card.reterminalized` (F7b).
11. The actors are `card.reopened` (human, dean-rivera), `correction.issued` (human, dean-rivera) and `card.reterminalized` (system_job, worker.terminal). The verified payload's `from_correction` equals the correction id (F6).

D-7's own walk was MOVED WHOLE into helpers (`_authority`, `_tuple_of`, `_to_the_gate`, `_one_authority`, `_skeptic`), and the D-7 test calls them.
- Of its 70 removed lines, 66 reappear verbatim among the added lines.
- The other 4 are the renamed `tuple_of`, the report text passed as a parameter, and `events = sorted(…)` becoming `return sorted(…)`.
- No assertion was dropped, and the D-7 test is green.

**The smaller witnesses (`test_terminal_organ`)**, each the only witness of the failure mode it is named for (the sabotages in §5 show which σ each is the only one to catch):
- `test_a_CONFESSION_served_BEFORE_the_REOPEN_does_not_RETURN_the_card` (F1b).
- `test_a_SECOND_CONFESSION_approved_in_the_EXPORT_WINDOW_holds_at_guard` (F4a, and F8: the hold is exactly `{card_id, "guard", "reterminalize"}`, and the humans' mark `zq4523mark` is absent from the beat's output).
- `test_a_FLIPPED_BYTE_holds_a_RETURNING_card_and_stages_NO_WORD` (F7a).
- `test_a_card_reopened_at_PENDING_PROOF_returns_THERE_then_SEALS_after` (F7c, and the return to a base other than `resolved`).

**Red first.** All five witnesses, run on the final test bytes with the cure reverted (`git checkout 64b004d7 -- packages/spine/worker.py`, run, then `git checkout HEAD -- packages/spine/worker.py`; porcelain 0 afterwards):

```
test_living_loop  …test_a_REOPENED_card_RETURNS…   Ran 1 test in 22.178s   FAILED (failures=1)
  AssertionError: {'resolved': 0, 'held': []} != {'resolved': 0, 'held': [], 'returned': 1}
test_terminal_organ (the four)                      Ran 4 tests in 18.372s   FAILED (failures=3, errors=1)
  FAIL  …CONFESSION_served_BEFORE_the_REOPEN…   AssertionError: {'resolved': 0, 'held': []} != {'resolved': 0, 'held': [], 'returned': 1}
  FAIL  …SECOND_CONFESSION…EXPORT_WINDOW…        AssertionError: {'res[15 chars]d': []} != {'res[15 chars]d': [{'card_id': '2fe367c3-…', …}]}
  FAIL  …PENDING_PROOF_returns_THERE…            AssertionError: {'resolved': 0, 'held': []} != {'resolved': 0, 'held': [], 'returned': 1}
  ERROR …FLIPPED_BYTE_holds_a_RETURNING…         ValueError: not enough values to unpack (expected 1, got 0)
```

- The journey is red at the return itself. Every step before it (reopen, correction, F1a, confession on the wire, F1c, the human's resolve) is green on the base.
- The same witnesses were also red before any product byte was written. That was the first run, with the three organ tests then existing: `Ran 3 tests in 19.702s` · `FAILED (failures=2, errors=1)`, and the journey `Ran 2 tests in 23.890s` · `FAILED (failures=1)`, with D-7 green in the same run.

**Green, the final run on the pushed bytes** (`672b6e05`). One module per process, `SPINE_TEST_WORKER=4523 PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v`; 0 logs carry `skipped '`:

```
test_tenancy_guard | Ran 11 tests in 21.646s | OK
test_suite_integrity | Ran 6 tests in 29.171s | OK
test_statespec | Ran 33 tests in 3.407s | OK
test_route | Ran 30 tests in 57.279s | OK
test_terminal_organ | Ran 14 tests in 24.263s | OK
test_correction | Ran 7 tests in 19.269s | OK
test_confession | Ran 53 tests in 28.288s | OK
test_console_holds | Ran 27 tests in 24.869s | OK
test_lifecycle | Ran 35 tests in 24.034s | OK
test_human_act_actor | Ran 10 tests in 20.178s | OK
test_worker_seams | Ran 13 tests in 22.635s | OK
test_stale_clock | Ran 23 tests in 20.869s | OK
test_triage_exits | Ran 36 tests in 19.233s | OK
test_console_reject | Ran 14 tests in 21.948s | OK
test_health_seam | Ran 31 tests in 21.259s | OK
test_paging | Ran 12 tests in 17.610s | OK
test_workorder | Ran 75 tests in 22.919s | OK
test_reason_visible | Ran 22 tests in 40.603s | OK
test_model_routing | Ran 17 tests in 40.608s | OK
test_prompts | Ran 42 tests in 40.973s | OK
test_pipeline | Ran 83 tests in 73.325s | OK
test_notice_templates | Ran 47 tests in 121.966s | OK
test_walking_skeleton | Ran 5 tests in 20.532s | OK
test_walk_join | Ran 1 test in 18.553s | OK
test_full_loop_rehearsal | Ran 1 test in 22.571s | OK
test_living_loop | Ran 20 tests in 36.861s | OK
```

- **Why this set.** The brief's named modules (the `test_correction*` glob matches only `test_correction`, and `test_confession*` only `test_confession`), plus the SQL pair (`test_tenancy_guard`, `test_suite_integrity`). Then every test module that imports `packages.spine.worker`, by `grep`: `test_triage_exits`, `test_console_reject`, `test_health_seam`, `test_paging`, `test_workorder`, `test_reason_visible`, `test_model_routing`, `test_prompts`, `test_pipeline`, `test_notice_templates`, `test_stale_clock`, `test_worker_seams`, `test_lifecycle`. Then the engine's and model's own modules (`test_route`, `test_statespec`) and `test_human_act_actor`.
- **The two new-test totals.** `test_terminal_organ` went 10 → 14 and `test_living_loop` 19 → 20.
- **An earlier full run.** The same 26 modules ran on the uncommitted cure before the F7c witness existed, and all were green (`test_terminal_organ` then `Ran 13 tests in 25.535s` · `OK`).
- **Container.** `spine-intake-test-pg-4523`: `docker ps -a --filter name=spine-intake-test-pg-4523` lists 0 after the run. `db_util.stop_db` removes it after each module, and a final `docker rm -f -v` returned rc 0.

## 5 · Sabotages: one hunk each, each red, then reverted

- **How they ran.** `scratchpad/4523/sabotage.py` applied each exact single-match replacement to the committed tree. Each diff is kept in `scratchpad/4523/logs/sab/<name>/diff.patch`.
- **What ran on each.** `test_terminal_organ` and `test_living_loop`, one per process, then `git checkout -- <path>`. The tracked porcelain was 0 lines after all 10.

| σ | Failure mode | One-hunk change | test_terminal_organ | test_living_loop | First red |
|---|---|---|---|---|---|
| S1 | F1b | `e.seq > (SELECT max(r.seq)…` → `e.seq > (SELECT 0 * max(r.seq)…` (the "since the reopen" clause bypassed) | `Ran 14 tests in 21.551s` · `FAILED (failures=1)` | `Ran 20 tests in 35.406s` · `OK` | `…CONFESSION_served_BEFORE_the_REOPEN…`: `{'resolved': 0, 'held': [], 'returned': 1} != {'resolved': 0, 'held': []}` |
| S2 | F1c | the served literals plus `'notice.dispatched'` (a confession in flight counts) | `Ran 14 tests in 22.219s` · `OK` | `Ran 20 tests in 34.573s` · `FAILED (failures=2)` | the journey at F1c: `{'res…d': [{'card_id': '47e8d1be-…', …}]} != {'res…d': []}`. The second red, D-7, is a CASCADE: my journey's failure left its reopened card with a live confession, which then held D-7's exact output. |
| S3 | F4a (**the guard bypassed**) | `_guard_and_effect`: `if act.guard(before)` → `if (act.guard(before) or action_name == "reterminalize")` | `Ran 14 tests in 22.333s` · `FAILED (failures=1)` | `Ran 20 tests in 35.107s` · `OK` | `…SECOND_CONFESSION…`: `{'res…d': [], 'returned': 1} != {'res…d': [{'card_id': …}]}` |
| S4 | F5 (**the word unsealed**) | the return's expectations plus `"rides": "card.reterminalized"` (the move lands, nothing is staged) | `Ran 14 tests in 23.586s` · `FAILED (errors=2)` | `Ran 20 tests in 35.969s` · `FAILED (errors=1)` | `ValueError: not enough values to unpack (expected 1, got 0)` (no word) |
| S5 | F3 (**the axis overwritten**) | the engine's `_write`: `after.overlay.value` → `"handoff_confirmed"` for `reterminalize` | `Ran 14 tests in 23.918s` · `OK` | `Ran 20 tests in 33.593s` · `FAILED (failures=1)` | `('resolved', …, 'handoff_confirmed', None) != ('resolved', …, 'none', None)` |
| S6 | F7a | `if not verdict.ok:` → `if not verdict.ok and action != "reterminalize":` (the proof gate skipped) | `Ran 14 tests in 21.900s` · `FAILED (errors=1)` | `Ran 20 tests in 39.842s` · `OK` | `…FLIPPED_BYTE_holds_a_RETURNING…`: `ValueError: not enough values to unpack` (no hold; it returned over RED) |
| S7 | F6 | `"from_correction": ids` → `[]` | `Ran 14 tests in 22.132s` · `FAILED (failures=1)` | `Ran 20 tests in 40.784s` · `FAILED (failures=1)` | `Lists differ: [] != ['4f4fdab1-…']` |
| S8 | F6 | the return's `_actor` → `{"type": "human", "ref": "dean-rivera"}` | `Ran 14 tests in 23.532s` · `OK` | `Ran 20 tests in 40.841s` · `FAILED (failures=1)` | `('card.reterminalized', 'system_job', 'worker.terminal') not found in {… ('card.reterminalized', 'human', 'dean-rivera') …}` |
| S9 | F2 | `WHERE c.tenant_id = %s AND c.base = 'reopened_for_correction'` → `WHERE c.tenant_id = %s` | `Ran 14 tests in 22.205s` · `FAILED (failures=1)` | `Ran 20 tests in 40.351s` · `FAILED (failures=2)` | a returned card is re-read as returning and held at `guard` every beat: `{'res…d': [{'card_id': …}]} != {'res…d': []}` (F7c, the journey's post-return beat, and D-7's exact output). |
| S10 | F7c | `"prior_terminal": card.prior_terminal.value` → `"resolved"` | `Ran 14 tests in 22.169s` · `FAILED (failures=1)` | `Ran 20 tests in 40.976s` · `OK` | `'resolved' != 'resolved_pending_proof'` |

- **What the table shows.** Every σ reddens at least one witness.
  - S1, S3, S6 and S10 are caught ONLY by their small witness; the end-to-end journey stays green on them. Those four witnesses therefore have signal by §1 of the testing doctrine.
  - S2, S5 and S8 are caught only by the journey.
  - S4, S7 and S9 are caught by both.
- **F2 needs no witness of its own.** A card never reopened has no `card.reopened`, so `max(r.seq)` is NULL and the comparison excludes it. And the engine's `expect_base` refuses anything else. S9 shows the base filter's real job: not re-reading a card already returned.

## 6 · The failure modes, closed or named

| Mode | Status |
|---|---|
| F1a | Cured and witnessed (the journey; S2's family). |
| F1b | Cured, and witnessed by the organ test (S1). |
| F1c | Cured and witnessed (the journey, S2). The statespec guard is a second wall behind it (S3). |
| F2 | Cured (base filter, engine `expect_base`, model guard). Witnessed as "a returned card is not re-read" (S9). |
| F3 | Cured by the engine's write-back. Witnessed by the journey's row read (S5). |
| F4a | Cured and witnessed (S3). |
| F4b | **Not driven.** A correction sealed but not yet confessed does not hold the return. Its confession is then refused by U11h's off-span refusal (C1c above C1a, so nothing is minted; C1b under the lock) and routes to a fresh reopen. That is existing behaviour, argued here, not witnessed by me. |
| F5 | Cured (the engine's one transaction). Witnessed (S4). |
| F6 | Cured and witnessed (S7, S8). `card.reterminalized` is not in `fold.HUMAN_ACT_LITERALS`, so a machine actor folds faithfully. |
| F7a | Cured and witnessed (S6). |
| F7b | Witnessed by the journey's verified order. |
| F7c | Cured by the ordering, and witnessed (S10 for the base named in the word; the chain order is asserted in the same test). A σ that moves the returns ahead of the pending selection is multi-hunk and was not run. |
| F8 | The performer has no caller input. The hold is `{card_id, layer, action}`. Asserted in the F4a witness (mark absent). No σ was run: there is no caller value to echo. |

## 7 · The explorer (verbatim)

```
statespec: 7144 reachable states · 29492 transitions · 45 actions (0 never fired)
statespec: GREEN — every reachable state lawful, every diamond commutes
```

`git diff --quiet 64b004d7 -- packages/spine/statespec` → rc 0, so the model is untouched.

## 8 · Files: +/−, and blob sha256 (first 16 hex) at `672b6e05`

| File | + | − | sha256 |
|---|---|---|---|
| packages/spine/worker.py | 97 | 13 | 45e65a53e3ad3a57 |
| packages/spine/tests/test_living_loop.py | 241 | 70 | b292b08d8cabfabd |
| packages/spine/tests/test_terminal_organ.py | 222 | 0 | e0db0ad716192fa9 |

- **Totals.** `git diff --stat 64b004d7..HEAD` → `3 files changed, 560 insertions(+), 83 deletions(-)`, and `--name-status` shows 3 `M`. No file was added or removed.
- **The 83 deletions.** 70 are D-7's walk moved into helpers (§4). 13 are in `worker.py`:
  - the `seal_proof` block generalised into the `moves` loop;
  - the `pending[0]` export argument;
  - the `out`/`_seal` tail.
- **What was not touched.** No migration, no sealed-set file, nothing under `statespec/`, `route/apply.py` or `evals/`. No root canon file.
- **The founder's marks.** `git diff 64b004d7 | grep '^-' | grep -v '^---' | grep -c '[⌁⚑]'` = 0, and the same on `+` lines = 0.
- **Fixtures.** Fictional only: the seeded seat `dean-rivera`, the existing `loop-okafor` and `+15550152`. No new number and no email address.

**`python3 evals/check_landing.py --base 64b004d7 --head HEAD`** (verbatim):

```
check_landing: base 64b004d7  head HEAD  1 commit(s)  3 path(s)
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

`git status --porcelain` in the worktree is 0 lines.

## 9 · Beyond the brief (each forced by the unit, and named)

- **D-7's walk moved into five test helpers**, so the journey walks the same card the same way instead of copying about 70 lines. Every assertion was kept, and D-7 is green.
- **A fourth small witness (F7c, the pending-proof return)** beyond the three I planned. It is the only witness of S10.
- **The organ's output gains `"returned"`,** but only when it is non-zero.

## 10 · Not done, and why

- **Canon's confession-ordering reach clause is not read.** Canon asks that each harmed person be reached gateway-accepted-or-better, or the last inch be accepted by a name (ARCHITECTURE.md:1125). The return reads the confession's honest end instead: a named human's resolve, or the human-set clock's expiry.
  - It is a named `ponytail:` ceiling in `_corrected`, with the upgrade: add `confession_reach` and the open `restore_reach_tasks` to the read.
  - A card can therefore return while a harmed person's last-inch task is still open. The task stays open and visible; nothing is lost. It is still weaker than canon's letter, and is said so plainly.
- **The served-confession read runs before the engine's lock.** A second `ponytail:` in `_corrected` names this.
  - It is safe because the read is monotone while the card stays reopened, and only this organ ends a reopened stretch. That rests on the one-worker-per-campus premise door 4522's A1 already names as unestablished.
  - The upgrade: re-read it under the card lock (a caller transaction around `commit_action`) if a second performer or worker process appears.
- **G-4's reporter-facing branch and `reopen_verdict_error` are not built** (out of scope). A reopened card with no confession, for example a wrong not-campus verdict with no dispatched audience, stays reopened until they exist.
- **A correction sealed while reopened but not yet confessed does not hold the return** (F4b). Its confession is refused off-span and routes to a fresh reopen. Not driven by me.
- **Returns to `closed_unverified` and `closed_not_campus` are not driven end to end.** The base is the model's effect written by the engine (R-1's witnesses). The overlay clause (a live overlay holds a return to a terminal but not to pending proof) is the model's guard asked by the engine, and was not driven at the organ.
- **No console surface.** The `event:card.reterminalized` lexicon entry stays `null` (`web/src/console/lexicon.ts:164`, the A35 sheet), and nothing shows a returned card's hold. Both are for the founder's sheet.

## 11 · Problems outside the unit, for the orchestrator

- **A test-isolation cascade in `test_living_loop`.** Every test shares tenant T1, and the organ's export covers the whole tenant. When my journey fails midway (S2), its reopened card with a live confession stays on the campus and holds D-7's exact-output assertion. The same was true before this unit for any card left at the gate. It is a fixture property, not a product defect. Advisory: give each ending its own tenant if this recurs.
- **`_corrected` joins `spine.events` on `payload->>'notice_id'`.** There is no index on that expression. It is fine at T0, but a campus with a long chain pays a scan per beat, and only when reopened cards exist (the filter on `c.base` runs first). This is not marked in code as a ceiling; I name it here.
- **Door 4522's A1 premise, two processes on one campus, now covers a third leg.** A second worker process could return a card between another's selection and its lock only if a human also re-reopened it in that window. The model guard would then pass with no confession. It is the same premise and needs the same cure.

## 12 · Revert

`git revert 672b6e055936b6a93f2110d6d8f0547de672a72d`, on whatever branch it lands. It is one commit with no migration. The revert also restores D-7's inline walk.

## Walls kept

- **Paths.** I opened no `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*` or `.env`. Every `git grep` excluded them.
- **Writes and network.** I wrote only in the worktree and in `scratchpad/4523/` (plus this report). The only network calls were `git fetch` and the push.
- **Agents and CI.** I spawned no agents. I did not run the oracle, `land.sh` or `boot.sh`, opened no pull request and did not touch `main`.

Cost: this worker only, about 0.44 M tokens.

---

## §9 · The cure (door 4525)

*§9.1 was written at 2026-09-24T20:36Z (from `date -u`), before any cure byte changed. The worktree was at `672b6e05` with porcelain 0. Door 4525's report (`scratchpad/doors/u11i-reterminalize-DOOR-4525.md`, sha256 `45eaf23f9b768928…`) was read whole. The rest of §9 was added as the work ran.*

### 9.1 · Failure modes of the cure, enumerated before the code

The return's rule becomes canon's, which the door quotes: *"every correction-notice terminal + confession-ordering guard satisfied"* (ARCHITECTURE.md:1443). The confession-ordering guard's terminal condition is *"each harmed recipient's correction reaches gateway-accepted-or-better, OR … a named human who accepts the last-inch task"* (:1125-1130).

- **C1 — B1, an unreached harmed person, their last-inch task open.** The confession ended (a named human resolved it), but a harmed person has no rung at gateway-accepted-or-better and their `restore_reach_tasks` row is still open (`resolved_at IS NULL`). The return must hold.
- **C2 — B1 by the sweeper.** The same shape, where the confession's honest end is `notice.expired` (the lifecycle organ on the human-set clock), in the very beat that ends it.
- **C3 — never sent.** A harmed person's only row was withdrawn unsent at the confession's end (`endpoint_suppressed`, detail carrying `": never sent"`). `restore_reach.py`'s `_ENDING_MARKS` reads that as obligation-ended, so NO last-inch task exists.
  - What that person is promised is the founder's question (ruling 100 of 2026-09-25: a promise to a person is never presumed).
  - The cure decides nothing about it. It HOLDS the return with a reason an operator can read on the card's read, and it neither passes the person over silently nor spins the hold as something else.
- **C4 — B2, a harm correction sealed after the latest reopen and never confessed.** Or one whose confession never reached its honest end since the reopen. The return must hold whatever other confession was served, and its sealed word must never name only the corrections that happened to finish.
- **C5 — the reach closes only by a name.** A person's reach closes when they are reached, or when EVERY last-inch task for them on that notice is resolved (0095's `restore_reach_resolved_together` CHECK makes `resolved_at` imply a non-blank `resolved_by`). A cure that treated an open task as closed, or a resolved one as open (a deadlock), fails.
- **C6 — the grain is the person, not the row.** A person reached on one channel and failed on another is reached (`confession_reach`'s `_outcome_of`: any reached channel wins).
- **C7 — a harmed set the record cannot read.** No approval, or no snapshot bound to it, or an empty sealed harmed set. That must HOLD, never pass: *"an EMPTY confession … as a complete one"* is `confession_reach`'s own named failure.
- **C8 — the hold reason leaks a person or a caller's words.** The card's read carries ids, counts and machine words only, the holds read's own law (*"NO PERSON-DATA CROSSES THIS READ"*): no `member_ref`, no reason text.
- **C9 — A3, the return leg's count hidden at zero.** `"returned"` must be reported at 0 exactly as `"resolved"` is, on every path, the early return included.
- **C10 — A4, the return's checkpoint unwitnessed.** A return whose payload lost `checkpoint_id` must redden a witness.
- **C11 — A5, the join on `payload->>'notice_id'` unindexed.** A migration must follow the tree's conventions (numbering, self-record, the corpus laws in `test_migrations`), or I stop and say so.
- **C12 — a hold read that disagrees with the organ.** The organ and the card's read must be ONE function, so the screen never says "held" while the organ returns, or the reverse (`console/holds.py`'s own *"a second copy of a state machine"* law).
- **C13 — the first commit's F1a/F1b/F4a/F7a/F7c laws regress** under the stronger rule.

**Where each is witnessed (planned):**
- C1, C4, C5, C9, C10 and C12 (through the route): the end-to-end journey in `test_living_loop`, re-shaped into the door's two driven cases.
  - The harmed resident's wire refuses. The confession ends. The card HOLDS, with its reason on `GET /cards/{id}/holds`.
  - A named human resolves the last-inch task. A second correction is sealed. The card HOLDS again, with the second reason.
  - The second confession flies and ends. The card returns, naming BOTH corrections, and the standalone verifier reads the chain GREEN.
- C2 and C3: an organ witness driven by the sweeper's own expiry through a real beat (the never-sent shape).
- C7: an organ witness (a harmed set the record cannot read).
- C13: the existing four organ witnesses, their fixtures upgraded to readable, reached harmed sets.
- The door's drives of `closed_unverified` and `closed_not_campus`: an organ drive.
- C6 and C8: argued from the reused `confession_reach` and asserted by the models' shapes. A σ decides whether either needs a witness of its own.
- C11: `test_migrations` and the tenancy pair.

### 9.2 · Result

- **The cure is one NEW commit**, `99bdd4c593d214809ae8ba256a534f905b99a543`, whose parent is `672b6e05`. Nothing was amended or force-pushed.
  - The push was `672b6e05..99bdd4c5  claude/u11i-reterminalize-4523 -> claude/u11i-reterminalize-4523`.
  - `git ls-remote origin refs/heads/claude/u11i-reterminalize-4523` → `99bdd4c593d214809ae8ba256a534f905b99a543	refs/heads/claude/u11i-reterminalize-4523`.
  - No pull request. The branch stays on its base `64b004d7`, for the hand to cherry-pick.
- **B1 and B2 are cured.** The return now holds on each of these:
  - an unreached harmed person whose last inch no named human has resolved;
  - a person withdrawn unsent (`never_sent`);
  - a harmed set the record cannot read;
  - any harm correction sealed since the latest reopen that has no confession served since it.

  The organ and the card's own read decide with ONE function.
- **A3 is cured:** `returned` is always reported. **A4:** the return's checkpoint is asserted. **A5:** an expression index, as migration 0125, with a provisional number. **A2:** the journey now sorts after D-7, and its cascade is gone. **A1** is unchanged, and is recorded by the hand.

### 9.3 · The rule, who reads it, and where an operator reads it

**`notify/correction.py::correction_holds(conn, tenant_id, card_id) -> (corrections, holds)`.** The card returns exactly when `holds == []`.

```python
reopened = max(seq) of card.reopened on this card            # none yet -> hold 'reopen_not_sealed'
ended    = confession notices (harm_correction, correction_event_id set)
           whose notice.resolved | notice.expired is sealed at seq > reopened
named    = correction.issued on this card at seq > reopened with harmed_recipients non-empty
holds    = [awaiting_confession(k, latest confession of k, len(harmed)) for k in named if k not in ended's corrections]
         + [awaiting_confession(None, None, 0)]  if nothing ended and nothing named
         + for each ended confession n: _reach_holds(n)
_reach_holds(n): harmed = confession_reach(n)["harmed"]      # the approval's sealed set; error or {} -> 'reach_unreadable'
                 for each harmed person not 'reached':
                     some restore_reach_task (n, person) resolved   -> closed   (a named human's; 0095's CHECK)
                     else a task exists (all open)                   -> 'last_inch_open'
                     else a row withdrawn with an _ENDING_MARKS mark -> 'never_sent'
                     else                                            -> 'unreached'
                 counted per reason: {correction_event_id, notice_id, reason, people} — never a person
```

- **Who uses it.** The organ uses it in `worker.py::_corrected`: it selects reopened cards and keeps only those with no holds. Everything after that is the first commit's contract, unchanged: `commit_action(..., "reterminalize", expect_base="reopened_for_correction")`, the GREEN verdict, `_checkpoint_over`, and `card.reterminalized{from_correction, prior_terminal, checkpoint_id, export_sha256}` as `worker.terminal`. `from_correction` now names every correction whose confession ended in the stretch.
- **Where an operator reads the reason: the field.** It is `correction_holds` on `GET /api/console/cards/{id}/holds` (the API model `CardHolds`, `console/holds.py`).
  - Each entry is `{correction_event_id, notice_id, reason, people}`, with `reason` from `RETURN_HOLDS`: `reopen_not_sealed · awaiting_confession · last_inch_open · never_sent · unreached · reach_unreadable`.
  - It is empty unless the card is `reopened_for_correction`.
  - It carries ids, a machine word and a count, and never a person: the holds read's own law, asserted by the never-sent witness. The people with tasks are named, where a seat may act on them, on the gated `/escalations` read.
  - **The console's Holds panel (`web/src/console/Holds.tsx`) does not read this field yet.** See §9.10.

**Two engineering readings for the hand to record as presumed rulings. Canon does not say either, and I do not claim it does.**
- **(i) The bar is "resolved by a named human", which is stronger than canon's "accepts" the last-inch task** (ARCHITECTURE.md:1127). This tree records no acceptance, only 0095's resolve, and that CHECK makes `resolved_at` imply a non-blank `resolved_by`.
- **(ii) ANY resolved task for that person on that notice closes their reach, not EVERY task.**
  - Measured while driving the journey: after a named human resolves a person's task, the last-inch sweep re-opens a new task for the same person on the very next beat. `restore_reach.py::open_restore_reach_tasks`'s `ON CONFLICT … WHERE resolved_at IS NULL` guards only OPEN tasks, and the ended confession's `failed` row still derives as unreached.
  - My first cut read "every task resolved". It held the journey at B2 with `(c1, confession, 'last_inch_open', 1)` after the human's resolve, and would have held every such card forever.
  - Canon's own words carry the reading: *"the human accepting IS the terminal"*.

**The founder's question, plainly (for the digest).** A harmed person can have their confession row withdrawn unsent at the confession's end: the notice resolved or expired while their row was still `queued`. `restore_reach.py`'s `_ENDING_MARKS` then treats their obligation as ended, and no last-inch task opens.
- **What is that person promised?** A last-inch task, as for any other unreached harmed person? A fresh confession? Or nothing more?
- Ruling 100 says a promise to a person is never presumed, so the cure decides nothing. The return HOLDS on them, with `reason = "never_sent"` and `people = n` on the card's read.
- As built, nothing in the machine can clear that hold. Such a card stays `reopened_for_correction` until he rules, or until a later unit gives the person a way back onto the ladder. That is the conservative side, and it is said here, not hidden.

### 9.4 · The witnesses

**The primary verdict, renamed:** `test_living_loop::test_the_REOPENED_card_RETURNS_only_once_EVERY_CORRECTION_is_SERVED_and_its_HARMED_REACHED`. It replaces the first commit's `test_a_REOPENED_card_RETURNS_once_its_CONFESSION_is_SERVED_and_a_SKEPTIC_VERIFIES_both_words`, which is my own and was never landed.
- The name now sorts after D-7 (A2).
- Every one of the old test's assertions is kept, or made stronger, in the new one.
- It drives the door's two cases end to end:
  1. D-7's walk to `resolved`.
  2. Reopen, then correction #1 naming `loop-okafor`. A beat with the authority gives `{"resolved": 0, "returned": 0, "held": []}`, and the read gives `[(c1, None, 'awaiting_confession', 1)]` (F1a, C4).
  3. The confession is authorized. `FakeWire(refuse={EP[OKAFOR]})` makes it `failed`, and R6's task opens. The card is still waiting, and the read gives `[(c1, confession1, 'awaiting_confession', 1)]` (F1c).
  4. A named human resolves the confession. The next beat still gives `waiting`, and the read gives `[(c1, confession1, 'last_inch_open', 1)]` (**B1 / C1**).
  5. Correction #2 names `loop-tam`, and a named human resolves `loop-okafor`'s task through `POST /api/console/escalations/{id}/resolve`. The next beat gives `waiting`, and the read gives `[(c2, None, 'awaiting_confession', 1)]` (**B2 / C4, C5**).
  6. Confession #2 flies (`reaching.sent == [EP[TAM]]`) and is resolved. The next beat gives `{"resolved": 0, "returned": 1, "held": []}`.
  7. The row reads `('resolved','verified_resolved','protect_complete','none',None)`, and `from_correction == [c1, c2]`.
  8. The return's `checkpoint_id` is a checkpoint over this card (**A4**). The read is now `[]`, and one more beat gives `waiting`.
  9. The standalone verifier reads GREEN over the route's export. The verified chain on the card reads in order: `card.proof_finalized → card.reopened → correction.issued → notice.approved → notice.dispatched → restore_reach.opened → notice.resolved → correction.issued → restore_reach.resolved → notice.approved → notice.dispatched → notice.resolved → card.reterminalized`.
  10. The actors: `card.reopened`, `correction.issued` and `restore_reach.resolved` are human `dean-rivera`; `card.reterminalized` is `system_job`/`worker.terminal`. The verified `from_correction` is `[c1, c2]`.
- **`test_terminal_organ` has three new legs:**
  - `test_a_confession_whose_HARMED_SET_cannot_be_READ_holds_the_return` (C7) → `[(c, 'reach_unreadable', 0)]`.
  - `test_a_harmed_resident_NEVER_SENT_at_the_sweepers_EXPIRY_holds_the_return_IN_WORDS` (C2, C3). This is driven by the worker's own lifecycle organ:
    - `out["lifecycle"] == {"expired": 1}`;
    - the harmed row is `endpoint_suppressed` with `": never sent"` in its detail;
    - 0 tasks, and no return;
    - the read gives `[(c, 'never_sent', 1)]`, and the read's JSON carries neither the member ref nor the humans' reason mark.
  - `test_the_RETURNS_to_the_CLOSED_BASES_and_the_OVERLAY_clause` (the door's could-not-verify drive). It gives `{"resolved": 0, "returned": 3, "held": [{overlay card, guard, reterminalize}]}`:
    - `closed_unverified` is kept with resolve `closed_unverified`;
    - `closed_not_campus` is kept with resolve `in_progress`;
    - a live overlay holds the return to `closed_not_campus`;
    - a live overlay rides beneath the return to `resolved_pending_proof`.

    **This leg is green on the pre-cure bytes, except the A3 key.** The behaviour it drives existed from the first commit. It was asked for as a drive, and it is not presented as red-first. S3, S5 and S10 redden it.
- **The first commit's four organ witnesses** now carry readable, reached harmed sets (the fixture `_harmed`: a membership, and a harm_correction snapshot whose trace names it by reference with the `high_need` key). Their laws are unchanged.
- **A3 across modules:** every exact organ output gains `"returned": 0`. That is 11 places in `test_terminal_organ`, 2 in `test_worker_seams` (`test_the_BOOT_says_WHICH_authority_is_PINNED`) and 5 in `test_living_loop` (D-7's included). This asserts more, never less.

### 9.5 · Red first, verbatim

**The cure's product files reverted to `672b6e05`, over the final test bytes** (`git checkout 672b6e05 -- worker.py notify/correction.py console/holds.py`, run, then `git checkout HEAD -- …`; porcelain 0):

```
journey  FAIL test_the_REOPENED_card_RETURNS_only_once_…   AssertionError: {'resolved': 1, 'held': []} != {'resolved': 1, 'returned': 0, 'held': []}
         Ran 1 test in 26.559s · FAILED (failures=1)
organ    Ran 17 tests in 27.858s · FAILED (failures=11, errors=1)
  FAIL test_a_confession_whose_HARMED_SET_cannot_be_READ_holds_the_return            {'resolved': 0, 'held': [], 'returned': 1} != {'resolved': 0, 'returned': 0, 'held': []}
  FAIL test_a_harmed_resident_NEVER_SENT_at_the_sweepers_EXPIRY_holds_the_return_…   {'resolved': 0, 'held': [], 'returned': 1} != {'resolved': 0, 'returned': 0, 'held': []}
  ERROR test_a_FLIPPED_BYTE_holds_a_RETURNING_card_and_stages_NO_WORD                KeyError: 'returned'
  FAIL (9 more, each the A3 key: {'resolved': N, 'held': …} != {'resolved': N, 'returned': 0, 'held': …})
seams    FAIL test_the_BOOT_says_WHICH_authority_is_PINNED   {'resolved': 0, 'held': []} != {'resolved': 0, 'returned': 0, 'held': []}
         Ran 13 tests in 23.384s · FAILED (failures=1)
```

The unreadable and never-sent legs are red ON THE RETURN ITSELF (`'returned': 1`), which is B1's shape at the organ.

**The journey past the A3 key** (the `672b6e05` product with only the A3 hunk applied): `ERROR … line 2725 … KeyError: 'correction_holds'`. That is the card's read at F1a: no such field existed.
- The journey's B1 and B2 points, over the cured read with the organ's old reading restored, are shown by sabotages S11, S12 and S13 in §9.7.
- There, the journey is red at `{'resolved': 0, 'returned': 1, 'held': []} != {'resolved': 0, 'returned': 0, 'held': []}`, at the B1 point (S11) and at F1a/B2 (S12). S13 is red at the B2 read, `(c1, …, 'last_inch_open', 1)` after the human's resolve.

**Green on the cure** (the committed `99bdd4c5`): the journey `Ran 1 test in 27.456s` · `OK`, and `test_terminal_organ` `Ran 17 tests in 30.047s` · `OK`.

### 9.6 · Runs after the cure

All runs are one module per process, `SPINE_TEST_WORKER=4523 PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest -v`, with 0 logs carrying `skipped '`.

**E\* (the inventory INV-4507's §3b: 171 tests in 25 modules).**
- **Before** was run on `672b6e05`, exported by `git archive` into `scratchpad/4523/before-672b6e05`, with the walled paths excluded from the export and never opened. The export was deleted after. **After** was run on `99bdd4c5`.
- The runs are at module grain, so every E\* test in them ran. I did not re-derive the 171 per test, because the inventory's tree was `cc207fd5`.

```
module                     | before (672b6e05)            | after (99bdd4c5)
test_api                   | Ran 23 tests in 46.898s | OK | Ran 23 tests in 43.502s | OK
test_cascade_cancel        | Ran 22 tests in 25.025s | OK | Ran 22 tests in 20.949s | OK
test_console_approve       | Ran 12 tests in 24.418s | OK | Ran 12 tests in 22.341s | OK
test_console_dispatch      | Ran 23 tests in 25.843s | OK | Ran 23 tests in 21.829s | OK
test_console_escalations   | Ran 20 tests in 22.804s | OK | Ran 20 tests in 22.261s | OK
test_console_freeze        | Ran 15 tests in 23.553s | OK | Ran 15 tests in 19.683s | OK
test_console_holds         | Ran 27 tests in 26.754s | OK | Ran 27 tests in 22.881s | OK
test_console_instruction   | Ran 12 tests in 22.841s | OK | Ran 12 tests in 21.168s | OK
test_console_ledger        | Ran 9 tests in 22.830s | OK  | Ran 9 tests in 19.363s | OK
test_console_quarantine    | Ran 25 tests in 23.214s | OK | Ran 25 tests in 23.944s | OK
test_console_reject        | Ran 14 tests in 21.599s | OK | Ran 14 tests in 20.382s | OK
test_console_text_boundary | Ran 8 tests in 23.394s | OK  | Ran 8 tests in 21.180s | OK
test_full_loop_rehearsal   | Ran 1 test in 24.352s | OK   | Ran 1 test in 20.930s | OK
test_health_seam           | Ran 31 tests in 22.900s | OK | Ran 31 tests in 19.715s | OK
test_intake_interstitial   | Ran 4 tests in 20.792s | OK  | Ran 4 tests in 19.989s | OK
test_lifecycle             | Ran 35 tests in 20.817s | OK | Ran 35 tests in 22.334s | OK
test_living_loop           | Ran 20 tests in 39.956s | OK | Ran 20 tests in 39.641s | OK
test_notice_page           | Ran 18 tests in 24.840s | OK | Ran 18 tests in 24.207s | OK
test_reason_visible        | Ran 22 tests in 43.553s | OK | Ran 22 tests in 41.126s | OK
test_session               | Ran 18 tests in 20.175s | OK | Ran 18 tests in 19.924s | OK
test_session_oidc          | Ran 40 tests in 38.864s | OK | Ran 40 tests in 41.857s | OK
test_stale_clock           | Ran 23 tests in 19.682s | OK | Ran 23 tests in 20.758s | OK
test_third_party_verifier  | Ran 10 tests in 20.173s | OK | Ran 10 tests in 20.683s | OK
test_triage_exits          | Ran 36 tests in 20.938s | OK | Ran 36 tests in 21.138s | OK
test_verification          | Ran 20 tests in 20.828s | OK | Ran 20 tests in 21.036s | OK
```

**Every other module I touched or that drives the touched code, after the cure** (`99bdd4c5`):

```
test_migrations | Ran 10 tests in 0.464s | OK
test_tenancy_guard | Ran 11 tests in 20.444s | OK
test_suite_integrity | Ran 6 tests in 28.354s | OK
test_statespec | Ran 33 tests in 3.385s | OK
test_route | Ran 30 tests in 58.982s | OK
test_terminal_organ | Ran 17 tests in 24.760s | OK
test_correction | Ran 7 tests in 19.840s | OK
test_confession | Ran 53 tests in 29.581s | OK
test_human_act_actor | Ran 10 tests in 19.162s | OK
test_worker_seams | Ran 13 tests in 21.198s | OK
test_restore_reach | Ran 16 tests in 19.146s | OK
test_workorder | Ran 75 tests in 24.362s | OK
test_paging | Ran 12 tests in 19.206s | OK
test_model_routing | Ran 17 tests in 40.180s | OK
test_prompts | Ran 42 tests in 39.123s | OK
test_pipeline | Ran 83 tests in 73.674s | OK
test_notice_templates | Ran 47 tests in 117.224s | OK
test_walking_skeleton | Ran 5 tests in 19.448s | OK
test_walk_join | Ran 1 test in 19.214s | OK
test_console | Ran 55 tests in 23.831s | OK
test_console_notices | Ran 16 tests in 21.527s | OK
test_console_design | Ran 20 tests in 0.134s | OK
test_console_lexicon | Ran 17 tests in 0.339s | OK
test_console_panel_sentences | Ran 16 tests in 0.102s | OK
test_console_route_guard | Ran 7 tests in 0.023s | OK
test_access_matrix | Ran 6 tests in 22.604s | OK
test_notify_compose | Ran 24 tests in 38.374s | OK
test_reassess | Ran 4 tests in 18.891s | OK
test_overlay_release | Ran 8 tests in 20.615s | OK
```

- **Totals.** With the E\* column, that is 54 distinct modules green after the cure, and 0 red. The first round's 26-module set is contained in it. `test_console_holds`, `test_living_loop`, `test_lifecycle`, `test_stale_clock`, `test_triage_exits`, `test_reason_visible`, `test_health_seam`, `test_console_reject` and `test_full_loop_rehearsal` are in the E\* column.
- **Explorer.** The statespec is untouched: `git diff --quiet 64b004d7 99bdd4c5 -- packages/spine/statespec` gives rc 0. The explorer's `7144 · 29492 · 45 (0 never fired)` from §7 therefore stands on unchanged model bytes. `test_statespec` is green, above.

### 9.7 · Sabotages after the cure: 19, one hunk each, every one red, every one reverted

- **How they ran.** `scratchpad/4523/sabotage2.py` applied each to the committed `99bdd4c5`. Diffs are in `scratchpad/4523/logs/cure2/sab/<σ>/diff.patch`.
- **What ran on each.** `test_terminal_organ` and `test_living_loop`, one per process, then `git checkout -- <path>`. The tracked porcelain was 0 after all 19.
- **How to read the table.** "T" is `test_terminal_organ` and "L" is `test_living_loop`.

| σ | Failure mode | One hunk | T | L | First red |
|---|---|---|---|---|---|
| S1 | F1b | `ended`: `e.seq > %s` → `e.seq > 0 * %s` | `Ran 17 tests in 25.958s` · `FAILED (failures=1)` | `Ran 20 tests in 39.990s` · `OK` | CONFESSION_served_BEFORE…: `{'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}` |
| S2 | F1c | the served literals + `'notice.dispatched'` | `Ran 17 tests in 23.492s` · `OK` | `Ran 20 tests in 38.516s` · `FAILED (failures=1)` | the journey's F1c read: `last_inch_open` instead of `awaiting_confession` (**D-7 no longer cascades: failures=1, not 2**) |
| S3 **the guard bypassed** | F4a | `_guard_and_effect`: `or action_name == "reterminalize"` | `Ran 17 tests in 26.862s` · `FAILED (failures=2)` | `Ran 20 tests in 38.996s` · `OK` | SECOND_CONFESSION…: `returned 1` instead of held at guard; also the CLOSED_BASES overlay leg |
| S4 **the word unsealed** | F5 | the return's expectations + `"rides": "card.reterminalized"` | `Ran 17 tests in 22.760s` · `FAILED (failures=1, errors=2)` | `Ran 20 tests in 41.119s` · `FAILED (errors=1)` | `ValueError: not enough values to unpack (expected 1, got 0)` |
| S5 **the axis overwritten** | F3 | the engine's `_write`: overlay → `handoff_confirmed` for `reterminalize` | `Ran 17 tests in 29.523s` · `FAILED (failures=1)` | `Ran 20 tests in 38.424s` · `FAILED (failures=1)` | `(…, 'handoff_confirmed', None) != (…, 'none', None)` |
| S6 | F7a | `if not verdict.ok and action != "reterminalize":` | `Ran 17 tests in 24.778s` · `FAILED (errors=1)` | `Ran 20 tests in 41.018s` · `OK` | FLIPPED_BYTE…: `ValueError: not enough values to unpack` |
| S7 | F6 | `"from_correction": []` | `Ran 17 tests in 24.668s` · `FAILED (failures=1)` | `Ran 20 tests in 37.993s` · `FAILED (failures=1)` | `Lists differ: [] != ['d29f637e-…', '8c35bcac-…']` |
| S8 | F6 | the return's actor → human `dean-rivera` | `Ran 17 tests in 24.433s` · `OK` | `Ran 20 tests in 40.039s` · `FAILED (failures=1)` | `('card.reterminalized', 'system_job', 'worker.terminal') not found` |
| S9 | F2 | `_corrected`'s `AND base = 'reopened_for_correction'` dropped | `Ran 17 tests in 25.806s` · `FAILED (failures=1)` | `Ran 20 tests in 40.128s` · `FAILED (failures=1)` | a returned card re-read as returning and held at guard (**D-7 no longer cascades**) |
| S10 | F7c | `"prior_terminal": "resolved"` | `Ran 17 tests in 24.025s` · `FAILED (failures=2)` | `Ran 20 tests in 38.038s` · `OK` | `'resolved' != 'resolved_pending_proof'` (PENDING_PROOF and CLOSED_BASES) |
| S11 | **B1** | `_reach_holds`: `return []` before `confession_reach` | `Ran 17 tests in 26.762s` · `FAILED (failures=2)` | `Ran 20 tests in 39.666s` · `FAILED (failures=1)` | the journey at B1: `{'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}`; unreadable and never-sent legs |
| S12 | **B2** | `named` read: `if correction not in served` → `if False` | `Ran 17 tests in 25.559s` · `OK` | `Ran 20 tests in 34.784s` · `FAILED (failures=1)` | the journey returns early: `'returned': 1` |
| S13 | C5 | a named human's resolve ignored (`and False`) | `Ran 17 tests in 23.281s` · `OK` | `Ran 20 tests in 37.151s` · `FAILED (failures=1)` | the B2 read carries `(c1, …, 'last_inch_open', 1)` after the resolve (the deadlock) |
| S14 | C3 | the withdrawn person passed over (`continue`) | `Ran 17 tests in 25.463s` · `FAILED (failures=1)` | `Ran 20 tests in 40.213s` · `OK` | NEVER_SENT…: `'returned': 1` |
| S15 | C7 | the unreadable set returns `[]` | `Ran 17 tests in 25.060s` · `FAILED (failures=1)` | `Ran 20 tests in 40.595s` · `OK` | HARMED_SET_cannot_be_READ…: `'returned': 1` |
| S16 | **A3** | `returned` omitted at zero | `Ran 17 tests in 27.608s` · `FAILED (failures=8, errors=1)` | `Ran 20 tests in 37.180s` · `FAILED (failures=2)` | `KeyError: 'returned'`; D-7 `{'resolved': 1, 'held': []} != {… 'returned': 0 …}` |
| S17 | **A4** | `"checkpoint_id": None if action == "reterminalize" else _checkpoint_over(` | `Ran 17 tests in 26.507s` · `OK` | `Ran 20 tests in 40.317s` · `FAILED (failures=1)` | `0 != 1 : the return names no checkpoint over this card` |
| S18 | C12 | the holds read blind to reopened cards | `Ran 17 tests in 28.999s` · `FAILED (failures=2)` | `Ran 20 tests in 41.922s` · `FAILED (failures=1)` | `Lists differ: [] != [(…, 'reach_unreadable', 0)]` |
| S19 | C8 | the read's `notice_id` carries the member refs | `Ran 17 tests in 24.568s` · `FAILED (failures=1)` | `Ran 20 tests in 42.468s` · `FAILED (failures=1)` | `'rt-934d7d4f' unexpectedly found in '{"card_id":…'` |

- **The small witnesses with signal.** S1, S3, S6, S10, S14 and S15 are caught only by the organ witnesses; the end-to-end journey stays green on them. So each of those witnesses has signal by the doctrine's §1.
- **The end-to-end journey.** It is the only witness of S2, S8, S12, S13 and S17. S16 reddens D-7 in the module run, because D-7's exact output now asserts `returned: 0`. That red is the witness itself, not a cascade.
- **A2 is cured.** Under S2 and S9 the module run reddens ONLY the journey (failures=1). In the first round each read failures=2: D-7 was held by the journey's leftover card.

### 9.8 · A5: the index migration

- **The migration.** `db/migrations/0125_the_return_reads_a_notices_seals_by_its_id.sql` (new, 35 lines): `CREATE INDEX events_by_notice ON spine.events (tenant_id, (payload->>'notice_id'))`, plus a `COMMENT ON INDEX`, plus the self-record. It sits in `BEGIN; … COMMIT;` as the tree's migrations do.
- **Not forbidden, not forced.** An index in a migration is this tree's own shape (0115's `escalation_open_by_tenant`, 0091, 0097). No test forbids a migration that only adds an index: `test_migrations` is green (numbering gapless, the self-record present, the counting tripwire clean). And every DB module applies it through `db_util.start_db`, so all 54 green modules above ran on a schema carrying it.
- **The number is provisional.** Under SR-3 (ruling 88), migration numbers are allocated at landing by the landing hand. Ruling 88's text names G-1's landing as carrying a 0125. If that lands first, this file and its `'0125'` self-record are renumbered by the hand.
- **Not run or not measured.**
  - I did not run `db/apply_harness.py` (the oracle's `db-apply` row).
  - I did not measure the planner's use of the index. On a fictional T0 tenant a sequential scan wins anyway, and the migration's header says so.

### 9.9 · Files, and the landing checks

The cure commit `672b6e05..99bdd4c5`: `7 files changed, 626 insertions(+), 146 deletions(-)`, 1 `A` and 6 `M`. The unit as a whole, `64b004d7..99bdd4c5`: `7 files changed, 1055 insertions(+), 98 deletions(-)`.

| File (at `99bdd4c5`) | cure + | cure − | sha256 (16 hex) |
|---|---|---|---|
| db/migrations/0125_the_return_reads_a_notices_seals_by_its_id.sql (new) | 35 | 0 | 06b4ebe2bd4a570b |
| packages/spine/console/holds.py | 38 | 3 | 6b011e511b38cce8 |
| packages/spine/notify/correction.py | 153 | 0 | d687e8729158eeed |
| packages/spine/worker.py | 40 | 47 | f049743b705642e0 |
| packages/spine/tests/test_living_loop.py | 138 | 63 | cb43ddd90056545e |
| packages/spine/tests/test_terminal_organ.py | 220 | 31 | 4e8a0a5909038cc9 |
| packages/spine/tests/test_worker_seams.py | 2 | 2 | 47967de6ec94b388 |

- **What the removed lines are.**
  - `worker.py`'s 47 are the first cut's `_corrected` body (its SQL and its docstring, rewritten; the old reading kept struck in prose) and the two A3 lines.
  - `test_living_loop`'s 63 are my own unlanded journey, re-shaped into the stronger one (§9.4), plus five A3 edits.
  - `test_terminal_organ`'s 31 are my own fixtures, re-shaped, plus the A3 edits.
  - `test_worker_seams`'s 2 are A3 edits on a landed test. Each keeps its old assertion and adds a key.
- **No weakening.** No assertion was weakened or dropped.
- **The founder's marks.** Lines carrying ⌁/⚑ in the cure diff: 0 deleted, 0 added.
- **What was not touched.** No sealed-set file, no root canon, nothing under `statespec/`, `route/`, `evals/` or `web/`.
- **Fictional data only:** `loop-okafor`, `loop-tam`, `dean-rivera`, `rt-<hex>` fixture refs, and the existing `555-01xx` numbers.

**`check_landing`, three ways, verbatim:**
- **(a) The coordinator's literal command on the branch** (`--base origin/main --head HEAD`, with `origin/main` = `2a52b6a9`): **refused**, as expected for a branch that stays on its own base.

  ```
  check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD. Both shas are in this checkout, so this is the range as given.
    This is a JUDGEMENT, not an inability.
  ```

- **(b) The same command on the pick.**
  - The pick: in my worktree, `git checkout --detach origin/main` → `git cherry-pick 672b6e05 99bdd4c5` (rc 0, local commits `a533032c` and `f4fb3bbf`). All seven files are byte-identical to the branch (`git diff --quiet 99bdd4c5 HEAD -- <file>` rc 0 ×7).
  - `check_landing` there, rc 0:

  ```
  check_landing: base origin/main  head HEAD  2 commit(s)  7 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
    · fix_plan.md untouched
    · session/HANDOFF_LOG.md untouched
  • trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
    · f4fb3bb declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
    · a533032 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 1055 added line(s) in 7 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```

  - The end-to-end set on the picked bytes:

  ```
  test_migrations | Ran 10 tests in 0.627s | OK
  test_terminal_organ | Ran 17 tests in 26.185s | OK
  test_living_loop | Ran 20 tests in 45.846s | OK
  test_walk_join | Ran 1 test in 23.484s | OK
  test_full_loop_rehearsal | Ran 1 test in 25.070s | OK
  test_walking_skeleton | Ran 5 tests in 22.480s | OK
  test_console_holds | Ran 27 tests in 27.731s | OK
  test_worker_seams | Ran 13 tests in 24.522s | OK
  ```

  - Afterwards: `git checkout claude/u11i-reterminalize-4523`. The pick commits were never pushed and are unreferenced.
- **(c) On the branch's own base** (`--base 64b004d7 --head HEAD`): `✓ all five checks clean`, 2 commits, 7 paths, 1055 added lines. The trailers are 99bdd4c and 672b6e0, each declaring the unattended basis.

**Clean up.**
- `git status --porcelain` in the worktree is 0 lines.
- The container `spine-intake-test-pg-4523`, which a run of mine left up, was removed (`docker rm -f -v` rc 0). The filter now lists 0.
- I touched no other worker's container: `spine-intake-test-pg-4525` was not mine, and I did not look for it.

### 9.10 · Not done, beyond the brief, and problems outside the unit

**Not done:**
- **The console's Holds panel.** `web/src/console/Holds.tsx` does not render `correction_holds`.
  - Its calm sentence (a ⚑ founder sentence: "Nothing holds this card open — …") therefore still renders for a reopened card held on a correction, as it did for every reopened card before this unit.
  - The words for each reason are the founder's (the A35 sheet).
  - The web tests could not run here: there is no `web/node_modules` in my worktree, and `npm ci` is network.
  - So the reason is readable on the API read today, and the console surface is a web unit with his sentences. **Said plainly, not dressed.**
- **Non-harm corrections** (a material-error correction with no harmed people) hold nothing, because they are not confessed. A reopen whose only correction is non-harm stays `awaiting_confession`, and the lifecycle for those corrections is unbuilt (U11g's reopen row).
- **A1** (the two-process window) is unchanged. The `ponytail:` in `_corrected` now cites door 4525's L2 drive.
- **Not run:** `db/apply_harness.py` and the planner measurement (§9.8).
- **The E\* count** is reported at module grain (§9.6).

**Beyond the brief:**
- The re-read of the last inch as "any resolved task closes it" (§9.3 (ii)), forced by a measured behaviour.
- The `test_worker_seams` A3 edit.

**Problems outside the unit:**
- **(P1) The last-inch sweep re-opens a task after a named human resolves it.** This is measured in the journey. The same person, on the same ended notice, gets a new OPEN task (and a new `restore_reach.opened` seal) on the next beat, because `open_restore_reach_tasks` guards only open tasks and `derive_unreached` keeps deriving the unchanged `failed` row.
  - So the `/escalations` queue shows the person again the moment a human closes them.
  - That is `notify/restore_reach.py`'s own behaviour, and no witness in `test_restore_reach` or `test_console_escalations` covers resolve-then-sweep.
  - For the unit and the doors: it reads like a defect, and it is not mine to cure here.
- **(P2) Migration-number collision.** This is the SR-3 / G-1 0125 collision named in §9.8.
- **(P3) The founder's question on `never_sent`** (§9.3), for the digest.

### 9.11 · Revert

- `git revert 99bdd4c593d214809ae8ba256a534f905b99a543` reverts the cure alone. That restores 672b6e05's refused reading, so do not do it alone unless the unit is also dropped.
- `git revert 99bdd4c5 672b6e05` reverts the whole unit (two commits). The migration is dropped with it.

Cost: this worker only, about 1.1 M tokens across both rounds (about 0.44 M for the first round, about 0.65 M for the cure). No agents were spawned.

### 10.2 · Result

- **The second cure is one NEW commit**, `7a0c070a344ba4e729450a866199803083f11a35`, whose parent is `99bdd4c5`. Nothing was amended or force-pushed.
  - The push was `99bdd4c5..7a0c070a  claude/u11i-reterminalize-4523 -> claude/u11i-reterminalize-4523`.
  - `git ls-remote origin refs/heads/claude/u11i-reterminalize-4523` → `7a0c070a344ba4e729450a866199803083f11a35	refs/heads/claude/u11i-reterminalize-4523`.
  - No pull request. The branch stays on `64b004d7`, and the unit is now three commits: `672b6e05`, `99bdd4c5`, `7a0c070a`.
- **B3 is cured.** `correction_holds` holds on EVERY harm correction on the card that has no confession whose honest end is sealed, whether it was sealed before the latest reopen or after it. 0087's one confession per correction settles "confessed" across stretches. The F1b rule (a confession ended since the latest reopen) is kept.
- **A6 is cured.** Harm corrections STAGED on the card and not yet folded hold, as `correction_not_sealed`.
- **A10 is cured.** A harmed person nothing in the machine will ever task now holds as `no_last_inch`, not `unreached`: every row withdrawn by their own `declaration_revoked`, or no delivery row at all.
- **C12 is kept.** Everything above is in the ONE function, so the organ and `GET /cards/{id}/holds` still agree.

### 10.3 · The rule now (short code, `notify/correction.py` at `7a0c070a`)

```python
reopened = max(seq) of card.reopened                     # None -> [reopen_not_sealed]
ended    = confessions whose notice.resolved|expired is sealed at seq > reopened      # unchanged (F1b)
named    = EVERY correction.issued on the card with harmed_recipients, with NO confession
           (notices.correction_event_id = it) whose notice.resolved|expired is sealed, ANY stretch   # B3
staged   = correction.issued rows in spine.event_staging on the card, NOT folded, harmed non-empty   # A6
holds    = [correction_not_sealed(None, None, len)          for each staged]
         + [awaiting_confession(k, latest confession, len)  for each k in named]
         + [awaiting_confession(None, None, 0)]            if nothing ended since the reopen and no other hold
         + reach holds for each ended confession:
             reached -> none; any task resolved by a name -> none; a task open -> last_inch_open;
             no delivery row -> no_last_inch; a row withdrawn with an _ENDING_MARKS mark -> never_sent;
             every row endpoint_suppressed with an _OBLIGATION_ENDED word (declaration_revoked) -> no_last_inch;
             otherwise (a channel still live, its clock running) -> unreached
RETURN_HOLDS = ("reopen_not_sealed", "correction_not_sealed", "awaiting_confession", "last_inch_open",
                "never_sent", "no_last_inch", "unreached", "reach_unreadable")
```

**A6: which way, and why.** I chose to read the staged rows. The re-read under the card lock that the door offered as an alternative would NOT close this window:
- `issue_correction` takes no card lock;
- `correction_holds` reads folded `spine.events`;
- so a correction staged after the chain organ's fold is invisible under any lock.

Reading `spine.event_staging` in the one function closes the window the door drove, and it shows on the card's read as well.
- **What it leaves.** A correction staged AFTER this read, inside the return's own commit, is a correction on a card that has returned. Its confession is refused off the live span and routes to a reopen, where B3's rule now holds it. The door says the same.
- **A1 is unchanged.** The two-process window stays the hand's advisory, and the `ponytail:` in `_corrected` still names it.

**`no_last_inch`, documented beside `never_sent`** in `RETURN_HOLDS`' comment: *"harmed people unreached whom NOTHING in the machine will ever task … no act in this tree clears it — only his ruling on what they are owed, or a later act that puts them back on the ladder"*.
- `unreached` now means only what its sentence says: a channel still live, with its clock running, whose task the sweep opens when the clock runs out.
- **For the digest, beside `never_sent`.** What is a harmed person owed whose own revoked declaration withdrew every row, or who has no delivery row at all? The return HOLDS on them and decides nothing (ruling 100). I found no production path today that leaves a harmed person with no row once their confession has flown, so the second shape is defensive.

### 10.4 · The witnesses, red first

**The journey is re-ordered into canon's natural order (B3).** The first correction, naming `loop-okafor`, is sealed on the RESOLVED card through the corrections route, and THEN the card is reopened. So the F1a read must name that correction: `[(c1, None, 'awaiting_confession', 1)]`. The skeptic's order now reads `card.proof_finalized → correction.issued → card.reopened → notice.approved → …`. Every other step and assertion is unchanged.

**Three new organ witnesses (`test_terminal_organ`, 17 → 20):**
- `test_a_correction_sealed_BEFORE_the_REOPEN_and_never_CONFESSED_holds_the_return` (B3, the door's D4 shape at the organ). A sealed `correction.issued` (the `issue_correction` payload shape, a human actor) is staged BEFORE `card.reopened`. A second correction's confession is served and reached after the reopen. The card must HOLD, and its read must be `[(c0, 'awaiting_confession', 1)]`.
- `test_a_correction_STAGED_after_the_FOLD_holds_the_return_that_BEAT` (A6, the door's `RC.test_r5_staged_window` shape):
  - `worker._seal` folds;
  - a correction is staged;
  - `worker._terminal` runs, and gives `{"resolved": 0, "returned": 0, "held": []}` with the read `[(None, 'correction_not_sealed', 1)]`;
  - the next beat's fold turns it into `[(its event id, 'awaiting_confession', 1)]`.
- `test_a_harmed_resident_the_machine_will_NEVER_TASK_holds_as_NO_LAST_INCH` (A10). There are two cards: one harmed row `endpoint_suppressed`/`declaration_revoked`, and one card with no delivery row. After a sweep beat there are 0 tasks, no return, and each read is `[(c, 'no_last_inch', 1)]`.

**Red first, on `99bdd4c5`'s product.** These were run before any second-cure product byte existed, over the new tests (`logs/cure3/redfirst/`):

```
journey  FAIL test_the_REOPENED_card_RETURNS_only_once_…  line 2728
         AssertionError: Lists differ: [(None, None, 'awaiting_confession', 0)] != [('361b6a30-…', None, 'awaiting_confession', 1)]
         Ran 1 test in 18.655s · FAILED (failures=1)
organ    FAIL test_a_correction_STAGED_after_the_FOLD_holds_the_return_that_BEAT   line 1091
         AssertionError: {'resolved': 0, 'returned': 1, 'held': []} != {'resolved': 0, 'returned': 0, 'held': []}
         FAIL test_a_correction_sealed_BEFORE_the_REOPEN_and_never_CONFESSED_holds_the_return   line 1062
         AssertionError: {'resolved': 0, 'returned': 1, 'held': []} != {'resolved': 0, 'returned': 0, 'held': []}
         FAIL test_a_harmed_resident_the_machine_will_NEVER_TASK_holds_as_NO_LAST_INCH   line 1135
         AssertionError: Lists differ: [('5dd8b060-…', 'unreached', 1)] != [('5dd8b060-…', 'no_last_inch', 1)]
         Ran 20 tests in 20.778s · FAILED (failures=3)
```

**The same, on the FINAL test bytes with the cure reverted** (`git checkout 99bdd4c5 -- notify/correction.py console/holds.py worker.py`, run, then `git checkout HEAD -- …`; porcelain 0; `logs/cure3/redfirst_final/`):

```
journey  line 2728  AssertionError: Lists differ: [(None, None, 'awaiting_confession', 0)] != [('746a736d-…', None, 'awaiting_confession', 1)]
         Ran 1 test in 17.543s · FAILED (failures=1)
organ3   FAIL …sealed_BEFORE_the_REOPEN…  {'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}
         FAIL …STAGED_after_the_FOLD…     {'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}
         FAIL …NEVER_TASK…NO_LAST_INCH   [('3e8f3604-…', 'unreached', 1)] != [('3e8f3604-…', 'no_last_inch', 1)]
         Ran 3 tests in 17.311s · FAILED (failures=3)
```

B3 and A6 are red ON THE RETURN ITSELF (`'returned': 1`). A10 is red at the read's word, where the organ already held.

**Green, on the cure** (`7a0c070a`): `test_terminal_organ` `Ran 20 tests in 21.696s` · `OK`, and the journey `Ran 1 test in 19.561s` · `OK`.

### 10.5 · Runs after the second cure

All runs were at `7a0c070a`, one module per process, with `SPINE_TEST_WORKER=4523`. No log carries `skipped '`.

**E\* (INV-4507 §3b: 25 modules, 171 tests), at module grain as before:**

```
test_api | Ran 23 tests in 38.135s | OK
test_cascade_cancel | Ran 22 tests in 18.944s | OK
test_console_approve | Ran 12 tests in 18.424s | OK
test_console_dispatch | Ran 23 tests in 19.276s | OK
test_console_escalations | Ran 20 tests in 18.429s | OK
test_console_freeze | Ran 15 tests in 18.506s | OK
test_console_holds | Ran 27 tests in 21.910s | OK
test_console_instruction | Ran 12 tests in 18.023s | OK
test_console_ledger | Ran 9 tests in 17.971s | OK
test_console_quarantine | Ran 25 tests in 20.504s | OK
test_console_reject | Ran 14 tests in 18.348s | OK
test_console_text_boundary | Ran 8 tests in 18.283s | OK
test_full_loop_rehearsal | Ran 1 test in 18.035s | OK
test_health_seam | Ran 31 tests in 17.740s | OK
test_intake_interstitial | Ran 4 tests in 17.568s | OK
test_lifecycle | Ran 35 tests in 19.375s | OK
test_living_loop | Ran 20 tests in 33.119s | OK
test_notice_page | Ran 18 tests in 21.046s | OK
test_reason_visible | Ran 22 tests in 36.868s | OK
test_session | Ran 18 tests in 17.517s | OK
test_session_oidc | Ran 40 tests in 36.651s | OK
test_stale_clock | Ran 23 tests in 17.908s | OK
test_third_party_verifier | Ran 10 tests in 18.203s | OK
test_triage_exits | Ran 36 tests in 18.204s | OK
test_verification | Ran 20 tests in 18.180s | OK
```

**The rest of the touched and driving modules:**

```
test_migrations | Ran 10 tests in 0.377s | OK
test_tenancy_guard | Ran 11 tests in 17.487s | OK
test_suite_integrity | Ran 6 tests in 27.056s | OK
test_statespec | Ran 33 tests in 3.386s | OK
test_route | Ran 30 tests in 51.687s | OK
test_terminal_organ | Ran 20 tests in 22.434s | OK
test_correction | Ran 7 tests in 17.982s | OK
test_confession | Ran 53 tests in 24.683s | OK
test_human_act_actor | Ran 10 tests in 18.492s | OK
test_worker_seams | Ran 13 tests in 18.738s | OK
test_restore_reach | Ran 16 tests in 17.574s | OK
test_workorder | Ran 75 tests in 20.735s | OK
test_paging | Ran 12 tests in 17.011s | OK
test_model_routing | Ran 17 tests in 33.937s | OK
test_prompts | Ran 42 tests in 34.543s | OK
test_pipeline | Ran 83 tests in 67.955s | OK
test_notice_templates | Ran 47 tests in 101.671s | OK
test_walking_skeleton | Ran 5 tests in 16.659s | OK
test_walk_join | Ran 1 test in 17.173s | OK
test_console | Ran 55 tests in 17.736s | OK
test_console_notices | Ran 16 tests in 17.713s | OK
test_console_design | Ran 20 tests in 0.131s | OK
test_console_lexicon | Ran 17 tests in 0.331s | OK
test_console_panel_sentences | Ran 16 tests in 0.098s | OK
test_console_route_guard | Ran 7 tests in 0.021s | OK
test_access_matrix | Ran 6 tests in 16.963s | OK
test_notify_compose | Ran 24 tests in 35.018s | OK
test_reassess | Ran 4 tests in 16.864s | OK
test_overlay_release | Ran 8 tests in 17.196s | OK
```

**Total: 54 distinct modules green, 0 red.** The statespec is untouched (`git diff --quiet 64b004d7 7a0c070a -- packages/spine/statespec` gives rc 0), so the explorer's `7144 · 29492 · 45 (0 never fired)` stands.

### 10.6 · Sabotages after the second cure: 22, one hunk each, every one red, every one reverted

- **What was run.** `scratchpad/4523/sabotage3.py` holds the 19 from §9.7, re-anchored where the second cure moved the code (S12 and S14), plus S20–S22. Each was applied to the committed `7a0c070a` and run on `test_terminal_organ` and `test_living_loop`, one per process.
- **Restores.** Each was then `git checkout -- <path>`. The tracked porcelain was 0 lines after all 22.
- **Evidence.** Diffs are in `logs/cure3/sab/<σ>/diff.patch`, and the full table is in `logs/cure3/sab/SUMMARY.txt`.

| σ | Failure mode | test_terminal_organ | test_living_loop |
|---|---|---|---|
| S1 since-reopen bypassed | F1b | `Ran 20 tests in 22.675s` · `FAILED (failures=1)` | `Ran 20 tests in 32.028s` · `OK` |
| S2 served bypassed | F1c | `Ran 20 tests in 20.780s` · `OK` | `Ran 20 tests in 30.632s` · `FAILED (failures=1)` |
| S3 **guard bypassed** | F4a | `Ran 20 tests in 21.791s` · `FAILED (failures=2)` | `Ran 20 tests in 35.040s` · `OK` |
| S4 **word unsealed** | F5 | `Ran 20 tests in 21.717s` · `FAILED (failures=1, errors=2)` | `Ran 20 tests in 33.684s` · `FAILED (errors=1)` |
| S5 **axis overwritten** | F3 | `Ran 20 tests in 22.188s` · `FAILED (failures=1)` | `Ran 20 tests in 34.338s` · `FAILED (failures=1)` |
| S6 gate skipped | F7a | `Ran 20 tests in 22.717s` · `FAILED (errors=1)` | `Ran 20 tests in 33.881s` · `OK` |
| S7 pointer dropped | F6 | `Ran 20 tests in 21.622s` · `FAILED (failures=1)` | `Ran 20 tests in 33.849s` · `FAILED (failures=1)` |
| S8 actor human | F6 | `Ran 20 tests in 21.857s` · `OK` | `Ran 20 tests in 34.251s` · `FAILED (failures=1)` |
| S9 base filter | F2 | `Ran 20 tests in 21.719s` · `FAILED (failures=1)` | `Ran 20 tests in 33.477s` · `FAILED (failures=1)` |
| S10 word base | F7c | `Ran 20 tests in 22.097s` · `FAILED (failures=2)` | `Ran 20 tests in 34.895s` · `OK` |
| S11 reach unread | B1 | `Ran 20 tests in 21.709s` · `FAILED (failures=3)` | `Ran 20 tests in 33.820s` · `FAILED (failures=1)` |
| S12 named unread (re-anchored) | B2/B3 | `Ran 20 tests in 22.510s` · `FAILED (failures=2)` | `Ran 20 tests in 32.561s` · `FAILED (failures=1)` |
| S13 resolve ignored | C5 | `Ran 20 tests in 22.089s` · `OK` | `Ran 20 tests in 33.696s` · `FAILED (failures=1)` |
| S14 never-sent passed (re-anchored) | C3 | `Ran 20 tests in 22.810s` · `FAILED (failures=1)` | `Ran 20 tests in 33.615s` · `OK` |
| S15 unreadable passes | C7 | `Ran 20 tests in 22.886s` · `FAILED (failures=1)` | `Ran 20 tests in 34.719s` · `OK` |
| S16 returned hidden | A3 | `Ran 20 tests in 23.042s` · `FAILED (failures=8, errors=1)` | `Ran 20 tests in 32.757s` · `FAILED (failures=2)` |
| S17 checkpoint dropped | A4 | `Ran 20 tests in 22.733s` · `OK` | `Ran 20 tests in 34.300s` · `FAILED (failures=1)` |
| S18 read blind | C12 | `Ran 20 tests in 21.784s` · `FAILED (failures=5)` | `Ran 20 tests in 32.061s` · `FAILED (failures=1)` |
| S19 read names people | C8 | `Ran 20 tests in 21.796s` · `FAILED (failures=1)` | `Ran 20 tests in 33.608s` · `FAILED (failures=1)` |
| **S20** `named` narrowed back to `seq > max(card.reopened)` | **B3** | `Ran 20 tests in 22.286s` · `FAILED (failures=1)` | `Ran 20 tests in 31.662s` · `FAILED (failures=1)` |
| **S21** staged rows not read (`for people in staged if False`) | **A6** | `Ran 20 tests in 21.697s` · `FAILED (failures=1)` | `Ran 20 tests in 31.789s` · `OK` |
| **S22** `no_last_inch` for a revoked declaration read as `unreached` | **A10** | `Ran 20 tests in 20.859s` · `FAILED (failures=1)` | `Ran 20 tests in 32.767s` · `OK` |

**The new sabotages' first reds:**
- **S20:** the organ's `…sealed_BEFORE_the_REOPEN…` gives `{'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}`, and the journey's F1a read gives `[(None, None, 'awaiting_confession', 0)] != [('f7c44926-…', None, 'awaiting_confession', 1)]`.
- **S21:** `…STAGED_after_the_FOLD…` gives `{'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}`.
- **S22:** `…NEVER_TASK…` gives `[('d45061f5-…', 'unreached', 1)] != [('d45061f5-…', 'no_last_inch', 1)]`.

S21 and S22 are caught ONLY by their organ witness, with the journey green, so both witnesses have signal by the doctrine's §1. S20 is caught by both the organ witness and the journey.

### 10.7 · Files, and `check_landing`

The second cure, `99bdd4c5..7a0c070a`, changed 5 files (all `M`); the whole unit, `64b004d7..7a0c070a`, is `7 files changed, 1241 insertions(+), 98 deletions(-)`.

| File (at `7a0c070a`) | second cure + | second cure − | sha256 (16 hex) |
|---|---|---|---|
| packages/spine/notify/correction.py | 87 | 31 | ea9975a2a2519308 |
| packages/spine/console/holds.py | 2 | 1 | e31a0c23499cfca8 |
| packages/spine/worker.py | 7 | 4 | 838d481122cf7e26 |
| packages/spine/tests/test_living_loop.py | 13 | 10 | 769cdf60c8418898 |
| packages/spine/tests/test_terminal_organ.py | 124 | 1 | 10651cc8d849121e |
| db/migrations/0125_the_return_reads_a_notices_seals_by_its_id.sql (unchanged) | — | — | 06b4ebe2bd4a570b |
| packages/spine/tests/test_worker_seams.py (unchanged) | — | — | 47967de6ec94b388 |

- **What the removed lines are.**
  - `correction.py`'s 31 are the narrowed `named` query, the old hold assembly, the old `RETURN_HOLDS` comment and tuple, and the old per-person classification. Each is rewritten; struck prose is kept in the docstring.
  - `worker.py`'s 4 and `holds.py`'s 1 are docstring lines.
  - `test_living_loop`'s 10 are the reopen/correction order swapped, plus one skeptic-order line and the docstring sentence.
  - `test_terminal_organ`'s 1 is a signature line widened.
- **Nothing weakened.** No assertion was dropped or weakened.
- **The founder's marks.** Lines carrying ⌁/⚑ in the second cure: 0 deleted, 0 added.
- **Untouched.** No sealed-set file, no canon, nothing under `statespec/`, `route/`, `evals/` or `web/`.
- **Fictional data only:** `loop-okafor`, `loop-tam`, `dean-rivera`, `rt-<hex>`, the tenants `…00f8`–`…00fa`.

**`python3 evals/check_landing.py --base origin/main --head HEAD`:**
- **The branch.** The branch stays on `64b004d7`, so run on the branch this is refused exactly as §9.9(a) records: `origin/main` is not an ancestor.
- **The pick.** It was run on the pick in my worktree:
  - `git fetch` gave `origin/main` = `d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8`;
  - `git checkout --detach origin/main`, then `git cherry-pick 672b6e05 99bdd4c5 7a0c070a` gave rc 0, with local commits `663811e9`, `29476d91` and `da15d399`, never pushed;
  - all 7 files are byte-identical to `7a0c070a` (rc 0 ×7);
  - afterwards the worktree went back to the branch (`git checkout claude/u11i-reterminalize-4523`, HEAD `7a0c070a`, porcelain 0). Output, rc 0:

```
check_landing: base origin/main  head HEAD  3 commit(s)  7 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
  · da15d39 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  · 29476d9 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  · 663811e declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 1241 added line(s) in 7 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

- **The end-to-end set on the pick (`d68cc7ad` + the unit):**
  - `test_migrations | Ran 10 tests in 0.346s | OK`
  - `test_terminal_organ | Ran 20 tests in 21.509s | OK`
  - `test_living_loop | Ran 20 tests in 34.790s | OK`
  - `test_walk_join | Ran 1 test in 16.597s | OK`
  - `test_full_loop_rehearsal | Ran 1 test in 17.880s | OK`
  - `test_walking_skeleton | Ran 5 tests in 16.381s | OK`
  - `test_console_holds | Ran 27 tests in 21.547s | OK`
  - `test_worker_seams | Ran 13 tests in 18.644s | OK`
  - `test_suite_integrity | Ran 6 tests in 27.226s | OK`
- **Red on the pick (A8, the landing step the hand records): `test_archmap | Ran 9 tests in 3.635s | FAILED (failures=1)`,** `ARCHITECTURE_MAP.md differs from the tree at line 15`.
  - A regeneration into scratch (`python3 tools/archmap.py`, never committed) differs from `main`'s map ONLY by the unit's own additions: `393 public symbols` (was 391), `CardHolds`' longer line, `class CorrectionHold`, `def correction_holds`, `125 migrations`, and the `0125_…` row.
  - `main` carries no 0125, so the migration number is still free on `d68cc7ad`, subject to SR-3.
- **On the branch's own base:** `check_landing --base 64b004d7 --head HEAD` gives `✓ all five checks clean`.

**Clean up.**
- My container `spine-intake-test-pg-4523` was up after the pick runs and is removed (`docker rm -f -v` rc 0, filter count 0).
- No process of mine is left running.
- The worktree porcelain is 0.

### 10.8 · Not done, and problems outside the unit

**Not done, and why:**
- **A1** (the two-process window) is unchanged, advisory, and recorded by the hand.
- **A7** (the last-inch sweep re-opens a task after a named human's resolve) is `restore_reach.py`'s behaviour; it goes to a follow-up unit, recorded by the hand.
- **A9** (the console panel's calm sentence on a held reopened card) goes into the seating batch with a `correction_holds` read.
- **A8** (`ARCHITECTURE_MAP.md`): the landing regenerates it. My branch's base predates the map, so it is not regenerated here.
- **Not run:** `db/apply_harness.py` and the planner measurement for index 0125, as in §9.8.

**Beyond the brief:**
- The journey re-ordered into canon's natural order (the correction sealed on the resolved card, then the reopen), so the primary verdict drives B3's read as well as the organ witness.
- `CorrectionHold.correction_event_id` and `_corrected`'s docstrings updated to the new rule.

**For the digest (the founder's):** one question, now with three shapes. What is a harmed person owed:
- whose confession row was withdrawn unsent (`never_sent`, §9.3); or
- whose own revoked declaration withdrew every row; or
- who has no delivery row at all (`no_last_inch`)?

The return HOLDS on all three and decides nothing.

### 10.9 · Revert

- **The second cure alone:** `git revert 7a0c070a344ba4e729450a866199803083f11a35`. That restores `99bdd4c5`'s refused B3 reading, so do not do it alone.
- **The whole unit:** `git revert 7a0c070a 99bdd4c5 672b6e05` (three commits, newest first; the migration goes with `99bdd4c5`).

Cost: this worker only, about 0.84 M tokens across all three rounds (about 0.18 M for this second cure), read from the harness's remaining-token counter. No agents were spawned.

---

## §11 · The third cure (door 4525's B4, A11)

*§11.1 was written at 2026-09-25T02:40Z (from `date -u`, read in the writing command), before any third-cure byte changed. The worktree was at `7a0c070a` with porcelain 0. Door 4525's "## Second re-check (7a0c070a)" (the report is now 875 lines, sha256 `ce45bd3115988287…`) was read whole. It marks B1, B2, B3, A3, A4, A5, A6 and A10 cured, and C12 kept.*

### 11.1 · Every stretch-bound read in the rule, and whether canon's promise is stretch-bound (the hand's ask, before the code)

A mechanical grep of `notify/correction.py` finds one value that carries the stretch: `reopened = max(seq) of card.reopened on this card`. It is used in exactly one query, `ended`: the confessions whose `notice.resolved|notice.expired` is sealed at `seq > reopened`. `ended` feeds three reads, and nothing else in the rule reads the stretch.
- `named` has been stretch-blind since B3.
- `staged` (A6) is stretch-blind.
- The per-person reach classification reads tasks and rows per notice, with no stretch.
- `worker.py::_corrected` and `console/holds.py` only select `base = 'reopened_for_correction'`.

**The three reads that `ended` feeds:**

- **E-a. The reach guard, `_reach_holds`, over `ended` only.**
  - **Is canon's promise stretch-bound? NO.**
    - Canon's row (ARCHITECTURE.md:1443) is *"every correction-notice terminal + confession-ordering guard satisfied"*.
    - The guard's terminal (:1125-1130) is per `harm_correction` and per harmed recipient: reached, or a named human on the last inch.
    - A harmed person of a confession that ended in an earlier stretch, or while the card was active, is still owed that. The card's first terminal never read reach: the engine's escalation axis reads `escalation_tasks`, not `restore_reach_tasks`, and that is outside the unit.
  - **This is B4. CURE:** read reach over EVERY confession on the card whose honest end is sealed, in any stretch, exactly as B3 made `named` stretch-blind.
- **E-b. F1b's positive condition:** at least one confession has ended since the latest reopen, or the read holds as `awaiting_confession` with no id.
  - **Is the promise stretch-bound? YES, by canon's own row.**
    - The reopen exists for a correction. Row 1442: *"a `harm_correction` or material error on a terminal card reopens it into a correction-only state"*. The return is that correction completing (row 1443).
    - A stretch in which nothing completed has not completed its correction.
  - **It is load-bearing for a race B3 does not cover.** The common order is reopen FIRST, then the correction (the first round's journey, and U11g's route). Between the two, `named` is empty. Without this rule, the next beat returns the card before the human has sealed the correction: F1a, driven red in round 1.
  - **KEEP**, and name its cost. A reopen with nothing new to confess never returns. An example is a reopen made only to finish an earlier confession's last inch. The material-error lifecycle is unbuilt (§9.10). That is a reopen outside canon's row, and it holds conservatively.
- **E-c. `from_correction`, the sealed word's list:** the corrections of the confessions that ended since the latest reopen.
  - **Is the promise stretch-bound? It is a record field, not a promise to a person.** It records what THIS return returns FROM: canon's `card.reterminalized{from_correction}` is *"the correction completes"* for the reopen.
  - After E-a's cure, the return is also GUARDED by the reach of confessions that ended earlier. Their own ends are on the chain already (`notice.resolved`/`notice.expired`, and `restore_reach.resolved` when a human walks the last inch).
  - Naming them in `from_correction` would claim this reopen corrected them. Leaving them out claims nothing false.
  - **KEEP stretch-bound, stated here.** It is witnessed: the B4 witness asserts `from_correction == [the stretch's own correction]` after the earlier confession's last inch is walked.

### 11.2 · Failure modes, before the code

- **B4 (E-a).** A confession that ended BEFORE the latest reopen has a harmed person who is unreached, with a last-inch task that no named human has resolved. It does not hold the return.
  - B4b: the cure must not deadlock on an earlier confession whose harmed people were reached, or whose last inch a named human resolved.
  - B4c: it must not start naming earlier corrections in `from_correction` (E-c).
- **A11. A correction the fold QUARANTINED holds nothing.**
  - `store/fold.py` marks a quarantined staging row `folded` (*"so it blocks nothing"*). So it is neither staged nor sealed, and the rule never sees it.
  - What the record can honestly say is that a correction exists and cannot be read. The return must HOLD with its own machine word, never pass silently.
  - Nothing in the tree reconciles an event-shaped quarantine row: `intake/damper.py::readmit_quarantined` refuses them (*"re-staging one is a different act nobody has ruled"*). So the hold is, today, one only that act or his ruling clears, and that is said beside `never_sent` and `no_last_inch`.
- **A11b (found while reading for A11).** A `correction.issued` whose `harmed_recipients` is not an array can come from a doctored staging row: the fold does not check a payload's shape. `jsonb_array_length` RAISES on it, so `correction_holds` raises, and the terminal organ raises for the whole campus every beat. That campus then has no `resolved`, no return, and `errors["terminal"]`.
  - The honest read is the same word: a correction the record cannot read.
  - **ONE rule for A11 and A11b:** a `correction.issued` that is sealed, staged or quarantined, whose harmed set is unreadable (quarantined at all, or a non-array list), holds as `correction_unreadable`. The length expression is made total (`CASE jsonb_typeof … = 'array'`), so no row can raise.
- **Regressions to hold:** B1, B2, B3, A6, A10, C12, and the F1a/F1b/F4a/F7a/F7c laws.

**Witnesses (planned):**
- **B4:** an organ witness in E7's shape. The earlier confession is ended before the reopen with its harmed row `failed`, and the real sweep opens the task. After the reopen a second confession ends, reached. The card must HOLD with `(c_before, 'last_inch_open', 1)`. Then the real `resolve_restore_reach_task` is called by a named human, the next beat RETURNS, and `from_correction` equals the stretch's own correction (E-c).
- **A11 + A11b:** an organ witness with one card and two corrections.
  - A `correction.issued` staged with no `_actor`, which the real fold quarantines.
  - A `correction.issued` with a string `harmed_recipients`, which the fold seals.

  Neither may let the card return, and neither may raise. The read must be `(None, 'correction_unreadable', 0)` and `(its id, 'correction_unreadable', 0)`.
- **The regressions:** every existing witness, E\* at module grain, and the sabotage set plus one per new witness.

**§11.1, appended at 2026-09-25T02:46Z before this edge's code: one more scope-edge of the same shape, found while re-reading `ended` for the hand's ask.**
- **E-d.** `ended` also requires `n.correction_event_id IS NOT NULL`. So a `harm_correction` notice with NO tie to a sealed correction has its reach read by nobody. That is a confession composed straight through C1b, which `confession.py::confession_reach`'s own docstring names as the one shape that can carry a NULL.
- **Where it comes from.** Production's only confession path, C1c's `authorize_confession_send`, always sets the tie. The shape exists only through a direct library call.
- **Is the promise tie-bound? NO.** The guard reads the harmed set off the confession's own approval, not off the tie.
- **CURE:** the reach guard reads every `harm_correction` notice whose honest end is sealed, tied or not. F1b's "a confession ended since the reopen" and `from_correction` keep requiring the tie, because both speak of a sealed correction.
- **Witness:** an untied confession, its harmed person unreached with an open task, holds the return. It is written first and shown red first.

### 11.3 · Result

- **The third cure is two NEW commits on `7a0c070a`.** Nothing was amended or force-pushed. The commits are:
  - `4d29ac6b3b829412cb86056fc70993091bc1e9a3`: B4, A11 and A11b;
  - `27eca118375bbe919526745b97b7cb6b652eabcb`: edge E-d, found by the hand's enumeration.
- **Pushed.** The push was `7a0c070a..27eca118  claude/u11i-reterminalize-4523 -> claude/u11i-reterminalize-4523`, and `git ls-remote origin refs/heads/claude/u11i-reterminalize-4523` → `27eca118375bbe919526745b97b7cb6b652eabcb	refs/heads/claude/u11i-reterminalize-4523`. There is no pull request.
- **The unit is now five commits on `64b004d7`:** `672b6e05`, `99bdd4c5`, `7a0c070a`, `4d29ac6b` and `27eca118`.
- **What is cured:**
  - **B4:** the reach guard reads every confession on the card whose honest end is sealed, in any stretch.
  - **E-d:** it reads them tied to a sealed correction or not.
  - **A11 and A11b:** a correction the record cannot read holds as `correction_unreadable` — quarantined by the fold, or with a harmed list that is not a list — and never raises.
- **What stays stretch-bound, each stated in the docstring with its reason (§11.1):**
  - F1b's "a confession ended since the latest reopen" (E-b);
  - `from_correction` (E-c).
- **C12 is kept:** it is all in `correction_holds`.

**A disclosure: my scratch evidence from earlier rounds is gone.** The machine rebooted between rounds; door 4525's second re-check notes the same. My scratch directory `scratchpad/4523/` then held only this round's files. So these files, cited in §9 and §10, no longer exist:
- `logs/cure2/…`, `logs/cure3/…`, `logs/sab/…`;
- `sabotage.py`, `sabotage2.py`, `sabotage3.py`;
- `run_mods.sh`, `run_in.sh`.

The verbatim lines those sections paste are what remain of them. This round's harness was rebuilt as `scratchpad/4523/run_in.sh` and `scratchpad/4523/sabotage4.py`. `sabotage4.py` carries all 27 sabotages, the earlier 22 re-anchored plus 5 new ones. Every log below is under `scratchpad/4523/logs/cure4/`.

### 11.4 · The rule now (`notify/correction.py` at `27eca118`, short code)

```python
reopened = max(seq) of card.reopened                                  # None -> [reopen_not_sealed]
ended    = EVERY harm_correction notice on the card whose notice.resolved|expired is sealed,
           ANY stretch (B4), tied or untied (E-d), with the end's seq
since    = [(n, k) in ended if seq > reopened and k is not None]      # F1b and from_correction (E-b, E-c)
named    = every sealed correction.issued on the card, harmed list non-empty OR unreadable,
           with no confession whose end is sealed, ANY stretch (B3)
staged   = unfolded staged correction.issued on the card, same filter (A6)
quarantined = staging_quarantine rows for this card, literal correction.issued, same filter,
           reconciled_at IS NULL (A11)
holds    = [correction_not_sealed | correction_unreadable(-1)          for each staged]
         + [correction_unreadable(None)]                               * quarantined
         + [awaiting_confession(k, latest confession, n) | correction_unreadable(k) for named]
         + [awaiting_confession(None)]                                 if not since and not holds
         + _reach_holds(n) for EVERY (n, k) in ended                    # B4, E-d
# every harmed-list length is TOTAL: CASE jsonb_typeof(...) = 'array' THEN jsonb_array_length ELSE -1 (A11b)
RETURN_HOLDS = ("reopen_not_sealed", "correction_not_sealed", "correction_unreadable",
                "awaiting_confession", "last_inch_open", "never_sent", "no_last_inch",
                "unreached", "reach_unreadable")
```

**`correction_unreadable`, beside `never_sent` and `no_last_inch`.** No act in this tree clears it:
- a quarantine row of event shape is not re-staged by anything (`readmit_quarantined` refuses them), and `reconciled_at` is never written for them;
- a sealed malformed correction cannot be confessed.

So the hold stands until the owed re-staging act exists, or until his ruling. **For the digest,** this is the fourth shape of the same question: what is owed to the people a correction named, when the record of that correction cannot be read?

### 11.5 · The witnesses, red first

`test_terminal_organ` grows from 20 to 23 witnesses:
- **`test_a_confession_ended_BEFORE_the_REOPEN_its_harmed_UNREACHED_holds_the_return`** (B4, the shape of the door's E7).
  - A confession is ended before the reopen (`notice.resolved` staged before `card.reopened`), with its harmed row `failed`. The real sweep opens the task.
  - After the reopen a second confession is served and reached.
  - The card must HOLD, with the read `[(c_before, 'last_inch_open', 1)]`.
  - Then a named human resolves the task through the real `resolve_restore_reach_task`. The next beat RETURNS the card, with `from_correction == [c_after]` (E-c).
- **`test_a_correction_the_record_CANNOT_READ_holds_the_return_and_raises_NOTHING`** (A11 and A11b).
  - One correction is staged with no `_actor`. The real fold quarantines it: `out["chain"]["quarantined"] == 1`.
  - One correction is staged with `harmed_recipients` as a string. The fold seals it.
  - Neither may raise (`errors == {}`), and neither may return. The read must be `[(None, 'correction_unreadable', 0), (sealed id, 'correction_unreadable', 0)]`.
- **`test_an_UNTIED_confession_its_harmed_UNREACHED_holds_the_return`** (E-d). A `harm_correction` notice with `correction_event_id` NULL, its harmed row `failed`, and its task open. It must HOLD with the read `[(None, 'last_inch_open', 1)]`.

**Red first on `7a0c070a`'s product** (`logs/cure4/redfirst/organ.log`). This ran before any product byte of the third cure existed, with the two witnesses then written:

```
FAIL test_a_confession_ended_BEFORE_the_REOPEN_its_harmed_UNREACHED_holds_the_return   line 1170
     AssertionError: {'resolved': 0, 'returned': 1, 'held': []} != {'resolved': 0, 'returned': 0, 'held': []}
FAIL test_a_correction_the_record_CANNOT_READ_holds_the_return_and_raises_NOTHING      line 1219
     AssertionError: {'terminal': 'InvalidParameterValue: cannot get array length of a scalar'} != {}
Ran 22 tests in 19.568s · FAILED (failures=2)
```

- A11b's red is the organ ITSELF raising for the campus: `errors["terminal"]`.
- **The same two witnesses on the final tests with the cure reverted** (`git checkout 7a0c070a -- notify/correction.py worker.py`, run, then `git checkout HEAD -- …`; porcelain 0; `logs/cure4/redfirst_final/organ2.log`): `Ran 2 tests in 15.424s` · `FAILED (failures=2)`, with the same two first reds.
- **E-d's witness, red on `4d29ac6b`**, before its product line changed (`logs/cure4/redfirst/untied.log`): `FAIL test_an_UNTIED_confession_its_harmed_UNREACHED_holds_the_return line 1247`, `AssertionError: {'resolved': 0, 'returned': 1, 'held': []} != {'resolved': 0, 'returned': 0, 'held': []}`, `Ran 1 test in 16.206s` · `FAILED (failures=1)`.
- **Green at `27eca118`:** `test_terminal_organ` `Ran 23 tests in 19.209s` · `OK`, and the journey `Ran 1 test in 17.485s` · `OK`.

### 11.6 · Runs after the third cure

Run at `27eca118`, one module per process, `SPINE_TEST_WORKER=4523`, 0 logs carrying `skipped '`.

**E\*** (INV-4507 §3b, 25 modules), at module grain:

```
test_api | Ran 23 tests in 33.477s | OK
test_cascade_cancel | Ran 22 tests in 16.566s | OK
test_console_approve | Ran 12 tests in 16.112s | OK
test_console_dispatch | Ran 23 tests in 17.574s | OK
test_console_escalations | Ran 20 tests in 16.535s | OK
test_console_freeze | Ran 15 tests in 16.364s | OK
test_console_holds | Ran 27 tests in 20.141s | OK
test_console_instruction | Ran 12 tests in 17.057s | OK
test_console_ledger | Ran 9 tests in 18.143s | OK
test_console_quarantine | Ran 25 tests in 21.531s | OK
test_console_reject | Ran 14 tests in 18.002s | OK
test_console_text_boundary | Ran 8 tests in 18.917s | OK
test_full_loop_rehearsal | Ran 1 test in 17.952s | OK
test_health_seam | Ran 31 tests in 17.739s | OK
test_intake_interstitial | Ran 4 tests in 17.817s | OK
test_lifecycle | Ran 35 tests in 19.990s | OK
test_living_loop | Ran 20 tests in 36.767s | OK
test_notice_page | Ran 18 tests in 23.020s | OK
test_reason_visible | Ran 22 tests in 41.335s | OK
test_session | Ran 18 tests in 19.765s | OK
test_session_oidc | Ran 40 tests in 38.860s | OK
test_stale_clock | Ran 23 tests in 17.855s | OK
test_third_party_verifier | Ran 10 tests in 19.249s | OK
test_triage_exits | Ran 36 tests in 19.891s | OK
test_verification | Ran 20 tests in 19.854s | OK
```

**The rest.** `test_intake` was added this round because the rule now reads `spine.staging_quarantine`, which the damper owns.

```
test_migrations | Ran 10 tests in 0.361s | OK
test_tenancy_guard | Ran 11 tests in 18.185s | OK
test_suite_integrity | Ran 6 tests in 28.444s | OK
test_statespec | Ran 33 tests in 3.443s | OK
test_route | Ran 30 tests in 53.118s | OK
test_terminal_organ | Ran 23 tests in 24.778s | OK
test_correction | Ran 7 tests in 18.203s | OK
test_confession | Ran 53 tests in 26.353s | OK
test_human_act_actor | Ran 10 tests in 19.016s | OK
test_worker_seams | Ran 13 tests in 19.599s | OK
test_restore_reach | Ran 16 tests in 18.926s | OK
test_workorder | Ran 75 tests in 23.105s | OK
test_paging | Ran 12 tests in 18.635s | OK
test_model_routing | Ran 17 tests in 38.666s | OK
test_prompts | Ran 42 tests in 39.824s | OK
test_pipeline | Ran 83 tests in 91.124s | OK
test_notice_templates | Ran 47 tests in 121.036s | OK
test_walking_skeleton | Ran 5 tests in 19.156s | OK
test_walk_join | Ran 1 test in 18.828s | OK
test_console | Ran 55 tests in 20.302s | OK
test_console_notices | Ran 16 tests in 20.299s | OK
test_console_design | Ran 20 tests in 0.137s | OK
test_console_lexicon | Ran 17 tests in 0.316s | OK
test_console_panel_sentences | Ran 16 tests in 0.151s | OK
test_console_route_guard | Ran 7 tests in 0.022s | OK
test_access_matrix | Ran 6 tests in 19.211s | OK
test_notify_compose | Ran 24 tests in 37.164s | OK
test_reassess | Ran 4 tests in 18.490s | OK
test_overlay_release | Ran 8 tests in 18.625s | OK
test_intake | Ran 18 tests in 18.791s | OK
```

- **Totals:** 55 distinct modules green, 0 red.
- **The model is unchanged:** nothing under `statespec/` or `route/` changed since `64b004d7`, so the explorer's `7144 · 29492 · 45 (0 never fired)` stands.
- **An aborted first launch.** A first launch of these runs was stopped by me through the harness's own task stop (my own background task, nothing else) when edge E-d surfaced. That was a minute in, during `test_api`. Every line above comes from the full relaunch at `27eca118`.

### 11.7 · Sabotages after the third cure: 27, one hunk each, every one red, every one reverted

**How they ran.** `scratchpad/4523/sabotage4.py` was applied to the committed `27eca118`. Each sabotage then ran `test_terminal_organ` and `test_living_loop`, one per process, followed by `git checkout -- <path>`. The tracked porcelain was 0 after all 27, and `grep -c restored` gives 27. The diffs are in `logs/cure4/sab/<σ>/diff.patch`, and the full lines are in `logs/cure4/sab/SUMMARY.txt`.

In the table, T is `test_terminal_organ` and L is `test_living_loop`.

| σ | Mode | T | L |
|---|---|---|---|
| S1 since-reopen bypassed | F1b | `Ran 23 tests in 25.303s` · `FAILED (failures=2)` | `Ran 20 tests in 37.676s` · `OK` |
| S2 served bypassed | F1c | `Ran 23 tests in 24.626s` · `OK` | `Ran 20 tests in 36.608s` · `FAILED (failures=1)` |
| S3 **guard bypassed** | F4a | `Ran 23 tests in 23.326s` · `FAILED (failures=2)` | `Ran 20 tests in 36.297s` · `OK` |
| S4 **word unsealed** | F5 | `Ran 23 tests in 22.261s` · `FAILED (failures=1, errors=3)` | `Ran 20 tests in 37.489s` · `FAILED (errors=1)` |
| S5 **axis overwritten** | F3 | `Ran 23 tests in 24.443s` · `FAILED (failures=1)` | `Ran 20 tests in 35.417s` · `FAILED (failures=1)` |
| S6 gate skipped | F7a | `Ran 23 tests in 23.293s` · `FAILED (errors=1)` | `Ran 20 tests in 37.335s` · `OK` |
| S7 pointer dropped | F6 | `Ran 23 tests in 24.133s` · `FAILED (failures=2)` | `Ran 20 tests in 36.541s` · `FAILED (failures=1)` |
| S8 actor human | F6 | `Ran 23 tests in 24.401s` · `OK` | `Ran 20 tests in 37.164s` · `FAILED (failures=1)` |
| S9 base filter | F2 | `Ran 23 tests in 23.521s` · `FAILED (failures=1)` | `Ran 20 tests in 37.114s` · `FAILED (failures=1)` |
| S10 word base | F7c | `Ran 23 tests in 21.760s` · `FAILED (failures=2)` | `Ran 20 tests in 34.815s` · `OK` |
| S11 reach unread | B1 | `Ran 23 tests in 23.838s` · `FAILED (failures=5)` | `Ran 20 tests in 36.208s` · `FAILED (failures=1)` |
| S12 named unread | B2/B3 | `Ran 23 tests in 24.274s` · `FAILED (failures=3)` | `Ran 20 tests in 36.295s` · `FAILED (failures=1)` |
| S13 resolve ignored | C5 | `Ran 23 tests in 23.945s` · `FAILED (failures=1)` | `Ran 20 tests in 34.803s` · `FAILED (failures=1)` |
| S14 never-sent passed | C3 | `Ran 23 tests in 23.825s` · `FAILED (failures=1)` | `Ran 20 tests in 37.075s` · `OK` |
| S15 unreadable passes | C7 | `Ran 23 tests in 25.063s` · `FAILED (failures=1)` | `Ran 20 tests in 37.976s` · `OK` |
| S16 returned hidden | A3 | `Ran 23 tests in 23.549s` · `FAILED (failures=8, errors=1)` | `Ran 20 tests in 35.901s` · `FAILED (failures=2)` |
| S17 checkpoint dropped | A4 | `Ran 23 tests in 23.646s` · `OK` | `Ran 20 tests in 37.246s` · `FAILED (failures=1)` |
| S18 read blind | C12 | `Ran 23 tests in 23.666s` · `FAILED (failures=8)` | `Ran 20 tests in 37.073s` · `FAILED (failures=1)` |
| S19 read names people | C8 | `Ran 23 tests in 24.426s` · `FAILED (failures=1)` | `Ran 20 tests in 37.875s` · `FAILED (failures=1)` |
| S20 named after reopen only | B3 | `Ran 23 tests in 24.542s` · `FAILED (failures=1)` | `Ran 20 tests in 36.032s` · `FAILED (failures=1)` |
| S21 staged unread | A6 | `Ran 23 tests in 24.197s` · `FAILED (failures=1)` | `Ran 20 tests in 38.262s` · `OK` |
| S22 no_last_inch → unreached | A10 | `Ran 23 tests in 24.749s` · `FAILED (failures=1)` | `Ran 20 tests in 36.694s` · `OK` |
| **S23** reach read over `since` only | **B4** | `Ran 23 tests in 24.395s` · `FAILED (failures=2)` | `Ran 20 tests in 37.255s` · `OK` |
| **S24** quarantined rows held `* 0` | **A11** | `Ran 23 tests in 24.217s` · `FAILED (failures=1)` | `Ran 20 tests in 37.627s` · `OK` |
| **S25** the named length read raw (no CASE) | **A11b** | `Ran 23 tests in 23.823s` · `FAILED (failures=1)` | `Ran 20 tests in 37.425s` · `OK` |
| **S26** `from_correction` over every ended confession | **E-c** | `Ran 23 tests in 22.164s` · `FAILED (failures=2)` | `Ran 20 tests in 34.972s` · `OK` |
| **S27** reach tied to a sealed correction again | **E-d** | `Ran 23 tests in 22.601s` · `FAILED (failures=1)` | `Ran 20 tests in 35.040s` · `OK` |

**The new sabotages' first reds, and the witnesses each reddens:**
- **S23:**
  - `…ended_BEFORE_the_REOPEN…` and `…UNTIED_confession…`;
  - `{'resolved': 0, 'returned': 1, 'held': []} != {… 'returned': 0 …}`.
- **S24:**
  - `…CANNOT_READ…`;
  - `Lists differ: [('2ffe74c8-…', '[22 chars], 0)] != [(None, 'correction_unreadable', 0), ('2ffe[58 chars], 0)]`.
- **S25:**
  - `…CANNOT_READ…`;
  - `{'terminal': 'InvalidParameterValue: cannot get array length of a scalar'} != {}`.
- **S26:**
  - `…CONFESSION_served_BEFORE_the_REOPEN…` and `…ended_BEFORE_the_REOPEN…`;
  - `Lists differ: ['07221570-…', 'e6d076b5-…'] != ['e6d076b5-…']`.
  - This is the E-c choice, witnessed.
- **S27:**
  - `…UNTIED_confession…`;
  - `{… 'returned': 1 …} != {… 'returned': 0 …}`.

**What each witness catches alone.**
- S23 through S27 are caught ONLY by their organ witness, with the end-to-end journey green, so each of those witnesses has signal by the doctrine's §1.
- S13 (a named human's resolve ignored) now reddens the organ too, at B4's release step.

### 11.8 · Files, `check_landing`, and cleanup

The third cure (`7a0c070a..27eca118`) is `3 files changed, 211 insertions(+), 28 deletions(-)`, all `M`. Of that, `4d29ac6b..27eca118` (E-d) is `correction.py` +6/−4 and `test_terminal_organ.py` +26/−2. The unit (`64b004d7..27eca118`) is `7 files changed, 1424 insertions(+), 98 deletions(-)`.

| File (at `27eca118`) | third cure + | third cure − | sha256 (16 hex) |
|---|---|---|---|
| packages/spine/notify/correction.py | 89 | 23 | 4346d35b08b378cc |
| packages/spine/tests/test_terminal_organ.py | 119 | 3 | 79f55f0fc605f025 |
| packages/spine/worker.py | 3 | 2 | 1d5f2e156af839a5 |
| packages/spine/console/holds.py (unchanged since 7a0c070a) | — | — | e31a0c23499cfca8 |
| packages/spine/tests/test_living_loop.py (unchanged) | — | — | 769cdf60c8418898 |
| packages/spine/tests/test_worker_seams.py (unchanged) | — | — | 47967de6ec94b388 |
| db/migrations/0125_the_return_reads_a_notices_seals_by_its_id.sql (unchanged) | — | — | 06b4ebe2bd4a570b |

- **What the removed lines are.**
  - `correction.py`'s 23 are rewrites: the stretch-bound `ended` query, the raw-length `named` and `staged` queries, the hold assembly, and the `RETURN_HOLDS` tuple. The docstring keeps the old reach scope struck.
  - `worker.py`'s 2 and `test_terminal_organ.py`'s 3 are a docstring line and fixture-signature lines widened.
- **Nothing weakened.** No assertion was weakened or dropped.
- **The marks.** Lines carrying ⌁ or ⚑ in the third cure: 0 deleted, 0 added.
- **Nothing sealed or out of scope was touched:** no sealed-set file, no canon, nothing under `statespec/`, `route/`, `evals/` or `web/`.
- **Fictional data only:** the tenants `…00fb`–`…00fd`, `rt-<hex>` member refs, `dean-rivera`.
- **SQL.** Every new or changed statement carries its own `tenant_id = %s`. `test_tenancy_guard` and `test_suite_integrity` are green (§11.6). There is no f-string SQL.

**`check_landing --base origin/main --head HEAD` on the pick.**
- `origin/main` = `d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8` (fetched).
- In my worktree I ran `git checkout --detach origin/main` and then `git cherry-pick 672b6e05 99bdd4c5 7a0c070a 4d29ac6b 27eca118`. That gave rc 0, with local commits `86f3f29b`, `2d6e61e5`, `729a3efd`, `55ab803c` and `01df8e96`, never pushed.
- All 7 files are byte-identical to `27eca118` (rc 0 ×7).
- I then returned to the branch: `git checkout claude/u11i-reterminalize-4523`, HEAD `27eca118`, porcelain 0. The command's output, rc 0:

```
check_landing: base origin/main  head HEAD  5 commit(s)  7 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 5 commit(s), parsed by `git interpret-trailers --parse`
  · 01df8e9 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  · 55ab803 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  · 729a3ef declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  · 2d6e61e declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  · 86f3f29 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 1424 added line(s) in 7 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

**On the pick**, the end-to-end set passes:
- `test_migrations 10`
- `test_terminal_organ 23` (`Ran 23 tests in 23.665s` · `OK`)
- `test_living_loop 20` (`Ran 20 tests in 38.970s` · `OK`)
- `test_walk_join 1`
- `test_full_loop_rehearsal 1`
- `test_walking_skeleton 5`
- `test_console_holds 27`
- `test_worker_seams 13`
- `test_suite_integrity 6`

`test_archmap` is still RED (A8, the landing step): `Ran 9 tests in 3.758s` · `FAILED (failures=1)`. A scratch regeneration differs from `main`'s map ONLY by the unit's own additions:
- `391 → 393 public symbols`;
- `CardHolds`' line;
- `class CorrectionHold`;
- `def correction_holds`;
- `124 → 125 migrations`;
- the `0125_…` row.

`main` still ends at 0124.

On the branch's own base, `check_landing --base 64b004d7 --head HEAD` gives `✓ all five checks clean`.

**Cleanup.**
- My container `spine-intake-test-pg-4523` was left up by the last pick run. It was removed with `docker rm -f -v` (rc 0), and the filter count is now 0.
- No test process of mine is left.
- The worktree porcelain is 0.

### 11.9 · Not done, and what stays with the hand or the founder

- **A1** (the two-process window) is unchanged. The `ponytail:` in `_corrected` names it.
- **A7, A8 and A9** stay as the hand recorded them:
  - A7: the sweep re-opens a task after a human's resolve;
  - A8: the architecture map is regenerated at landing;
  - A9: the console panel's calm sentence.
- **E-b's cost, named.** A reopen with nothing new to confess never returns. An example is a reopen made only to finish an earlier confession's last inch. That reopen falls outside canon's row 1442, which says a reopen is for a correction. The founder may rule otherwise; until then it holds conservatively.
- **For the digest, one question in four shapes.** What is owed to a harmed person the machine will never reach or task:
  - `never_sent`;
  - `no_last_inch` (their own revoked declaration);
  - `no_last_inch` (no delivery row at all);
  - `correction_unreadable` (the correction's own record cannot be read).

  The return HOLDS on all four and decides nothing (ruling 100).
- **Not run:** `db/apply_harness.py` and the planner measurement for index 0125, as before.

### 11.10 · Revert

- **The third cure alone:** `git revert 27eca118 4d29ac6b`. That restores `7a0c070a`'s refused B4 reading, so do not do it alone.
- **The whole unit:** `git revert 27eca118 4d29ac6b 7a0c070a 99bdd4c5 672b6e05` (five commits, newest first).

Cost: this worker only, about 0.78 M tokens across all four rounds, read from the harness's remaining-token counter. That is about 0.44 M for the unit, 0.18 M for the first cure, 0.08 M for the second, and 0.08 M for this third cure. No agents were spawned.
