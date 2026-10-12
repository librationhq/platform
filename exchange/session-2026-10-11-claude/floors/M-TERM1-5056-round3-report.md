*Saved verbatim by the orchestrating hand from worker 5056's round-3 SubagentHandback message (M-TERM1 round 3 on doors 5060 r2 and 5061 r2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:47 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5056, TERM-1 round 3: the human terminal, the stage-true DRAFT lines, the ceiling wording, the stale vitest title, and the item-shape guard. All five code items are done and committed, and every check passed on the final tip. Committed locally only. Nothing pushed or fetched, no pull request, no landing.

## Measured state (times from `date`, IST)
- **Round 3 opened at 01:57:18 on 2026-10-12.** W HEAD was `6fd610ac5`, porcelain 0, `.pyc` 0, containers matching 5056: 0. `web/node_modules` from round 2's `npm ci` was present and ignored.
- **The session limit stopped me at about 02:30.** Your message says I stopped at the `dispose_not_campus` cure. That is not what the record shows:
  - every code commit of round 3 was already made, the last being `a7664287d` (listed below);
  - I was partway through the module pass; the last capture before the stop is `r3m-j5.txt`, written at 02:29.
- **On resume at 05:36:04:** HEAD `a7664287d9a770bdfe05a15247d7d1202a4a6cff`, porcelain 0 lines, containers matching 5056: 0 (no leftover). W held 69 `.pyc` files; they are mine, from my journey-4 run at 02:28, whose subprocess drops `PYTHONDONTWRITEBYTECODE`. I cleaned them at the end (count 0).
- **What remained after the stop, done after resume:** eight modules (console_holds, confession, correction, verification, store_terminal_holds, tenancy_guard, fictional_register, suite_integrity), the four scanners, `npm test`, `tsc`, archmap, the person-data scan and the cleanup.
- **Closed at 05:45:31:** HEAD unchanged, porcelain 0, `.pyc` 0, containers 0.

I read both round-2 door reports whole:
- `DOOR-TERM1-a-r2-5060.md` (170 lines), verdict "**Verdict: SAFE.** My round-1 blocker (B1) is cured … Nothing blocks; the strongest advisory is A1 — the new DRAFT console line is untrue for some of the holds it is shown for."
- `DOOR-TERM1-b-r2-5061.md` (146 lines), verdict "**Verdict: SAFE.** Round 1's block is cured … One terminal path outside the organ still closes over an unconfessed harm: the human act `dispose_not_campus`."
- Both are under `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/floors/`.

## What I built (round-3 numstat is `git diff --numstat 6fd610ac5 HEAD`)
| file | round 3 | whole branch from a2eed0dfb | sha256/16 at tip |
|---|---|---|---|
| packages/spine/triage/ratify.py | +22 −0 | +22 −0 | 0d6adb2784c33cb5 |
| packages/spine/worker.py | +12 −3 | +63 −0 | 78290c2591336e0c |
| packages/spine/tests/test_terminal_correction_hold.py | +96 −3 | +546 −0 | 376fa7b7585845ef |
| packages/spine/tests/test_ac15_worst_night.py | +50 −0 | +1512 −0 | 84693c15234be68e |
| web/src/console/Holds.tsx | +48 −16 | +63 −6 | 4fbf9862f09f3ee4 |
| web/src/console/Holds.test.tsx | +55 −2 | +89 −1 | e18701fe2707f17f |
| packages/spine/notify/correction.py | unchanged | +33 −3 | edcd0c3436c90312 |
| packages/spine/console/holds.py | unchanged | +12 −5 | 4daaf601aa1a92ad |
| ARCHITECTURE_MAP.md | unchanged | +3 −1 | 7a2ef0d8ef4ac302 |

### Item 1 — the human terminal (door 5061 A1)
- **533c3481a, witness.** In my witness module, door 5061's V1 and V2 drives, each as its own subtest:
  - V1: `_turned_away`, then `issue_correction`; the beat sends the card back to `triaged` holding `awaiting_confession`;
  - V2: a card that never left triage.
  - Each must raise a `ValueError` carrying "DRAFT, not locked" and the hold's machine word, with the card still `triaged` and no `report.dispositioned` staged or sealed. A control card disposes.
