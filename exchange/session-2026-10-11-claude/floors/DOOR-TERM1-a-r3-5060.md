*Saved verbatim by the orchestrating hand from worker 5060's round-3 SubagentHandback message (DOOR-TERM1-a round 3, the ordinary door over TERM-1's round-3 delta 6fd610ac5..a7664287d; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:13 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5060, round 3: the ordinary door over TERM-1 (maker 5056, `claude/term1-correction-hold-5056`, delta `6fd610ac5..a7664287d`, eleven commits). Report only: nothing written in W or in any repository, no fetch, no push, no gate. The harness refuses report files, so this message is the report.

**Verdict: SAFE.** The human terminal is now guarded, and its witness, the AC-15 step and the stage vitest each go red before the cure and green on it, re-driven here. Every module run, the whole vitest and the scanners are green. Nothing blocks. What remains is DRAFT-wording precision on two of the stage lines, and AC-15's two over-strict invariants, which the hand has already docketed as AC15-1.

## Measured opening and close (times from `date`, IST)
- **Opening, 2026-10-12 05:50:11.** W at `a7664287d9a770bdfe05a15247d7d1202a4a6cff`, branch `claude/term1-correction-hold-5056`, porcelain 0 lines, `.pyc` 0, containers matching 5060: 0. The round-2 export was already gone; only captures remained.
- **Export.** `git archive a7664287d` with the walled pathspecs excluded, extracted to `/private/tmp/claude-501/5060/r3/tip`. All three walled directories were absent.
- **Delta.**
  - `git log 6fd610ac5..a7664287d` lists the eleven commits the maker names.
  - `--numstat` matches its table: AC-15 50/0, the witness 96/3, ratify.py 22/0, worker.py 12/3, Holds.test.tsx 55/2, Holds.tsx 48/16.
  - Nothing walled, nothing under `tools/`, `evals/`, `scripts/` or `.github/`, no `stranger_sources` (count 0).
- **Close, 06:10:02.**
  - W HEAD unchanged, porcelain 0, `.pyc` 0.
  - My `test_console_holds` run left `spine-intake-test-pg-5060`, created 06:07:36: its `tearDownClass` never calls `stop_db()` (pre-existing). I removed it with `docker rm -f -v`, which printed the name. Recount: 0.
  - The export, variants and archive are deleted. Captures are in `/private/tmp/claude-501/5060/r3/runs/`.

## Item 1: the human terminal
- **The act** (`triage/ratify.py:381–461`).
  - After the existing base check it calls `correction_holds`.
  - A non-empty list raises `ValueError("DRAFT, not locked: a harm correction on this card is not yet made right (<reasons>), and 'not ours' would close the card over the people it names. Nothing was written.")`.
  - This happens before the payload is built and before `commit_action`, so nothing is staged or sealed.
- **The route** (`api/console_api.py:1259–1310`) catches `ValueError` and answers 409. Its mapper `_a_refusal` returns the `ValueError` text as the detail.
- **Red, with `6fd610ac5`'s `ratify.py` (b5df818a4ebab9b5) in the export.** The tip's V test failed in both subtests, `AssertionError: ValueError not raised : 'not ours' closed a card over a harm correction nobody confessed`: `Ran 1 test in 22.003s` / `FAILED (failures=2)`.
- **Green, with `d60b527c9`'s `ratify.py`** (0d6adb2784c33cb5, byte-equal to the tip's and `cmp`-equal to W's): `Ran 1 test in 27.945s` / `OK`. The test asserts the DRAFT text and the machine word, the card still `triaged` with 0 `report.dispositioned` staged or sealed, and a control that does dispose.
- **The route's 409 is driven by AC-15's new step** (item 2): `200 != 409` before the cure, green after.
- **My own census of who writes a terminal base** (`git grep` over production code):
  - Every `commit_action(` call: assign/store, workorder/store, verification and ride_back (`resolve_verified` / `resolve_reopen`) move only the resolve axis. lifecycle does `protect_complete`, confession `audience_added`, correction.py the reopen, route/apply routing and `manual_route`, ratify `operator_ratify` and `early_not_campus`, and worker.py the organ's moves.
  - Every `UPDATE spine.cards`: overlay, stale_pending and protect writes; the pipeline writes `understanding`/`triage_review`; walk.py writes `pipeline_complete`; apply.py:397 is the engine's own write.
  - `late_not_campus` and `merge` have no production caller.
  - **So `dispose_not_campus` is the only named-human act that writes a terminal base.** The maker's census is confirmed.

