*Saved verbatim by the orchestrating hand from worker 5037's SubagentHandback message (DOOR-AC4-a, the ordinary door over AC-4; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:55 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5037 — AC-4 overlay and confirmed-handoff matrix (maker 5006), branch `claude/ac4-matrix-5006`, `a2eed0dfb..32fdd1a1e`

The harness refuses sub-agent report files, so this report comes back as a message. All times are IST, read from `date`. No commands were chained with `&`. I wrote nothing in W or in H. My scripts and logs are in `<scratchpad>/5037/`. The export was at `/private/tmp/claude-501/5037/`, as the brief named it, and I deleted it at the end.

## Measured opening and close
- **Opening, 19:26:56.**
  - W HEAD: `32fdd1a1e8446e439b6ca9caad031608760d8043`.
  - `git status --porcelain`: empty.
  - Containers: `spine-intake-test-pg-5024`, `-5028`, `-5021`, `-1019`, `-732`. None named 5037.
- **Close, 19:51:20.**
  - HEAD unchanged; porcelain 0 lines.
  - W has three ignored `__pycache__` directories. Their files are dated 19:21:15, before I opened, so they are not mine.
  - H's porcelain matches the session-start snapshot.
- **One 5037 container was left behind, and I removed it.**
  - It was created at 14:15:18Z (19:45:18 IST), inside the `test_console_holds` run.
  - `test_console_holds.py:220` calls `db_util.start_db()`, and nothing in that file calls `stop_db`.
  - I removed it with `docker rm -f -v spine-intake-test-pg-5037`.
  - `docker ps -a --format '{{.Names}}' | grep -c 5037` then returned **0** at 19:51:48.
- **Disclosures.**
  - My first background run exited 127 before any test ran (zsh has no `time -p` command). I re-ran it with `/usr/bin/time -p`.
  - The W runs used my cwd (H) with `-P` and `PYTHONPATH=W`. Imports resolve from W, and the module also inserts W's root itself (`:204`).

## Items

**1. Commits, numstat, map.**
- `git rev-list --count a2eed0dfb..32fdd1a1e` returned **3**.
- The parent chain is linear: `a2eed0dfb` ← `9db2c0808` ← `76d545c9a` ← `32fdd1a1e`.
- `git diff --numstat a2eed0dfb..32fdd1a1e`:
  - `2 1 ARCHITECTURE_MAP.md`
  - `1251 0 packages/spine/tests/test_ac4_overlay_handoff_matrix.py`
  - No other file.
- Per commit: `9db2c0808` is 1246/0 on the module; `76d545c9a` is 2/1 on the map; `32fdd1a1e` is 28/23 on the module.
- sha256/16 and line counts at the tip: `37a17635ba485981` / 1251 (module) and `07811ddf4931f06a` / 1619 (map). Both match the report.
- The map diff moves 163→164 files and 154→155 `test*.py`, and lists the new name.
- `python3 -P W/tools/archmap.py --check` printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit=0.

**2. The published lists.**
- My script imported the module from the export and called `_model_exits()` and `_merge_producers()`.
- The phases match the model:
  - It printed `PHASES == nonterminal bases: True`.
  - The model's nonterminal bases, in enum order: `['received', 'understanding', 'triage_review', 'triaged', 'routing_exception', 'active', 'resolved_pending_proof', 'reopened_for_correction']`.
- The typed EXITS table equals the derived exits for all 8 phases (True ×8).
- I checked the exits test is not vacuous. I widened `late_not_campus`'s guard to `(ACTIVE, TRIAGED)` in the export's `statespec/model.py`. `test_the_terminal_exits_are_the_models` then failed with "Items in the second set but not the first" (Ran 3, FAILED failures=1). I restored the file; `cmp` against the tip returned 0.
- **The merge scan is non-vacuous.** I appended `_AC4_DOOR_PLANT = "merge"` to the export's `route/apply.py`. The result: `AssertionError: Lists differ: ['route/apply.py:626'] != []`, "Ran 3 tests in 0.411s / FAILED (failures=1)". Restored; `cmp` 0.
- **The scan has a gap:** `f"merge"` gets past it ("Ran 3 tests in 0.427s / OK"). See A3.
- Outside Python, SQL migrations name `'merged'` only in filters (for example `0003:50,70`, `0126:42,46`). None of them produces a merge.