- **1021bdcff, AC-15 extension.** Each interleaving runs a new step, "late guidance harm — the human disposition":
  - a stray report is browned out into `triage_review`;
  - a harm correction is named on it through `POST /cards/{id}/corrections`;
  - `POST /cards/{id}/not-campus` follows.

  The sixteen invariants judge the record after it, and the run asserts 409 and DRAFT words.
- **d60b527c9, cure.** `dispose_not_campus` asks `correction_holds` (the same read as the organ and the panel) after its base check, and refuses while the read is non-empty. The refusal is `"DRAFT, not locked: a harm correction on this card is not yet made right (<reasons>), and 'not ours' would close the card over the people it names. Nothing was written."` The console route already maps a `ValueError` to 409 with that sentence as its detail. The read-before-lock window carries a `ponytail:` comment.
- **a7664287d, my own slip, cured.** The new step's beats ran without a signer, so the stray card's events were never anchored. Once the act refused and the card stayed open, the export read `RED [merkle]` (diagnosed with a scratch driver: four events, `card_merkle` leaves missing). Every beat of the step now passes the authority.
- **The census of human acts that write a terminal base.** I checked every production `commit_action(` call and every `UPDATE spine.cards`. The only named-human act that writes a terminal base is `dispose_not_campus`, now covered.
  - The other terminal actions are `seal_proof`, `close_unverified` and `reterminalize`; all three are the organ's and are covered.
  - `late_not_campus` and `merge` have no production caller.
  - `reopen_for_correction` (human) goes to `reopened_for_correction`, which is not terminal.
  - `ride_back` and `verification` move the resolve axis only.
  - `walk.py`, `pipeline.py` and `route/apply.py` write non-terminal bases.

  This agrees with door 5061's table.

### Item 2 — the DRAFT line by stage (doors 5060 A1 / 5061 A4)
- **6ef541adc, vitest.** A `last_inch_open` hold must show "A harm correction on this card waits for a person to be reached." and not the confession line. An id-less `awaiting_confession` and a `reopen_not_sealed` must each show neither line and no calm.
- **feb3fe991, cure.**
  - The confession line shows only for `awaiting_confession` with a correction id, `correction_not_sealed` and `correction_unreadable`.
  - The reach line shows for `last_inch_open`, `unreached`, `never_sent`, `no_last_inch` and `reach_unreadable`.
  - Pre-correction reopens and `returns_to_triage` say nothing.
  - One DRAFT mark per card. `CorrectionHold` gains the optional `correction_event_id`.
  - No line carrying a ⚑ changed (`grep -E '^[-+]' | grep -c ⚑` → 0).

### Item 3 — the ceilings (door 5061 A3 and item 4(2); door 5060 A5)
- 6286dcfec, in `_terminal` and the witness module's docstring:
  - ceiling (3) now says a pending card's reopen lets a confession run and clears only an `awaiting_confession` hold; for an open-ended hold it clears nothing, and the same hold then holds the return;
  - an `active` card held by an open-ended hold has no exit in the tree, stated as door 5061's reading, not driven;
  - the §42 cite now says the batch file is in the hand's session records and not yet in this tree.
- 215748362 adds round 3's failure mode to the witness module's list.

### Item 4 — the stale vitest title (door 5060 A3)
- cff9154ed changes the title only. It read "… — the panel stays silent" and now reads "… — no calm line, whatever else the panel says". Its assertions are byte-identical.
- Per the hand's reading, a title is not an assertion, so no register entry.

### Item 5 — the item-shape guard (door 5060 A6)
- ade5eafb4 adds a vitest: `correction_holds: [null]` must be admitted amber.
- 1f10107f3 is the cure: the shape check requires each item to be an object with a string `reason`. Anything else takes the existing amber branch.

