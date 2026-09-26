# DOOR 4609 — the ambiguous-only harmed person on a reopened card (maker 4597; door 4551's A9(c))

Written 2026-09-26T01:00:47Z (UTC) = 2026-09-26 06:30 IST (read from `date -u` in the writing command; IST converted in Python).
Worker id 4609 · throwaway worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4609` (detached at the tip; removed with `git worktree remove`, exit 0) · container `spine-intake-test-pg-4609` (each run's `tearDownClass` removed it; `docker ps -a` count for 4609 at the end: 0) · scratch `<383a960a… scratchpad>/4609/` only. I spawned no agents, touched neither `main` nor the branch, and wrote nothing in any worktree: every sabotage and the "main's bytes" swap were done IN MEMORY by a scratch runner (`swaprun.py`: it execs the chosen source of `restore_reach.py` into the loaded module before any importer binds its names, and prints the sha of what it ran). Nothing reached a real person or provider: every wire was the living loop's fake (`FakeWire`, journey 3's `Phones`), every name the fixtures' own.

## 1. The tip and the bytes

- `git fetch origin` (exit 0) → `origin/main` = `df55890c781f5954432f26716b53dc9af962d1c4`; `origin/claude/ambiguous-hold-4597` = `8228aaf346e6736b17072139dd535c9244162ed3`, parent `df55890c`, one commit.
- `git diff --numstat df55890c 8228aaf3`: `11 2 correction.py` · `46 10 restore_reach.py` · `169 1 test_journey_3_recipient_guided.py` · `2 1 test_journey_4_maintainer_recovers.py` · `58 1 test_restore_reach.py` (11+46+169+2+58 = 286 added, which is check_landing's "286 added line(s) in 5 file(s)").
- Per-file sha256 (16 hex) and line counts at the tip, recomputed from `git show 8228aaf3:<path>`: `b27d87b0d3393d57` 959 · `66b032aca5b90506` 447 · `d2d69dfe1da619a4` 694 · `19cdc475fe1d7e9b` 1035 · `f160e907d654b724` 562 — all five equal to the maker's §4 table.
- Trailers (`git interpret-trailers --parse`): `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df55890c` · `Co-Authored-By: Claude Opus 5.5 (1M context) …` · `Claude-Session: …`.

## 2. The diff, line by line — what the sweep now does, and for whom

**The exact condition** (`restore_reach.py:473-478`, one more aggregate in the existing per-(notice, person) statement): `bool_and(d.state = 'outcome_ambiguous') AND EXISTS (… n.notice_id = d.notice_id AND n.harm_correction AND c.base = 'reopened_for_correction')`, each table under its own `%(t)s` tenant predicate. So a person is `stranded` when EVERY delivery row they have on that notice is `outcome_ambiguous`, the notice is a confession (`harm_correction`), and the notice's card reads `reopened_for_correction` at the moment of the sweep.
- **"harmed"** is carried by the notice, not looked up: a confession's audience is the human-named harmed set (`criteria/people.py:956-962`: "`True` is a CONFESSION's audience answering 'who did we harm?' — named by a human in `correction.issued`").
- **"no email rows"** (the brief's wording) is door 4551's scenario, not the condition. The arm asks for every row ambiguous: a person whose email row is ambiguous too is stranded; a person with any other row beside the ambiguous one is not (the unit witness's `rr-amb-mixed`, SMS ambiguous + email `dispatched`, is not tasked — and σ2 below reddens exactly on it).
- **The card's CURRENT base, over any stretch's confession.** The arm does not ask which stretch the confession belongs to. That matches `correction_holds`' B4 reading (the reach guard reads every ended confession in any stretch), so the arm reaches the ambiguous-only people the hold reads, in whichever stretch their confession ended — and it also re-tasks already-walked people of an old confession whenever the card is reopened again (measured, A1).

**The classification** (`:587-603`): R5's one line `if any_closed if mark else all_closed:` is byte-unchanged; the new `elif stranded:` sits after it and before the suppression arm. A stranded person has no `endpoint_suppressed` row (every row is ambiguous), so its order against the suppression arm is immaterial. The candidate filter gains `and not stranded` (`:503`), so `_high_need`'s two refusals now also cover stranded people — the widening the maker names (a ghost or key-less trace on a confession notice is "a shape this repo did not write").

**R5's bound and door P1-1's trade are untouched — driven, not read:** my probe `ProbeO_ordinary` (Tam lost on an ORDINARY notice of a card never reopened) printed the same line on main's bytes and on the tip:
```
{"step": "ordinary notice, active card, Tam's SMS lost", "base": "active", "last_inch": {"opened": 1, "standing": 0, "refused": 0}, "tam_rows": ["outcome_ambiguous", "the transport died after the bytes left"], "tam_tasks": [], "derive_unreached_tam": []}
```
Journey 3's ④ Tam pin is green in the module run (§6) and reddens only when both scope clauses are dropped (σ5 below).

**Nothing else in the classification moved** — the maker's sabotages re-driven by me, in memory, each against the unit witness and both journey-3 classes in one process:

| σ | hunk (exec'd sha, 16 hex) | W-UNIT | `AnUnknownApology` | `RecipientGuided` (E\*) | run line |
|---|---|---|---|---|---|
| σ2 | `bool_and` → `bool_or` (`c10a2231d20467ef`) | FAIL: `[('rr-amb-mixed', 'channel_failed', False), ('rr-am[29 chars]lse)] != [('rr-amb-only', …)]` | ok | ok | `Ran 3 tests in 69.978s` · `FAILED (failures=1)` |
| σ3 | reopened clause → `c.base IS NOT NULL` (`be2bef19591fb8f5`) | FAIL (the never-reopened confession derives a person) | ok | ok | `Ran 3 tests in 60.147s` · `FAILED (failures=1)` |
| σ4 | `n.harm_correction` → `true` (`ca4dfd0582c32214`) | FAIL (the ordinary notice of the reopened card derives a person) | ok | ok | `Ran 3 tests in 60.850s` · `FAILED (failures=1)` |
| σ5 | both scope clauses dropped (`aa2bb53b0aee5221`) | FAIL | ok | FAIL at `test_journey_3_recipient_guided.py:328` `self.assertEqual(dispatched["last_inch"]["opened"], 2)` → `AssertionError: 3 != 2` | `Ran 3 tests in 50.577s` · `FAILED (failures=2)` |

All four equal the maker's §5 table in shape and in which test fails. As the maker says, E\* as a whole was not run under any σ (neither by it nor by me).

**`correction.py`** is comment-only (+11/−2 in the `RETURN_HOLDS` comment); the tuple is unchanged, and its production reader `console/holds.py:165` (`reason: Literal[RETURN_HOLDS]`) is untouched. `git grep correction_holds -- web` prints nothing. **Journey 4**: two docstring lines. No line carrying ⌁ or ⚑ was changed (`git diff -U0 … | grep -c '^[-+].*[⌁⚑]'` → 0; the ⚑ lines sit at `restore_reach.py:164` on main and `:181` at the tip, and at `test_restore_reach.py:493` → `:494`).

## 3. Door 4551's scenario, driven by me (the probe's form; uuids cut to 8 hex by me, otherwise verbatim)

`ProbeC_ambiguous_apology` copied from door 4551's `probe_concerns.py`, extended past the three beats: walk Tam's task if one exists, then two beats. Driven through the real routes and `worker.beat`.

Before, on **main's bytes** (`SWAP=base`, exec'd sha `4ef90e03b084ae82` = `git show df55890c:packages/spine/notify/restore_reach.py | shasum -a 256`; 00:47:01Z → 00:47:37Z, `Ran 2 tests in 36.008s` / `OK`):
```
after reopen beat:        holds [[2f004c41…, null, "awaiting_confession", 1]]
dispatching beat:         last_inch {"opened": 0, "standing": 1, "refused": 0}, sms_rows {"loop-tam": ["outcome_ambiguous", "the transport died after the bytes left"]}, email_rows {}, notice [e4937d46…, "notice_active"], tam_tasks []
end of the confession:    status 200, "state":"notice_resolved"
beat 1 after the end:     terminal {"resolved": 0, "returned": 0, "held": []}, last_inch {"opened": 0, …}, holds [[2f004c41…, e4937d46…, "unreached", 1]], base "reopened_for_correction", tam_tasks []
beat 2 after the end:     (identical: "unreached", reopened_for_correction, tam_tasks [])
beat 3 after the end:     (identical)
walk:                     "no task for Tam exists to walk"
beats 1 and 2 after:      (identical: "unreached", reopened_for_correction, tam_tasks [])
```
**After — the tip** (exec'd sha `b27d87b0d3393d57`; 00:47:37Z → 00:48:13Z, `Ran 2 tests in 35.490s` / `OK`):
```
after reopen beat:        holds [[204fabf4…, null, "awaiting_confession", 1]]
dispatching beat:         last_inch {"opened": 1, "standing": 1, "refused": 0}, sms_rows {"loop-tam": ["outcome_ambiguous", "the transport died after the bytes left"]}, email_rows {}, notice [890051bc…, "notice_active"], tam_tasks [[b522e0e6…, "loop-tam", 890051bc…, "channel_failed", false]]
end of the confession:    status 200, "state":"notice_resolved"
beats 1, 2, 3 after end:  each terminal {"resolved": 0, "returned": 0, "held": []}, holds [[204fabf4…, 890051bc…, "last_inch_open", 1]], base "reopened_for_correction", tam_tasks [[b522e0e6…, …, "channel_failed", false]]
walk:                     POST /escalations/b522e0e6…/resolve → 200, tam_tasks []
beat 1 after the walk:    terminal {"resolved": 0, "returned": 1, "held": []}, last_inch {"opened": 1, "standing": 1, "refused": 0}, holds [], base "resolved", tam_tasks [[fb108bd5…, "loop-tam", 890051bc…, "channel_failed", false]]
beat 2 after the walk:    terminal {"resolved": 0, "returned": 0, "held": []}, last_inch {"opened": 0, …}, holds [], base "resolved", tam_tasks [[fb108bd5…, …]]
```
So: the task exists at the dispatching beat, before the confession ends; the hold's word is `last_inch_open`; resolving the task clears the hold and the next beat returns the card (U11i's return). The same beat also re-opens a task for Tam that then stands on the resolved card (A1).

**A second reopen after the return** (my `ProbeC2_second_reopen`, tip; 00:56:56Z → 00:57:15Z, `Ran 1 test in 18.413s` / `OK`). Stretch 1 walked and returned, and the re-opened task walked too; then a correction naming a DIFFERENT person (Wren) and a reopen:
```
stretch 1 returned:                terminal {"resolved": 0, "returned": 1, "held": []}, base "resolved", tam_tasks [[53f5ef3f…, "loop-tam", b1d403bb…, "channel_failed", false]]
re-opened task walked; quiet beat: last_inch {"opened": 0, …}, base "resolved", tam_tasks []
stretch 2 (Wren); the next beat:   last_inch {"opened": 1, …}, base "reopened_for_correction", holds [[null, "awaiting_confession", 1]], tam_tasks [[8048d8a6…, "loop-tam", b1d403bb…, "channel_failed", false]]
```
Tam, walked twice on the stretch-1 confession, is tasked a third time the moment the card reopens for someone else, and does not hold that return (A1).

## 4. The words a person reads — my judgment on the one call

**The operator's screen.** A task's "why" renders ``sentence(`reason:${e.reason}`)`` (`web/src/console/Escalations.tsx:343`). For `channel_failed` that is the ratified sentence (`web/src/console/lexicon.ts:357-358`, A35-RAT 2026-08-14), and the existing vitest pins it verbatim with the raw token gone (`Escalations.test.tsx:197-202`, read, not run): *"the channel is dead and no clock will fix it — the machine will not try again, so reaching them is a human's walk."* The row shows nothing else about the delivery: the kicker says "unreached", then the member ref, then the notice context (`Escalations.tsx:323-368`). My probe measured `GET /api/console/escalations` returning Tam under `channel_failed`.

**What the tree itself says of this person's channel:**
- The row: `outcome_ambiguous`, "the transport died after the bytes left" (measured).
- `restore_reach.py:64`: "`outcome_ambiguous` is deliberately NOT dead (canon resends on ambiguity)".
- `notify/confession.py:1592-1594`, the reach read the return's own guard uses: "this person may or may not have been told, and the record says UNKNOWN rather than choosing".
- 0094's header defines the word: "a channel the machine KNOWS is dead … the bytes will never arrive on that channel". It states the rule the column exists for: "the allowlist widens rather than the meaning of an existing word stretching quietly".
- The lexicon keeps the two apart: `delivery:failed` → "the carrier failed it — nothing reached them" (seated); `delivery:outcome_ambiguous` → `null` (nothing seated).
- The maker's own end-to-end walks Tam with the resolve reason "reached the resident at the desk; the apology had arrived". In the witness's own story, the channel worked.

**The seal.** The same word is written into `restore_reach.opened` on the append-only chain. The end-to-end asserts it in the stranger-verified export: `opened[0] == (TAM, "channel_failed", "system_job")`. Every such task opened before any upgrade stays sealed that way; the `ponytail:`'s upgrade path changes future tasks only.

**Whether the stretch is named truly.**
- The `ponytail:` at `:594-598`, the module paragraph at `:103-118` and the maker's report §3 all name it truly: "true of them but for 'the channel is dead' (the outcome is UNKNOWN, not dead)".
- The fourth word is the founder's question, as the maker says. 0094's column comment reads "Never free text: a third fact was a founder question and a fourth still is", and a sentence nobody has seated is his (THE_HANDOFF §2.2).
- Two test docstrings do not name it truly (A2).

**My judgment: this is a false sentence to an operator, and so it blocks (B1).** The naming reaches engineers who read the code. The operator reads the lexicon sentence, whose first clause asserts as known a fact that the row, the module, the confession read and the maker all say is unknown. The same false word is sealed into the proof a stranger verifies. What keeps it from being a mere "named stretch" is not the naming, which is honest, but where the stretch lands: on the one surface that exists because a person was not reached, in the human-voice slot DON'T 5 guards, and in the append-only chain. The refusal is of the word, not of the arm. The arm, its scope, the hold's `last_inch_open`, the return and the witnesses are sound (§2, §3, §5, §6).

## 5. Red first, then green

**Red, on main's bytes.** The tip's two new witnesses were run with `restore_reach.py` swapped in memory to `df55890c`'s bytes (exec'd sha `4ef90e03b084ae82`, `stranded-in-code=False`; `correction.py`'s change is comment-only). 00:46:14Z → 00:46:48Z, exit 1:
```
AssertionError: Lists differ: [] != [('rr-amb-only', 'channel_failed', False)]
AssertionError: Tuples differ: ([], [({'resolved': 0, 'returned': 0, 'held[489 chars][])]) != ([('loop-tam', 'channel_failed', False)], [[652 chars])])])
Ran 2 tests in 34.013s
FAILED (failures=2)
```
The full diff (`maxDiff = None`) printed `- ([],` / `+ ([('loop-tam', 'channel_failed', False)],` and, for each of the three beats, `-      'unreached',` / `+      'last_inch_open',` and `-    [])` / `+    [('loop-tam', 'channel_failed', False)])`. That is the maker's §5 exactly, and the maker's two AssertionError lines verbatim.

**Green on the tip.** Both witnesses ran inside the module run (§6): the loader counts 2 tests in journey 3's module (`RecipientGuided` + `AnUnknownApology`) and 17 in `test_restore_reach`; `Ran 163 tests … OK`.

## 6. The runs (one process)

`SPINE_TEST_WORKER=4609 PYTHONPATH=<worktree> python3 -m unittest packages.spine.tests.test_journey_3_recipient_guided packages.spine.tests.test_restore_reach packages.spine.tests.test_console_holds packages.spine.tests.test_terminal_organ packages.spine.tests.test_living_loop packages.spine.tests.test_journey_4_maintainer_recovers packages.spine.tests.test_confession packages.spine.tests.test_console_escalations`, 2026-09-26T00:48:46Z → 00:52:09Z, `exit 0`:
```
Ran 163 tests in 202.042s

OK
```
By the loader: 2 + 17 + 27 + 23 + 20 + 1 + 53 + 20 = 163. The five the maker could not run (`test_terminal_organ` 23, `test_living_loop` 20, `test_journey_4_maintainer_recovers` 1, `test_confession` 53, `test_console_escalations` 20) are green at the tip, so its §10 "read, not measured" is now measured for these five. `test_full_loop_rehearsal`, which the maker also listed, was not in my brief and was not run.

## 7. The walls and the checkers

- `python3 evals/check_landing.py --base df55890c --head HEAD` (the script resolves the repo from its own path; HEAD = `8228aaf3`), its output to a file and its exit status read in the same command: `check_landing exit 0`. The output equals the maker's §7 line for line, including "sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched", "person-data: ✓ clean over 286 added line(s) in 5 file(s)" and "check_landing: ✓ all five checks clean". The only difference is the base printed as `df55890c` (I passed the short sha).
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- `git status --porcelain` → 0 lines, before and after every run.
- **The statespec is untouched.** `git diff --name-only df55890c 8228aaf3 -- db evals web tools` → 0 paths. No migration, no new literal, no new state or act: the arm writes an existing reason (0094) and an existing literal (`restore_reach.opened`).
- **Walled paths.** I opened none. Every `git grep` was path-scoped or carried the exclusions, and none printed a walled path. The ⌁/⚑ lines are untouched (§2).

## 8. The ledger delta (maker §8) against the bytes

Rows at `df55890c` (`git show df55890c:exchange/CAPABILITY_LEDGER.md`): line 195 is G-A15-b, 231 is J-3.delivery, 328 is G-J3-e, as the maker says.
- **The witnesses exist by those names.** The runner printed both: `…test_restore_reach.RestoreReach.test_an_AMBIGUOUS_harmed_person_on_a_REOPENED_card_is_TASKED_at_once_and_NOBODY_ELSE` and `…test_journey_3_recipient_guided.AnUnknownApology.test_an_APOLOGY_whose_send_DIED_goes_to_a_HUMAN_at_once_and_the_card_RETURNS_once_walked`. The ledger-column forms match.
- **J-3.delivery's gained sentence** is true of the bytes: tasked at once under `channel_failed`, held as `last_inch_open` until a named human resolves, and P1-1 elsewhere (§3, ProbeO). It does not carry the stretch; see A4.
- **G-A15-b's gained sentence** is true ("… then returns"), measured.
- **G-J3-e's gained sentence** is true and measured (the returning beat opens `fb108bd5…`). It omits two measured facts (A4).
- **The ceilings.**
  - The OpenSSL hedge is true: `HEDGED` sits at `test_capability_ledger.py:274-281` at `df55890c`, and journey 3's module is not in it.
  - "`channel_failed` says 'the channel is dead' of an outcome that is unknown" is true; it is B1.
  - "P1-1 … never tasked, on any card" is true for every ambiguous row produced today. Both producers move from `sending` (`send.py:1024`, `:1628`), so the row has no accept moment. The schema's `('dispatched','outcome_ambiguous')` edge would put a clock under such a row, but I found no producer for it; this is read, not driven.
  - E\* admission only by a dated doctrine append is true (doctrine §2, §8.1).

## 9. The maker's figures against my captures

The numstat, the five shas and line counts, the trailers, check_landing's output, the archmap line, the red-first's two AssertionError lines and diff shape, and the σ2–σ5 fail/ok pattern (including σ5's `3 != 2` at ④) all agree. Runtimes differ as they must: its red `34.445s` against my `34.013s`; its σ lines 62.204/62.659/63.977/53.764 s against my 69.978/60.147/60.850/50.577 s. Its "53 tests" and "17 tests" module runs covered modules outside my brief (`test_correction`, `test_tenancy_guard`, `test_suite_integrity`), which I did not re-run. Its §3 reading claims hold by my greps: `fold_staging(` has one production caller, `worker.py:1176`; `web/` never reads `correction_holds`; `console/holds.py:165` types the reason by `RETURN_HOLDS`.

## BLOCKING

**B1. The task's word tells the operator, and seals into the proof, that the channel is dead for a person whose outcome is unknown.** For an ambiguous-only harmed person the sweep opens the task under `channel_failed` (`restore_reach.py:599`), and the Escalations row renders that reason's ratified sentence and nothing else about the delivery (`Escalations.tsx:343`; `lexicon.ts:357-358`): "the channel is dead and no clock will fix it — …". For this person the tree's own records say the first clause is unknown or untrue: the row is `outcome_ambiguous`, "the transport died after the bytes left"; `restore_reach.py:64` says "deliberately NOT dead"; `confession.py:1592-1594` says "may or may not have been told … UNKNOWN rather than choosing"; 0094 defines the word as "a channel the machine KNOWS is dead … the bytes will never arrive"; the maker's `ponytail:` and report §3 say the clause is not true of them; and the maker's own walk records "the apology had arrived". The word is also sealed in `restore_reach.opened` on the append-only chain the stranger verifies (the end-to-end asserts it), and every task opened before an upgrade keeps it forever. 0094 names the rule this breaks: "the allowlist widens rather than the meaning of an existing word stretching quietly". The stretch is named, but it is named to engineers, not to the operator who reads it. So this is the brief's first case, a false sentence to an operator, not the second. No existing word is true: `unreached_timeout` says "the channel window ran out", and 0094 calls that exactly the word the column exists to prevent. The cure is therefore the founder's fork, which the hand has already filed (DOCKET-2026-09-26, the 06:10 IST line): a fourth reason on 0094's CHECK with his seated sentence, or his explicit ruling that `channel_failed`'s sentence stands for an unknown outcome, which would make it his sentence and not a false build sentence. Refusing leaves main's state in place: this person has no task and a hold that says a clock is running (§3, before). The rest of the unit is sound and needs no change beyond the word. I commission nothing; the orchestrator decides.

## Advisory

- **A1. The re-open on the returning beat, and a new trigger for it: every later reopen re-tasks already-walked ambiguous people (door 4525's A7 shape; G-J3-e, RED).**
  - Measured (§3): the beat that returns the card opens a new `channel_failed` task for Tam (`fb108bd5…`), which then stands open on a `resolved` card; two beats later it is still open.
  - Measured (`ProbeC2`): after both of Tam's tasks are walked, a reopen for a different person (Wren) tasks Tam again on the stretch-1 confession (`8048d8a6…`), and Tam does not hold that return. The arm keys on the card's CURRENT base over every confession on the card, so each reopen re-tasks every ambiguous-only person of every earlier confession.
  - This is the A7 class (a resolved task does not block the sweep), which the maker names and does not assert. The second trigger is new with this unit and not named in the maker's report or its G-J3-e delta. It is duplicate-over-drop (canon's side), not a drop, so it does not block.
- **A2. Two test docstrings say the stretch is not there.**
  - `test_journey_3_recipient_guided.py`, `AnUnknownApology`'s docstring, gives "its ratified sentence" as "no clock will fix it — the machine will not try again, so reaching them is a human's walk". The ratified sentence begins "the channel is dead and": the quotation drops exactly the clause that is false of this person, inside quotation marks.
  - `test_restore_reach.py`'s new witness docstring says `channel_failed` is "the ruled word whose sentence is true of them", which contradicts the product's own `ponytail:` ("true of them but for 'the channel is dead'").
- **A3. The announcing sentence in `restore_reach.py`'s header still says the gap is uncured (§3.15).** Lines 64-67 still read "… that gap is the wire-refusal gap one state over, it is NOT ruled, and it is flagged rather than cured here." The unit cures one shape of it (the new paragraph at `:103-118`), and the earlier sentence was not brought true.
- **A4. The ledger delta, three edits if it is merged.**
  - J-3.delivery's gained sentence should carry the stretch, or B1's outcome, beside `channel_failed`, not only in the ceilings.
  - G-J3-e's gained sentence should add that the returning-beat task stands open on the returned card, and the re-task on a later reopen (A1).
  - The P1-1 ceiling's "never tasked, on any card" holds for every ambiguous row produced today (both producers move from `sending`), not for the schema's unproduced `dispatched → outcome_ambiguous` edge.
- **A5. The maker's report cites the ⚑ line at `restore_reach.py:164`.** That is main's line; at the tip it is `:181`. It is untouched either way.

## Could not verify

- **CI.** Every run here used `Python 3.14.3` and `OpenSSL 3.6.3`, not CI's Python 3.12 or OpenSSL 3.0.x (THE_HANDOFF §3.13). The end-to-end's `_skeptic` leg carries the OpenSSL hedge of doors 4506 and 4510 unchanged.
- **The web surface was read, not run.** The claim that the operator reads the `channel_failed` sentence rests on `Escalations.tsx:343`, `lexicon.ts:357-358` and the existing vitest's assertion (`Escalations.test.tsx:197-202`), plus my measured API read. I ran no vitest; it is not in the brief's list.
- **E\* was not run under any σ,** so "no end-to-end test refuses σ2–σ4" is measured for the two journey-3 tests only.
- **Not re-run:** `test_full_loop_rehearsal`, `test_correction`, `test_tenancy_guard` and `test_suite_integrity`, which are outside my brief's list.
- **The P1-1 ceiling's email edge.** That no producer writes `dispatched → outcome_ambiguous` is a grep of the two producers, not a drive.
- **Operator behaviour.** Whether an operator acts differently on "the channel is dead" is not measurable here. B1 rests on the sentence being false of the person, not on a measured harm.

## Cost

- **Tokens:** about 0.21 M, read from the harness's remaining-token counter (15,000,000 at the start → 14,785,689 at the last read before this report). Read, not measured precisely.
- **Tool uses:** about 50, by my count of this transcript.
- **Wall time:** 00:41:12Z (the first `date -u`, after the fetch) → 01:00:47Z (the writing command's `date -u`). Of that, 567.518 s was test runtime by the runners' own nine `Ran` lines (35.49 + 202.042 + 36.008 + 34.013 + 50.577 + 60.85 + 69.978 + 60.147 + 18.413, summed by python3).
- **Delegated:** nothing. I spawned no agents.

REFUSED
