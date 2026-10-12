*Saved verbatim by the orchestrating hand from door 5098's round-2 SubagentHandback message (DOOR-AC5F1-b round 2: the ruling-64(b) bypass door over the AC-5 cure's rounds 2 and 2b, `54f07d2a5..f3f78b137`, cut by the fourth strike and finished after the resume; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:07 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5098, round 2: the ruling-64(b) bypass door over AC5-FLOOR-1's cure of my round-1 refusal, on `claude/ac5-floor1-5094`, range `54f07d2a5..f3f78b137` (14 commits). This door was report-only. I edited, committed, pushed and fetched nothing, ran no `gh`, and spawned no agent. All writes went under `<scratchpad>/5098/r2/`.

**Verdict: SAFE.** My round-1 B1, B2 and B3 are each cured. I re-drove my own round-1 sabotages, unchanged in effect, and each now turns its witness red. This delta has no behaviour or security finding. One advisory needs action before landing: a sentence in the checker-change register is false on this host (A1).

## The session-limit cut, and state
- **Round 2 began** `Mon Oct 12 13:59:21 IST 2026`. W HEAD was `f3f78b13731264a8ceee8cd33e2609d696ab5521`, porcelain 0, and no container was named 5098.
- **The cut came at about 14:15 IST on 2026-10-12.** Your message places it at "Now the maker's reports."; my record goes further.
  - My r2 scratch files carry timestamps from 13:59:30 to 14:13:55 (`ls -lT`).
  - My last act before the cut was writing the ruling-123 script and `changed.txt` at 14:13:55. I had not run it yet.
  - Every file I had sabotaged was already restored, with `cmp` exit 0.
- **Done before the cut** (logs in `r2/`):
  - Mandate 1 whole: I re-drove SB-2b, SB-7, SB-8, SB-5 and SB-5once.
  - Mandate 2: the SB-3 and SB-4 re-drives, and my reading of A6 and A7.
  - Mandate 3: FM-8 run on the prior worker, and the check of where the given-up band is disclosed.
  - Mandate 4: FM-11 and FM-12 run on the prior worker, FM-9 under my SB-9c, and two extra probes, SB-7b and SB-12.
  - Mandate 7: the ruled-number comparison.
  - Mandate 8: the `test_ac5_floor1` run. It used the pre-cut export of the same commit, extracted at 13:59:30, and ran from 14:00 to 14:02:53, before the first sabotage at 14:03.
- **Resumed** `Tue Oct 13 01:46:57 IST 2026`. W HEAD `f3f78b137…`, porcelain 0, no container named 5098.
  - As instructed, I deleted the pre-cut export and product copies and exported afresh with `git archive f3f78b137`, excluding the three walled paths.
  - The fresh export was `diff -rq -x __pycache__`-equal to a second fresh extraction.
- **Done after the resume:** mandate 6, the AST part of mandate 5, mandate 3's journey-4 run, probe and SB-8t, the remaining mandate-8 modules, archmap, and the person-data guard.
- **Close** `Tue Oct 13 02:00:56 IST 2026`.
  - W HEAD `f3f78b13731264a8ceee8cd33e2609d696ab5521`, porcelain 0.
  - H at `a2eed0dfb`, porcelain 5, untouched.
  - No container named 5098.
  - The export, the indexed copy and the product copies are deleted. The logs and scripts remain in `r2/`, and the round-1 scripts in `<scratchpad>/5098/tools/`.
- **Method, unchanged from round 1.**
  - `tools/sab.py` applies each sabotage, replacing exactly one occurrence and refusing otherwise. Each sabotage was restored from a tip copy with `cmp` exit 0.
  - Modules ran through `tools/runmod.py` or `r2/tools/runmany.py`, which put the tree first on `sys.path` and print `TREE`. Every run printed the export's or the indexed copy's `packages`.
  - `SPINE_TEST_WORKER=5098`.

## Mandate, item by item

### 1. B1–B3: my sabotages re-driven
`17a96157c` changed the shape of the line SB-2b targets. I applied the same cut to the new line: the receipt-armed expression minus 3.5 s, with `BUDGETS` untouched.