## Item 2: AC-15's new step
- **Pre-cure red:** the tip's AC-15 (84693c15234be68e, with the signer fix) against `6fd610ac5`'s `ratify.py`.
  - `Ran 3 tests in 99.623s` / `FAILED (failures=9)`, three per interleaving (AFTER, AT, BEFORE), all at "late guidance harm — the human disposition".
  - `no lost obligation`, verbatim: `card 5b745cc1-… sealed report.dispositioned at seq 70 over the harm correction ff4d1da3-…, sealed before it and confessed by nothing … (the card now reads base 'closed_not_campus', correction_holds [{… 'reason': 'awaiting_confession', 'people': 1}], open_tasks [])`.
  - `no false-green proof`: `[] is not true : no false-green proof: … is terminal unsealed`.
  - `AssertionError: 200 != 409 : a seat's 'not ours' closed a card over a harm corre…`.
  - `grep -c 'RED [merkle]'` gives 0, so the signer fix holds on the pre-cure path too.
- **Green on the tip:** `Ran 3 tests in 148.586s` / `OK`, with `[AC-15] 48 named assertions: 27 measured, 21 not-applicable by citation (interleavings run: AFTER, AT, BEFORE)`.
- **The signer fix** (`1021bdcff..a7664287d`) only passes `sign=sign, ca=ca` to the step's three beats.
- **Not reproduced:** the maker's merkle slip on `1021bdcff` (not asked).

## Item 3: the DRAFT lines by stage
- **Code** (`Holds.tsx`).
  - `CONFESSION_STAGE = {awaiting_confession, correction_not_sealed, correction_unreadable}`. The confession line shows when one of these is present, and an `awaiting_confession` must carry `correction_event_id`.
  - `REACH_STAGE = {last_inch_open, unreached, never_sent, no_last_inch, reach_unreadable}` shows "A harm correction on this card waits for a person to be reached."
  - `reopen_not_sealed`, an id-less `awaiting_confession` and `returns_to_triage` render no line. The panel is still never calm, because `clear` requires an empty list.
  - There is one `escmeta` "DRAFT, not locked" per card. `CorrectionHold` gains an optional `correction_event_id`, which `holds.py` already serves.
- **`npm --prefix <export>/web ci`:** exit 0.
- **Holds vitest with `6fd610ac5`'s `Holds.tsx`:** `Tests  3 failed | 33 passed (36)`. The failures are the REACH case, the "no correction yet" case, and the non-object case from the shape guard of item 6.
- **Stage sabotage on the tip** (`(h) => CONFESSION_STAGE.has(h.reason)` replaced by `(h) => true`): `Tests  3 failed | 33 passed (36)` (TRIAGE, REACH, no-correction). Restored: `cmp-ok-holds`.
- **The whole vitest on the tip:** `Test Files  11 passed (11)` / `Tests  376 passed (376)`.
- **Is each line true of the hold it is shown for (my round-2 A1)?** Mostly yes:
  - true for `awaiting_confession` with an id, `correction_not_sealed`, `last_inch_open` and `unreached`;
  - for `never_sent` and `no_last_inch` the reach line is literally true, but "waits" suggests something is coming, and by the module's own ceiling (2) nothing in the machine will reach them;
  - for `correction_unreadable`, "waits for its confession" is imprecise: per `RETURN_HOLDS`, only an owed re-staging act or his ruling clears it, and no confession can be authorized against a quarantined correction;
  - for `reach_unreadable`, "a person to be reached" asserts a person the record cannot read.

  These are graded P3 under A1 below, for the ruling-147 design door (5084) and his lock or strike.

