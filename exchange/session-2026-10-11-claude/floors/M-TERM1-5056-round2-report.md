*Saved verbatim by the orchestrating hand from worker 5056's round-2 SubagentHandback message (M-TERM1 round 2 on doors 5060's B1 and 5061's addendum; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:27 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5056, TERM-1 round 2: door 5060's B1 and door 5061's addendum. Committed locally only. Nothing pushed or fetched, no pull request, no landing.

**Measured opening (times from `date`, IST).** I started at 00:45:40 on 2026-10-12 and finished at 01:25:38.
- W HEAD was `6ce2bdd0421507f0b49d1dc9fab3d98bab3d4d1a`, porcelain 0 lines, containers matching 5056: 0.
- W held **69** ignored `.pyc` files, not the 66 your message said:
  - 66 are timestamped 21:07, from door 5060's journey-4 subprocess;
  - **3 are mine**, timestamped 20:36: `packages/__pycache__/__init__…`, `packages/spine/__pycache__/pii…` and `packages/spine/__pycache__/__init__…`. My round-1 person-data scan ran without `PYTHONDONTWRITEBYTECODE=1`.
- I deleted all 69, and the empty `__pycache__` directories. Count afterwards: 0.

I read both door reports whole: DOOR-TERM1-a-5060.md (178 lines) and DOOR-TERM1-b-5061.md (159 lines).

## What I built, by item (round-2 numstat is `git diff --numstat 6ce2bdd04 HEAD`)
| file | round 2 | whole branch from a2eed0dfb | sha256/16 at tip |
|---|---|---|---|
| packages/spine/worker.py | +46 −17 | +54 −0 | 135eb066a57d9e5f |
| packages/spine/notify/correction.py | +8 −0 | +33 −3 | edcd0c3436c90312 |
| packages/spine/console/holds.py | +4 −2 | +12 −5 | 4daaf601aa1a92ad |
| packages/spine/tests/test_terminal_correction_hold.py | +244 −4 | +453 −0 | 2b9755e6b99bc712 |
| web/src/console/Holds.tsx | +31 −6 | +31 −6 | 76a96609aff74ac2 |
| web/src/console/Holds.test.tsx | +35 −0 | +35 −0 | a7bb3241f34ba764 |
| packages/spine/tests/test_ac15_worst_night.py | unchanged | +1462 −0 | c7352e4f4a1f97f5 |
| ARCHITECTURE_MAP.md | unchanged | +3 −1 | 7a2ef0d8ef4ac302 |

1. **B1, the close leg** (doors 5060 and 5061).
   - c44eb8494 adds a witness: a class on `test_verification.RideBackWindowsEnd`'s apparatus, imported by module, with its inherited tests bound to `None`. It walks c1 and c2, lapses both asks, and seals a harm correction on c1 through `issue_correction`. c1 must stay at `work_done` and be held at `correction`; the c2 control closes.
   - 40d581adc is the cure. The gate's read becomes one helper, `worker.py::_correction_held`, asked of every selected card as before and now also of every card in `closing`. That set is filtered before `moves` is built, so a held card is held at `correction` and not closed.
   - The `_terminal` docstring's heading is now true. It also says why the two returns need no second read: `_corrected` is this same read, and `_verdict_errors` sends a card back to triage, not to a terminal.
2. **A5, reopened-path equivalence** (3cfcc7f33). Door 5060's R1–R7 are built with `test_terminal_organ`'s own fixtures, borrowed through `vars(TheTerminalHolds)` so the loader never sees that class. Each is asserted at its pre-TERM-1 answer, and `reopen_not_sealed` is asserted by a test for the first time (R2: the reopen staged, before the fold). After the gate beat, R1 is `triaged`, R4 is `resolved` and the rest stay reopened (`returned: 2`).
3. **Door 5061 A3, the over-hold** (3db25fa27). A card reopened from `closed_not_campus` with nothing dispatched goes back to triage. A fixture UPDATE then writes it to the gate tuple; its read is `([], [])` and it resolves.
4. **Door 5061 A2 and A6.**
   - 74f369d94 adds a witness: one gate card carrying a harm correction the real fold quarantines (no `_actor`), one carrying an untied confession whose harmed resident is unreached with the last inch open, and a control.
   - 0858545c0 is the cure: an id-less hold is named by its reason alone, not "None", and the docstring now says "its correction id, where the hold has one".
5. **A4, the web** (05f512220 vitest, then edfa40264). `Holds.tsx` renders one line, "A correction on this card waits for its confession.", in the panel's own `.escwhat` face, plus "DRAFT, not locked" in `.escmeta` (ruling 147). It shows no id, no person and no count.
   - A card whose only hold is `returns_to_triage` stays silent, because no confession is owed through it.
   - `correction_holds` is typed `{ reason: string }[]`, the only field the panel reads.
   - No line carrying a ⚑ was touched (`git diff | grep -c ⚑` → 0), and I added no ⚑.
   - 352a534be corrects the `CorrectionHold` docstring: the list is read on any base.
