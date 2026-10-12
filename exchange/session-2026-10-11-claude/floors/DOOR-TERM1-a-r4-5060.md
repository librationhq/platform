*Saved verbatim by the orchestrating hand from worker 5060's round-4 SubagentHandback message (DOOR-TERM1-a round 4, the ordinary door over TERM-1's round 4, a7664287d..8eda4e00a; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:59 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5060, round 4: the ordinary door over TERM-1's round-4 delta `a7664287d..8eda4e00a` on `claude/term1-correction-hold-5056` (twelve commits: eleven code and one register note; `git diff --shortstat` gives `6 files changed, 214 insertions(+), 40 deletions(-)`). Report-only: nothing written in W or in any repository, no fetch, no push, no gate. The harness refuses report files, so this message is the report.

**Verdict: SAFE.** Door 5084's two blockers are cured and both new reds go red under a sabotage of mine. The 409 text reaches the route unchanged. Door 5061's over-refusal legs bite in both directions, the register note is append-only and true, and every module, the vitest, `tsc`, archmap and the person-data guard are green. Two P2/P3 advisories remain, A1 and A2 below; neither lets a card close over a harm.

## Measured opening and close (times from `date`, IST)
- **Opening, 2026-10-12 06:45:38.** Your message says "past 06:50"; my clock read 06:45.
  - W at `8eda4e00a35ef95904d01fb93a37826f319dd029`, branch `claude/term1-correction-hold-5056`, porcelain 0 lines, `.pyc` 0, containers matching 5060: 0.
  - Nothing of mine was left beyond earlier rounds' capture folders.