## Every red, then its green (worker 5056)
- **V1/V2 on 6fd610ac5 + witness:** both subtests `AssertionError: ValueError not raised : 'not ours' closed a card over a harm correction nobody confessed` / `Ran 1 test in 42.855s` / `FAILED (failures=2)`. On the cure: `Ran 1 test in 25.733s` / `OK`.
- **AC-15 extension on the pre-cure act:** `Ran 3 tests in 122.333s` / `FAILED (failures=9)`, three per interleaving:
  - `no lost obligation: card … sealed report.dispositioned at seq 65 over the harm correction …, sealed before it and confessed by nothing … (the card now reads base 'closed_not_campus', correction_holds [{… 'reason': 'awaiting_confession', 'people': 1}] …)`;
  - `no false-green proof: … is terminal unsealed`;
  - `200 != 409`.
  - After the anchoring fix, re-shown on the pre-cure act: BEFORE, same three failures, `Ran 1 test in 50.525s` / `FAILED (failures=3)`.
  - Green on the tip: `Ran 3 tests in 133.862s` / `OK`.
  - Between those runs, the first module run on the cure without the anchoring fix gave `FAILED (failures=3)`, each `RED [merkle] … a stored leaf does not equal sha256(0x00 ‖ row_hash)`. That was the slip above.
- **Stage vitest before the cure:** `Unable to find an element with the text: A harm correction on this card waits for a person to be reached.` and `expected <div class="escwhat"></div> to be null` / `Tests 2 failed | 33 passed (35)`. On the cure: `Tests 35 passed (35)`. Sabotage (`CONFESSION_STAGE.has(h.reason)` replaced by `true`): `Tests 3 failed | 32 passed (35)`. Restored.
- **Shape vitest before the cure:** `TypeError: Cannot read properties of null (reading 'reason')`, `expected null to be truthy` / `Tests 1 failed | 35 passed (36)`. On the cure: `Tests 36 passed (36)`.

## Changed assertions
**No pre-existing assertion changed, so no register entry.** In assertion code:
- AC-15 gains assertions only.
- My witness module gains a test only.
- In `Holds.test.tsx`, my round-2 case's fixture gains `correction_event_id: CORRECTION`. That case is new in this branch and not on main; its `expect`s are unchanged.
- The one title edit is described in item 4.

## Modules on the tip a7664287d, each once except as disclosed (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5056 PYTHONPATH=W python3 -P -m unittest packages.spine.tests.<m>`, one per call)
| module | result |
|---|---|
| test_terminal_correction_hold (run at 215748362; only AC-15 changed after) | `Ran 7 tests in 80.891s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 133.862s` / `OK` (48 named assertions: 27 measured, 21 not-applicable by citation) |
| test_terminal_organ | `Ran 28 tests in 55.177s` / `OK` |
| test_living_loop | `Ran 20 tests in 87.014s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 52.922s` / `OK` |
| test_journey_2_operator_accepts | `Ran 1 test in 44.414s` / `OK` |
| test_journey_3_recipient_guided | `Ran 1 test in 38.393s` / `OK` |
| test_journey_4_maintainer_recovers | `Ran 1 test in 59.373s` / `OK` |
| test_journey_5_verifier_establishes | `Ran 1 test in 57.847s` / `OK` |
| test_console_holds | `Ran 25 tests in 31.527s` / `OK` |
| test_confession | `Ran 53 tests in 28.030s` / `OK` |
| test_correction | `Ran 7 tests in 18.561s` / `OK` |
| test_verification | `Ran 47 tests in 211.734s` / `OK` |
| test_store_terminal_holds | `Ran 21 tests in 26.154s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 23.356s` / `OK` |
| test_fictional_register | `Ran 13 tests in 15.686s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 46.965s` / `OK` |
| test_console_panel_sentences | `Ran 16 tests in 0.151s` / `OK` |
| test_readability_floor | `Ran 4 tests in 0.038s` / `OK` |
| test_console_design | `Ran 20 tests in 0.233s` / `OK` |
| test_console_lexicon | `Ran 17 tests in 0.727s` / `OK` |

- `npm --prefix W/web test`: `Test Files  11 passed (11)` / `Tests  376 passed (376)`.
- `tsc -p web/tsconfig.json --noEmit`: exit 0. This is beyond the brief and read-only.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data guard:
  - whole branch: `added lines scanned: 2343 | lines with kinds: 0 | whole-text kinds: []`;
  - round 3 alone: `added lines scanned: 283 | lines with kinds: 0 | whole-text kinds: []`.