6. **Door 5061's A5 precision** (9b5b1aa10). The `correction_holds` docstring now says `returns_to_triage` was base-gated already on main. What TERM-1 re-keys on the base is `reopen_not_sealed`, the id-less `awaiting_confession` and `since`. My round-1 commit 77c4a5d62 and my round-1 report said three re-keyed holds including `returns_to_triage`; that sentence was imprecise, and this commit is its correction.
7. **Item 4, the three ceilings** (6fd610ac5). They are named in the `_terminal` docstring and in the witness module's docstring, which also lists the round-2 failure modes and says which legs carry a control:
   - the read-before-lock race (P2, with the upgrade path in the `ponytail:` on `_correction_held`);
   - the open-ended holds now binding the gate, as the reopened reading already does. FOUNDER-BATCH-2026-10-11.md §42 and ruling 100 are cited; I decided nothing about them.
   - a pending card cleared only by a named human's reopen, with no page sent to anyone.

## Each red, then its green (all on worker 5056)
- **B1 on 6ce2bdd04:** `AssertionError: Tuples differ: ('closed_unverified', 'closed_unverified', 'protect_complete') != ('active', 'work_done', 'protect_complete') … : the close leg closed a card over a harm correction nobody confessed` / `Ran 1 test in 25.884s` / `FAILED (failures=1)`. On the cure: `Ran 1 test in 21.690s` / `OK`.
- **A5 equivalence:**
  - On the tip, together with the A3 test: `Ran 2 tests in 21.965s` / `OK`.
  - On a2eed0dfb's `correction.py` (with the tip's worker): the R test passed. The A3 test red: `Tuples differ: ([], [(None, 'awaiting_confession', 0)]) != ([], [])`. Run line: `Ran 2 tests in 20.987s` / `FAILED (failures=1)`.
  - Sabotage `reopen … and False`: `Tuples differ: ([], []) != ([], [(None, 'reopen_not_sealed', 0)])` / `Ran 1 test in 22.233s` / `FAILED (failures=1)`.
- **A3 under door 5061's S7** (`reopen = reopen or reopened is not None`): `Tuples differ: ([], [(None, 'awaiting_confession', 0)]) != ([], [])` / `Ran 1 test in 22.524s` / `FAILED (failures=1)`.
- **A2/A6 on the tip before the cure:** only the words red: `-  'detail': 'correction_unreadable None'` / `+  'detail': 'correction_unreadable'`, and the same for `last_inch_open None`. `Ran 1 test in 25.648s` / `FAILED (failures=1)`. On the cure: `Ran 1 test in 22.455s` / `OK`.
  - Under S11 (the gate drops `correction_unreadable`): `{'resolved': 2, …} != {'resolved': 1, …}` / `Ran 1 test in 22.965s` / `FAILED (failures=1)`.
- **Vitest before `Holds.tsx` changed:** `Unable to find an element with the text: A correction on this card waits for its confession.` / `Tests  1 failed | 32 passed (33)`. On the cure: `Tests  33 passed (33)`.
  - The triage case was green when written. Under its sabotage (filter replaced by `length > 0`): `× … a card going back to TRIAGE owes no confession: no line, no calm` / `Tests  1 failed | 32 passed (33)`.

Every sabotage was restored with `git checkout HEAD --`, and porcelain was 0 afterwards.

## Modules on the tip 6fd610ac5, each once (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5056 PYTHONPATH=W python3 -P -m unittest packages.spine.tests.<m>`, one per call)
| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 6 tests in 71.499s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 101.844s` / `OK` (48 named assertions: 27 measured, 21 not-applicable by citation) |
| test_terminal_organ | `Ran 28 tests in 56.910s` / `OK` |
| test_living_loop | `Ran 20 tests in 70.327s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 40.743s` / `OK` |
| test_journey_2_operator_accepts | `Ran 1 test in 42.637s` / `OK` |
| test_journey_3_recipient_guided | `Ran 1 test in 39.785s` / `OK` |
| test_journey_4_maintainer_recovers | `Ran 1 test in 39.524s` / `OK` |
| test_journey_5_verifier_establishes | `Ran 1 test in 31.450s` / `OK` |
| test_console_holds | `Ran 25 tests in 32.893s` / `OK` |
| test_confession | `Ran 53 tests in 37.891s` / `OK` |
| test_correction | `Ran 7 tests in 30.240s` / `OK` |
| test_verification | `Ran 47 tests in 217.292s` / `OK` |
| test_store_terminal_holds | `Ran 21 tests in 24.265s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 48.181s` / `OK` |
| test_fictional_register | `Ran 13 tests in 17.321s` / `OK` |
| test_tenancy_guard (the tests add SQL) | `Ran 11 tests in 27.155s` / `OK` |

- `npm --prefix W/web ci` (exit 0), then `npm --prefix W/web test`: `Test Files  11 passed (11)` / `Tests  373 passed (373)`.
- `web/node_modules/.bin/tsc -p web/tsconfig.json --noEmit` → exit 0. This read-only type check is beyond the brief; I ran it because `build` runs `tsc -b` over test files too.
- `python3 -P tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data scan over every added line of `a2eed0dfb..HEAD`: `added lines scanned: 2083 | lines with kinds: 0 | whole-text kinds: []`.
- My journey-4 run wrote 69 `.pyc` files (its subprocess drops `PYTHONDONTWRITEBYTECODE`); I deleted them, count afterwards 0. Containers matching 5056: `0`. Porcelain, ignoring node_modules: 0.