| finding | sabotage | witness | red, verbatim |
|---|---|---|---|
| B1 | SB-2b: `picked_at - age + BUDGETS["card_landing_seconds"] - 3.5` | FM-2 | `AssertionError: 2.036253 not greater than or equal to 4.2 : `card_landed` staged 2.036 s after durable receipt, against at least 4.2 s: the worker's card clock was cut short of the ruled 4.5 s` / `Ran 1 test in 26.754s` / `FAILED (failures=1)` |
| B2 | SB-7: the organ filter removed, the mark still skipped | FM-7 | `AssertionError: 1 != 0 : 1 chain seal(s) inside the 4.55 s window after the first beat: a pickup ran organs other than understanding, and PS-11's two seals per beat no longer hold` / `Ran 1 test in 30.804s` |
| B3 | SB-8: a blind `time.sleep` at the pickup's stop check | FM-10 | `AssertionError: 25.438920083921403 not less than or equal to 9.5 : a stop during the pickup wait took 25.44 s against 9.5 s …` / `Ran 1 test in 50.696s` |
| B3, round-1 A3 | SB-5: the drain kept only on the stop-right-after-a-beat path | FM-10 | `AssertionError: 0 != 1 : the stop during the pickup wait returned before the landed card's pass sealed: no drain on this path` / `Ran 1 test in 28.109s` |
| round-1 A3 | SB-5once: the `finally` drains only when not `once` | FM-10 | ``AssertionError: 0 != 1 : `--once` returned before the landed card's pass sealed: no drain on this path`` / `Ran 1 test in 33.974s` |

- **B1's register line is present and true** (CHECKER_CHANGES, correction item 1).
  - test_pipeline's `> 3.5` lower bound drives `P.run_pipeline` with no `card_deadline_at`, so it reaches only `_run_pass`'s `None` branch.
  - One nuance the line does not need to state: since `17a96157c`, the standing worker takes that `None` branch for any card at least 4.5 s old at the fetch. So test_pipeline's witness reaches production again for old cards, and FM-2 bounds the young-card expression on both sides.
- **FM-10's bound is computed from the constants**, not hard-coded: `bound = (1.0 + P.BUDGETS["card_landing_seconds"] + worker.TAIL_DRAIN_SECONDS)`.
  - On the tip it sits at `test_ac5_floor1.py:494-495`. The cited `:490-491` is where it sat at `80b1cb3a9`; `f3f78b137` added four docstring lines above it.
  - Under SB-8 it printed 9.5.

### 2. Round-1 A1–A3, A6, A7
- **Round-1 A1 (single-picker invariant): cured.** SB-3 fires `on_landed` before the landing commits, plus 0.5 s. FM-3 went red: `AssertionError: 11 != 1 : the picker handed one card off the beat 11 times: it took the card again while its pass was in flight, and only the lease refused the second pass` / `Ran 1 test in 23.751s`.
- **Round-1 A2 (no message in the log): cured.** SB-4 logs `repr(exc)` in the tail's line. FM-4 went red: `AssertionError: True is not false : the tail's log line carried the exception's MESSAGE, which can carry row content; the type is all a log may say` / `Ran 1 test in 23.980s`.
- **Round-1 A3 (drain paths): cured for two of three paths.**
  - The stop during the pickup wait and `--once` are now witnessed (the table above).
  - A raise out of `run_forever` is still unwitnessed. FM-10's docstring and the maker's report both say so. It runs through the same `finally`. Advisory, A5.
- **Round-1 A6 (PS-106 row): done.**
  - The PS-106 amendment names its witnesses: FM-7, FM-12, FM-5 and FM-10.
  - It completes the drain rationale with the hold before a landing.
  - The round-2b amendment records the drain going from 5 to 4, with the arithmetic.
- **Round-1 A7 ("No checker moved"): present but partly false.** The correction names three checkers changed in substance: test_pipeline's AC-5 witness, the seams stop witness and journey 4's restart leg. Its third item is not true on this host (A1).

### 3. The hand's C5 decision, read as a checker question
- **The code.** `_understand` passes `picked_at - age + BUDGETS["card_landing_seconds"] if age < BUDGETS["card_landing_seconds"] else None`.
- **Red on the prior code.** I put `54f07d2a5`'s `worker.py` into the export (restored afterwards, `cmp` 0) and ran FM-8a, FM-8b, FM-11 and FM-12:
  - `AssertionError: -0.0023369999999998115 not greater than or equal to 4.2 : the old card landed -0.002 s after its pass started: …`
  - `AssertionError: 1 != 0 : the old card was LANDED, so the machine never routed it and organ 1 drafted nothing`
  - `Ran 4 tests in 61.502s` / `FAILED (failures=4)`