- Containers 0. Porcelain 0. `.pyc` 0 after cleanup.

## Findings I did not cure
1. **AC-15's `no false-green proof` would fail any lawful `closed_not_campus` card.** It demands a proof seal (`card.proof_finalized` or `card.reterminalized`) of every terminal card, and a not-campus card never carries one. It went red in my pre-cure runs for that reason as well as for the harm. The invariant is maker 5022's, and changing it would be a checker change. On the cure the stray card never reaches a terminal, so the invariant is not exercised there. The AC-15 docstring says so.
2. **The organ's verdict-error return carries an unconfessed harm correction back to `triaged`** (V1). AC-15 counts `card.reterminalized` as a terminal seal, so V1 would fail AC-15's invariant at that return, which is not a terminal. I drove V1 only in my own module, not in AC-15. This is the corner `_verdict_errors`' `ponytail:` already refers to him.
3. **Owed, not run:** `test_triage_exits`, `test_disposition_preflight`, `test_human_act_actor`, `test_writer_order`, `test_overlay_release`, `test_stale_clock` and `test_console_text_boundary` drive `dispose_not_campus` or its route but are not on the brief's list. Read, not run: every one sets `app.tenant_id` on its connection (`correction_holds` asserts the session tenant).
4. **Still standing:** the race (both doors' A1, P2, unwitnessed); `LateDisposition.tsx:96` (pinned strings, a separate item); and door 5061's A2 on founder-batch item 42's option (1), which is the hand's batch to correct.

## Doors owed on the tip
The ruling-147 design door over the two DRAFT lines and their face, which must be fresh and must not have built them, plus re-checks by door 5060 (ordinary) and door 5061 (64(b)).

## Slips, disclosed
- **The AC-15 step shipped without a signer** in 1021bdcff. I caught it on the module run and cured it in a7664287d, with the red re-shown.
- **More runs than once each.** AC-15 ran twice in the module pass because of that cure, plus one BEFORE class re-shown red and two runs of the scratch diagnostic driver (`<scratchpad>/5056/drv/ac15diag5056.py`). The red, green and sabotage evidence came from single-test and single-file runs.
- **My journey-4 run wrote 69 `.pyc` files.** I deleted them.
- **The commit order splits the stage cure into two commits:** the vitest red at 6ef541adc, the cure at feb3fe991. Between them, `tsc` would refuse the test file's new `correction_event_id` fixture field; it passes at the tip.
- No `cd` in any chain, no `&`, no shell variable named `path`, no walled path opened, no other worker's container touched.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/term1-correction-hold-5056 revert --no-edit a7664287d9a770bdfe05a15247d7d1202a4a6cff 2157483621839401d4de457ed0e41dd8632a614c 6286dcfece144ecf81ed14b227bff30fe06a3387 1f10107f317e41560cbe6b1d1f86fa767993a5d8 ade5eafb41e930b30b2e5ef891ed1e30c4aabc5d cff9154ed39d99a002e4127010d9318bdbe0a391 feb3fe9917ebd8574be125b73ba28bb1c75dc5cd 6ef541adc18d9b9ce82bb32f76dab94d9c11752b d60b527c95d35f9d95ef46f99afdfe39b95d91bb 1021bdcff9c70be5daf49aacda06505b2a6c88f9 533c3481a1671f15e0f6380f95f9b626803115bb`

That reverts round 3. Rounds 2 and 1 follow as in my earlier reports. For the whole branch: `git -C <W> revert --no-edit a2eed0dfb..a7664287d`.

**Branch tip (local, not pushed):** `claude/term1-correction-hold-5056` at `a7664287d9a770bdfe05a15247d7d1202a4a6cff`.

Captures are in `<scratchpad>/5056/`: `r3-v-red.txt`, `r3-v-green.txt`, `r3-ac15-red.txt`, `r3-ac15-red2.txt`, `r3-diag.txt`, `r3-diag2.txt`, `r3-vitest-red.txt`, `r3-vitest-green.txt`, `r3-vitest-sab.txt`, `r3-vitest-shape-red.txt`, `r3-vitest-shape-green.txt`, `r3m-*.txt` and `r3-npm-test.txt`.
