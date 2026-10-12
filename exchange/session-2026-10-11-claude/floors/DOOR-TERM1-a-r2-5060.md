*Saved verbatim by the orchestrating hand from worker 5060's round-2 SubagentHandback message (DOOR-TERM1-a round 2, the ordinary door over maker 5056's round-2 delta 6ce2bdd04..6fd610ac5; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:50 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5060, round 2: the ordinary door over TERM-1 (maker 5056, `claude/term1-correction-hold-5056`, delta `6ce2bdd04..6fd610ac5`, eleven commits). Report only: nothing written in W or in any repository, no fetch, no push, no gate. The harness refuses report files, so this message is the report.

**Verdict: SAFE.** My round-1 blocker (B1) is cured: I re-drove the close-leg witness red on round 1's worker and green on the cure, and no path in `_terminal` lets a held card reach a terminal. Every reopened shape still holds as it did on main. Nothing blocks; the strongest advisory is A1 — the new DRAFT console line is untrue for some of the holds it is shown for.

## Measured opening and close (times from `date`, IST)
- **Opening, 2026-10-12 01:29:21.**
  - W at `6fd610ac57ff82f7bf0670990d8bac6aba85a0b2`, branch `claude/term1-correction-hold-5056`.
  - Porcelain 0 lines, 0 `.pyc` files in W, 0 containers matching 5060.
- **Scratch.** I deleted my round-1 export and archive. The fresh export is `git archive 6fd610ac5` with the walled pathspecs excluded (`sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`), extracted to `/private/tmp/claude-501/5060/r2/tip`. The three walled directories were absent (3 × "No such").
- **Close, 01:47:48.**
  - W HEAD unchanged, porcelain 0, `.pyc` 0.
  - One container of mine was left: `spine-intake-test-pg-5060`, created 01:45:27 by my `test_console_holds` run. I removed it with `docker rm -f -v spine-intake-test-pg-5060`, which printed the name. Recount: 0.
  - The export trees, variants and archive are deleted. Only the captures remain, in `/private/tmp/claude-501/5060/r2/runs/`.

## Item 0: the delta
- `git log --oneline 6ce2bdd04..6fd610ac5` lists the eleven commits the maker names.
- **Round-2 numstat matches the maker's table:** holds.py 4/2, correction.py 8/0, test_terminal_correction_hold.py 244/4, worker.py 46/17, Holds.test.tsx 35/0, Holds.tsx 31/6.
- **Whole-branch numstat matches:** worker.py 54/0, correction.py 33/3, holds.py 12/5, the witness 453/0, AC-15 1462/0, map 3/1, web 35/0 and 31/6.
- **The tip's sha prefixes match:** worker 135eb066a57d9e5f, correction edcd0c3436c90312, holds 4daaf601aa1a92ad.
- **No walled path, and nothing under `tools/`, `evals/`, `scripts/` or `.github/`, and no `stranger_sources`** (grep count over the changed names: 0).

## Item 1: B1
- **Code.** `_correction_held` (`worker.py:1410–1432`) asks `correction_holds` and appends `{"layer": "correction", …}` when holds come back. It is asked first in the `rows` loop, and then over `closing`:
  ```python
  closing = {card_id: ask for card_id, ask in closing.items()
             if not _correction_held(conn, tenant_id, card_id, held)}
  ```
  That filter runs after the `rows` loop and before the early-return test (`if not pending and not returning and not reentering and not closing`) and before `moves` is built.
- **Can a held card in `closing` still reach a terminal? No.** The moves are built from four lists only:
  - `pending`: `rows` cards at `resolve = 'verified_resolved'`; a `closing` card is at `work_done`;
  - `_corrected`: only `base = 'reopened_for_correction'`, and it is this same read;
  - `_verdict_errors`: only reopened cards, and its move is `reopen_verdict_error`, to `triaged`, not a terminal;
  - the filtered `closing`.

  `_terminal` makes no other `commit_action`. The docstring's two "no second read" claims are true.