**3. Direct writes.**
- I grepped the module for `INSERT INTO|UPDATE |DELETE FROM|_set_phase|set_phase|spine\.cards|execute\(`. There is no `_set_phase`-like helper and no card-row write in the matrix. What the grep found:
  - **`:513` and `:1083`:** `INSERT INTO spine.oncall_contacts`. These are fixture rows (C-W15's shape; no route configures on-call).
  - **`:907–911`:** `UPDATE spine.emergency_handoff_attempts` inside `gh.handoff_named(self, "eh_attempt_immutable")`. This is a refusal probe in a savepoint, asserting sqlstate 23514 and the constraint name. It writes nothing.
  - **`:938–940`:** `UPDATE spine.cards SET base = 'closed_not_campus'` inside `assertRaises(CheckViolation)`, asserting `overlay_blocks_terminals`. This is a refusal probe in test_d, outside the matrix. The connection is autocommit (`test_living_loop.py:420`), and nothing is written.
- Helpers the module borrows:
  - `_second_tenant` inserts a tenant and copies graph/operator rows (`test_governed_handoff.py:2583–2594`). Fixture only.
  - `cutc_after_entry` and `cutc_leases_expired` only poll the database clock (`:3359–3370`).
- Product functions the module calls without a route, all named in its docstring: `enter_understanding` (`:550`), `record_poll` (`:590`), `fold_staging`, and `commit_action` (as the probe).
- The build asserts every card at `(phase, "engaged")` (`:553–555`).

**4. The 32 traces.** My W run of the module, tallied with awk over its table, gave:
- (a) 32 PASS
- (b) 32 PASS
- (c) 32 N/A
- (d) 28 PASS and 4 N/A
- (e) 32 PASS

The maker's figures agree. Each sabotage below ran the `AC4AckOnFirstContact` class in the export, and each file was restored with `cmp` = 0 against `git show 32fdd1a1e:<file>`.

- **(a), first attempt: the route stages the seal twice** (`api/app.py:463`, `if not already:` changed to a loop over two).
  - Result: "Ran 4 tests in 25.025s / FAILED (failures=2, errors=8)".
  - It is red, but not at (a). The performer would not act on a card with two deflection seals, so the drive failed at `:806` (`[] != [(0, 'observed', 'accepted')]`). That left the (a) cells NOT RUN.
- **(a2): a second seal staged by `confirm_handoff`, after the performer had acted.**
  - Result: "Ran 4 tests in 29.315s / FAILED (failures=8)". All 8 failures are at obligation (a): "AssertionError: 2 != 1 : the deflection was sealed twice".
  - (b) passed on all 8, and test_b, test_c and test_d passed.
  - **So (a) catches this sabotage on its own.**
- **(b), first attempt: `confirm_handoff` sets served slots to `discharged`.** The store refused it (`CheckViolation … "discharge_is_sealed"`), so this hit the store's own constraint, not (b).
- **(b2): `confirm_handoff` sets an unserved slot to `served`.**
  - Result: "Ran 4 tests in 33.078s / FAILED (failures=1)", at `(phase='active', obligation='b')`: "Lists differ: [(0, 'served')] != [(0, 'unserved')]".
  - **So (b) catches it on its own**, on the one card that has an owed slot.
- **FX-2: the governed fact names the wrong artifact digest.** I replaced `artifact_sha256` in `spine.eh_contact_payload` (`0127:1400`) with the digest of `'door-5037'`.
  - Result: "Ran 4 tests in 31.645s / FAILED (failures=8)". All 8 failures are test_b, one per phase.
  - Every matrix cell, test_c and test_d passed.
  - **So the artifact half of the pairing catches it.** The timing half is a different story; see A5.
- **(d) refusals.** `early_not_campus` goes through the route (409, "emergency overlay is still live"). The other exits go through `commit_action` and assert `"overlay" in holds`. `seal_proof` additionally asserts the terminal organ's `guard` hold.
- **(d) release.** The overlay is shown released after confirmation in outcomes 1–3 (`_released` at `:812`, `:1003`, `:1050`).
- **The four (d) N/A cells are true of the model only for that prior.**
  - The derived walk gives `('reopened_for_correction', 'resolved_pending_proof') []`.
  - The same walk also gives `['reterminalize']` as a terminal exit under a live overlay for three other priors: `closed_not_campus`, `closed_unverified` and `resolved`.
  - The product cannot reach those three. `intake/intake.py:113` is the only writer of `'engaged'`. The only other overlay writes are `api/app.py:502` (`contact_attempted`) and `triage/release.py:53` (`handoff_confirmed`). This confirms the maker's F3. See A2.
- **(e).** `_PAGE_OWED` (`triage/handoff.py:922–923`) is: `page_id IS NULL AND phase<>'human_confirmed' AND (phase='manual_required' OR first_due_at<clock_timestamp())`. Outcome 1 is asserted to have no page. Outcomes 2–4 each have one page row and one sealed `page.sent`, with the chain recomputed.

**5. F2 reproduced, and graded P1.**
- **Reproduction.** In the export, I wrapped the D-7 ending (`test_living_loop.LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT`) in a subclass. The only addition is `gh.cutc_ratify(self, contacts=(gh.CUTC_DESK,))` first. The card in that test carries **no overlay**. The terminal organ printed:
  `{'resolved': 0, 'returned': 0, 'held': [{'card_id': …, 'layer': 'coverage', 'detail': 'event seq 1 (card None) is covered by no verified checkpoint — it cannot ride inside a green proof\nanchored: card … (checkpoint …)'}]}`
  - Result: FAIL at `test_living_loop.py:2684`, "Ran 1 test in 21.115s / FAILED (failures=1)".
  - Control, the same test unmodified in the same export: "Ran 1 test in 22.053s / OK".
- **The rule, read on main.**
  - `proof/verify.py:542–547`: the loop over events, with `_fail("coverage", …)` at 544–547.
  - `worker.py:1223–1228`: the chain organ anchors only `e.card_id IS NOT NULL` (`:1227`).
  - `0127:654`: the ratification proof is staged with card `NULL`. The revocation is staged the same way at `:677`.
- **The blast radius.** The organ makes one whole-tenant export per beat (`worker.py:1559–1569`). When the verdict fails, every organ move is held (`:1593–1597`): `seal_proof`, `reterminalize`, `reopen_verdict_error` and `close_unverified`. I drove `resolved` only; the other three I read.
- **Grade: P1, confirmed.** On a campus that ratifies the standing artifact FX-2 requires, the terminal organ ends no card. That contradicts AC-1's clean-seed run, which needs `resolved` plus verifier success. It fails closed, with the hold named, so it is not P0.
- **What still works:** the human not-campus terminal is not gated. The module's own test_d closes a card `closed_not_campus` on an artifact campus and gets 200.
- **Which test would catch F2, and whether any does.** The D-7 ending would, as shown above. Nothing does today:
  - Tests that reach `resolved` through the terminal: `test_journey_5_verifier_establishes.py`, `test_proof_export.py`, `test_living_loop.py`, `test_terminal_organ.py`.
  - Tests that ratify an artifact: `test_governed_handoff.py`, `test_governed_handoff_races.py`, `test_overlay_release.py`, and the new module.
  - The only module in both lists is the new one, and it ratifies after the terminal beat on purpose.

**6. F1 reproduced.**
- **The second unanswered entry is recorded nowhere: confirmed.** My W run printed exactly the maker's line:
  `AC4_DESK_FAILURE after the second unanswered entry: {"episode": ["queued", null, false], "attempts": [[0, "prepared", "unavailable", "claimed", 2]], "organ": {"recovered": 1, "restored": 1, "claimed": 1, "entered": 1, "unknown": 1, "deadline_missed": 1, "manual": {}}}`
  - What the code does:
    - `handoff.py:1305–1308` writes `actual_result_kind=%s, result_provenance='accept_result'`.
    - After the restore, the attempt still carries generation 1's `unavailable` (lease generation is now 2).
    - So generation 2's write is identical, and `0127:1083` (`IF NEW IS NOT DISTINCT FROM OLD THEN RETURN NEW; END IF;`) returns it unchanged. That happens before the accept-result branch at `:1113–1121`, which would have moved the row to `reconcile` and sealed `outcome_observed`.
  - The organ's own output counts `unknown: 1`, while the record holds nothing for that entry.
  - **Adjudication check.** `exchange/PRESUMED_RULINGS.md:1108` (PR-91) names a "repeated unavailable no-op". Its witness, `test_governed_handoff.py:2076`, repeats the write inside the same reconcile state, not a fresh entry in a later lease generation. Whether PR-91 meant to cover this case is not established.
  - **Grade: P2 on my reading.** The hold stays live, the first silence paged the on-call human, and the card stays held. But the episode reports a second desk outage as `queued`, and one entry into the desk goes unrecorded. It is P1 if the sealed lane's desk-failure obligation requires every entry to be recorded; that list is SEALED — PENDING.
- **`cascade: none_configured` (`handoff.py:1394`): confirmed, and already ruled.**
  - `evals/records/the-47-mind-outputs-2026-08-29.sql:621` records "founder RATIFIED 2026-08-28 … cascade: none_configured — §8.4's never-a-pretended-NOC". The same choice appears at `0120_the_page_lane.sql:57`, `paging.py:135–139`, and `handoff.py:1382` ("no second on-call, no cascade").
  - It is a ruled design, not a defect. Whether it meets AC-4's sealed "desk failure" obligation is the founder's call.

**7. The investigation's two cites: both wrong, as the maker said.** I read them with `git show a2eed0dfb:<file> | awk`.
- **Races `:139–140`:** `duplicate = encoded(self.entry)[:-1] + b',"lease_generation":1}'` / `self.assertEqual(self.fake.accept(base, entry=duplicate).status, "conflict")`. That is a duplicated JSON key in the entry, refused as `conflict`.
  - Receipt idempotency is elsewhere: `:89` (`test_reopen_and_same_payload_keep_first_entry_despite_new_permit`) and `:153` (`test_two_concurrent_accepts_have_one_receipt`).
- **console_holds `:794`:** `test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`. It is about audiences and notices, not the overlay. It actually shows a card *can* get past two holds, so it is no witness for "premature terminalization: met".

**8. Module runs** (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5037 PYTHONPATH=W python3 -P -m unittest …`, one per call).

| Module / command | Result | Wall |
|---|---|---|
| test_ac4_overlay_handoff_matrix | "Ran 12 tests in 388.660s / OK" | real 389.59 (6.5 min; the maker measured 7.1) |
| test_overlay_release | "Ran 11 tests in 43.304s / OK" | real 44.19 |
| test_console_holds | "Ran 25 tests in 27.681s / OK" | real 28.59 |
| test_suite_integrity | "Ran 6 tests in 41.132s / OK" | real 41.38 |
| test_fictional_register | "Ran 13 tests in 13.789s / OK" | real 13.92 |
| person-data scan, `non_fictional_pii` over the added lines of `git diff -U0 a2eed0dfb..32fdd1a1e` | "added lines: 1253 lines with kinds: 0 whole-text kinds: []" | — |
| `docker ps -a … \| grep -c 5037` at the end | **0** | — |

- The leftover container in my run was `test_console_holds`'s, not `test_stale_clock`'s.
- The maker's attribution is consistent with that: in its run, `test_stale_clock` ran after `test_console_holds`, and `start_db` removes any container of the same name first. That would hide the earlier leftover.

**9. Trailers.** `git interpret-trailers --parse` shows the same two trailers on all three commits:
- `Claude-Session: local_a946506c-a00e-4098-95fa-6fb3f4402040`
- `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`

There is no `Landing-Basis` trailer; these are branch commits, not a landing. The author identity is the repository's usual one: 948 of the 1166 commits on main share it.

## BLOCKING
**None.**

## Advisory
- **A1. (d) on `active` cannot show that the overlay is what blocks the terminal.**
  - `commit_action` builds `holds` from every live clause (`route/apply.py`, `_guard_and_effect`), whatever actually refused the move.
  - The maker's own `sab1.log` shows `active … PASS (3 refused)` with the overlay clause removed: the card's other holds still refuse.
  - The other six phases with exits do carry signal.
  - A sharper check would assert `holds == ("overlay",)` where the card has no other hold, or name active's other holds in the cell.
- **A2. The reopened-phase N/A has no tripwire.**
  - `test_the_terminal_exits_are_the_models` compares only the `(reopened_for_correction, resolved_pending_proof)` key.
  - The model's three other live-overlay reopened keys, each with `reterminalize` as an exit, are never compared.
  - The merge N/A has a scan that turns red when a producer lands. This N/A has none: if an `overlay_engage` or `overlay_reengage` producer lands, nothing in this module turns red.
- **A3. The merge scan's limits are wider than its comment says.**
  - An f-string (`f"merge"`) gets past it (measured above), because f-strings no longer tokenize as `STRING`.
  - The `ponytail:` comment names constants and `REFINEMENT` lookups as the limits, not f-strings.
  - It scans only Python under `packages/spine`. Today the SQL migrations contain only readers of `'merged'`.
- **A4. The docstring overstates "through its production caller where one exists".** `close_unverified` has a producer, the terminal organ's ride-back window (U-CU, named at `test_console_holds.py:94–95`). The module drives it only through `commit_action`.
- **A5. FX-2's timing half is never tested on a late handoff.**
  - The "fires within the seed clock" half is asserted only in outcome 1, where entry is inside the clock by construction.
  - test_b's docstring names the failure mode "a handoff that fires late is credited as on time", but the module has no trace where the fact fires late.
  - `test_governed_handoff_races.py:1424` asserts the late (`False`) case, but separately. That is the "measured apart" the pairing was written to fix.
- **A6. (b) shows nothing is destroyed; it does not show that work continues beneath the overlay.**
  - The handoff window's beats pass no understanding bundle, so the early-phase cards could not have advanced anyway.
  - The statespec's "tracks continue beneath" (the `overlay_engage` source string) is therefore not witnessed. This is a reading of "preserve" for the hand, not a defect.
- **A7. Landing order.** The module cites `exchange/FLOOR-ENUMERATIONS.md` §AC-4. That file is untracked in H and not on main; the module's own docstring says so at `:12–13`. Landing the module first would leave the citation pointing at nothing.
- **A8. Pre-existing, not in this change: `test_console_holds.py:220` leaks a container.** It starts a database and never stops it, leaving `spine-intake-test-pg-<worker>` running.
- **A9. Commit attribution.** The commits name Claude Fable 5.1, from the brief, rather than the maker's own model. The hand's STATE note says the landing is squashed, so main would not be misattributed. That is the hand's call.
- **A10. F2 (P1) and the second-entry half of F1 (P2 on my reading) are product findings for the hand.** They are not blocks on this module, which names both plainly (docstring `:166–175`, test_c `:1182–1190`). The `cascade: none_configured` half of F1 is a founder-ratified design (item 6).

## Could not verify
- How the module behaves on CI's Python 3.12, and its flake rate. Each module ran once.
- Whether other suites already refuse my sabotages (a2), (b2) and FX-2: `test_governed_handoff`, `test_governed_handoff_races` and `test_overlay_release` were not run under them. So the doctrine's second condition ("no end-to-end test already refuses that sabotage") is not established for those three witnesses.
- What the desk-failure episode does after the second silent entry's lease expires, beyond the printed state. The 30-minute stale-page arm was not run, as for the maker.
- Whether the standalone verifier under `verifier/` refuses an artifact campus's route export for the same coverage reason. I drove only the in-process terminal organ.
- F2 for `reterminalize`, `reopen_verdict_error` and `close_unverified`: read in `worker.py:1593–1597`, not driven.
- Whether PR-91's "repeated unavailable no-op" was meant to cover a fresh entry in a later lease generation.
- The sealed lane's list (SEALED — PENDING): whether the module's five traces outside the matrix are what that lane means, and whether F1's second-entry half rises to P1.
- Shard 6's total wall time with the new module in it.

SAFE
