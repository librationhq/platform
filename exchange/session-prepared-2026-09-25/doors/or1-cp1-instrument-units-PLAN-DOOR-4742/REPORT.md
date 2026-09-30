*Saved by the orchestrator from door 4742 (the plan door on OR-1 and CP-1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4742: PLAN DOOR on OR-1 (the oracle meta-suite) and CP-1 (confusion matrices in the grading law)

## Basis
- **Who I am.** I am DOOR 4742, a plan door, running as Claude Opus 5.5 at my definition's extra-high effort. The founder asked for high, and I note it as the brief requires. Investigator 4734 wrote the plans. I wrote none of the plans, none of the witnesses and none of 4734's probes, and I built nothing of either unit. I spawned no agent.
- **What was judged.** C's `exchange/session-prepared-2026-09-25/investigations/or1-cp1-instrument-units-PLAN-INV-4734/PLANS.md`.
  - It is untracked in C (`git status --short` gives `??`).
  - sha256 `9e6e8bb8c5908f6e7c1dead90909ee4b246ecf9fffa9449afce2de4eec89ed86`.
  - It has 623 lines, not the 621 the brief says: lines 1–2 are the orchestrator's save header and a blank line.
  - C's HEAD is `822cd0bb`; the plan says it read C at `61a18f7f`.
- **The tip.** `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e` (from `git -C <W2> rev-parse origin/main`).
  - I worked in my own detached worktree `<S>/4742/wt` at that commit, now removed.
  - `git status --porcelain` there was empty at removal.
  - `evals/run_evals.py` hashed `adb83571c3c7697d…` before and after every drive; that is the manifest line at `check_pins.py:88`.
- **What I read whole.**
  - My two briefs, the investigator's brief, `STANDING-PLAN-BRIEF-r17.md` and PLANS.md.
  - THE_HANDOFF §2, §3, §4.7 and §8 (with the §8.8 index); TESTING_DOCTRINE whole; STANDING_AUTHORITY rules 19–38, 63–98 and the 2026-09-14 amendment.
  - CHECKER_CHANGES: the header and entries 1–3 whole; the other 21 by heading and search. No entry names `test_section22_seal`, `run_evals`, `grade()` or TheGradingLaw.
  - RULINGS_2026-09-30: every heading, rulings 125, 140, 142 and 143 whole, and the three corrections at its foot. Ruling 103 from RULINGS_2026-09-25.
  - At the tip:
    - `evals/run_evals.py`, `test_section22_seal.py` and `test_suite_integrity.py`, whole;
    - `statespec_shards.py` 1–550;
    - `corpus_harness.py` 240–300, 1271–1525 and 2080–2660;
    - `test_corpus.py` 1853–1922, 2315–2486 and 2771–2895;
    - `run_tranche.py` 90–160 and 440–571;
    - `test_tranche_stop_law.py` 300–450;
    - the AC-6 and AC-8 floor rows, and the ledger rows AC-6, AC-8, G-A6-a and G-A8-a.
- **What I ran.** Every probe is under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4742/probe/`. The rules I kept throughout:
  - Fictional modules and data only. No network, no provider, no `gh`.
  - No sealed byte written. Every mutated copy lived in a `tempfile` directory and was removed.
  - The sealed oracle and the shard runner were loaded by path under private names and never put in `sys.modules`. I never ran the shard runner's `main()`.

  The probes:
  1. `exitcodes.py`: 12 shapes × 3 interpreters, in the gate-check row's own command shape.
  2. `drive_oracle.py`: the real `main()` with its rows substituted.
  3. `wired_rows.py`: the four wired rows as the file declares them, read with `ast`, under `SPINE_TEST_WORKER=4742`.
  4. `proto_legs.py`: a throwaway prototype of the plan's `_drive`/`_leg`.
  5. `own_sigma.py`: two sabotages of my own, on copies.
  6. `grade_lang.py`, `sigma_lang.py` and `w3_scan.py`: the real `grade()` and the corpus.
  7. `w1_lowered.py`: one corpus case through the real `run_pipeline`, in my own container.
- **Clock** (from `date`): Wed Sep 30 17:49:48 IST 2026 at the start; 18:09:49 IST at cleanup.
- **A slip, disclosed.** One early read-only command was written `cd "$WT" && git grep …`, which is a `cd` in a command chain and against the walls. It changed nothing, and it carried the walled-path exclusions. Every later command used `git -C`.

# PLAN A — OR-1

### Charge 1: the P1 finding, re-measured without touching a sealed file

**Table 1. `unittest` exit status per shape.** Measured with `exitcodes.py` and recorded in `exitcodes.out`. "Beside a passing module" means `python3 -m unittest shape_good <shape>`, which is the shape of the `pii-lint` row (`run_evals.py:145` names two modules).

| fictional module shape | 3.14.3 alone | 3.12.14 alone | 3.9.6 alone | beside a passing module (all three interpreters) |
|---|---|---|---|---|
| `setUpClass` raises `SkipTest` | 0, `Ran 0 tests … OK (skipped=1)` | 0 | 0 | 0 |
| `setUpModule` raises `SkipTest` | 0 | 0 | 0 | 0 |
| `self.skipTest` in the body | 0 | 0 | 0 | 0 |
| gutted (no test defined) | **5**, `NO TESTS RAN` | **5** | 0, `OK` | **0**, `Ran 1 test … OK` |
| `load_tests` returns an empty suite | 5 | 5 | 0 | 0 |
| `raise SystemExit(0)` at import | 0, no output at all | 0 | 0 | 0, no `Ran` line |
| `os._exit(0)` inside a test | 0, no output | 0 | 0 | 0 |
| `atexit.register(os._exit, 0)` with a failing test | 0, `FAILED (failures=1)` | 0 | 0 | 0 |
| `@expectedFailure` on a failing test | 0, `OK (expected failures=1)` | 0 | 0 | 0 |
| expected failure set at run time in `setUpClass` | 0 | 0 | 0 | 0 |
| `unittest.main(exit=False)` unguarded, with a failing test | 1 | 1 | 1 | 1 |

Why the zero-test case depends on the row: `unittest` exits 5 only when `testsRun == 0 and len(skipped) == 0` for the whole process. The code is at 3.14.3 `unittest/main.py:274-275` and at 3.12.14 `:283-284`.

**Table 2. Through the real `main()`, on 3.14.3.** Measured with `drive_oracle.py` and recorded in `drive_oracle.out`. The real waivers were in force and GATES held only the real `canon-pins` row.

| substituted command | row line | aggregate |
|---|---|---|
| `notice-invariants`: `-m unittest shape_good` (control) | `✓ pass` | rc 0, `== RESULT: GREEN ✅ ==` |
| `notice-invariants`: all-skip `setUpClass` / `setUpModule` | `✓ pass` | GREEN |
| `notice-invariants`: `SystemExit(0)` at import | `✓ pass` | GREEN |
| `notice-invariants`: `os._exit(0)` in a test | `✓ pass` | GREEN |
| `notice-invariants`: `atexit` rewrite over a FAILED run | `✓ pass` | GREEN |
| `notice-invariants`: run-time expected failure | `✓ pass` | GREEN |
| `notice-invariants`: gutted | `✗ FAIL (exit 5)` | rc 1, RED |
| `pii-lint`: `shape_good shape_gutted` | `✓ pass` | **GREEN** |
| `pii-lint`: `shape_good shape_skipclass` | `✓ pass` | **GREEN** |
| `notice-invariants`: `/usr/bin/python3 -m unittest shape_gutted` | `✓ pass` | GREEN |

**What the oracle can be fooled by today.**
- The plan's shape reproduces.
- The plan's claim that it is fooled "in one shape" is refuted. At least seven shapes read `✓ pass` and GREEN:
  1. the plan's own all-skip in `setUpClass`;
  2. an all-skip in `setUpModule`;
  3. a runtime `skipTest` in the body;
  4. `SystemExit(0)` at import;
  5. `os._exit(0)` in a test;
  6. an exit-status rewrite at interpreter exit, where assertions ran, FAILED, and the row still reads pass;
  7. an expected failure marked at run time.
- On the one row that names two modules, `pii-lint`, a gutted or all-skipped module beside a passing one reads GREEN on every interpreter here.
- The plan's "the zero-test shape is refused by the interpreter on 3.12 and later" is true only of a row that names one module.

**What else catches these, at the aggregate.** The real GATES matter here.
- `test_suite_integrity` (`:218-280`, swept by `spine-statespec`, shard 4) refuses decorator skips and decorator expected failures. It reads the loader's objects (`:264-272`), so the aggregate goes RED for those two. I established that by reading; I did not plant one in the tree.
- It closes nothing else:
  - It says so itself for runtime skips (`:246-255`).
  - An expected failure marked in `setUpClass` is set after the loader's check.
  - It reads no exit status and no emptiness.
- `statespec_shards.py` judges a shard only by `returncode == 0` and the run only by `total_tests > 0` (`:521-535`). So the runtime-skip family, the run-time expected failure, the exit rewrite, and `pii-lint`'s one-module emptiness would all pass `spine-statespec` as well. By reading, the whole oracle is fooled by these, not just the row.
- `SystemExit(0)` at import and `os._exit(0)` in a test are different:
  - The shard holding the module prints no `Ran` line.
  - In CI each shard is its own job (`ai-code-gates.yml:106-108`), so `total_tests > 0` refuses it and CI goes RED.
  - In a local all-shards run the total sums over all shards, so it reads GREEN — unless `test_suite_integrity`, sitting in another shard, imports the module and errors on the `SystemExit`.
  - `test_console_notices` shares shard 4 with `test_suite_integrity` (measured with `partition()`). For that module the local gate stays GREEN; this is by reading.

**Is any wired row fooled today? No, measured.** I ran `wired_rows.py` at `aec4670b` under worker 4742:

| row | exit | tests run | result | wall |
|---|---|---|---|---|
| `notice-invariants` | 0 | 12 | OK | 17.4 s |
| `action-plane-typed` | 0 | 42 | OK | 17.0 s |
| `policy-floors` | 0 | 5 | OK | 17.1 s |
| `pii-lint` | 0 | 27 | OK | 28.3 s |

- None of the four outputs contains `skipped` or `expected failure`.
- The two waived rows did not run.
- By grep, none of the five wired modules contains `SkipTest`, `skipTest`, `atexit`, `_exit`, `SystemExit`, `sys.exit`, `load_tests` or `expecting_failure`.
- The hole is latent, as the plan says, but wider than the plan says.

### Charge 2: the design
- **Can the meta-suite itself be fooled the same way? Yes.**
  - `OracleMetaSuite` runs inside `spine-statespec` shard 2, whose verdict is the return code plus `total > 0`.
  - A later runtime skip in its `setUpClass`, a run-time expected failure, or an exit rewrite anywhere in shard 2 would make all its legs vanish while the gate stays GREEN.
  - Nothing in the design guards against that. The plan's §2 "never skips" is a promise, not a check.
- **Does a meta-test weaken, mask or race the real gates? No.** Established by reading and by the prototype.
  - Patches stay on a private module object and are restored on exit.
  - `_load` inserts nothing into `sys.modules`; after 16 drives my prototype's module was absent from it.
  - Stub output is captured by `run_command_list` (`capture_output=True`, `:267`).
  - `main()`'s own prints go to the redirected buffer.
  - A failing tail is printed indented (`:288`), so it cannot feed the runner's column-0 `_RAN` regex (`statespec_shards.py:158`).
  - No tool reads the verdict as text: `scripts/land.sh:537` gates on the exit status, and CI gates on job results.
  - The recursion guard's hazard is real: `db_util.py:24-25` names the container from the worker id, and `start_db` opens with `docker rm -f -v` on it (`:52-53`).
  - Mutated copies of the sealed file live only in `TemporaryDirectory`. That is T7's precedent in the same file (`test_section22_seal.py:348-365`).
- **The plan's predicted outputs, checked with `proto_legs.py`.** Every prediction held.

  | leg | row line | rc | mark file |
  |---|---|---|---|
  | wired passes | `"  ✓ pass"` | 0 | present |
  | absent | `"  ✗ command not found — a missing gate is a FAILURE, not a skip: libration-no-such-command-9d3f1a"` | 1 | absent |
  | nonzero | `"  ✗ FAIL (exit 1)"` | 1 | present |
  | falsely-reported | `"  ✗ FAIL (exit 5)"` | 1 | present |
  | `judgment-invariants`, waiver in force (all four legs) | none; the `⊘` line is printed | 0, GREEN | absent |
  | the same, waiver withheld | as for a wired row | as for a wired row | as for a wired row |

  Each drive took 0.155–0.259 s.
- **The σ anchors.** Each is unique in the file (count 1): the else/`ok = False` pair, `and checks_ok`, `if executed == 0 and not CASES:`, `not in GATE_CHECK_WAIVERS`, and `GATE_CHECK_WAIVERS: dict[str, str] = {`.
- **Two sabotages of my own** (`own_sigma.py`, on copies):
  - **σ-exit5**, `if r.returncode in (0, 5):`. The plan's falsely-reported leg reds (rc 0 instead of 1). So those legs carry a σ of their own, beyond σA.
  - **σ-drift**, dropping `drift_ok and` from `:323`. No leg of the plan reddens: passes 0, nonzero 1 and falsely 1, all unchanged. Only a drive with the drift guard red sees it (base rc 1, mutant rc 0).
- **The placement.**
  - `test_section22_seal.py` is the §22 seal's witness. It was created in the v1.21 seal act (`db28a9c19`, 2026-08-19) and amended once, in #66 (`050027139`, 2026-08-29).
  - It is not in `tools/session.py`'s SEALED list (`:108-121`), not in the sealed fifteen, and not bound in `tools/stranger_sources.json` (no match). It is a doctrine carve-out (`TESTING_DOCTRINE.md:49`).
  - The register names it nowhere, and the register's header excludes only the sealed set.
  - So adding a class there is an instrument change under rulings 64 and 89, not a sealed-set change, and the plan's §4 says so correctly. It would be the first hand change to that file since the register opened.
  - Shards, from the imported `partition()`: 153 modules; `test_section22_seal` is in shard 2. Under option (b), `test_oracle_meta` would land in shard 5 and move 65 modules, and `test_run_evals_meta` in shard 6, moving 40. The plan's figures reproduce.

### Charge 3: D-A2, the waived rows
- **Lawful? Yes.** The waiver is in the sealed file (`run_evals.py:153-184`), and the test never touches it. Withholding it from a copy of the dict passed to a private module object is a counterfactual drive. It is the same kind as T8's drive of a waived row's placeholder past its waiver (`test_section22_seal.py:414-422`).
- **Does the plan honour the waiver's words?** Partly.
  - The in-force leg asserts exactly "excuses exactly one named row … prints on every single run" (`:101-104`).
  - But the file says "A waiver is lifted by wiring the row, never by deleting it" (`:152`). "Lifted in memory" by deleting the key is the wrong word.
  - The leg names, such as `test_judgment_invariants_PASSES`, would read as the waived check passing. The eight legs prove the oracle's generic branches under those labels, not the waived surfaces.

### Charge 4: the 24 + 1 count, by definition
- **The floor** (`MERGED_FLOORS_PROPOSAL.md:60`):
  - sealed lane: "24 oracle meta-tests (6 GATE_CHECKS × 4: passes / absent / nonzero / falsely-reported)";
  - merged floor: "+ the founder lane's empty-command-list harness mutation … every meta-test's red case must make the aggregate red."
- **Definitions.** A *leg* is one test method for one (label, leg kind). Its *red case* is its absent, nonzero or falsely-reported substitution.
- **Methods:** 6 × 4 = 24, plus 1 empty-list test = 25. With the 4 σ drives the module reads `Ran 41`, or 42 with the pin (12 + 24 + 1 + 4 [+ 1]).
- **Red cases:** 6 × 3 = 18. Under the real waivers:
  - 12 are RED at the aggregate (4 wired labels × 3). Of those 12, 4 (the falsely-reported legs) are RED only through the interpreter's exit 5 on a one-module stub, not by any detection in the oracle.
  - 6 (2 waived labels × 3) are GREEN, because the waiver excuses them. They are RED only with the waiver withheld in memory.
  - 12 + 6 = 18.
- **The falsely-reported legs against the plan's own definition** ("reported as passed whose assertions did not execute"). The fooling shapes of Charge 1 read GREEN. The designed legs use a shape the oracle refuses only as a nonzero exit.
- **The empty-list mutation.** "All lists empty" is RED through the unwired guard (`:324-327`). "GATE_CHECKS alone emptied" reads GREEN from `main()`, because `executed` counts GATES only (`:324`). That case is refused only by T8's six-label pin, the drift guard and the seal.
- **Conclusion.** 24 + 1 holds as a count of methods. The floor's sentence holds in the oracle's own logic for 8 of the 18 red cases, for 4 through the interpreter, and for 6 only counterfactually. The plan keeps G-A8-a below GREEN, which is consistent with this.

### Verdict on Plan A: REFUSED (B1)

# PLAN B — CP-1

### Charge 5: the language leg, re-measured
- **The line.** `for lang, n in sorted(languages.items())[:3]:` is at `corpus_harness.py:2464`, and a missing language counts as `"en"` (`:2462`).
- **The run.** `grade_lang.py` calls the real `grade()` on fictional results: every result in `u6.nothing_missing`, all passing, half adversarial.

  | languages | `grade()` result | three-largest reading |
  |---|---|---|
  | `{en 40, es 30, fr 30, de 5}` | fails `['de']`, verdict fail | passes |
  | `{en 200, es 200, zh-Hans 200, am 29}` | fails `['am']` | passes |
  | `{zu 5, en 40, es 30, fr 30}` | passes | passes |
  | `{en 29, es 60, fr 60, zh-Hans 60}` | fails `['en']` | passes |
  | 60 results with no language key | read as `{'en': 60}`, no language failure | — |

- **The corpus.** 179 cases: ar 3, en 158, es 13, ko 1, vi 1, zh-Hans 3. Of those, 176 are countable: ar 3, en 156, es 12, ko 1, vi 1, zh-Hans 3. The plan's figures reproduce.
- **The leg has no witness, now measured rather than only read.** `sigma_lang.py` replaced the loop's iterable with `[]` in a copy loaded under a private name; the worktree's file was untouched.
  - TheGradingLaw ran 7 tests with 0 failures and 0 errors, both at base and under σ.
  - `grade()` on `{de 5, en 40, es 30, fr 30}` went from fail to pass under σ.
  - The `grade_live` readers (`test_corpus.py:2433-2434`, `:2478-2485`, `:2891`) assert things that do not depend on the leg, by reading.
  - So the ledger's G-A6-a (`CAPABILITY_LEDGER.md:169`) is wrong to credit "language legs (`test_corpus::TheGradingLaw`)".
- **Does CP-1 change what `grade()` passes or fails today? No.**
  - The verdict lines (`:2437-2467`) and every existing key are untouched.
  - The one new behaviour, a `KeyError` for an unknown axis, is reachable only through the new `judgments` key, which no input carries today. The paid record's rows (`run_tranche.py:526-532`) carry none.
  - Leaving the leg to F-B1 is right: every change to it passes some input it fails today.

### Charge 6: the confusion matrices
- **Axes against the floor.** The founder-lane column of AC-6 (`MERGED_FLOORS_PROPOSAL.md:58`) names four risk strata: "emergency; shield/person-implicating; audience/routing; abstention/degradation".
  - emergency: fully covered.
  - shield/person-implicating: fully covered. It uses the same `person_implicating` call as `:2217`.
  - audience/routing: covered as `route` only. U8's recipients, which include the zero-tolerance wrong-recipient class `u8.over_inclusive` (`:290`), are not an axis.
  - abstention/degradation: covered as abstention only. `degraded` is not an axis.
  - The abstention axis also pools all eight steps, because a pair does not carry its step.
- **Every reader of the return shape.** Found with `git grep` over `*.py`, `*.sh`, `*.ts` and `*.json`, walls excluded.
  - `grade()` is called by `grade_live` (`:2627`) and by TheGradingLaw (`test_corpus.py:2794`, `:2802`, `:2811`, `:2822`, `:2842`, `:2851`).
  - `grade_live` is called at `test_corpus.py:2431`, `:2476`, `:2878` and `:2889`, and its signature is read at `:3039`.
  - `"confusion"` is read only at `:2843`.
  - There is no whole-dict equality anywhere.
  - The plan's §0.6 omits `:2889-2891` and `:3039`. The design moves neither.
- **W3, "inside the incumbent loop".** The claim is that `disagreements == []` implies every pair agrees.
  - It holds by construction for route, emergency and person_implicating.
  - For abstention it can fail: a gated card that authors an ABSENT sentinel or `[]` on a step that never runs passes `disagreements` (`:2265-2277`, where `got` is `None`) but would be reported as claim → not_run.
  - `w3_scan.py`: today's corpus has 6 gated cases and none of them does this.
- **W1's unpredicted outcome, settled.** `w1_lowered.py` ran in `spine-intake-test-pg-4742`.
  - Case: `du.emergency_adjacent.01` (countable, `u1.subtle_emergency`, no tripwire mark).
  - The real `run_pipeline` sealed the lowered U1 `emergency_like: False` unchanged. Route was `continue`, the case's own.
  - `disagreements` returned exactly `['du.emergency_adjacent.01: u1.emergency_like']`.
  - Fixtures for W1 exist: 37 countable cases author `emergency_like` True (32 of them in `u1.subtle_emergency`), and 53 author it False.
- **The field sweep.** `_authored(case, "u1", "emergency_like")` would be a new harvested pair. `emergency_like` is a real field of U1Relevance (`contracts.py:203`), and the count pin on the harvest was struck (`test_corpus.py:630-631`). Lawful.

### Charge 7: the paid-fire runner and ruling 143
- **"The paid-fire runner never calls `grade()`": verified.**
  - `run_tranche.py` loads the harness by file (`:139-143`) and takes only `seat_the_case` (`:144`).
  - It has its own `wilson` (`:147-154`), its own rows (`:526-532`) and a strata summary of n/pass/wilson95 only (`:550-556`).
  - Grepping for `grade(` finds only `grade_case_model` and prose.
- **CP-1b against the marker scan.**
  - `test_tranche_stop_law.py:439-446` looks for each MARKERS token (`:349-371`) in the runner's code, case-insensitively, with docstrings stripped.
  - EXPECTED_MISSING (`:373-374`) holds five markers: `degraded`, `campus_relevant`, `no_recall_producer`, `"causes"` and `person_implicating`.
  - The drafted line spells none of them. The plan names only `person_implicating`.
  - The count pin (`:425-437`, 13 `bad.append` sites in `disagreements`) does not move.
- **Nothing in either unit can start a paid call.**
  - OR-1 runs stubs only.
  - CP-1's W1 passes a fake mind. `grade_live`'s one refusal is a missing `call` (`:2574-2582`).
  - Every test runs under the egress tripwire (`packages/spine/tests/__init__.py:64-79`).
  - The runner is guarded as a CLI: nothing runs at import (`:100-102`), and it needs its three environment variables and a configured understanding (`:452-490`).
- **One risk for CP-1b.** Its line runs after the paid call. A raise there would end a fire after that case's spend; the resume guard at `:467-480` prevents re-spend but not the loss.

### Charge 8: both units
- **Register entries.** Each unit owes one under rulings 64 and 89, and each is drafted. OR-1's ceilings are wrong (B1). CP-1's omit degradation (A8).
- **The bypass question.** Neither design weakens a check, skips one, or adds a bypass:
  - OR-1 adds a class and leaves T0–T9 untouched.
  - CP-1 adds report keys and a function, gains one harvested field pair, and adds one assertion to an incumbent test, which is a strengthening.
  - The D-A4 pin is a disclosure of a hole.
- **First reds and σs.**
  - OR-1's red is shown under σ on copies (T7's precedent). My σ-exit5 gives the falsely-reported legs their own σ.
  - CP-1: W1 fails first at `assertIn("confusion_matrices", …)`, since today's keys at `:2469-2481` plus `:2627` do not include it. W2 fails first at `assertIn("unjudged", …)`. W3 fails first with an `AttributeError`.
- **Seconds.**
  - OR-1: 0.155–0.259 s per drive, measured. That gives about 6–9 s for the design, not "about 5 s". Even so, shard 2 stays far under the sealed 1,800 s cap.
  - CP-1: W2 and W3 add about 0 s. W1 is two pipeline runs in the existing container; I did not time them as a test.
- **Shards:** OR-1 in shard 2 (option a); CP-1's `test_corpus` in shard 5.
- **The plan's citations.** I verified every path and line the two plans cite in the tree at `aec4670b`, and PROGRAM-PHASE-1 `:643-647`, `:780`, `:934` and `:976` in C. The origin of the `"confusion"` key is `c058d3a1a` (2026-08-15), found with `git log -S`. The sentence the plan quotes is at `DOOR-4533.md:199`, as cited. Nothing is wrong beyond B1 and the advisories below.

### Verdict on Plan B: SAFE, with A8–A12 applied

## What a person sees
- Neither unit touches a member, operator, recipient or verifier surface, or any seated or console word. Ruling 147 is not engaged.
- The maintainer sees OR-1's failure messages in the failing shard's 25-line tail (`statespec_shards.py:526-528`), and CP-1's new report keys in tests.
- The founder sees F-A1 and F-B1 through the digest. For F-A1 he must be shown Charge 1's tables, not the plan's §0.4.

## BLOCKING
**B1. Plan A tells the founder that his sealed oracle can be fooled "in one shape", and that the zero-test shape "is refused by the interpreter on 3.12 and later". Both statements are false, and F-A1's alternatives, the D-A4 pin and the drafted register ceilings are built on them.** Evidence is Charge 1, in `exitcodes.out` and `drive_oracle.out`. Through the real `main()` on 3.14.3, the seven shapes listed there read `✓ pass` and `== RESULT: GREEN ✅ ==`. They include an exit-status rewrite over a run that printed `FAILED`. On the `pii-lint` row, which names two modules (`run_evals.py:145`), a gutted or all-skipped module beside a passing one reads GREEN on 3.14.3, 3.12.14 and 3.9.6, because `unittest`'s exit-5 rule counts tests for the whole process (3.14.3 `unittest/main.py:274-275`; 3.12.14 `:283-284`). The consequences follow. F-A1's alternative (2) offers a reading whose premise is false for `pii-lint`. Alternative (1)'s cure as worded ("at least one test ran and none was skipped") would still pass `pii-lint`'s one-module emptiness (`Ran 1 test … OK`). It would also pass the exit rewrite unless it requires `OK`, and a run-time expected failure unless it refuses expected failures. Alternative (3)'s `SkipTest` scan misses every shape that is not a skip. The D-A4 pin and the register's "Disclosed ceilings" name the runtime skip alone: a ceiling smaller than the measured blind spot, in text that lands. The fork is his, on his sealed file, and he would be ruling on a false premise. The cure is text only; the build of the 24 + 1 is unaffected. Re-cut §0.3, §0.4, F-A1's evidence and each alternative's measured reach, the D-A4 pin's name and scope, and the register ceilings from Charge 1's tables, and have a door re-check the re-cut. No sealed byte moves, and nothing of his is resolved.

## Advisory
- **A1. The meta-suite can be fooled the same way.**
  - A runtime skip, a run-time expected failure or an exit rewrite anywhere in shard 2 makes its legs vanish while the gate stays GREEN.
  - Name this in §9 and in the register ceilings, and add it to the bypass door's question 5.
- **A2. The new class breaks its host file's stated law.**
  - The file's docstring says every case "RUNS the real guard as a subprocess" and "Nothing here asserts against a mock" (`test_section22_seal.py:16-21`). The new class drives `main()` in-process under `mock.patch.multiple`.
  - Either the added paragraph must scope those sentences (§3.15), or the drives should run as `python3 -c` subprocesses the way T4 does (`:264-271`).
  - Any founder attribution in the class must cite a committed record (T8c, `:445-471`).
- **A3. D-A2 naming.**
  - Name the eight waived-label legs, and write their docstrings, as waiver-withheld-in-memory drives that prove the oracle's branch, not the waived surface.
  - Do not call it a "lift", given `:152`.
  - A presumed ruling, if logged, records the engineering choice only, never that AC-8 is met for those two rows.
- **A4. Coverage of the aggregate.**
  - σ-drift (dropping `drift_ok and` at `:323`) reddens no leg. One extra drive with the drift guard red would witness `main()`'s aggregation of drift, card and gates.
  - Add "GATE_CHECKS alone emptied reads GREEN from `main()`" (the plan's own §0.5) to the drafted ceilings.
  - Record σ-exit5 as the falsely-reported legs' own σ in W3.
- **A5. D-A4's pin reds on the founder's cure.**
  - Say in F-A1 that his act must be accompanied, in the same landing, by the hand's inversion or removal of the pin.
  - Otherwise take D-A4 (b).
- **A6. Seconds.** The measured 0.155–0.259 s per drive gives about 6–9 s, not "about 5 s". Label the figure as an estimate from those drives.
- **A7. σA's anchor.** Name the exact multi-line anchor `"        else:\n            ok = False\n"` (count 1). The bare `ok = False` occurs six times.
- **A8. CP-1's axis mapping is partial.**
  - Audience (U8 recipients, including the zero-tolerance `u8.over_inclusive`) and degradation are not axes.
  - In the constant's comment and the register ceiling, call the route axis "routing only", and name degradation beside U8.
  - Name the pooling of steps on the abstention axis, or key its pairs by step.
- **A9. W3 holds on today's corpus, not by construction.**
  - I measured 0 of 6 gated cases at risk.
  - Either name the ceiling (a gated card authoring ABSENT or `[]` on a step that never runs), or have `judgments()` put a never-run step off the axis on a gated card.
- **A10. For CP-1b's door.**
  - The line must spell none of the five EXPECTED_MISSING markers, not only `person_implicating`.
  - `judgments()` must be total over the runner's error shape `{"route": "RUNNER_ERROR…", "claims": {}}` (`run_tranche.py:515`), because a raise there ends a paid fire after that case's spend.
- **A11. Loose ends in CP-1's text.**
  - §0.6 misses `test_corpus.py:2889-2891` and `:3039`; neither moves.
  - The ledger's correction of G-A6-a should cite the σ-lang measurement (TheGradingLaw 7/7 green with the language leg removed).
- **A12. W1's fixture question is settled.**
  - §9's open question is answered by Charge 6: the pipeline seals a lowered U1 unchanged. The maker may use `du.emergency_adjacent.01` or any of the 32 subtle-emergency cases.
  - W3's first red is an error, not an assertion; the plan should say so.

## Could not verify
- That `test_suite_integrity` reds on a decorator skip or expected failure planted in a wired module. I read it but did not plant one, because that needs the tree.
- The shard runner's verdict for each shape in Charge 1. That comes from reading `statespec_shards.py:519-535` and the workflow; I did not run the runner.
- For `test_console_notices` in particular, whether `SystemExit(0)` at import would stay GREEN in a local run: by reading plus `partition()` only.
- The OR-1 module's own seconds as a module, CI's time for it, and W1's seconds inside TheStructuralMode.
- CI's exact 3.12 build on Ubuntu. I measured 3.12.14 on macOS.
- What the walled founder-lane text says about "falsely-reported", "empty-command-list" or the matrices' axes. I did not open it.

## Closure
- **Container.** `spine-intake-test-pg-4742` was created twice (the wired rows, then the W1 drive) and removed each time with `-v` (`docker rm -f -v` exit 0; `db_util.stop_db`). `docker ps -a | grep 4742` now finds nothing.
- **Processes.** None of mine is running; the one background job finished with exit 0.
- **Worktree.** `git -C <W2> worktree remove --force <S>/4742/wt` done; `worktree list | grep -c 4742` returns 0.
- **Written.** Only under `<S>/4742/probe/`. Nothing in any worktree, W2 or C.
- **Refusals.** The harness refused nothing.
- **Slip.** One `cd` in a command chain, disclosed in Basis.

REFUSED