- **Shortcuts.**
  - "Always arm at pass start" passes FM-8, but FM-2's upper bound refuses it (main's pass-start arming measured 6.526607 against 4.8 in round 1), and so does FM-1.
  - FM-8a asserts the landing event itself (`understand.card_landed`, count 1). So a cure that let an old card run to a degraded conclusion without landing it fails.
  - The threshold is not pinned exactly. SB-8t moves it to 4.9 s, and FM-8a, FM-8b and FM-2 all stayed green: `Ran 3 tests in 61.644s` / `OK` (A4).
- **Ruled numbers:** unmoved (item 7).
- **Journey 4.**
  - The module passed: `Ran 1 test in 33.395s` / `OK`.
  - Probe `r2/tools/j4probe.py` runs the module unmodified and records each in-process `_walk`'s clock and each `_pending_cards(with_age=True)` age. It gave: `PROBE ages at fetch (card id prefix, s): [('d3153d87', 1.727), …]`, all six walks `receipt-armed`, `Ran 1 test in 30.707s` / `OK`. `d3153d87` is the first card reported, the restart card.
  - So on this host the leg rests on a receipt-armed clock with about 2.8 s left, less setup. It does not rest on the full window, and it does not rest on a race (A1).
- **The given-up band [4.5, 5.0).** It is disclosed in the docstring (`worker.py:661-663`). It is not in the register or the PS row (A6).
- **The decision itself.** I read it as defensible: the floor is already missed for such a card, and the decision keeps its machine route and its draft. It is the hand's call, and disclosed. I raise no advisory against it.

### 4. FM-9, FM-11, FM-12
- **FM-9.**
  - My SB-9c makes the organ drop every off-beat result (`if walked is None or understanding.connect is not None:`). FM-9 went red: `AssertionError: unexpectedly None : routed off the beat, but organ 1 drafted no notice on the beat` / `Ran 1 test in 22.620s`.
  - It bites on product code. The borrowed LivingLoop parts are its campus, its instant mind and its readers. Those are inputs and reads; they are not what it asserts.
  - So it is a witness of the product with a fixture dependency (A8). `test_living_loop.py` is one of the 14 files bound by `tools/stranger_sources.json`.
- **FM-11.** Red on the prior worker: `AssertionError: 'not-a-secret' unexpectedly found in "Understanding(…`. The DSN in the witness is fictional (`db.example.edu`).
- **FM-12.** Red on the prior worker: `AssertionError: Lists differ: ['INFO:packages.spine.worker:beat: {"under[255 chars]]}}'] != []`. The witness is one-sided (A3).

### 5. Rulings 64(b)/89/235
- **Only the unit's own test module changed.**
  - `git diff --name-status 54f07d2a5 f3f78b137 -- packages/spine/tests evals tools .github scripts crucible` gives `M	packages/spine/tests/test_ac5_floor1.py`.
  - Over `a2eed0dfb..f3f78b137` it gives `A	packages/spine/tests/test_ac5_floor1.py`.
  - No other test or instrument file changed, and no sealed file: the seven changed files are the round-1 set.
- **Assertion multiset by AST, round 1 → tip.** The module goes `base 25 tip 49 removed 0 added 24`. Per test method:

  | method | round 1 | tip | added |
  |---|---|---|---|
  | FM-1 | 1 | 1 | — |
  | FM-2 | 2 | 3 | assertGreaterEqual |
  | FM-3 | 7 | 8 | assertEqual |
  | FM-4 | 4 | 5 | assertFalse |
  | FM-5 | 6 | 6 | — |
  | FM-7 | 4 | 5 | assertEqual |
  | FM-8a (new) | 0 | 2 | |
  | FM-8b (new) | 0 | 2 | |
  | FM-9 (new) | 0 | 5 | |
  | FM-10 (new) | 0 | 5 | |
  | FM-11 (new) | 0 | 2 | |
  | FM-12 (new) | 0 | 4 | |

  Across test methods the count goes 24 → 48 with nothing removed. The module counts one more on each side because one assertion sits in a helper.
- **The five removed lines** are docstring text plus `raise TailBroke("floor1: round two could not be built")`. That line became `raise TailBroke(TAIL_MESSAGE)`, carrying the same string.
- **Every change matches the register correction's before → after list.**
- **Append-only:** register 18/0 and PS 4/0 by numstat.
- **Revert order:** round 2b's 3 commits plus round 2's 11 are exactly the 14 that `git log 54f07d2a5..f3f78b137` lists, followed by round 1's 8.

