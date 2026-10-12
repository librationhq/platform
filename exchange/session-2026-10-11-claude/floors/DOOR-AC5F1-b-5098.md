*Saved verbatim by the orchestrating hand from door 5098's SubagentHandback message (DOOR-AC5F1-b: the ruling-64(b) bypass door over AC5-FLOOR-1, `claude/ac5-floor1-5094`, `a2eed0dfb..54f07d2a5`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:10 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5098: ruling-64(b) bypass door over AC5-FLOOR-1 (maker 5094), branch `claude/ac5-floor1-5094`, delta `a2eed0dfb..54f07d2a5`. I built none of it. This door was report-only. I edited, committed, pushed and fetched nothing, ran no `gh` and spawned no agent. Every write went under `<scratchpad>/5098/`.

## State (times read from `date`)
- **Start, `Mon Oct 12 12:17:08 IST 2026`.** In W, `rev-parse HEAD` gave `54f07d2a59acd2b86a1faf20cd155d5d84d00826` and `status --porcelain | wc -l` gave 0, on branch `claude/ac5-floor1-5094`. No container was named 5098.
- **Close, `Mon Oct 12 13:05:39 IST 2026`.** W HEAD was `54f07d2a59acd2b86a1faf20cd155d5d84d00826` with porcelain 0. H was at `a2eed0dfb` with porcelain 5 (the hand's entries, untouched). `docker ps -a | grep -c 5098` gave 0. The export, the indexed copy and the product-file copies are deleted. The run logs and the door's scripts (`tools/probe.py`, `sab.py`, `runmod.py`, `astmulti.py`, `ruled.py`, `piiscan.py`) stay under `<scratchpad>/5098/`.
- **Method.**
  - The export is `git archive 54f07d2a5` with the three walled paths excluded.
  - Before the clean runs, `diff -rq -x __pycache__` of the restored export against a fresh extraction exited 0.
  - The indexed copy was made with `git init` + `git add -A`. It holds 1756 files, which equals `ls-tree -r 54f07d2a5` minus the walled prefixes (1756).
  - Python 3.14.3, psycopg 3.3.4, `SPINE_TEST_WORKER=5098`.
  - Every module ran through `tools/runmod.py`, which puts the named tree first on `sys.path` and prints `TREE [...]`. Every run printed the export's or the indexed copy's `packages`.

## Mandate, item by item

### 1. Do the new witnesses measure what they claim?
**Where "receipt" and "actionable" are read (from the code):**
- **FM-1, FM-3, FM-4, FM-5, FM-7.**
  - "Receipt" is the `received_at` of `console.queue`, which is `min(reports.received_at)` per card (`db/migrations/0019_queue_honesty.sql:54-55`). That is the intake transaction's `now()` (`0004_intake_and_cures.sql:79`, `DEFAULT now()`).
  - "Actionable" means the `read_queue` row's base is in `_RATIFY_BASES`. Printed from the tip: `('triage_review', 'triaged')`. Neither `received` nor `understanding` counts.
  - Lag is `clock_timestamp()` on the watcher's own connection minus `received_at`. Both are database clocks, so the lag is an upper bound (50 ms poll plus read time). No test clock enters the measure.
- **FM-2.** It reads `event_staging.created_at` (`0002_sealed_store.sql:162`, `DEFAULT now()`, the landing transaction's start) minus `reports.received_at`, joined in SQL. Its `time.sleep(2.0)` only creates the hold.

**Red first on main's product files.** I copied `worker.py`, `pipeline.py` and `walk.py` from `a2eed0dfb` into the export, ran the module, then restored the tip copies. `cmp` exited 0 for all three. Verbatim:
```
AssertionError: False is not true : receipt -> actionable, per card, 3.2 s apart: [4.599, 7.421, 10.232] against a 5.0 s MAXIMUM — a card waited behind the one before it
AssertionError: 6.526607 not less than or equal to 4.8 : `card_landed` staged 6.527 s after durable receipt, against 4.8 s: ...
AssertionError: False is not true : at the shipped 30 s beat the card was actionable None s after receipt, against 5.0 s: it waited on `received` for the next beat
AttributeError: <module 'packages.spine.worker' ...> does not have the attribute 'TAIL_DRAIN_SECONDS'
Ran 6 tests in 92.810s
FAILED (failures=3, errors=1)
```
FM-3 and FM-4 were `ok` on main, as the maker states.

**Green on the tip:** `Ran 6 tests in 70.878s` / `OK`.

**Figures on the tip.** These come from `tools/probe.py`, which runs one unmodified Floor1 test and prints what its watcher saw. It is a probe, not a witness.
- FM-1 actionable `[4.549, 4.56, 4.556]`, picked `[0.074, 1.385, 1.401]`.
- FM-2 `assertLessEqual(4.51202, 4.8)`.
- FM-7 actionable `[4.55]`, picked `[2.005]`. A second run gave `[4.532]` and `[2.016]`, with `stop() took 3.45 s`.
- FM-1's scenario forced to the shipped 30 s interval gave actionable `[4.581, 4.558, 4.522]`, picked `[0.072, 3.369, 1.35]`, `OK`.

**Can a shortcut pass them?**
- **A cure that only moved the clock.**
  - FM-1 refuses it. The maker's C5-alone run gave `[4.58, 4.574, 5.793]`, and my SB-1 below gives the same shape.
  - FM-2 accepts it, by design: it is C5's witness.
  - FM-7 refuses it (main gave `None`).
- **A cure that only shortened the beat.**
  - FM-1 runs at `interval=0`, so the beat length cannot move it.
  - FM-7's `still == first` should go red, because a full beat would stamp the mark inside the ~4.6 s window. That is reasoning; I did not run it.
- **Fast box versus slow box.**
  - No witness can pass main's code on a fast box. Main fails FM-1 because of the ruled 6.0 s first-progress budget, and fails FM-2 because of the 2 s hold plus pass-start arming (at least 6.5 s). Neither depends on box speed.
  - A slow box can turn them falsely red. FM-1's margin is 0.44 s. FM-2's margin is 0.288 s against ε = 0.3. FM-7's picked margin is about 0.95 s.
  - No witness sleeps and then asserts on a test clock.

**My own sabotages, one per witness, none on the maker's list.** Each was applied by `tools/sab.py`, which replaces exactly one occurrence and refuses otherwise. After each run the file was restored from the tip copy and `cmp` exited 0.

| id | sabotage | run | result |
|---|---|---|---|
| SB-1 | `run_forever` gives the mind no connection factory (worker.py:2528 → `pass`) | FM-1 | RED `[4.528, 4.523, 5.728] against a 5.0 s MAXIMUM`: caught |
| SB-2 | card clock = receipt + 0 | whole module | FM-1, FM-2, FM-3, FM-4 and FM-7 `ok`. FM-5 FAIL `0 != 1 : the stop returned while the landed card's pass was still in flight`: caught only by accident, because the tail now outlives the 5 s drain |
| SB-2b | card clock = receipt + 4.5 − 3.5 = 1.0 s in the worker expression (worker.py:672-673), `BUDGETS` untouched | module; test_worker_seams; test_living_loop | `Ran 6 tests in 69.209s` `OK`; `Ran 19 tests in 108.049s` `OK`; `Ran 20 tests in 37.693s` `OK`: NOT caught (B1) |
| SB-2c | the same 1.0 s on pipeline's `None` branch (pipeline.py:1701) | test_pipeline | `FAIL: test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS` / `AssertionError: 1.0662822499871254 not greater than 3.5`: caught (the control for B1) |
| SB-3 | `on_landed()` fires BEFORE `_land_the_card`, plus 0.5 s (pipeline.py:1781-1785) | FM-3 | `Ran 1 test in 22.481s` `OK`. The probe shows `_off_the_beat calls per card: [24]`: NOT caught (A1) |
| SB-4 | the tail's log line prints `repr(exc)` (the message) instead of the type | FM-4 | `OK`: NOT caught (A2) |
| SB-5 | the drain runs only on a stop taken right after a beat; there is none on `--once`, on a stop during the pickup wait, or on a raise | FM-5 | `Ran 1 test in 30.876s` `OK`: NOT caught (A3) |
| SB-7 | a pickup runs EVERY organ (worker.py:1909-1910 removed; the mark is still skipped) | FM-7 | `OK`. The probe shows `worker._seal calls between first report and last stop: 1 of 2 in the run; window 4.61 s`, against the tip's `0 of 1 in the run; window 4.60 s`: NOT caught (B2) |
| SB-8 | the pickup wait ignores a stop (worker.py:2495: `_sleep_unless_stopped` → `time.sleep`) | FM-7; seams `test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS` | FM-7 `OK` with `PROBE stop() took 25.40 s` (the tip took 3.45 s); seams `Ran 1 test in 20.404s` `OK`: NOT caught (B3) |

### 2. Does any existing witness lose teeth?
- **What the delta touches among the checks.**
  - `git diff --name-status a2eed0dfb 54f07d2a5 -- packages/spine/tests evals tools .github scripts crucible` prints exactly `A	packages/spine/tests/test_ac5_floor1.py`. That is the only test file added or changed.
  - The delta changes 0 sealed files: a `grep -c -x` of the 15-name sealed and canon list over `diff --name-only` gave 0.
  - `test*.py` went from 154 to 155 by `ls-tree`.
- **Assertion multiset by AST.** `tools/astmulti.py` counts every Call whose callee starts with `assert` or `fail`, plus every bare `assert`, keyed by callee and the dump of its arguments. Base → tip:

  | module | base | tip | removed | added |
  |---|---|---|---|---|
  | test_stale_clock | 75 | 75 | 0 | 0 |
  | test_prompts | 111 | 111 | 0 | 0 |
  | test_notice_templates | 133 | 133 | 0 | 0 |
  | test_pipeline | 249 | 249 | 0 | 0 |
  | test_journey_4 | 81 | 81 | 0 | 0 |
  | test_worker_seams | 99 | 99 | 0 | 0 |
  | test_living_loop | 303 | 303 | 0 | 0 |

  test_ac5_floor1 is absent at base and holds 25 at the tip (assertTrue 12, assertEqual 6, assertLessEqual 2, assertLogs 2, assertIn 1, assertFalse 1, assertRaises 1).
- **The three witnesses that unpack `_pending_cards`.**
  - They are test_stale_clock.py:258 (`[c for c, _ in picked]`), test_prompts.py:1123 (`dict(_pending_cards(...))`) and test_notice_templates.py:1589 (`for c, _refs in ...`).
  - All three call with the default. By reading worker.py:500-502, the pair is returned unless `with_age` is set.
  - Their bytes are unchanged (`git diff --stat` over them is empty), and so is their AST. I did not run those three modules.
- **Callers that leave `Understanding.connect` at None.**
  - The only product construction site is `assemble_understanding` (worker.py:2349).
  - Every direct `worker.beat(...)` caller runs inline. That includes journey_4's `_DIES_MID_PASS` and its restart leg.
  - Only `run_forever` fills `connect` (worker.py:2527-2528).
  - The witness main used for the floor's shape is test_pipeline `DegradedLandingTest.test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS` (:2565). It calls `P.run_pipeline` directly (:2662) and passes no `card_deadline_at`. So it now pins the `None` branch, which the standing worker never takes: B1.
- **The drain in `run_forever`'s `finally`** (worker.py:2566) is witnessed only on the interval-0 stop path (A3).

### 3. Is "No checker moved" true?
It is true by bytes and false in substance, in three places:
- B1: test_pipeline's AC-5 lower bound no longer reaches the arming the standing worker uses.
- B3: the stop-between-beats witness covers only a worker with no mind.
- The register note's own (a): journey_4's restart leg now passes on a race rather than with a 4.5 s margin. The maker disclosed this; I did not run it.

Unchanged in substance:
- test_living_loop's stop-between-organs witness (test_living_loop.py:1280-1290) drives full beats only.
- The `--interval 1` standing witnesses in test_worker_seams (:579-584, :711-716) pass an env with only PATH, the DSN and the tenant, so they take the unchanged sliced-sleep branch.
- No existing witness compares the whole understanding dict; test_living_loop.py:2461 compares only the unconfigured shape. So the new `released` key changes no assertion.

### 4. The ruled numbers
- `tools/ruled.py` runs AST `literal_eval` on the module-level literals at both commits:
  - `BUDGETS equal=True` (`first_progress_seconds 6.0`, `card_landing_seconds 4.5`)
  - `BREAKER equal=True` (`window 10`, `error_rate_to_open 0.5`, `min_samples 4`, `open_seconds 30.0`, `latency_to_open_ms 20000.0`)
  - `BEAT_SECONDS equal=True tip=30`
  - `CARDS_PER_BEAT equal=True tip=10`
- Lines 95-175 of `pipeline.py` at the base and the tip, compared with `diff <(git show "a2eed0dfb:packages/spine/understand/pipeline.py" | sed -n '95,175p') <(…54f07d2a5…)`: no output, `exit=0`.
- At the tip those lines are: 96 `"first_progress_seconds": 6.0`, 107 `"card_landing_seconds": 4.5`, 128/129/134/135 for the breaker's four, and 154 `"latency_to_open_ms": 20000.0`. The first hunk of the `pipeline.py` diff is `@@ -1394`.
- Every changed line that names `card_landing_seconds` only reads it: pipeline.py:1700-1701, now under `if card_deadline_at is None:`, and worker.py:672-673.
- The constants did not move. Their application in production is unwitnessed from below (B1).

### 5. Ruling 123
- `git diff --name-only a2eed0dfb..54f07d2a5` lists 7 files.
- Each full path occurs 0 times in the tip's `tools/stranger_sources.json`, which holds 14 path-like strings.
- `grep -c` of the basenames `worker.py`, `pipeline.py`, `walk.py`, `test_ac5_floor1`, `ARCHITECTURE_MAP`, `CHECKER_CHANGES` and `PROVISIONAL_SETTINGS` in the json gives 0 for each.
- The json itself is unchanged (`diff --stat` printed 0 lines).
- test_stranger on the indexed copy: `Ran 34 tests in 4.517s` / `OK`.

RULING 123: not engaged (measured)

### 6. PS-106 and PS-11
- **The PS-106 row** (`exchange/PROVISIONAL_SETTINGS.md:202`).
  - It carries its value, its reason and what would change it.
  - Its "where it lives" cites `worker.py:354-369` and `:371-377 @ 3c5665b34`. I verified both: `UNDERSTAND_PICKUP_SECONDS = 2` is at 369, `TAIL_DRAIN_SECONDS = 5` at 377, and worker.py is unchanged from 3c5665b34 to the tip.
  - It names no witness.
- **What the witnesses cover.**
  - FM-7 witnesses the pickup half: it reads `worker.UNDERSTAND_PICKUP_SECONDS + 1.0`.
  - FM-5 witnesses the drain half. Its first leg relies on 5 s exceeding the ~1.4 s tail; its second leg patches the drain to 0.
  - Neither witnesses the row's statement that PS-11 is unchanged (B2).
- **PS-11, by reading.**
  - `_seal` has two callers: worker.py:1969 (the chain organ) and worker.py:1818 (inside `_terminal`, defined at 1587).
  - `organ()` returns at worker.py:1909-1910 for any organ name other than `only`. So `beat(only="understanding")` never calls `_seal`.
  - Full beats stay at least 30 s apart, because `_pick_up_between_beats` returns only at its `end` (worker.py:2494-2499).
  - The probe counted 0 `_seal` calls inside FM-7's window on the tip.
  - So PS-11's count is kept by construction and is unwitnessed.

### 7. Modules, one per call, on the tip's bytes

| module | tree | result (verbatim) |
|---|---|---|
| test_ac5_floor1 | export | `Ran 6 tests in 70.878s` / `OK` |
| test_worker_seams | export | `Ran 19 tests in 108.433s` / `OK` |
| test_pipeline | export | `Ran 82 tests in 68.861s` / `OK` |
| test_living_loop | export | `Ran 20 tests in 39.214s` / `OK` |
| test_suite_integrity | export | `Ran 6 tests in 39.234s` / `OK` |
| test_fictional_register | indexed copy | `Ran 13 tests in 12.596s` / `OK` |
| test_stranger | indexed copy | `Ran 34 tests in 4.517s` / `OK` |
| test_capability_ledger | indexed copy | `Ran 3 tests in 0.662s` / `OK` |
| `tools/archmap.py --check` | indexed copy | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0) |

**Person-data guard.** `tools/piiscan.py` ran `packages.spine.pii.non_fictional_pii` over every `+` line of `git diff -U0 a2eed0dfb..54f07d2a5`. It covered 709 added lines in 7 files: ARCHITECTURE_MAP.md 2, CHECKER_CHANGES.md 8, PROVISIONAL_SETTINGS.md 9, test_ac5_floor1.py 386, pipeline.py 34, walk.py 10 and worker.py 260 (2+8+9+386+34+10+260 = 709). Every file returned kinds `none`.

The red-first evidence is under item 1.

## BLOCKING

**B1. The standing worker's card clock lost its lower-bound witness, and the register does not say so: a checker weakened in substance with its bytes unchanged.** On main, the worker armed the 4.5 s card clock on the line test_pipeline pins. That line is `_run_pass`'s unconditional `card_deadline_at = time.monotonic() + BUDGETS["card_landing_seconds"]`. `test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS` (test_pipeline.py:2565, direct `P.run_pipeline` at :2662) bounds it from below at test_pipeline.py:2697-2701: `> 3.5`, "something OTHER than the card clock moved it". On the tip that line runs only when `card_deadline_at is None` (pipeline.py:1700-1701). `worker._understand` always passes `picked_at - age + BUDGETS["card_landing_seconds"]` (worker.py:652-674). So the arming the standing worker uses is a new expression, bounded only from above, by FM-2's `≤ 4.8`. The measurements: SB-2c, which cuts the `None` branch to 1.0 s, makes test_pipeline fail with `AssertionError: 1.0662822499871254 not greater than 3.5`. SB-2b, which cuts the worker's expression to 1.0 s with `BUDGETS` untouched, leaves all three green: test_ac5_floor1 `Ran 6 tests in 69.209s` `OK`, test_worker_seams `Ran 19 tests in 108.049s` `OK`, test_living_loop `Ran 20 tests in 37.693s` `OK`. So the ruled 4.5 s stays where it is as a constant, yet in production it can be cut to 1.0 s with no witness I ran going red. Under that cut, any card whose U1 has not answered within 1.0 s of receipt lands for a human, and a landed card is never machine-routed (D-137 ruling 1, as the register note itself says). The register note (`exchange/CHECKER_CHANGES.md`, the 2026-10-12 note) says "No checker moved", and its (a) names only journey_4. Cure, for the orchestrator to dispatch: give FM-2 a lower bound and add a register line. The tip's lag is `4.51202`, so a bound such as `≥ card_landing_seconds − 0.3` holds with margin and goes red under SB-2b. The register line should say that test_pipeline's AC-5 witness now covers only the `None` branch.

**B2. FM-7 does not measure its own clause "while the other organs keep the beat". That clause is what PS-106's claim of an unchanged PS-11 rests on.** FM-7's docstring (test_ac5_floor1.py:39-41) and its third assertion (:381-382, "a FULL beat ran inside the interval: the other organs left their cadence") read only `spine.tenants.last_beat_at`. But `beat(only=...)` skips the mark at worker.py:2035-2036, independently of the organ filter at worker.py:1909-1910 that actually keeps every other organ out of a pickup. Under SB-7 (the filter removed, the mark still skipped) FM-7 stays green: `Ran 1 test in 25.966s` `OK`. Meanwhile the probe counted `worker._seal calls between first report and last stop: 1 of 2 in the run; window 4.61 s`, against the tip's `0 of 1 in the run; window 4.60 s`. With the filter gone, every ~2 s pickup at idle would run the chain and terminal organs. That breaks PS-11's "at most two `_seal` calls per beat per worker", which the PS-106 row, the PS-106 comment block at worker.py:354-369 and the register note all rely on. The code at the tip is right by reading; nothing witnesses it. Cure: FM-7 asserts that only the understanding organ ran inside the interval, for example a wrapped `worker._seal` count of 0, or the keys of the pickup's `out`. That assertion goes red under SB-7.

**B3. The stop-between-beats witness no longer reaches a standing worker that has a mind, and the register does not say so.** Door 4588 A1's law says a stop between beats is honoured within one 1 s slice. test_worker_seams `StandingWorkerReconnects.test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS` (test_worker_seams.py:634) witnesses it. Its subprocess env holds only PATH, the DSN and the tenant (:647-650), so its worker has no mind. On main, the wait between beats was the same `_sleep_unless_stopped(interval)` with or without a mind, so the witness reached both cases. On the tip, `_pick_up_between_beats` forks on whether a mind is configured (worker.py:2491), and the mind branch has its own stop check (worker.py:2495), which this witness never drives. SB-8 replaces that check with a blind `time.sleep`. The seams witness still passes (`Ran 1 test in 20.404s` `OK`), and so does FM-7 (`OK`), while the probe measured `stop() took 25.40 s` (3.45 s on the tip). A production worker sent SIGTERM would wait out the 30 s interval, past the 10 s `docker stop` grace that PS-106 itself cites, and would be killed with tails in flight. The register note does not name this. Cure: a bound on stop promptness with a mind configured, either FM-7's `stop()` timed against a bound or the seams witness run with a mind, going red under SB-8, plus a register line.

## Advisory
- **A1. Nothing witnesses the single-picker invariant claimed in `_off_the_beat`'s docstring (worker.py:765, "THE SINGLE-PICKER INVARIANT SURVIVES"). The lease is the only backstop FM-3 sees.**
  - Under SB-3 (`on_landed()` fired before `_land_the_card`, plus 0.5 s), FM-3 stays green: `Ran 1 test in 22.481s` `OK`. The probe shows `_off_the_beat calls per card: [24]`: one card in flight was handed to a new pass 24 times, and the lease refused each.
  - The invariant holds on the tip by construction: `on_landed` fires after the landing transaction (pipeline.py:1781-1785), and `_pending_cards` selects only `received` and `understanding`.
- **A2. FM-4 witnesses "card id and exception type" in the tail's log line. It does not witness the docstring's "never the message, which can carry row content".**
  - Under SB-4 (`repr(exc)` logged), FM-4 stays `OK`.
  - This is not a regression against main, whose per-card `failures` in `_understand` already carry `TypeName: message`.
- **A3. FM-5 witnesses only the stop taken right after a beat at interval 0.**
  - Under SB-5 (the drain removed from the `finally` and kept only on that path), FM-5 stays green: `Ran 1 test in 30.876s` `OK`.
  - So `--once`, a stop during the pickup wait at the shipped interval, and a raise would all lose the drain without any witness noticing.
- **A4. The margins on this box are thin, and all of them lean toward false red, never false green.**
  - FM-1's maximum is 4.56 s against 5.0 (0.44 s). FM-2 is 4.51202 against 4.8 (0.288 s, ε 0.3). FM-7's picked times are 2.005-2.056 against 3.0.
  - No fast box can pass main's code.
  - FM-1 refuses C5 alone only through its third card: 5.793 in the maker's run, 5.728 in my SB-1.
- **A5. No witness drives paced arrivals at the shipped interval. The pickup actually comes 2 s after the previous pickup returns, not every 2 s.**
  - FM-1 runs at interval 0, where full beats run back to back; the SB-3 probes counted 83 and 104 `_seal` calls in about 6 s. FM-7 drives a single card at the first pickup after a beat.
  - My probe at 30 s gave `[4.581, 4.558, 4.522]`. Card 2 was picked at 3.369 s, 1.13 s before its 4.5 s clock, because a pickup holds until its card lands. The ponytail budget of 3.2 s stated at worker.py:362-367 carries this; it is unmeasured on the pinned box.
- **A6. The PS-106 row names no witness, and its drain rationale leaves out the hold before a card lands.**
  - With a pass in flight, a stop takes the remaining hold until the landing (up to ~4.5 s) plus the drain (up to 5 s).
  - I measured 3.45 s once on the tip. The worst case against the 10 s grace is unmeasured.
- **A7. The register note's headline "No checker moved" holds by bytes only.**
  - Its own (a) already names one witness (journey_4's restart leg) whose basis changed. B1 and B3 are two more.
  - Its numstat (+387 for the module) is correct for its stated range `a2eed0dfb..d4be31840`. At the tip the figure is +386, after `59e998f0c`.

## Could not verify
- I did not re-run the maker's own sabotages S1-S7; the brief asked for mine.
- I did not run modules outside the brief's list that use `beat`, `_understand` or `_pending_cards`: journeys 1-5, test_prompts, test_stale_clock, test_notice_templates, test_verification, test_your_number_never_reaches_the_mind, test_full_loop_rehearsal, test_console, test_tenancy_guard. So whether any of them refuses SB-2b, SB-7 or SB-8 is not established. A static grep finds no worker-driven test that references `card_landed` or `card_landing_seconds`. Journey_4's step ⑤ runs `--interval 1`; I did not check its env.
- The journey_4 restart-leg race (the maker's 20000 of 20000 at load average 11.19) is not measured by me.
- That a cure which only shortened the beat would turn FM-7 red is reasoned from `still == first`, not run.
- The AC-5 campaign re-run, the pinned box and staging are out of this door's scope.
- I have not seen door 5097's findings.

## Disclosures
- **The walls.** I opened no walled path. Every search ran inside the export or the indexed copy, both of which excluded `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/`. One `ls-tree` file count piped names through `grep -v` of those prefixes; it printed no walled name and no content.
- **Slip 1.** I ran one read-only `grep` as `cd <export> && grep …`, a `cd` inside a chain. It ran in my export; nothing was written.
- **Slip 2.** I ran one `python3 -` heredoc with H as the working directory. `sys.path` had the indexed copy first, the import came from the indexed copy, and nothing was written to H (H porcelain was 5 at close).
- **Restoration.** Every sabotage and probe edited only export files, and each was restored with `cmp` exit 0. Before the clean module runs, the export was `diff -rq`-equal to a fresh extraction of the tip.

REFUSED