**No checker change and no register entry.** No pre-existing assertion moved. Every changed test file is either new in this branch or gained new cases only. The hand classifies the terminal gate as product.

## Findings I did not cure
1. **The race (A1 of both doors)** is still a named ceiling, and no test witnesses it.
2. **The open-ended holds** have no clock and no escalation, and D-031's timer is unbuilt. What the people on such a card are owed is §42 of the founder batch.
3. **`LateDisposition.tsx:96` still leaves out correction holds.** Its strings are pinned verbatim by `test_console_panel_sentences.py`'s `LATE_DISPOSITION_PENDING`, so a change there is a checker change; I left it for the hand.
4. **A pre-existing vitest title is now half stale.** "a card held at REST or at its RETURN is never read as calm … — the panel stays silent" no longer holds for the correction case, which now shows the DRAFT line. Its assertions (no calm) still hold, and I did not edit it.
5. **The new sentence is not on `sheets/HOLDS_LANE_SENTENCES_FOR_RATIFICATION.md`.** That file is walled and his. The sentence rides ruling 147's DRAFT mark instead.
6. **Not examined:** terminal commits outside the organ, such as `triage/ratify.py::dispose_not_campus`, a human act. I did not check them for unconfessed corrections.

## What I did not do, and why
- No push, no fetch, no landing: the brief forbids them.
- I did not run `test_console_panel_sentences`, `test_readability_floor`, `test_console_design` or `test_console_lexicon`. They statically scan `web/src`, including `Holds.tsx`, but they are not on the brief's list. By reading:
  - `Holds.tsx` is in `UNRULED_SURFACES`;
  - my two strings are 9 and 3 words;
  - I added no colour, no inline style and no `detail` read.

  This is reasoning, not a run. They are owed before the gate.

## Slips, disclosed
- The 3 round-1 `.pyc` files above were mine.
- More runs than once each, by design: single-test and single-class runs for each red, green and sabotage, and the full witness module on top.
- The equivalence run used a mixed tree: main's `correction.py` with the tip's `worker.py`.
- Commit 3cfcc7f33's parenthetical "(Ran 2 tests, the R test OK)" leaves out that the same run reported `FAILED (failures=1)`, which was the A3 test.
- `web/node_modules` from `npm ci` stays in W. It is ignored.
- No `cd` in any chain, no `&`, no walled path opened, no other worker's container touched.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/term1-correction-hold-5056 revert --no-edit 6fd610ac57ff82f7bf0670990d8bac6aba85a0b2 9b5b1aa1075715bebf1f5093131d31957dd358fe 352a534bed15b11cc79aa914a78c2408d295495d edfa40264695557eb0a34c98a966d4f6afd46987 05f5122200a51e7cffd714732009dea78acb615c 0858545c0d1fb022dfd230f1375c2f783bbbe103 74f369d9423d6fc581c935984deb33fbefe30734 3db25fa27a4a106123aaecd917f0c1dd747f94e7 3cfcc7f3303af49de1a41c9b93c82b1b9acac2a3 40d581adc3a031c32a6f95656f7658faefaeface c44eb8494500076ea3df20948bff863b7b2ca481`

That reverts round 2. Round 1 continues newest first: `6ce2bdd04 d1c9d67c5 77c4a5d62 857a176c6 cc777a3b3`. As one range for the whole branch: `git -C <W> revert --no-edit a2eed0dfb..6fd610ac5`.

**Branch tip (local, not pushed):** `claude/term1-correction-hold-5056` at `6fd610ac57ff82f7bf0670990d8bac6aba85a0b2`. Doors owed on it: an ordinary door and a 64(b) door.

Captures are in `<scratchpad>/5056/`: `r2-red-b1.txt`, `r2-green-b1.txt`, `r2-a5-tip.txt`, `r2-a5-main.txt`, `r2-sabA.txt`, `r2-sabS7.txt`, `r2-a2-red.txt`, `r2-a2-green.txt`, `r2-sabS11.txt`, `vitest-red.txt`, `vitest-green1.txt`, `vitest-sabW.txt`, `r2m-*.txt` and `r2-npm-test.txt`.