### 6. Ruling 123
- `git diff --name-only a2eed0dfb..f3f78b137` lists 7 files. Their intersection with the 14 files bound in the tip's `tools/stranger_sources.json` is `[]`.
- The json is byte-identical: `cmp` of the `a2eed0dfb` and `f3f78b137` blobs exited 0.
- `tools.stranger.check_source(root)` on the export: `check_source: PASS (no Refused raised)`.
- test_stranger on the indexed copy: `Ran 34 tests in 5.944s` / `OK`.

RULING 123: not engaged (measured)

### 7. Ruled numbers and PS-106
- **Ruled numbers unmoved.**
  - `tools/ruled.py a2eed0dfb f3f78b137` gave `BUDGETS equal=True` (6.0, 4.5), `BREAKER equal=True` (10, 0.5, 4, 30.0, 20000.0), `BEAT_SECONDS equal=True tip=30` and `CARDS_PER_BEAT equal=True tip=10`.
  - The diff of `pipeline.py` lines 95-175 between `a2eed0dfb` and the tip is empty (exit 0).
  - `pipeline.py`, `walk.py` and `ARCHITECTURE_MAP.md` are unchanged since round 1 (`diff --stat` empty).
- **PS-106 values.**
  - `UNDERSTAND_PICKUP_SECONDS = 2` at `54f07d2a5`, at `80b1cb3a9^` and at the tip.
  - `TAIL_DRAIN_SECONDS` went from 5 to 4 at `80b1cb3a9`, at `worker.py:382` there and at the tip, as the amendment cites.
- **The record says the hand set it, with the reason, in three places:**
  - the worker comment: "~~5~~ → 4 — SET BY THE HAND 2026-10-12 (round 2b)", with the 10.5 s / 9.5 s arithmetic;
  - the PS-106 round-2b amendment: "the hand's decision, written by maker 5094";
  - the register's round-2b line.

### 8. Modules (one per call, tip bytes)

| module | tree | result (verbatim) |
|---|---|---|
| test_ac5_floor1 | export (pre-cut, same commit, before any sabotage) | `Ran 12 tests in 130.261s` / `OK` |
| test_worker_seams | export | `Ran 19 tests in 122.659s` / `OK` |
| test_pipeline | export | `Ran 82 tests in 76.370s` / `OK` |
| test_living_loop | export | `Ran 20 tests in 43.846s` / `OK` |
| test_journey_4_maintainer_recovers | export | `Ran 1 test in 33.395s` / `OK` |
| test_suite_integrity | export | `Ran 6 tests in 39.378s` / `OK` |
| test_fictional_register | indexed copy | `Ran 13 tests in 13.275s` / `OK` |
| test_stranger | indexed copy | `Ran 34 tests in 5.944s` / `OK` |
| test_capability_ledger | indexed copy | `Ran 3 tests in 0.721s` / `OK` |
| `tools/archmap.py --check` | indexed copy | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0) |

- **The indexed copy** holds 1756 files, equal to `ls-tree -r f3f78b137` minus the walled prefixes (1756).
- **Person-data guard over `54f07d2a5..f3f78b137`:** 377 added lines in 4 files — CHECKER_CHANGES.md 18, PROVISIONAL_SETTINGS.md 4, test_ac5_floor1.py 298, worker.py 57 (18+4+298+57 = 377). Kinds `none` in each file.

## BLOCKING
**None.**

## Advisory
- **A1. The register correction's third item is false on this host. Journey 4's restart card is 1.727 s old at the restart fetch, not older than 4.5 s.**
  - Evidence is the j4 probe in item 3. The restart card was receipt-armed at the tip, and at `54f07d2a5` it would have been too, since the age is the same. The round-1 note's (a) also called it older than 4.5 s; that was inferred and never measured.
  - So `17a96157c` does not touch this leg here. The leg's margin is about 4.5 − 1.727 ≈ 2.8 s less setup, not "its 4.5 s margin again".
  - The race band is narrowed, not gone. On a host where the restart card's age falls in (4.5 − setup, 4.5), the clock is receipt-armed and already past at dispatch. The instant stub's win at `wait(0)` would then decide the leg again.
  - This is not behaviour or security. It is a false sentence about a checker's basis in the register, and ruling 235 gives the doors that register's truth to check. An appended correction line is owed; the hand may make it a landing condition.