- **The witness class is unchanged since it was added.** `TheCloseLegHoldsOnAHarmCorrection` hashes `d690fc2d612c3861` at both `c44eb8494` and `6fd610ac5`.
- **Red, with `6ce2bdd04`'s `worker.py` (7b443ba3b3c7aab6) in the export:** `AssertionError: Tuples differ: ('closed_unverified', 'closed_unverified', 'protect_complete') != ('active', 'work_done', 'protect_complete')` / `Ran 1 test in 56.037s` / `FAILED (failures=1)`.
- **Green, with `40d581adc`'s `worker.py` (141d3bf14e380b21):** `Ran 1 test in 35.142s` / `OK`.
- **Restored:** `cmp` against W's `worker.py` passed.

## Item 2: R1–R7 and the loader
- **The seven answers are the ones I drove on main in round 1:**
  - R1: `returns_to_triage`;
  - R2: `reopen_not_sealed` before the fold;
  - R3: `(None, awaiting_confession, 0)`;
  - R4: `([c4], [])`;
  - R5: `awaiting_confession` with the sealed id, 1;
  - R6: `last_inch_open` 1;
  - R7: `no_last_inch` 1;
  - after the gate beat, `returned: 2`, with R1 at `triaged`, R4 at `resolved` and the rest still reopened.
- **Driven on all three of `a2eed0dfb`'s product files.** The maker mixed main's `correction.py` with the tip's worker; I swapped in main's worker, correction and holds (8402f79f…, 0e9bb4dd…, db0571f4…). I ran the R test and the A3 test: `Ran 2 tests in 44.229s` / `FAILED (failures=1)`.
  - The R test passed, so it pins main's behaviour.
  - The one failure is the A3 test: `Tuples differ: ([], [(None, 'awaiting_confession', 0)]) != ([], [])`. That is what main's raw read gives a card that was reopened once and is off the reopen base, as expected.
  - Restored: `cmp ok` for all three files.
- **The loader never collects `TheTerminalHolds` (or any `RideBack` class) twice.** My script runs `TestLoader().loadTestsFromName("packages.spine.tests.test_terminal_correction_hold")` over the export. It collected 6 tests:
  - 5 in `TheGateHoldsOnAHarmCorrection`;
  - 1 in `TheCloseLegHoldsOnAHarmCorrection`;
  - none from `TheTerminalHolds`, `RideBack` or `RideBackWindowsEnd`; `dupes: []`.
- **Why that holds:** the borrowed fixtures come from the mapping `vars(organ.TheTerminalHolds)`. The class is never bound as a name in the module, the inherited `test_*` names are bound to `None`, and a `None` is not callable, so the loader skips it.
- **test_suite_integrity:** `Ran 6 tests in 50.219s` / `OK`. Its "defined but never collected" check compares names, not counts.

## Item 3: S7 and S11 re-driven
- **S7**, in the export's `correction.py`: after `reopened = cur.fetchone()[0]` I inserted `reopen = reopen or reopened is not None`. Running `test_a_card_REOPENED_ONCE_and_now_OFF_the_reopen_base_reads_CLEAR_at_the_gate`: `AssertionError: Tuples differ: ([], [(None, 'awaiting_confession', 0)]) != ([], [])` / `Ran 1 test in 32.107s` / `FAILED (failures=1)`. Restored: `cmp-ok-correction`.
- **S11**, in `_correction_held`: `owed = [h for h in owed if h["reason"] != "correction_unreadable"]`. Running `test_an_UNREADABLE_and_an_UNTIED_harm_HOLD_their_cards_at_the_gate_IN_THEIR_OWN_WORDS`: `AssertionError: {'resolved': 2, 'returned': 0, 'held': [{'card_id': 'e[85 chars]n'}]} != {'resolved': 1, …}` / `Ran 1 test in 35.015s` / `FAILED (failures=1)`.
- **Restored:** `diff -rq` of the export against a fresh extract of the archive: exit 0.

## Item 4: the web
- **The line, by reading the diff of `Holds.tsx`.**
  - "A correction on this card waits for its confession." renders in `.escwhat`, and "DRAFT, not locked" in `.escmeta`.
  - It shows when `correction_holds.some(h => h.reason !== 'returns_to_triage')`, so a card whose only hold is `returns_to_triage` stays silent.
  - `correction_holds: CorrectionHold[]`, where `CorrectionHold = { reason: string }`.
  - No ⚑ line was touched.