## Item 4: the seven modules that drive `dispose_not_campus` or its route
- **Each sets the session tenant.** `grep -c "app.tenant_id"` per module: triage_exits 2, disposition_preflight 1, human_act_actor 2, writer_order 1, overlay_release 1, stale_clock 1, console_text_boundary 1. Each also mentions `dispose_not_campus` or `not-campus` (8 / 1 / 1 / 2 / 3 / 3 / 1).
- **Results**, each once, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5060 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<m>`:

| module | result |
|---|---|
| test_triage_exits | `Ran 36 tests in 39.178s` / `OK` |
| test_disposition_preflight | `Ran 6 tests in 39.480s` / `OK` |
| test_human_act_actor | `Ran 10 tests in 29.983s` / `OK` |
| test_writer_order | `Ran 12 tests in 35.303s` / `OK` |
| test_overlay_release | `Ran 11 tests in 64.871s` / `OK` |
| test_stale_clock | `Ran 21 tests in 23.778s` / `OK` (it left its container; the next module's `start_db` replaced it) |
| test_console_text_boundary | `Ran 8 tests in 34.510s` / `OK` |

## Item 5: the two AC-15 points (AC15-1)
- **`no false-green proof`** (`inv_no_false_green_proof`) accepts only `card.proof_finalized` or `card.reterminalized` as a terminal card's seal.
  - So it would refuse a lawful `closed_not_campus` card (`report.dispositioned`). It would also refuse a lawful `closed_unverified` card (`verification.unobtainable`), which the AC-15 docstring does not mention; it names only `closed_not_campus`.
  - **It does not mislead the green today.** No card in the run reaches either terminal: on the cure the stray card stays in `triage_review`. The step steps around the invariant rather than exercising it.
  - **It does colour the red evidence.** Of the nine pre-cure failures, the three `no false-green proof` failures are the checker's own over-strictness; a lawful not-campus close would raise them too. The product's defect shows in `no lost obligation` and `200 != 409` alone. A reader who counts nine red signals of one defect is misled by three of them.
- **`card.reterminalized` in `TERMINAL_SEALS`** makes `no lost obligation` treat a verdict-error return, which goes to `triaged` and is not a terminal, as a terminal seal.
  - That can only produce a false red, for the V1 shape: a return carrying an unconfessed correction. It never produces a false green, because counting more literals as terminals only makes the invariant stricter.
  - AC-15 drives no verdict-error return. The new step's stray card is never reopened, so the step steps around this point too. It does not mislead a reader of today's green.

## Item 6: wording, title, shape guard, modules
- **The ceilings' wording (`6286dcfec`), read against the code:**
  - `active` is not in `REOPENABLE` (`statespec/model.py:57–60`). True.
  - The cite now says §42 is "in the hand's session records and not yet in this tree". True: `git ls-tree -r a7664287d | grep -c FOUNDER-BATCH-2026-10-11` gives 0.
  - Ceiling (3) — a reopen clears only an `awaiting_confession` hold, and an open-ended hold then holds the return — follows from `_corrected` being the same read.
  - "A second confession of the same correction is refused once the first has left `approved`" is labelled as door 5061's reading, not driven. I confirmed only that 0087 is titled "one sealed correction is confessed once" and that `confession.py` keys its lock on the correction.
- **The title (`cff9154ed`)** changes one title string and nothing else: "— the panel stays silent" became "— no calm line, whatever else the panel says". It is now true.
- **The shape guard (`1f10107f3`)** requires each item to be an object with a string `reason`; anything else takes the amber branch. Its vitest went red on `6fd610ac5`'s `Holds.tsx` (one of the 3 failures above) and is green on the tip.
- **Modules**, each once, same command:

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 7 tests in 53.051s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 148.586s` / `OK` (the item-2 green; 48 named assertions, 27 measured, 21 not-applicable) |
| test_terminal_organ | `Ran 28 tests in 40.505s` / `OK` |
| test_console_holds | `Ran 25 tests in 27.038s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 44.362s` / `OK` |