- **A2. FM-7 counts only the organs that seal, so a pickup that runs every organ except chain and terminal still passes it.**
  - Under SB-7b, FM-7 stayed green: `Ran 1 test in 25.044s` / `OK`.
  - PS-11's and PS-14's figures, the subject of B2, are now pinned.
  - The docstring clause "while the other organs keep the beat" and the message "a pickup ran organs other than understanding" are measured for those two organs only. The emergency handoff, dispatch, lifecycle, last_inch, ratified, workorder, stale and page organs could run at about 2 s and nothing would notice.
  - A cheap cure: assert that the pickup's `out` keys are a subset of {"errors", "understanding"}.
  - This is the residual of my round-1 B2. The `_seal` count was one of the two cures I offered then.
- **A3. FM-12 is one-sided: a pickup that never logs at all, failures included, passes it.**
  - Under SB-12 (`if False: _log_beat(out)`), FM-12, FM-4 and FM-7 stayed green: `Ran 3 tests in 40.653s` / `OK`.
  - Under PS-106 most passes run in pickups, so a pickup's per-card failures reach the log only through this condition, and nothing witnesses it.
  - This is not a lost witness. On main, nothing witnessed that `run_forever` logs a beat either: test_worker_seams' `_line` calls `_log_beat` directly.
- **A4. The receipt-arming threshold is pinned only within roughly 2.3 to 5.0 s.**
  - Under SB-8t (threshold 4.9 s), FM-8a, FM-8b and FM-2 stayed green.
  - FM-8 ages its cards 5.0 s and FM-2 ages its card 2.0 s, so nothing witnesses the boundary of the hand's given-up band.
- **A5. The drain on a raise out of `run_forever` is unwitnessed.** The maker disclosed this. It shares the `finally` with the two paths that are witnessed, and it is a crash path that a supervisor restarts.
- **A6. The given-up band [4.5, 5.0) is disclosed in the docstring only** (`worker.py:661-663`). Neither the register correction nor the PS row names it.
- **A7. FM-10's bound follows `TAIL_DRAIN_SECONDS`, so it cannot catch the drain being raised past the 10 s grace it exists to protect.**
  - Example: a `TAIL_DRAIN_SECONDS` of 8 would give a 13.5 s bound and still pass.
  - One line, `assertLessEqual(bound, 10.0)`, would pin the grace the PS-106 row cites.
  - FM-10 measures a stop taken after the landing (3.45 s in my round-1 probe, 3.48 s by the maker). The 9.5 s worst case, a stop while a pass has not yet landed, is not measured.
- **A8. FM-8b and FM-9 depend on borrowed LivingLoop fixtures.** The maker disclosed this. A change to `prepare_living_campus` or the borrowed helpers moves both witnesses. `test_living_loop.py` is bound under ruling 123, which makes any such change visible.
- **A9. Two citations drift or point outside the repository.**
  - FM-10's bound is cited at `test_ac5_floor1.py:490-491`, which was true at `80b1cb3a9`; at the tip it is at 494-495.
  - The FM-6 quotation matches `INV-AC5-FLOOR-1-5091.md:173` verbatim, but that file is untracked in H (`git ls-files --error-unmatch` refuses it), as the docstring now says.

## Could not verify
- **The 9.5 s worst-case stop**, taken while a pass has not yet landed. Not measured.
- **Journey 4 on a slower host**, where the restart card's age would fall at or near 4.5 s. Measured on this host only (1.727 s).
- **Modules outside the brief's list**, not run by me: journeys 1-3 and 5, `test_governed_handoff*`, test_prompts, test_stale_clock, test_notice_templates, test_verification, test_console, test_tenancy_guard, test_triage_exits.
- **The maker's own SB-9 and SB-9b** and its other sabotages. Not re-run; I ran my own.
- **Door 5097's round-2 findings.** Not seen.
- **The AC-5 campaign re-run and the pinned box.** Out of scope.

## Disclosures
- **Walls.** I opened no walled path. Every search ran inside exports that excluded them. The `ls-tree` count piped names through `grep -v -c` of the walled prefixes and printed nothing else.
- **What I read in H, writing nothing:** the two round-2 maker reports, line 173 of `INV-AC5-FLOOR-1-5091.md` (with `sed -n`), and `git ls-files` on that file.
- **Command hygiene.**
  - No `cd` in any chain.
  - The only heredocs were `cat > <scratch file>` writes of my own scripts. Their working directory was H, but they wrote only into my scratch. No Python ran from a heredoc.
  - My round-1 slip of reading through `sys.path` with H as the working directory did not recur.
- **The cut** is described under "The session-limit cut, and state" above.

SAFE