- **`npm --prefix <export>/web ci`:** exit 0 (01:36:39–01:36:43).
- **`npm --prefix <export>/web test`:** `Test Files  11 passed (11)` / `Tests  373 passed (373)`. Both TERM-1 cases ran (✓ "names the hold in one line…", ✓ "a card going back to TRIAGE owes no confession…").
- **The four static scanners**, each with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5060 PYTHONPATH=<export> python3 -P -m unittest …`, one per call:

| scanner | result |
|---|---|
| test_console_panel_sentences | `Ran 16 tests in 0.109s` / `OK` |
| test_readability_floor | `Ran 4 tests in 0.023s` / `OK` |
| test_console_design | `Ran 20 tests in 0.169s` / `OK` |
| test_console_lexicon | `Ran 17 tests in 0.604s` / `OK` |

- **These passes mean something; each scanner reaches `Holds.tsx`:**
  - readability walks `web/src` by `rglob`;
  - design names `Holds.tsx` in its console list (`:76`) and globs `console/*.tsx`;
  - lexicon globs `web/src/console/*.tsx`;
  - panel_sentences lists `Holds.tsx` in `UNRULED_SURFACES` (`:200`), so it is accounted for, not pinned.

## Item 5: the two things left for the hand
- **`LateDisposition.tsx:96`: a separate finding, not a behaviour finding on this unit.**
  - The line has never enumerated `rest_holds` or `ride_back` either. It lists the unserved slots, notices in flight, open clock tasks and the overlay, and it points at "Existing holds above", which is the Holds panel, and that panel now says the correction line.
  - It is a read-only facts panel ("Late completion is not available"), and no production path performs `late_not_campus`: the only not-campus producer is `triage/ratify.py:435`, `early_not_campus`, from pre-active bases.
  - Changing its pinned strings is a checker change (`LATE_DISPOSITION_PENDING`), so it is its own docket item with a register entry. TERM-1 does make the omission reach more cards, since correction holds now appear on `active` cards.
- **The stale vitest title (`Holds.test.tsx:155–156`): yes, it misleads, mildly** (A3). Its title says the panel "stays silent". Its second fixture is `correction_holds: [{ reason: 'last_inch_open' }]`, and for that fixture the panel now renders the DRAFT line. Its assertions (no `.esccalm`) still hold. A reader of the record who trusts the title would believe a correction hold is silent.

## Item 6: the three ceilings (`6fd610ac5`)
- **(1) The race: true as stated.** In round 1 I drove `correction.issued` at seq 2 ahead of `card.proof_finalized` at seq 3. The upgrade path (re-read under the lock AND lock the card in `issue_correction`) agrees with `correction.py`'s own A6 paragraph. Since the cure it covers the close leg too, because both legs go through `_correction_held`.
  - **It stays advisory on this unit** (A4):
    - it is the same accepted ceiling as `_corrected` and `rest_holds`;
    - the outcome equals canon's AFTER interleaving (reopen, then confess), and the chain records the order honestly;
    - the cure needs a card lock in `issue_correction`, which is cross-cutting.
  - It is still unwitnessed.
- **(2) The open-ended holds: true.**
  - None of the four named reasons has a performer, and no clock is attached; D-031's timer is not built.
  - The only reader of the terminal's `held` that I found is the beat output. My `git grep` for `["held"]`/`.held` in production code hit only `triage/handoff.py`'s own unrelated `held` counters.
  - One qualification: the "panel's DRAFT line" they get says "waits for its confession", which misdescribes three of them (A1).
- **(3) A pending card clears only by a named human's reopen, with no page: true by reading.**
  - `OFF_SPAN` includes `resolved_pending_proof`, and `REOPENABLE` contains it.
  - No code reads the terminal's `held` to page anyone.

## Item 7: modules on the export
Each was run once, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5060 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<m>`, one per call.

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 6 tests in 63.811s` / `OK` |
| test_terminal_organ | `Ran 28 tests in 43.127s` / `OK` |
| test_verification | `Ran 47 tests in 249.587s` / `OK` |
| test_console_holds | `Ran 25 tests in 34.899s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 50.219s` / `OK` |

- **Archmap:** `python3 -P -B <export>/tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- **Person-data guard** (`packages.spine.pii.non_fictional_pii`):
  - whole branch `a2eed0dfb..6fd610ac5`: `added lines scanned: 2083 | lines with kinds: 0 | whole-text kinds: []`;
  - round 2 alone: `added lines scanned: 368 | lines with kinds: 0 | whole-text kinds: []`. 368 = 4 + 8 + 244 + 46 + 35 + 31, the round-2 additions.
- **Containers: 0 at close**, after removing the one leftover described above.
- **The export is deleted.**

## BLOCKING
**None.**

## Advisory
- **A1. The DRAFT line is untrue for some of the holds it is shown for.**
  - "A correction on this card waits for its confession." shows for every reason except `returns_to_triage`. That includes the reach-stage holds — `last_inch_open`, `unreached`, `never_sent`, `no_last_inch`, `reach_unreadable` — where the confession has already ended and the card waits for a harmed person to be reached or walked to (or for his ruling). The pre-existing vitest fixture `last_inch_open` renders exactly this line.
  - On a reopened card, the id-less `awaiting_confession` and `reopen_not_sealed` can stand before any correction is issued; canon's common order is reopen first. There, "A correction on this card" asserts a correction that may not exist yet.
  - **It is operator-only, marked DRAFT under ruling 147, and the machine's hold is correct**, so I grade it P2, not blocking. The fix is one filter (show the line only for the confession-stage reasons `awaiting_confession`, `correction_not_sealed`, `correction_unreadable`) or a sentence that names no stage.
  - Ruling 147 also says derived operator screens are "checked by a design door that did not build them". No such door appears in the maker's report, and I am not it.
- **A2. `LateDisposition.tsx:96` leaves out correction holds.** This is a separate docket item, not this unit's (item 5): the line is pinned by a checker, the omission predates TERM-1 (rest and ride-back holds are also left out), and its pointer "Existing holds above" now leads to the DRAFT line.
- **A3. The vitest title at `Holds.test.tsx:155–156` is half stale and misleads a reader** (item 5). A title-only edit would cure it. Whether editing an existing test's title counts as a checker change needing a register entry is the hand's call.
- **A4. The read-before-lock race stays advisory and unwitnessed** (item 6). It now spans the gate and the close leg alike.
- **A5. The ceilings cite a file that is not in the tree at this tip.**
  - The `_terminal` docstring and the witness docstring cite `FOUNDER-BATCH-2026-10-11.md §42`. `git -C W ls-files` shows the file is absent at `6fd610ac5`; it exists only, untracked, in the hand's `exchange/session-2026-10-11-claude/`.
  - §42 is on point (title: "cards held at the terminal by a correction no performer can clear"), but a fresh clone cannot follow the cite until the records land.
- **A6. `Holds.tsx` now reads `h.reason` from list items its shape check never validates** (`:613–619` checks only `Array.isArray(h.correction_holds)`).
  - A 200 response carrying a non-object item would throw during render rather than be admitted amber, which the file's own comment at `:607–609` refuses ("admit it rather than crash or blank").
  - The product API serialises pydantic `CorrectionHold` objects, so this is not reachable through the product route. P3.

## Could not verify
- **No ruling-147 design door was run over the web change.** It is outside this brief; the DRAFT line's wording and face are judged here by reading and by the four scanners only.
- **`web build` and `tsc` were not run** (not in the brief). The maker reports `tsc --noEmit` exit 0; I did not observe it.
- **Terminal commits outside the organ.** A human `early_not_campus` (`triage/ratify.py:435`) on a card at triage that carries an unconfessed correction — the corner main's `_verdict_errors` ponytail names — was read only, not driven; it is pre-existing.
- **The race's real-world window** was forced by mock in round 1 and not observed under real concurrency.
- **Door 5061's round-2 findings** were not seen.
- **Token cost** was not measured.

## Slips and incidental observations, disclosed
- **The leftover container.** `test_console_holds`'s `tearDownClass` (`:250–253`) closes its connections and never calls `db_util.stop_db()`; the module is unchanged on this branch. That is what left `spine-intake-test-pg-5060`. In round 1 a later module's `start_db` had removed it silently. It is pre-existing hygiene, outside this unit, and I removed only my own container.
- **More runs than once each, by design of items 1–3:**
  - B1 red and green as single-class runs;
  - the R and A3 pair on main's files;
  - S7 and S11 single tests.

  Each module in item 7 ran once.
- **Patches, all inside my export only and each restored and checked:** the three main files, the two round-1 worker variants, S7 and S11 (`cmp`, then `diff -rq` exit 0).
- **No `cd` in any chain, no `&`, no shell variable named `path`, no walled path opened, no other worker's container touched.**

SAFE