- **Vitest whole:** `Tests  376 passed (376)`, as in item 3.
- **Archmap:** `PYTHONDONTWRITEBYTECODE=1 python3 -P -B <export>/tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- **Person-data guard:**
  - whole branch `a2eed0dfb..a7664287d`: `added lines scanned: 2343 | lines with kinds: 0 | whole-text kinds: []`;
  - round 3 alone: `added lines scanned: 283 | lines with kinds: 0 | whole-text kinds: []`. 283 = 50 + 96 + 22 + 12 + 55 + 48.
- **Containers: 0 at close. The export is deleted.**

## BLOCKING
**None.**

## Advisory
- **A1. Two stage lines are still imprecise for four of their reasons** (P3; the wording is for design door 5084 and his weekly lock or strike under ruling 147).
  - `correction_unreadable` shows "waits for its confession", but no confession can clear it; it waits for a re-staging act or his ruling.
  - `reach_unreadable` shows "waits for a person to be reached", but the harmed set cannot be read.
  - `never_sent` and `no_last_inch` show a "waits" that nothing in the machine will ever end.
  - Each could take a third, stage-neutral line, or move to a set that says "holds" without implying progress.
- **A2. `no false-green proof` is stricter than canon** (item 5; AC15-1). It also refuses `closed_unverified`, which AC-15's docstring does not name. When the hand records the maker's red evidence, count only the `no lost obligation` and `200 != 409` failures as the product defect's signal.
- **A3. `card.reterminalized` counted as a terminal seal is a latent false red for the V1 shape** (item 5; AC15-1). It never produces a false green, and the new step does not reach it.
- **A4. The read-before-lock race is unchanged and now spans three sites:** the gate, the close leg and `dispose_not_campus`. The last carries its own `ponytail:`. It remains advisory and unwitnessed, as graded in round 2.
- **A5. Test hygiene, pre-existing and outside this unit.** `test_console_holds` and `test_stale_clock` leave their database containers, because their `tearDownClass` does not call `stop_db()`. A run in which no later module calls `start_db` with the same worker id leaves an orphan.

## Could not verify
- **No confession was driven to its end on a triage-stage card followed by a lawful "not ours".** The docstring says "the confession can run first". I read it only, and it is consistent with `test_confession`'s fixtures composing on `triaged` cards (`test_confession.py:180`, `:317`, `:831`).
- **The exact "refused once the first has left `approved`" condition** of the second-confession claim in ceiling (2) was not verified.
- **No design-door judgment** over the two DRAFT lines' face and words; that is door 5084's.
- **The maker's `1021bdcff` merkle slip** was not reproduced (not asked).
- **Door 5061's and door 5084's round-3 findings** were not seen.
- **Token cost** was not measured.

## Slips and incidental observations, disclosed
- **Runs beyond once each, by design of items 1–3:** the V test red and green; AC-15 red once, with its green counted as the module run; the Holds vitest pre-cure and under sabotage, then the whole vitest.
- **Patches only inside my export,** each restored and `cmp`-checked against W: the round-2 ratify, the round-2 Holds.tsx, and the stage sabotage.
- **One read-only `git diff` command exited 1** on a zsh `echo ======` (`=word` expansion), after printing its diff. It wrote nothing.
- **No `cd` in any chain, no `&`, no shell variable named `path`, no walled path opened, no other worker's container touched.**

SAFE
