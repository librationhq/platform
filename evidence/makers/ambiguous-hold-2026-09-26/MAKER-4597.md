*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4597 — the ambiguous-only harmed person: the hold's word is true, and a human is given the task

Written 2026-09-26T00:37:09Z (UTC, from `date -u` in the writing command) = 2026-09-26 06:07 IST.
Worker id 4597 · branch `claude/ambiguous-hold-4597` · worktree `~/Work/.libration-platform-worktrees/ambiguous-hold-4597` · container `spine-intake-test-pg-4597` (removed). I spawned no agents. Nothing reached a real person or a real provider: every wire in every run was the living loop's fake, and every name, number and address is the fixtures' own fictional one.

## 1. The tip and the base

- **The base.** `git fetch origin` at 00:05Z, then `origin/main` = `df55890c781f5954432f26716b53dc9af962d1c4` ("fix: a stop during the worker's reconnect backoff is honoured; journey 4's heading"). The worktree was cut with `git worktree add -b claude/ambiguous-hold-4597 <worktree> df55890c781f…` → `HEAD is now at df55890c`.
- **The tip, pushed.** One commit, `8228aaf346e6736b17072139dd535c9244162ed3`, parent `df55890c`. `git ls-remote origin refs/heads/claude/ambiguous-hold-4597` → `8228aaf346e6736b17072139dd535c9244162ed3`, equal to local `HEAD`. `git status --porcelain` → 0 lines.
- **Trailers**, as `git interpret-trailers --parse` reads them (contiguous, the message's last paragraph):
  - `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df55890c`
  - `Co-Authored-By: Claude Opus 5.5 (1M context) <[an address-shaped token the person-data guard refuses, redacted]>`
  - `Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE`
- **Revert:** `git revert 8228aaf346e6736b17072139dd535c9244162ed3`. It is one commit touching five files and no migration, so it reverts cleanly on any branch that carries it. Until it lands, not landing it is the whole revert.

## 2. The failure modes, enumerated before any code (doctrine §1)

| # | failure mode | its witness |
|---|---|---|
| F1 | An ambiguous-only harmed person on a reopened card is never tasked, so the return holds forever (the finding). | the end-to-end `AnUnknownApology` (new): red first |
| F2 | The task opens under a word that lies. `unreached_timeout` says a clock ran out, and none did. | the end-to-end, which asserts the queue's `channel_failed`, and the verified `restore_reach.opened` payload |
| F3 | The arm reaches past its scope and changes door P1-1's trade: an ambiguous person on an ordinary notice, or on a confession of a card never reopened. | journey 3's ④ Tam pin (existing, E\*) for the ordinary notice on an active card; the new unit witness for the two clauses separately |
| F4 | The arm tasks a harmed person who still has a live leg, which breaks R5's "no queue noise while the machine still honestly works". | the new unit witness (the mixed resident) |
| F5 | A task opens, but a named human's resolve does not clear the hold, so the card never returns. Or the card returns without the resolve. | the end-to-end: three beats wait, then the resolve, then the return |
| F6 | The record of it is not verifiable: the opening, the resolve and the return are not on the chain a stranger reads, in order. | the end-to-end's last leg: the route's export, verified by the published CLI in its own process |

## 3. The word chosen, and why

**The hold's word is `last_inch_open`, an existing `RETURN_HOLDS` word. No word was added.** Its definition, "harmed people unreached, a last-inch task open", is true of the person once the sweep tasks them. It says what the brief asks of the word: no clock runs, and a human's task is the way out. I read each definition:

- `unreached` says "a channel still live … the clock or the machine IS still running". That is false for this person.
- `no_last_inch` says "whom NOTHING in the machine will ever task". That is false once the arm exists.
- `never_sent`, `reach_unreadable`, `awaiting_confession`, `correction_*` and `reopen_not_sealed` name other facts.

**Why the task exists before any reach hold can be read.** This is a reading of `worker.py::beat`, witnessed on one path by the end-to-end:

- The beat's order is `dispatch → last_inch → chain → terminal`.
- A reach hold is read only for a confession whose end is folded (`correction_holds`' `ended` reads `spine.events`), and only the chain organ folds (`git grep "fold_staging("` finds one production caller, `worker.py:1176`).
- So the sweep has run with the card reopened before any reach hold for the person can be read.

The end-to-end shows the task open at the dispatching beat itself, before the confession ends.

**The residue, named in the definitions and not cured:** a notice the sweep refuses to classify (P2-2), or an organ error. There `_reach_holds` still says `unreached`, as it already does for a `failed` person on a refused notice.

**The task's word is `channel_failed`, one of 0094's three ruled reasons.**

- Its ratified sentence (`web/src/console/lexicon.ts`, A35-RAT 2026-08-14) is "the channel is dead and no clock will fix it — the machine will not try again, so reaching them is a human's walk". Every clause is true of the person except "the channel is dead": the outcome is unknown, not known dead.
- `unreached_timeout`'s sentence begins "the channel window ran out". No window ran, and 0094's own comment calls that the word the column exists to prevent.
- A fourth word (`outcome_ambiguous`) is a migration on 0094's CHECK, plus a sentence the operator reads that nobody has seated. 0094's comment says "a fourth still is" a founder question.
- So the stretch is named at the arm with a `ponytail:` comment naming the upgrade path: one arm on 0094's CHECK and one lexicon sentence, the day he wants the unknown told apart on the task.

**Door 4525 A10's two shapes are not in this hunk. They already carry their own true word.** U11i's cure gave `declaration_revoked` and no-delivery-row persons `no_last_inch` (`test_terminal_organ::TheTerminalHolds::test_a_harmed_resident_the_machine_will_NEVER_TASK_holds_as_NO_LAST_INCH`). Tasking them is not one hunk with this one:

- `derive_unreached` reads delivery rows, and the rowless person has none.
- `declaration_revoked` is the member's own irreversible withdrawal. 0054 and `restore_reach.py` say "chasing them back is the act it exists to prevent".
- Their definition names his ruling as the way out.

## 4. The diff, explained (5 files; `git diff --numstat df55890c 8228aaf3`)

| file | +/− | lines after | sha256 (16 hex) |
|---|---|---|---|
| `packages/spine/notify/restore_reach.py` | +46 / −10 | 959 | `b27d87b0d3393d57` |
| `packages/spine/notify/correction.py` | +11 / −2 | 447 | `66b032aca5b90506` |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | +169 / −1 | 694 | `d2d69dfe1da619a4` |
| `packages/spine/tests/test_restore_reach.py` | +58 / −1 | 1035 | `19cdc475fe1d7e9b` |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | +2 / −1 | 562 | `f160e907d654b724` |

None of the five is sealed; the checker's sealed-set check agrees. No line carrying ⌁ or ⚑ was edited: `restore_reach.py:164` and `test_restore_reach.py:494` carry ⚑ and are untouched, and every `-` line in the diff was grepped.

- **`restore_reach.py::derive_unreached` — the arm.**
  - One more aggregate in the existing statement: `bool_and(d.state = 'outcome_ambiguous') AND EXISTS (SELECT 1 FROM spine.notices n JOIN spine.cards c ON c.tenant_id = %(t)s AND c.card_id = n.card_id WHERE n.tenant_id = %(t)s AND n.notice_id = d.notice_id AND n.harm_correction AND c.base = 'reopened_for_correction')`. Every tenant-scoped table in it carries its own tenant predicate.
  - A person with that flag (`stranded`) is a candidate. `_high_need` is asked of them too, so the ghost and missing-key refusals widen to them, the safe direction the docstring already names.
  - They are classified `channel_failed` in a new `elif stranded:` after R5's one line, which is untouched.
  - The two docstrings that announce the candidate set were brought true (`derive_unreached`'s, and `_high_need`'s).
  - The module header gains one paragraph after the P1-1 ceiling, and the P1-1 line gains its one exception.
- **`correction.py`, the `RETURN_HOLDS` comment only (no code).** `last_inch_open` names the case. `unreached` names the two shapes it still does not fit: a notice the sweep refused (P2-2), and an ordinary person with an ambiguous leg beside a closed one (P1-1 on a reopened card). `RETURN_HOLDS` itself is unchanged.
- **The Holds read's consumers**, grepped: `console/holds.py`'s `CorrectionHold.reason: Literal[RETURN_HOLDS]` (unchanged tuple) and the tests. `web/` reads no `correction_holds` at all (`git grep correction_holds -- web` is empty; door 4525's A9 said the panel reads the four clauses only). No consumer can break, and the API read `GET /api/console/cards/{id}/holds` shows the word; the end-to-end reads it there.
- **Tests.**
  - The new class `AnUnknownApology` in journey 3's module is door 4551's `ProbeC_ambiguous_apology` as a witness. It has its own database (it borrows `LivingLoop`'s `setUpClass`, as `RecipientGuided` does) and ends in the stranger's verified export.
  - One new unit witness in `test_restore_reach`, plus three graph spaces its fixture needs.
  - Journey 3's disclosure-pin paragraph and journey 4's not-walked line were brought true: the "no task for an ambiguous-only person" sentence now has its one exception.

## 5. Red first, then green (pasted)

**Red:** the two new witnesses, run with the product unchanged at `df55890c`. The command was `SPINE_TEST_WORKER=4597 PYTHONPATH=<worktree> python3 -m unittest <unit> packages.spine.tests.test_journey_3_recipient_guided.AnUnknownApology`, 00:21:57Z → 00:22:32Z:

```
AssertionError: Lists differ: [] != [('rr-amb-only', 'channel_failed', False)]
AssertionError: Tuples differ: ([], [({'resolved': 0, 'returned': 0, 'held[489 chars][])]) != ([('loop-tam', 'channel_failed', False)], [[652 chars])])])
Ran 2 tests in 34.445s
FAILED (failures=2)
```

The end-to-end's diff was truncated, so I added `maxDiff = None` to its class and re-ran it red, still at base product (`Ran 1 test in 18.490s`, `FAILED (failures=1)`). It shows the door's measurement exactly: no task at the dispatching beat, then three beats each holding `unreached` with no task, the card `reopened_for_correction`. `-` is what the tree did; `+` is what the witness asks:

```
- ([],
+ ([('loop-tam', 'channel_failed', False)],
   [({'held': [], 'resolved': 0, 'returned': 0},
     [('f281353f-…', '8dc040d7-…',
-      'unreached',
+      'last_inch_open',
       1)],
     'reopened_for_correction',
-    []),
+    [('loop-tam', 'channel_failed', False)]),
   … the same for beats 2 and 3 …
```

**Green:** the same two, on the arm: `Ran 2 tests in 35.881s` / `OK`.

**The sabotages** (doctrine §1). Each is one hunk on the finished arm, applied by a scratch runner (`<my scratchpad>/4597/sabotage.py`). Each ran against the unit witness and both journey-3 classes. The file was restored afterwards, and its sha256 was re-checked equal to `b27d87b0d3393d57` each time.

| σ | hunk | unit witness | `AnUnknownApology` | `RecipientGuided` (E\*) | run line |
|---|---|---|---|---|---|
| σ2 | `bool_and` → `bool_or` | FAIL: `rr-amb-mixed` tasked beside `rr-amb-only` | ok | ok | `Ran 3 tests in 62.204s` · `FAILED (failures=1)` |
| σ3 | reopened clause → `c.base IS NOT NULL` | FAIL: `rr-amb-active` (never-reopened confession) tasked | ok | ok | `Ran 3 tests in 62.659s` · `FAILED (failures=1)` |
| σ4 | `n.harm_correction` → `true` | FAIL: `rr-amb-plain` (ordinary notice, reopened card) tasked | ok | ok | `Ran 3 tests in 63.977s` · `FAILED (failures=1)` |
| σ5 | both scope clauses dropped | FAIL | ok | FAIL at ④ `self.assertEqual(dispatched["last_inch"]["opened"], 2)` → `3 != 2` (the Tam pin) | `Ran 3 tests in 53.764s` · `FAILED (failures=2)` |

σ1 (the arm absent) is the red-first above. By the doctrine's table the unit witness has signal against σ2, σ3 and σ4: it reddens, and neither journey-3 test does. **E\* as a whole was not run under any σ**, so "no end-to-end test refuses σ2–σ4" is measured for the two journey-3 tests only.

## 6. The module runs (one process each)

- The brief's four in one process: `SPINE_TEST_WORKER=4597 PYTHONPATH=<worktree> python3 -m unittest packages.spine.tests.test_journey_3_recipient_guided packages.spine.tests.test_correction packages.spine.tests.test_restore_reach packages.spine.tests.test_console_holds`, 00:30:07Z → 00:31:49Z, exit 0:
  `Ran 53 tests in 102.058s` / `OK`. By the loader, 2 + 7 + 17 + 27 = 53.
- The walls' two for a SQL edit, in one process: `… python3 -m unittest packages.spine.tests.test_tenancy_guard packages.spine.tests.test_suite_integrity`, 00:31:54Z → 00:32:40Z, exit 0:
  `Ran 17 tests in 45.736s` / `OK`. By the loader, 11 + 6 = 17.
- Base modules were not run at `df55890c`. Only the two new witnesses were run there, and they were red by design.

## 7. archmap and check_landing (verbatim)

`python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).

`python3 evals/check_landing.py --base df55890c781f5954432f26716b53dc9af962d1c4 --head HEAD`. The output went to a file, the exit status was read in that same command (`EXIT=0`), and the push followed as its own command:

```
check_landing: base df55890c781f  head HEAD  1 commit(s)  5 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 8228aaf declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df5
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 286 added line(s) in 5 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

## 8. The ledger delta, proposed (rows of `exchange/CAPABILITY_LEDGER.md` at `df55890c`; merge into the base row, never paste)

The rows describing this hold were found by `grep -n "unreached\|ambiguous\|P1-1\|reopened\|correction_holds\|last_inch"` on the ledger.

The witnesses, by full dotted name:
- **W-E2E** `packages.spine.tests.test_journey_3_recipient_guided.AnUnknownApology.test_an_APOLOGY_whose_send_DIED_goes_to_a_HUMAN_at_once_and_the_card_RETURNS_once_walked`
  (ledger column form: `tests/test_journey_3_recipient_guided.py::AnUnknownApology::test_an_APOLOGY_whose_send_DIED_goes_to_a_HUMAN_at_once_and_the_card_RETURNS_once_walked`)
- **W-UNIT** `packages.spine.tests.test_restore_reach.RestoreReach.test_an_AMBIGUOUS_harmed_person_on_a_REOPENED_card_is_TASKED_at_once_and_NOBODY_ELSE`
  (ledger column form: `tests/test_restore_reach.py::RestoreReach::test_an_AMBIGUOUS_harmed_person_on_a_REOPENED_card_is_TASKED_at_once_and_NOBODY_ELSE`)

1. **J-3.delivery** (line 231, AMBER → stays AMBER).
   - **Sentence gained:** "Since maker 4597 (door 4551 A9(c)), a harmed person whose every row of a reopened card's confession is `outcome_ambiguous` is tasked at once under `channel_failed`, and the return holds as `last_inch_open` until a named human resolves the task; everywhere else the sentence above stands (door P1-1's trade, pinned by the J-3 rehearsal's ④)."
   - **Mechanism gained:** `packages.spine.notify.restore_reach::derive_unreached`.
   - **Witness gained:** W-E2E; W-UNIT.
   - **Evidence gained:** this report, and the door's report on this unit when it exists.
2. **G-A15-b** (line 195, AMBER → stays AMBER).
   - **Sentence gained:** "A harmed person whose only confession rows are `outcome_ambiguous` no longer holds a reopened card forever under `unreached`: the sweep tasks them at once and the return waits as `last_inch_open` until a named human resolves the task, then returns (maker 4597; door 4551 A9(c))."
   - **Mechanism gained:** `packages.spine.notify.restore_reach::derive_unreached`.
   - **Witness gained:** W-E2E.
3. **G-J3-e** (line 328, RED → stays RED).
   - **Sentence gained:** "The same re-open reaches a harmed person tasked by maker 4597's arm: the beat that returns the card sweeps first and opens a new task after the human closed theirs (named in W-E2E's docstring, not asserted)."
   - No witness is gained.

**Ceilings that remain** (why AMBER stays AMBER):
- W-E2E drives the published verifier's OpenSSL path (`_skeptic`), which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x. Journey 3's module is not in `test_capability_ledger.py`'s `HEDGED` at `df55890c` (lines 274–281), so nothing mechanical stops a row going GREEN on W-E2E alone; adding it is the hand's checker change.
- `channel_failed` says "the channel is dead" of an outcome that is unknown (the `ponytail:` at the arm).
- P1-1 is untouched: an ordinary person with an ambiguous leg beside a closed one still reads `unreached` and is never tasked, on any card.
- A notice the sweep refuses still reads `unreached` for its people.
- W-E2E qualifies for E\* by doctrine §2's letter: the console routes and the worker's beat, to an export verified in its own process. It is admitted only by a dated doctrine append, which is the hand's act; I did not write one.

## 9. What the brief asked that I did not do, and why

- **"the two door 4525 A10 names if the same read covers them in one hunk — say which":** neither. They already hold as `no_last_inch` (true word), and tasking them is not this hunk (§3).
- **"the Holds panel … shows the word":** the web panel does not read `correction_holds` (door 4525 A9; `git grep` confirms). The API holds read shows it, and no web change was made. Seating a sentence on the panel is his (A35 sheet).
- **The ordinary-card trade (P1-1):** left, as the brief says, and witnessed as left (σ3, σ4, and journey 3's pin under σ5). Covering the ambiguous-beside-another-leg case is not the same hunk without touching R5: counting an ambiguous leg as closed would make it a high-need person's "earliest lapse" and task them while a live leg still runs.
- **The ledger:** not edited (brief). The delta is proposed in §8.
- **Door 4525's A7 (G-J3-e):** named in the new test's docstring, not asserted, not cured.

## 10. What I could not verify

- **Modules the brief did not allow me to run** could in principle see the arm: `test_terminal_organ`, `test_living_loop`, `test_journey_4_maintainer_recovers`, `test_full_loop_rehearsal`, `test_confession`, `test_console_escalations`. That none is affected is **read, not measured**. `git grep -l "outcome_ambiguous\|SendAmbiguous\|lose="` over the tests, intersected with files mentioning `reopen`, returns only journey 3, `test_restore_reach` and journey 4, and journey 4's only hit is my docstring edit. `test_terminal_organ`'s `_confession` plants only `gateway_accepted`/`queued`/`failed`/`declaration_revoked`, and the living loop's U11i test refuses (`failed`), not loses.
- **Journey 4's module was not run.** Its change is two docstring lines; `test_suite_integrity` and archmap parsed the file green.
- **CI** is not run by me. The local interpreter is not CI's (§3.13).
- **The "task before any reach hold" argument** (§3) is a reading of the beat order. It is measured on the end-to-end's single path only.

## 11. Slips, disclosed

1. **A pipe on the push.** `git push -u origin claude/ambiguous-hold-4597 2>&1 | tail -5` ran through `tail`, which hides the push's own exit status. The push was gated as the brief says: the checker's `EXIT=0` was read in its own earlier command, and the push was its own command. But the push's result was then established only by measurement: `git ls-remote` = `8228aaf3…` = local `HEAD`. This is the E-2 class, one step later in the chain.
2. **The red was re-run after a test edit.** The first red run's end-to-end diff was truncated, so I added `maxDiff = None` (one line, test-side only) and re-ran red at base product. Both red runs are pasted above.
3. **One failed search.** `grep … exchange/*.md` failed on zsh's no-match glob error. I re-ran it with `git grep -- exchange`. Nothing was read from a walled path: every search excluded `sheets`, `exchange/founder-lane` and `exchange/sealed-lane`.
4. **The sabotage runner rewrote a product file in the worktree** four times, transiently, and restored it with a sha check each time, before any commit. No other agent's files were touched.
5. **Scratch** went to `<my session scratchpad>/4597/` (`383a960a…/scratchpad/4597/`: logs, sabotage runner, commit message). This report is at the path the brief names.

## 12. Cost

- **Tokens:** about 0.36 M, read from the harness's remaining-token counter (15,000,000 at the start → 14,639,214 just before this report). Read, not measured precisely.
- **Tool uses:** about 118, by my count of this transcript.
- **Wall time:** 00:05:53Z (first `date`) → 2026-09-26T00:37:09Z, about 31 minutes. Of that, about 8.0 min (479.2 s, summed by python3 from the nine `Ran` lines) was test runtime by the runners' own lines (34.4 + 18.5 + 35.9 + 62.2 + 62.7 + 64.0 + 53.8 + 102.1 + 45.7 s).
- **Delegated:** nothing. I spawned no agents.