- **Export.** `git archive 8eda4e00a` with the walled pathspecs excluded (`sheets`, both lanes, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`), extracted to `/private/tmp/claude-501/5060/r4/tip`. All three walled directories were absent.
- **Delta.**
  - `git log a7664287d..8eda4e00a` lists the twelve commits the maker names.
  - `--numstat`: CHECKER_CHANGES 49/0, the witness 49/13, ratify.py 2/2, worker.py 10/2, Holds.test.tsx 63/3, Holds.tsx 41/20.
  - Nothing walled, nothing under `tools/`, `evals/`, `scripts/` or `.github/`, no `stranger_sources` (count 0).
- **Close, 06:55:56.**
  - W HEAD unchanged, porcelain 0, `.pyc` 0, containers 0. I removed my `spine-intake-test-pg-5060`, left by `test_console_holds`, with `docker rm -f -v`, which printed the name.
  - The export, variants and archive are deleted. Only the captures remain, in `/private/tmp/claude-501/5060/r4/runs/`.

## Item 1: the `UNSTAGED` set
- **Code** (`Holds.tsx`).
  - `:141–144`: `CONFESSION_STAGE = {awaiting_confession, correction_not_sealed}`, `REACH_STAGE = {last_inch_open, unreached, never_sent, no_last_inch}`.
  - `:150`: `UNSTAGED = new Set(['correction_unreadable', 'reach_unreadable'])`, exactly the two words.
  - `:688–689`: `unstaged = … some(h => UNSTAGED.has(h.reason))`.
  - The render guard is `(confessing || reaching || unstaged)`, with one `p.exportnote` mark inside the one `.esc` row.
- **`clear` is unchanged** (`:672–679`): it still requires `data.correction_holds.length === 0`, so the panel is never calm while any hold stands.
- **The silent words are unchanged.** `reopen_not_sealed` and `returns_to_triage` are in no set, and an id-less `awaiting_confession` still fails the id test in `confessing`.
- **Is the neutral line true of both words?**
  - `reach_unreadable` (a confession whose sealed harmed set cannot be read; `ended` selects only `harm_correction` notices): true.
  - `correction_unreadable`: true for a quarantined or sealed correction that names people. Not established for the doctored shape, a harmed field that is not a list; see A3.
- **Vitest.**
  - `npm --prefix <export>/web ci`: exit 0.
  - `npm --prefix <export>/web test -- src/console/Holds.test.tsx`: `Tests  40 passed (40)`, including ✓ "correction_unreadable alone says the stage-neutral line…", ✓ "reach_unreadable alone…", ✓ "each line wears the sibling rows' face…" and ✓ "a confession-stage and a reach-stage hold together: both lines, one mark".
- **My sabotage on the guard:** `(confessing || reaching || unstaged)` changed to `(confessing || reaching)`. Result: `Tests  2 failed | 38 passed (40)`; the failures are the two unreadable-word cases. Restored: `cmp-ok-holds` against W.

## Item 2: the 409 through the route
- **The text** (`ratify.py:443–448`): `"DRAFT, not locked: a harm correction on this card is not yet made right (" + reasons + "). 'Not ours' would close the card over the people it names. Nothing was written."`
- **The route mapper returns it unchanged.** `_a_refusal` returns `str(exc)` for a `ValueError` unless the text carries `overlay_blocks_terminals` or `stale_blocks_terminals`, or the exception carries `holds`.
  - Driven with a scratch script that imports the export's `console_api._a_refusal` and feeds it the template copied from `ratify.py:443–448`, with two reasons: `unchanged: True`, sentence word counts `[16, 11, 3]`.
  - The full route path is exercised by AC-15's step: status 409 plus `assertIn("DRAFT, not locked", …["detail"])`, green below.
- **Red first.** With `a7664287d`'s `ratify.py` (0d6adb2784c33cb5) and the tip's witness: `AssertionError: Lists differ: [27] != []` in V1 and V2 / `Ran 1 test in 18.533s` / `FAILED (failures=2)`.
- **Green:** the module run below. Restored with `cmp-ok-ratify`.
- **The existing text assertions are unchanged.** `assertIn("DRAFT, not locked", …)` and `assertIn("awaiting_confession", …)` are context lines in the round-4 diff. `test_ac15_worst_night.py` is not in the round-4 numstat at all, so `:546` is unchanged. Both are green below.

## Item 3: door 5061's A1, the CONFESSED and NONHARM legs (`52b0dd941`)
- **The legs.** CONTROL, CONFESSED and NONHARM each assert `_holds == []`, then that `dispose_not_campus` admits the card to `("closed_not_campus", 1)` — one `report.dispositioned` each, as subtests. CONFESSED gets a served slot, a tied confession ended by a name and a gateway-accepted resident. NONHARM gets `issue_correction(… harmed_recipients=[])`, which returns `False`.
- **Over-refusal sabotage**, in my export after the read: any sealed `correction.issued` appends `{"reason": "any_correction"}`, with the real reasons kept.
  - CONFESSED and NONHARM each raise `ValueError: DRAFT, not locked: a harm correction on this card is not yet made right (any_correction). 'Not ours' would close the card over the people it names. Nothing was written.` / `Ran 1 test in 18.272s` / `FAILED (errors=2)`.
  - V1 and V2 do not appear among the failures, so they stayed green.
- **Dropped-read sabotage** (`owed = []`): V1 and V2 give `AssertionError: ValueError not raised : 'not ours' closed a card over a harm correction nobody confessed` / `FAILED (failures=2)`. The three legs do not appear, so they passed.
- **Restored:** `cmp-ok-ratify`, then `diff -rq -x node_modules` of the export against a fresh extract: exit 0.
- **The changed assertion is quoted before and after in the note** (`CHECKER_CHANGES.md`, the "Every changed assertion" list): `self.assertTrue(issue_correction(` … `harmed_recipients=[f"rt-…"]))` → `self.assertEqual(issue_correction(` … `harmed_recipients=([f"rt-…"] if harmed else [])), harmed)`. This matches the diff.

## Item 4: the fourth ceiling (`a146b36eb`)
- **True to the code as stated.**
  - `api/console_api.py:2534`: `corrects_notice_id: uuid.UUID | None = None`.
  - `notify/confession.py:1255–1260` raises `"correction … names no corrects_notice_id: a confession is sealed against the EXACT guidance that harmed …"`.
  - `correction_holds`' `named` query keeps such a correction as `awaiting_confession` with its id until a tied confession ends, and none can.
  - `active` is not in `REOPENABLE`.
- It is labelled as door 5084's reading, not driven, and it is the same in `_terminal` and in the witness module. I did not drive it either.
- **Its triage-side consequence is not named** (A2).

## Item 5: the face
- **The vitest selectors.** For each of the three lines, `el.tagName === 'DIV'`, `el.className === 'escmeta'`, `el.closest('.esc')` is truthy and `el.closest('.escwhat')` is null. For the mark, `tagName === 'P'` and `className === 'exportnote'`. This is in the diff, and the case passed.
- **`tsc`:** `web/node_modules/.bin/tsc -p <export>/web/tsconfig.json --noEmit` exit 0. The tsconfig includes `src`, so the tests are type-checked.
- **Vitest whole:** `Test Files  11 passed (11)` / `Tests  380 passed (380)`.
- The face itself is 5084's to judge.

## Item 6: the register note (`8eda4e00a`)
- **Append-only.** `+49 −0`, no `-` lines, one hunk `@@ -723,3 +723,52 @@` after the old file's last line (725 lines at `a7664287d`).
- **The three verdicts are quoted with their paths, and each quote is in its file:**
  - 5084's "The round-3 stage split fixed door 5060's A1 for eight of the ten hold words" (count 1);
  - mine, "**Verdict: SAFE.** The human terminal is now guarded … Nothing blocks." (line 5);
  - 5061's "**Verdict: SAFE.** … One gap is advisory, not blocking: a sabotage that over-refuses passes every witness (A1)." — the verdict at line 5 and the sentence at line 9, joined by the note's ellipsis.
- **Every changed assertion** of round 4 is quoted before and after (the three `Holds.test.tsx` text changes and the witness's `assertEqual`), plus round 3's vitest title.
- **Every red** of the maker's round-4 report is copied, including both A2 sabotages and both directions of door 5061's A1.
- **The revert order**, `52b0dd941 a146b36eb 7cc68649e 739786279 3b004095a 5dc970019 e447c8415 7dd9c2d98 084fdcab0 9179d5ff4 40db116d0`, matches `git log`'s order, newest first, for the code commits.
- **The lock-batch record** is present: `never_sent`/`no_last_inch` sit with founder batch item 42; TERM-1's lines go with item 48's W-1..W-8 and J6's S1/S3; three-state renders are owed.

## Item 7: modules and checks
Each was run once from the export, one per call, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5060 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<m>`.

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 7 tests in 39.089s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 69.029s` / `OK` (`[AC-15] 48 named assertions: 27 measured, 21 not-applicable by citation (interleavings run: AFTER, AT, BEFORE)`) |
| test_triage_exits | `Ran 36 tests in 19.489s` / `OK` |
| test_human_act_actor | `Ran 10 tests in 20.441s` / `OK` |
| test_console_holds | `Ran 25 tests in 23.187s` / `OK` (its container removed by name afterwards) |
| test_suite_integrity | `Ran 6 tests in 39.600s` / `OK` |

- **Web:** `npm --prefix <export>/web ci` exit 0, then `npm --prefix <export>/web test`: `Test Files  11 passed (11)` / `Tests  380 passed (380)`.
- **Archmap:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- **Person-data guard:**
  - round 4, `a7664287d..8eda4e00a`: `added lines scanned: 214 | lines with kinds: 0 | whole-text kinds: []`;
  - whole branch: `added lines scanned: 2517 | lines with kinds: 0 | whole-text kinds: []`.

## BLOCKING
**None.**

## Advisory
- **A1. The read-before-lock race still spans the gate, the close leg and `dispose_not_campus`, and is still unwitnessed.** It stays advisory, as in rounds 2 and 3.
- **A2. A card in triage carrying a harm correction can have no confessable path, and nothing in the tree names that consequence** (P2; by reading, not driven).
  - The `dispose_not_campus` docstring says "A card on triage is not off the confession's span … so the confession can run first."
  - But a confession needs `corrects_notice_id` (`confession.py:1255–1260`), and `issue_correction` accepts only a notice that exists on the card (`correction.py:73–81`). On a card that never drafted a notice — the V2 shape, V1's turned-away card, and AC-15's new stray card in `triage_review`, whose correction is posted without `corrects_notice_id` — there is nothing to name. Its confession is refused, so "not ours" is refused for as long as the card lives.
  - Its only exit is ratification, which the same docstring calls "a lie entering an append-only store" for a report that is not the campus's. After ratification, the gate holds it under ceiling (4).
  - It never closes a card over a harm, so it does not block. It is the corner `_verdict_errors`' `ponytail:` already refers to the founder, and it belongs beside ceiling (4) and with batch item 42's addendum.
  - The cure is wording: qualify "the confession can run first" in `ratify.py` and name the triage-side consequence beside ceiling (4).
- **A3. One edge of the neutral line's noun** (P3, for door 5084).
  - `correction_unreadable` is also produced by a correction whose `harmed_recipients` field is not a list: the `CASE … ELSE true` arms of the staged, named and quarantine queries at `correction.py:388–390`, `:408–410` and `:418–421`. For that doctored shape the record cannot say the correction names anyone, so "A harm correction" goes beyond what the record shows.
  - `issue_correction` always writes a list, so the shape arises only from a row that writer did not produce.
  - The 409 uses the same noun.

## Could not verify
- **A2's chain was not driven.** I did not run a confession attempt on a triage card with no notice; the claim rests on reading `confession.py`, `correction.py`, `ratify.py` and the AC-15 step's request body.
- **Ceiling (4) was not driven**, as the code labels it.
- **The route's full 409 `detail` was not compared byte for byte through HTTP.** AC-15 checks only `assertIn`. Equality is shown on `_a_refusal` itself with the template copied from the source, plus the route's code read.
- **Door 5084's re-read and door 5061's round 4** were not seen.
- **No browser render;** the face is 5084's.
- **Token cost** was not measured.

## Slips and incidental observations, disclosed
- **Runs beyond once each, by design:** the Holds vitest (tip and sabotage), then the whole vitest once; the V test red, over-refusal and dropped-read as single-test runs.
- **Patches only inside my export,** each restored and checked: the guard, the round-3 ratify, and both ratify sabotages (`cmp`, then `diff -rq` exit 0).
- **`test_console_holds` again left its container.** Its `tearDownClass` lacks `stop_db()`, pre-existing and outside this unit. I removed my own by name.
- **No `cd` in any chain, no `&`, no shell variable named `path`, no walled path opened, no other worker's container touched.**

SAFE
