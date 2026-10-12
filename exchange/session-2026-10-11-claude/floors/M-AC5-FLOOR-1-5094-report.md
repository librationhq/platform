*Saved verbatim by the orchestrating hand from maker 5094's SubagentHandback message (M-AC5-FLOOR-1: the cure C1b + C5 + the PS-106 pickup cadence on `claude/ac5-floor1-5094`, `a2eed0dfb..54f07d2a5`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:12 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5094: AC5-FLOOR-1 (C1b + C5 + the PS-106 cadence). Branch `claude/ac5-floor1-5094`, local tip `54f07d2a59acd2b86a1faf20cd155d5d84d00826`. **I pushed nothing**, because the brief says "push nothing". I fetched nothing, ran no `gh`, spawned no agent and opened no walled path.

**Outcome:** all six new witnesses are green on the final tip, as are all eleven modules on the brief's list and `archmap --check`. Every witness goes red under its named sabotage. The ruled numbers are untouched: 4.5, 6.0, the breaker's five and the 20 s threshold.

## State
- **At start, 07:03:14 IST.** H HEAD and main were both `a2eed0dfb42a…`, H porcelain showed 5 entries (the hand's, left alone), and no container was named 5094. I created the worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/ac5-floor1-5094` at `a2eed0dfb`; its porcelain was 0.
- **Your 11:40 message.** I measured at 11:41:39 IST: three commits (`76f17c887`, `2ed7619f4`, `a2046a38d`), one dirty path and 0 containers. The dirty path was `worker.py`, holding the finished cadence step, which I had already run green (`Ran 6 tests in 71.191s` / `OK`). I kept it and committed it as `3c5665b34`. No finished step was redone.
- **At close, 12:09:52 IST.** HEAD `54f07d2a5`, porcelain 0, 0 containers named 5094. H is still at `a2eed0dfb` with 5 porcelain entries.

## Steps (red and green verbatim; SPINE_TEST_WORKER=5094)

1. **`76f17c887` — the witnesses, red on main.** New module `packages/spine/tests/test_ac5_floor1.py`, holding FM-1..FM-5 and FM-7.
   - FM-1: `AssertionError: False is not true : receipt -> actionable, per card, 3.2 s apart: [4.591, 7.398, 10.25] against a 5.0 s MAXIMUM`
   - FM-2: `AssertionError: 6.535489 not less than or equal to 4.8`
   - FM-7: `AssertionError: False is not true : at the shipped 30 s beat the card was actionable None s after receipt, against 5.0 s`
   - FM-5: `AttributeError: … does not have the attribute 'TAIL_DRAIN_SECONDS'`. Its waiting leg passed on main; the strand leg has nothing to count there.
   - FM-3 and FM-4 pass on main, as the investigator predicted: the inline pass already keeps both properties. Their red comes from sabotage only.
   - `Ran 6 tests in 96.678s` / `FAILED (failures=3, errors=1)`
2. **`2ed7619f4` — C5.**
   - `_pending_cards(with_age=True)` selects `extract(epoch FROM now() - min(r.received_at))::float8`. It is a flag because three existing witnesses unpack the pair; the default shape is unchanged.
   - `_understand` arms `picked_at - age + BUDGETS["card_landing_seconds"]`, reading the monotonic clock before the query, and passes it through `walk.understand_and_route` to `run_pipeline`/`_run_pass`. `None` keeps the old pass-start arming.
   - FM-2 is green. FM-1 is still red: `[4.58, 4.574, 5.793]` / `Ran 2 tests in 43.422s` / `FAILED (failures=1)`.
3. **`a2046a38d` — C1b.**
   - `on_landed` is called right after `_land_the_card`, and the walk passes it through.
   - `Understanding` gains `connect` (default None); `run_forever` fills it with `partial(_connect, dsn)`.
   - `_understand` runs each card through `_walk`, on its own thread and connection (`_off_the_beat`), and returns when the card lands or the pass is done.
   - FM-4: a post-landing raise is logged as `understanding: card %s raised %s after it landed …` (exception type only, never the message).
   - FM-5: `run_forever`'s `finally` calls `_drain_tails(TAIL_DRAIN_SECONDS)`, which waits up to 5 s (PROVISIONAL, PS-106) and names any card still in flight.
   - The `_off_the_beat` docstring says why the single-picker invariant survives: work leaves the beat only for cards already on `triage_review`, which `_pending_cards` never selects, and a pass that has not landed still holds the picker.
   - Two `ponytail:` comments: bursts of three or more cards, and the uncapped number of tails still running.
   - FM-1..FM-5 green; FM-7 red: `Ran 6 tests in 95.326s` / `FAILED (failures=1)`.
4. **`3c5665b34` — the cadence (PS-106).**
   - `UNDERSTAND_PICKUP_SECONDS = 2`, marked PROVISIONAL.
   - `run_forever` waits between beats in `_pick_up_between_beats`, which runs `beat(only="understanding")` every 2 s: no other organ, no mark. Without a mind it keeps the old sliced sleep.
   - `ponytail:` comment: the pickup cadence plus the other organs' time plus setup must stay under about 3.2 s.
   - PS-11 and PS-14 are unchanged, by reading the code: the only `_seal` callers are the chain organ (`worker.py`, `organ("chain", …)`) and `_terminal`. Neither runs in a pickup, and full beats keep `BEAT_SECONDS`, so PS-11's two seals per beat (≤ 5,760 a day) still hold and PS-14's ceiling beside it is untouched. PS-4 keys on the beat, which is unchanged.
   - `Ran 6 tests in 71.191s` / `OK`
5. **`d4be31840` — archmap.** `archmap: ARCHITECTURE_MAP.md differs from regeneration at line 989`. Regenerated, then `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
6. **`d86e47790` — register.**
   - `exchange/CHECKER_CHANGES.md`: a dated note under ruling 235. It says no checker moved, names what existing witnesses can now see, cites PS-106, lists the doors owed (an ordinary door and a 64(b) door, both fresh) and the revert order.
   - `exchange/PROVISIONAL_SETTINGS.md`: PS-106 appended. Both files are append-only: 0 removed lines.
7. **`59e998f0c` — a witness fix.** On `d86e47790`, test_suite_integrity failed with `AssertionError: Lists differ: ['test_ac5_floor1.py::_Watch'] != []`. The queue watcher became `Floor1._watch` and no assertion changed. I re-showed the red against main's product files (checked out from `a2eed0dfb`, then restored): `[4.555, 7.376, 10.226]`, `6.533343 not less than or equal to 4.8`, FM-7 `None`, FM-5 AttributeError, `Ran 6 tests in 92.747s` / `FAILED (failures=3, errors=1)`.
8. **`54f07d2a5` — register addendum**, appended: the revert order now begins with `59e998f0c`.

**Sabotages, on the cured code, one test each.** All seven are red; the tree was restored after each.

| sabotage | witness | red, verbatim |
|---|---|---|
| S1 join the tail thread before moving on | FM-1 | `[4.549, 4.534, 5.774] against a 5.0 s MAXIMUM` |
| S2 arm the clock at pass start | FM-2 | `6.552131 not less than or equal to 4.8` |
| S3a drop the re-await's breaker record | FM-3 | `Lists differ: [] != [False]` |
| S3b record at the landing too | FM-3 | `Lists differ: [False, False] != [False]` |
| S4 the tail swallows its exception | FM-4 | `left no line naming the card and the exception type` |
| S5 no drain at stop | FM-5 | `0 != 1 : the stop returned while the landed card's pass was still in flight` |
| S7 sleep the whole interval | FM-7 | `actionable None s after receipt, against 5.0 s` |

**Modules on the final tip `54f07d2a5`** (one per call; the result lines are verbatim):

| module | result |
|---|---|
| test_ac5_floor1 | `Ran 6 tests in 69.984s` OK |
| test_pipeline | `Ran 82 tests in 66.154s` OK |
| test_worker_seams | `Ran 19 tests in 106.938s` OK |
| test_living_loop | `Ran 20 tests in 34.578s` OK |
| test_journey_1_member_reports | `Ran 1 test in 21.370s` OK |
| test_journey_3_recipient_guided | `Ran 1 test in 29.745s` OK |
| test_journey_4_maintainer_recovers | `Ran 1 test in 26.292s` OK |
| test_console | `Ran 54 tests in 16.839s` OK |
| test_suite_integrity | `Ran 6 tests in 36.286s` OK |
| test_fictional_register | `Ran 13 tests in 11.428s` OK |
| test_tenancy_guard | `Ran 11 tests in 16.822s` OK |
| `archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

- **Person-data guard** (`pii.non_fictional_pii` over every added line): 709 added lines in 7 files, kinds `none` in each.
- **Commit messages:** each flags `email`, which is the required `Co-Authored-By` trailer. With that one line removed, all 8 messages read `none`.

## Files (a2eed0dfb..54f07d2a5)

| sha256 (16) | lines | file | +/− |
|---|---|---|---|
| c9979be22da9e6f7 | 2686 | packages/spine/worker.py | +260 −41 |
| e0da205f483e87a1 | 2104 | packages/spine/understand/pipeline.py | +34 −4 |
| 4fd63d2404cfe0cb | 238 | packages/spine/walk.py | +10 −2 |
| a8a89964b9e97dd4 | 386 | packages/spine/tests/test_ac5_floor1.py | +386 −0 |
| 69bfede63855e7a7 | 1619 | ARCHITECTURE_MAP.md | +2 −1 |
| 56debe6f5e5734c0 | 733 | exchange/CHECKER_CHANGES.md | +8 −0 |
| e5dfb44c216d4269 | 202 | exchange/PROVISIONAL_SETTINGS.md | +9 −0 |

## Findings for the door and the hand
- **C5 exposure (named in the register).** A card picked up more than 4.5 s after receipt now lands as soon as U1 is on the wire, unless U1 has already answered — and a landed card is never machine-routed. test_journey_4's restart leg drives exactly such a card and stays routed only because its instant stub answers first.
  - I measured this with a scratch loop over `pipeline._spawn` + `wait(0)`: `instant stub answered before the past-deadline check: 20000 of 20000`, at load average 11.19.
  - Under heavier load this is not established. Exempting re-runs of cards left on `understanding` from C5 is an option, and it is your call, not mine.
- **Connection factory: I departed from the brief.** I did not make `assemble_understanding` or the instrument pass a factory. `run_forever` fills `connect` from its own DSN instead. So `ac5_campaign.py:worker_main`, which calls `W.run_forever(db_util.DSN, …)`, gets the cure with no change. Only a direct `beat` caller must pass `connect=partial(W._connect, dsn)`.
- **What the campaign round needs from the instrument:**
  - run at the shipped interval (it hard-codes `interval=0`), or say plainly that it did not;
  - the recorded hashes of `worker.py`/`pipeline.py` will change;
  - the smoke's stated reason for not asserting the maximum (door A7) should change;
  - the inversion clause stays RED until item 49 is ruled.

## Not done, and why
- **Not done by the brief's own terms:** the push (the brief says push nothing); the campaign re-run (a later round); C2, C3, C1a, C4 and C6, and mechanism 2 (forks, or the founder's).
- **Left as ponytail ceilings:** no cap on live tails; sub-second pickup values round up to the 1 s stop slice.
- **Not run:** modules outside the brief's list that use `beat`, `_understand` or `_pending_cards`: journeys 2 and 5, test_verification, test_your_number_never_reaches_the_mind, test_full_loop_rehearsal, test_notice_templates, test_prompts, test_stale_clock. The door or the oracle should run them.
- **Not extracted:** FM-1's per-card figures on the cured code. A pass only asserts that all three were ≤ 5.0 s.
- **Not measured:** the setup time and the other organs' time on the pinned box.

## Disclosures
- **One slip:** I ran one command as `cd $W && … archmap.py --check`, a `cd` inside a chain. It ran in my worktree and nothing else was touched; every later call used absolute paths.
- Commit numbering is inconsistent ("1/5…4/5, 5/6, 6/6, 7/7").
- Scratch files are only under `<scratchpad>/5094/`.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac5-floor1-5094 revert --no-edit 54f07d2a5 59e998f0c d86e47790 d4be31840 3c5665b34 a2046a38d 2ed7619f4 76f17c887`. Since nothing landed or was pushed, abandoning the branch is the alternative.

Branch tip: `54f07d2a59acd2b86a1faf20cd155d5d84d00826` (local, not pushed).
