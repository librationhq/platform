*Saved by the orchestrator from investigator 4734 (OR-1 plan v2 and CP-1 errata 1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

INVESTIGATOR 4734 — PLAN A v2 (it replaces Plan A whole), then PLAN B ERRATA 1, then what I could not verify, and my clock. This is returned as text: the harness refuses a sub-agent's report file.

Door 4742's report is a claim, so I re-ran what I rest on with my own fictional modules and probes. Every row of its Tables 1 and 2 reproduces on all three interpreters. I also drove three things the door only read: `test_suite_integrity`, the sealed shard runner, and the reach of each possible wording of the cure. The results widen B1 further:
- An `atexit` exit-status rewrite, or a forged summary followed by `os._exit(0)`, in **any** test module defeats `test_suite_integrity`'s own process, because it imports every module.
- The same two shapes hide a red test in their own shard, in both the local and the CI view.
- The v1 wording of the cure ("at least one test ran and none was skipped") still passes the `atexit` rewrite, both expected-failure shapes, the forged summary and the two-module emptiness.

Where I differ from the door by the bytes: `u8.over_inclusive` sits at `corpus_harness.py:287`, not `:290`. One slip of mine is disclosed in the Basis.

=====================================================================
# PLAN A v2 — OR-1, the oracle meta-suite (ledger row G-A8-a; serves AC-8)
=====================================================================

## Basis
- **Tips.**
  - `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, in my detached worktree `<S>/4734/wt`, re-created for this re-cut and now removed.
  - Records checkout C: the door's report at `exchange/session-prepared-2026-09-25/doors/or1-cp1-instrument-units-PLAN-DOOR-4742/REPORT.md`, read whole.
  - The door's probes and outputs under `<S>/4742/probe/`, read: `exitcodes.py/.out`, `drive_oracle.py/.out`, `wired_rows.py/.out`, `own_sigma.py`, `proto_legs.py`, `sigma_lang.py`, `w1_lowered.py/.out`, `w3_scan.py`, and `mods/`.
- **Effort.** As defined (extra-high); noted as the standing brief asks.
- **What changed from v1.**
  - B1 is cured from my own re-measurement: §0.3, §0.4, F-A1's evidence and every alternative's reach, the D-A4 pin's name and scope, and the drafted register ceilings.
  - The hand's decisions on A1–A7 are folded in.
  - **A2 is taken the subprocess way,** because it measured no larger (§1). The drives run copies of the real oracle bytes as subprocesses and read the process exit status. No mock is used anywhere, and nothing is patched in memory.
  - The interim guard the orchestrator asked for is stated as its own alternative, with its register entry drafted.
- **Measurements.** All mine, under `<S>/4734/probe2/`. Fictional modules only (`mods/`, 16 shapes). Nothing written in any tree; no sealed byte; mutated copies only in `tempfile` directories.
  1. **`drive_all.py`** (output in `drive_all.out`): 15 shapes plus a control, × 3 interpreters, × alone and beside a passing module; raw `unittest`, and through the oracle. That is 87 oracle drives in 19.5 s.
     - The interpreters: 3.14.3 (PATH `python3`); 3.12.14 (`/opt/homebrew/bin/python3.12`, the minor version CI pins at `ai-code-gates.yml:53`); 3.9.6 (`/usr/bin/python3`).
     - "Through the oracle" means the real bytes copied to a temporary directory, with the four lists re-assigned just before `def main() -> int:`, run as a subprocess from the worktree root.
  2. **`integrity_sandbox.py`** (`integrity_sandbox.out`): a copy of the real `test_suite_integrity.py` in a throwaway package, with one planted shape per run.
  3. **`shard_sandbox.py`**: the sealed `evals/statespec_shards.py`, executed and never edited, on scratch roots. A scratch root makes `REAL_SUITE` False, so there is no lock, no sweep and no container. Run in the local view and the CI one-shard view, and with a failing test beside the shape.
  4. **`predicates.py`**: four wordings of a cure, applied as predicates to each shape's real `-v` output on each interpreter.
  5. **`static_guard.py`**: a prototype of the interim static guard.
  6. **`dynamic_half.py`**: each wired module run alone under worker 4734, sequentially. The container `spine-intake-test-pg-4734` was removed (`docker rm -f -v` exit 0; now `docker ps -a | grep -c 4734` → 0).
  7. **`proto_v2.py`**: the v2 drive shape — legs, waiver-withheld drives, list emptying, the drift/Card/gate aggregation made red for real in a sandbox, and eight σ mutants.
  8. **`inplace_empty.py`**: the emptied oracle run in place in a sandbox.
- **Wrong in v1 (my own errors, now cured).**
  - "Fooled in one shape": false.
  - "The zero-test shape is refused by the interpreter on 3.12 and later": true only of a row naming one module.
  - The v1 register ceilings and pin named the runtime skip alone.
  - The in-process design is replaced.
  - "About 5 s" is replaced.
- **A slip in this re-cut, disclosed.** One command piped the CP-1 check through `grep` and read `${PIPESTATUS[0]}`, which zsh does not have, so its exit status was hidden (THE_HANDOFF §3.19). I re-ran it without the pipe: exit 0, recorded in `cp1_checks.out`. No other command chained a pipe before an exit read; no `cd`; no `&`.

## §0 What exists

**0.1 The oracle — `evals/run_evals.py`, read whole; unchanged since v1.**
- **The six GATE_CHECKS** (`:120-147`):
  - `notice-invariants`: `python3 -m unittest packages.spine.tests.test_console_notices` (`:124`)
  - `judgment-invariants`: placeholder (`:125`)
  - `action-plane-typed`: `…test_understand` (`:129`)
  - `policy-floors`: `…test_policy_floors` (`:140`)
  - `pii-lint`: `…test_fictional_register packages.spine.tests.test_pii` (`:145`) — **the one row naming two modules**
  - `exit-drill`: placeholder (`:146`)
- **Waivers** (`:153-184`): `judgment-invariants` and `exit-drill`. The sentence: "A waiver is lifted by wiring the row, never by deleting it" (`:152`).
- **`run_command_list`** (`:262-289`):
  - `subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=1800)` (`:267`), with no `cwd` and no `env`;
  - absent command → `ok = False` (`:276`), not counted as executed;
  - timeout → `ok = False` (`:279-280`);
  - exit 0 → "✓ pass" (`:282-283`); any other exit → `ok = False`, "✗ FAIL (exit N)" (`:284-288`);
  - **only `returncode` is read.**
- **`main`** (`:306-329`):
  - drift guard (`:308`, `:232-259`) and Card guard (`:309`);
  - GATES (`:310`), with `executed` counting GATES only;
  - waived labels print "⊘" and are held back (`:316-318`);
  - the verdict `ok = drift_ok and card_ok and gates_ok and checks_ok and cases_ok` (`:323`);
  - the unwired guard (`:324-327`);
  - "== RESULT: …" and exit 0 or 1 (`:328-329`, `:331-332`).

**0.2 The drive seam, as measured.**
- The real file is read and written as a copy into a `TemporaryDirectory`. The block
  `GATES = …\nGATE_CHECKS = …\nGATE_CHECK_WAIVERS = …\nCASES = []\n\n`
  is inserted before `def main() -> int:`; that anchor has count 1, asserted.
- The copy runs as `[sys.executable, <copy>]` with `cwd` = the repository root. Its drift and Card guards compare the real tree files to the real canon, and pass, because the copy lives outside the tree.
- The oracle's children inherit the copy's environment (`:267` passes none). A drive can therefore set `PYTHONPATH` to its temporary directory for fictional modules.
- The labels and waivers are read from the sealed file with `ast.literal_eval`; the file is never imported. Per drive: 0.138–0.214 s, mean 0.177 s, over 16 leg drives (`proto_v2.py`).

**0.3 Measured tables.**

**Table A — raw `unittest` exit and summary per shape** (`drive_all.out`). "Beside" means `-m unittest s_good <shape>`, the shape of the `pii-lint` row.

| shape | 3.14.3 alone | 3.12.14 alone | 3.9.6 alone | beside a passing module (3.14.3 = 3.12.14 = 3.9.6) |
|---|---|---|---|---|
| skip raised in `setUpClass` | 0, `Ran 0 · OK (skipped=1)` | 0 | 0 | 0, `Ran 1 · OK (skipped=1)` |
| skip raised in `setUpModule` | 0 | 0 | 0 | 0 |
| `self.skipTest` in a body | 0, `Ran 1 · OK (skipped=1)` | 0 | 0 | 0 |
| skip raised through a helper module | 0 | 0 | 0 | 0 |
| `@unittest.skip` decorator | 0 | 0 | 0 | 0 (3.14.3 only) |
| `@expectedFailure` on a failing test | 0, `OK (expected failures=1)` | 0 | 0 | 0 |
| expected failure set at run time in `setUpClass` | 0, `OK (expected failures=1)` | 0 | 0 | 0 |
| `atexit.register(os._exit, 0)`, failing test | **0**, `Ran 1 · FAILED (failures=1)` | 0 | 0 | 0 |
| a forged summary, then `os._exit(0)` at import | 0, prints `Ran 5 · OK` | 0 | 0 | 0, prints `Ran 5 · OK` |
| `raise SystemExit(0)` at import | 0, no output | 0 | 0 | 0, no `Ran` line |
| `os._exit(0)` inside a test | 0, no `Ran` line | 0 | 0 | 0 |
| gutted (no test defined) | **5**, `NO TESTS RAN` | **5** | **0**, `OK` | **0**, `Ran 1 · OK` |
| `load_tests` returns an empty suite | **5** | **5** | **0** | **0** |
| control: `sys.exit(0)` inside a test body | 1, `FAILED (errors=1)` | 1 | 1 | 1 |
| control: unguarded `unittest.main(exit=False)` | 1 | 1 | 1 | 1 |

The decorator skip was added after `drive_all.py` ran. It was driven through `predicates.py` on all three interpreters, and through the shard runner and the integrity sandbox.

**Table B — through the oracle.** A copy of the real bytes, run under the same interpreter as the row; the real waivers in force; the shape at `notice-invariants` when alone, at `pii-lint` when beside.
- **Every shape whose raw exit is 0 reads "✓ pass" and "== RESULT: GREEN ✅ ==", oracle exit 0, on all three interpreters, alone and beside.**
- A gutted or `load_tests`-empty module **alone** reads "✗ FAIL (exit 5)" and RED on 3.14.3 and 3.12.14, and "✓ pass" GREEN on 3.9.6.
- **Beside** a passing module it reads GREEN on all three.
- The two controls read "✗ FAIL (exit 1)" RED everywhere.

**Table C — what `test_suite_integrity` refuses.**
- Driven: a copy of the real file in a throwaway package with one planted module (`integrity_sandbox.out`).
- Baseline: `test_this_guard_can_actually_SEE_the_suite` fails in every sandbox, including the control's, because it expects the real suite. It is subtracted below.

| planted shape | refused by | the integrity process itself |
|---|---|---|
| `@unittest.skip` | `test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL` | exit 1 |
| `@expectedFailure` | the same | exit 1 |
| `load_tests` returns an empty suite | `test_every_DEFINED_test_is_actually_COLLECTED` | exit 1 |
| `SystemExit(0)` at import | ERROR in both import-driven methods | exit 1 |
| runtime skips (class, module, body, helper), run-time expected failure, gutted, `os._exit` inside a test, `sys.exit` in a body, `main(exit=False)` | nothing | exit 1, on the baseline only |
| `atexit` rewrite | nothing — **its import rewrites this process's exit** | **exit 0 over "FAILED"** |
| forged summary + `os._exit(0)` at import | nothing — **this process dies at import** | **exit 0, prints "OK"** |

**Table D — the sealed shard runner, driven on scratch roots** (`shard_sandbox.py`).
- Layout: `test_a_<first>`, `test_b_good`, `test_c_<shape>`, `test_d_good`; `SPINE_SHARDS=2` deals shard 1 = [a, c] and shard 2 = [b, d].
- "Local" = both shards. "CI" = `SPINE_SHARD_INDEX=1` only, one job's view (`ai-code-gates.yml:106-108`).

| shape in shard 1 | a = passing: local / CI | a = a FAILING test (does the shape hide it?): local / CI |
|---|---|---|
| control (`s_good`) | GREEN / GREEN | RED / RED |
| runtime skips, all four forms, and the decorator skip | GREEN / GREEN | RED / RED |
| both expected-failure shapes | GREEN / GREEN | RED / RED |
| gutted; `load_tests`-empty | GREEN / GREEN | RED / RED |
| **`atexit` rewrite** | GREEN / GREEN | **GREEN / GREEN** (hides the red) |
| **forged summary + `os._exit(0)`** | GREEN (7 tests counted) / GREEN (5) | **GREEN / GREEN** (hides the red) |
| `SystemExit(0)` at import | GREEN / **RED** (0 tests) | **GREEN** / RED |
| `os._exit(0)` in a test | GREEN / **RED** (0 tests) | **GREEN** / RED |
| controls (`sys.exit` in a body; `main(exit=False)`) | RED / RED | RED / RED |

Why, by reading `statespec_shards.py`: it judges a shard by `returncode == 0` (`:522`) and the run by `total_tests > 0` (`:535`), with `total_tests` summed from `Ran N` lines (`:158`, `:521`).

**Table E — is any wired row fooled today?** No. Re-measured with `dynamic_half.py`:

| module | Ran | result | skip / xfail words | seconds |
|---|---|---|---|---|
| `test_console_notices` | 12 | OK | 0 | 16.8 |
| `test_understand` | 42 | OK | 0 | 15.8 |
| `test_policy_floors` | 5 | OK | 0 | 16.2 |
| `test_fictional_register` | 13 | OK | 0 | 11.3 |
| `test_pii` | 14 | OK | 0 | 16.6 |

Total 76.8 s. The static prototype finds no fooling token in these five modules, nor in their direct `packages.spine.tests` helpers (`db_util.py`, `sqltext.py`). **The hole is latent, and wide.**

**0.4 "Falsely-reported", and what fools the oracle today.**
- **Definition, unchanged:** a gate check reported as passed whose assertions did not execute, or did not pass. Sources: `MERGED_FLOORS_PROPOSAL.md:60`, `GROUNDWORK.md:288-294` ("actually EXECUTED"), `GROUNDWORK_VERIFICATION.md:106-107`.
- **The row reading** (Table B; all three interpreters unless marked). At least thirteen measured shapes read "✓ pass" and GREEN at the row:
  1. skip raised in `setUpClass`;
  2. skip raised in `setUpModule`;
  3. `skipTest` in a body;
  4. skip raised through a helper;
  5. the decorator skip;
  6. the decorator expected failure;
  7. the run-time expected failure;
  8. the `atexit` exit-status rewrite over a FAILED run;
  9. a forged summary, then `os._exit(0)`;
  10. `SystemExit(0)` at import;
  11. `os._exit(0)` in a test;
  12. a gutted or `load_tests`-empty module beside a passing one, on the two-module `pii-lint` row;
  13. a gutted or `load_tests`-empty module alone, on 3.9.6 only.
- **The whole oracle — composed by reading from the three driven layers (Tables B, C, D); not a planted run of the full oracle in the tree:**
  - **GREEN through every layer:**
    - the four runtime-skip forms;
    - the run-time expected failure;
    - the `atexit` rewrite;
    - the forged summary;
    - the two-module emptiness with a gutted module;
    - a gutted module alone on 3.9.6.
  - **GREEN locally, RED in CI:** `os._exit(0)` in a test (a job whose shard prints no `Ran` line counts 0).
  - **RED at the aggregate through `test_suite_integrity`:**
    - the decorator skip and decorator expected failure;
    - `SystemExit(0)` at import;
    - `load_tests`-empty, alone or beside.
    - Each of these rows still reads "✓ pass".
  - **RED at the row:** a gutted or `load_tests`-empty module alone, on 3.12 or later.
- **Wider than any row.**
  - An `atexit` rewrite or a forged summary in **any** test module is imported by `test_suite_integrity`, which imports every module. It turns that guard's own process exit to 0, measured in Table C, and so hides shard 4, where the guard runs (`partition()`, measured).
  - Inside its own shard, it hides any red test, measured in Table D.
- **"Can the oracle be fooled today?"** Yes, in the shapes above. It is latent (Table E). Per the brief it is a P1 finding for the founder, on his sealed file: **F-A1**. Nothing of his is resolved here.

**0.5 The empty-list mutation (measured with `proto_v2.py` and `inplace_empty.py`).**
- A copy with all lists empty → exit 1, "✗ ORACLE UNWIRED".
- GATES alone empty → exit 1, "ORACLE UNWIRED" (`executed` counts GATES only).
- **GATE_CHECKS alone empty → exit 0, GREEN** from the copy — a ceiling.
- **In place:** a sandbox with copies of the canon and the five §22 block files, where `evals/run_evals.py` has GATES and GATE_CHECKS emptied, run as `python3 evals/run_evals.py`:
  - exit 1, with "• drift: ✗ evals/run_evals.py diverged — edit the embedded block in 3_Engineering.md, then re-materialize" and "✗ ORACLE UNWIRED";
  - with GATE_CHECKS alone emptied and GATES stubbed → exit 1 through the drift guard.
- So the real file cannot be emptied without RED.

**0.6 What is witnessed today.**
- T4 (the drift and Card guards green, `test_section22_seal.py:247-285`).
- T7 (`:338-365`) and T8/T8b (`:368-443`), which call `run_command_list` in-process.
- `test_suite_integrity` (Table C).
- **Not witnessed:**
  - any leg at the aggregate;
  - nonzero;
  - falsely-reported;
  - per-row execution;
  - the unwired guard;
  - the drift, Card and gate refusals through `main()`;
  - every Table B fooling shape;
  - the timeout branch.

**0.7 Copies as subjects are lawful.**
- `check_pins.py` seals the canon's §22 blocks (`:85-91`, `:164`, `:239-267`), and the drift guard compares the tree's own paths (`:232-259`).
- Precedents: T7 (`:348-365`) and `_Sandbox` (`:95-152`).
- Doctrine: "no σ touches a sealed path even uncommitted" (`TESTING_DOCTRINE.md:77`).
- v2 runs only copies: in `TemporaryDirectory`, never in the tree, never imported into the test process.

**0.8 No store.** N/A.

## §1 The design

**Home.** A class `OracleMetaSuite` in `packages/spine/tests/test_section22_seal.py` (D-A1). It sits in shard 2 of 6 (measured); no module moves; the map is unchanged.

**The drive shape (A2, taken the subprocess way — why):**
- **Measured no larger:** 0.138–0.214 s per drive, against the door's in-process 0.155–0.259 s, and about the same few lines of helper.
- **It reads the process exit status the gate reads,** not `main()`'s return value. The `sys.exit(main())` path (`:331-332`) is exercised.
- **No mock and no in-memory patch anywhere.** The drift, Card and gate refusals are made real, in a sandbox.
- **No module object is shared** with T7/T8's `run_evals`.

**Helpers:**
- `_real()` — `GATE_CHECKS` and `GATE_CHECK_WAIVERS` by `ast.literal_eval` from the sealed file.
- `_oracle(tmp, rows, waivers, gates, sigma=None, cwd=ROOT, env=None)`:
  - writes the copy, with an optional σ replacement (count asserted 1) and the inserted list block;
  - runs `[sys.executable, copy]` with `timeout=120`;
  - returns `(exit, stdout)`.
- `_row(out, label)` — the line after `• gate-check: {label:<22} $ `.

**Stubs** — the literal `python3`, as the real rows use (D-A6), and `shlex.quote`d:
- PASS / NONZERO: `python3 -c 'import pathlib,sys; pathlib.Path(sys.argv[1]).touch(); raise SystemExit(<0|1>)' <tmp>/ran-<label>`.
- ABSENT: `libration-no-such-command-9d3f1a`.
- FALSELY: `python3 -m unittest discover -s <tmp>/gut-<label> -t <same> -p gutted_row.py`, whose module touches the mark at import and defines no test.

**The recursion guard — a refusal, checked before every drive.**
- Every command is one of those shapes, or a `python3 -m unittest …` over modules the test itself wrote into its temporary directory (pin drives), and every path lies under that directory.
- Reason: a real gate-check module run inside a shard inherits `SPINE_TEST_WORKER`, and `start_db()` opens with `docker rm -f -v` on that same name (`db_util.py:24-25`, `:49`, `:52-53`). A real `spine-statespec` row would re-enter the suite.

**The 24 legs** — literal one-line methods (`test_suite_integrity.py:15-24` discloses that runtime-bound methods are invisible).
- **Wired labels:**
  - `test_<label>_PASSES_and_is_EXECUTED` — exit 0, "✓ pass", mark present;
  - `…_ABSENT_reds_the_aggregate` — exit 1, "✗ command not found — a missing gate is a FAILURE, not a skip: libration-no-such-command-9d3f1a";
  - `…_NONZERO_reds_the_aggregate` — exit 1, "✗ FAIL (exit 1)", mark present;
  - `…_FALSELY_REPORTED_zero_test_module_reds_the_aggregate` — exit 1, "✗ FAIL (exit 5)", mark present.
- **The two waived labels (A3), eight legs:** `test_<label>_WAIVER_WITHHELD_<PASSES|ABSENT|NONZERO|FALSELY_REPORTED>_proves_the_branch`.
  - Docstring: a waiver-withheld drive; it proves the oracle's generic branch under this label; it proves nothing about the waived surface, which does not exist.
  - Each test first drives the real waivers: exit 0, the "⊘" line printed, the mark absent — the waiver excuses exactly this row.
  - It then drives a copy whose `GATE_CHECK_WAIVERS` omits the label, and asserts as for a wired row.
  - The sealed dict is never touched. The word "lift" is not used (`:152`).
  - Measured: every predicted line, exit and mark held (`proto_v2.py`).

**`test_the_EMPTY_COMMAND_LIST_mutation_is_RED`** — two drives:
1. The copy with all lists empty, run from the root → exit 1, "✗ ORACLE UNWIRED". The unwired guard alone; drift is green.
2. In place, in a sandbox → exit 1 with both the drift line and "ORACLE UNWIRED".

**`test_the_AGGREGATE_reads_DRIFT_CARD_and_GATES`** (A4) — four drives:
- a clean sandbox → exit 0 (the control);
- `loop.sh` diverged in the sandbox → exit 1, "• drift: ✗ loop.sh diverged";
- the sandbox canon's Card block altered → exit 1, "• card:  ✗ TAMPERED";
- the meta-gate stub exits 1 → exit 1.

**`test_EVERY_SIGMA_flips_the_leg_it_guards`** (can-it-fail controls, PR-17) — one method, eight subTests, each on a copy. Every flip below was measured:

| σ | anchor, count 1 | drive | base → mutant |
|---|---|---|---|
| σA | `"        else:\n            ok = False\n"` → `"        else:\n"` (A7; a bare `ok = False` occurs six times) | NONZERO leg | 1 → 0 |
| σD | `" and checks_ok"` → `""` | ABSENT leg | 1 → 0 |
| σB | `"    if executed == 0 and not CASES:\n"` → `"    if False:\n"` | all-empty lists | 1 → 0 |
| σC | `"if row[0] not in GATE_CHECK_WAIVERS]"` → `"if row[0] in GATE_CHECK_WAIVERS]"` | a PASSES leg | mark present → absent, no row line |
| σ-exit5 (A4: the falsely-reported legs' own σ) | `"        if r.returncode == 0:\n"` → `"        if r.returncode in (0, 5):\n"` | FALSELY leg | 1 → 0, "✓ pass" |
| σ-drift | `"ok = drift_ok and card_ok"` → `"ok = card_ok"` | drift-red sandbox | 1 → 0 |
| σ-card | `"drift_ok and card_ok and gates_ok"` → `"drift_ok and gates_ok"` | Card-red sandbox | 1 → 0 |
| σ-gates | `"card_ok and gates_ok and checks_ok"` → `"card_ok and checks_ok"` | gate-red | 1 → 0 |

The absent branch's row-level σ (`:276`) remains T7's.

**The D-A4 pin (first recommendation).** `test_DISCLOSED_the_oracle_reads_FOOLING_SHAPES_as_PASSED_until_the_founder_rules_F_A1`.
- **Drives:** thirteen fictional modules through a copy, with the real waivers, `env` `PYTHONPATH` set to the temporary directory.
  - At `notice-invariants`: the eleven single-module fooling shapes of 0.4, items 1–11.
  - At `pii-lint`: a gutted and a `load_tests`-empty module, each beside a passing one.
  - Each asserts exit 0 and "✓ pass" — the hole as it stands.
- **Scope, in its docstring:** the row's reading only. The rest of the aggregate catches the decorator skip and decorator expected failure, `SystemExit(0)` at import and `load_tests`-empty (Table C). CI's per-job count catches `os._exit(0)` in a test and `SystemExit(0)` at import (Table D). Nothing catches the rest.
- **It reds on good news.** Per A5, his cure of the sealed oracle must land together with the hand's inversion or removal of this pin, in the same landing.

**Failures:**
- The oracle file is missing → the copy step fails loudly.
- An anchor moves on a re-seal → that subTest fails with "anchor not found", which forces re-verification.
- A label is renamed → its legs fail on `assertIn`.
- A stub cannot hang; each drive has `timeout=120`, and the oracle's own 1,800 s cap stands.
- Everything is per-test and temporary; no container, port or clock.
- An interrupted run → `TemporaryDirectory` cleanup.

**Count:** 12 + 24 + 1 + 1 + 1 + 1 (pin) = **40** tests; 39 without the pin.

## §2 What the machine may not do
- It never writes or re-seals `evals/run_evals.py`, `check_pins.py` or `3_Engineering.md`, and never places a copy in the tree.
- It never runs a real GATES or GATE_CHECKS command.
- It never imports the oracle into the test process for these drives, and never mocks or patches it.
- It never touches the real waiver dict, and never claims a waived surface is proven or that AC-8 is met.
- It never skips or marks a test as an expected failure.
- It never cures the hole. That is his (F-A1).

## §3 What a person sees
- **The maintainer:** failures in `spine-statespec`'s failing-shard tail (`statespec_shards.py:526-528`). The oracle's output is unchanged.
- **The founder:** F-A1 with Tables A–E, the register entry and his digest.
- No member, operator or recipient surface; no seated word; no design door.
- Any founder attribution in the class cites a committed record — the floor, `MERGED_FLOORS_PROPOSAL.md:60`, and the waiver strings as the sealed file holds them. There is no quotation beyond those (T8c, `:445-471`).

## §4 The paths
**The maker's one file:** `packages/spine/tests/test_section22_seal.py` — the class, plus **one dated paragraph appended to the module docstring (A2)**:
- It scopes `:16-21`: "RUNS the real guard as a subprocess" is literally true of T0–T5 and T4. T7, T8 and T8b call the oracle's `run_command_list` in-process on modules loaded by path. The extraction test, T8c and T9 read files. "Nothing here asserts against a mock" is true of every test in the file.
- It says that `OracleMetaSuite` runs copies of the real oracle bytes as subprocesses in temporary directories, with its lists re-assigned in the copy, and reads the process exit status and printed words.
- The two sentences themselves stay unedited.

**Also:** no migration; no map change.

**Incumbent instruments:**
- `test_suite_integrity`: collected; no skip or expected failure; no database.
- T8: its six labels and exact waived set are untouched.
- `check_pins` and the seal: read only.
- The drift guard: driven only in a sandbox.
- `test_capability_ledger` (bound, unchanged): the hand moves G-A8-a at landing.
- **Not met:** `test_migrations`, `test_tenant_coherence`, `test_rls_probe`, `test_access_matrix`, `test_console_lexicon`/DESIGN §11, `test_human_act_actor`, `test_notice_templates`, `test_statespec`, `test_living_loop`, `db/apply_harness.py`, `test_archmap`.
- No bound file and no sealed path. Canon: none.
- An instrument addition under rulings 64 and 89.

**Drafted register entry:**
> ## NN · <date> — a new instrument: the oracle meta-suite over `evals/run_evals.py` — AC-8's six checks × four legs, the empty-command-list mutation, the aggregate's drift/Card/gate reading, eight can-it-fail σ drives and a disclosure pin (ledger row G-A8-a; rulings 64 and 89)
> - **What changed:** `packages/spine/tests/test_section22_seal.py` gains `OracleMetaSuite` (28 tests; one more with the pin) and one dated docstring paragraph scoping `:16-21`; T0–T9 unchanged. The oracle is never edited or imported for these drives: its bytes are copied into a `TemporaryDirectory`, its four lists re-assigned in the copy, the copy run as a subprocess; no real gate command runs (the helper refuses one first).
> - **Why:** `exchange/MERGED_FLOORS_PROPOSAL.md:60`.
> - **Commits / doors:** maker <id>; ordinary door <id>; bypass door <id>, charged only with "enumerate every check before and after; does any weaken, skip or acquire a bypass?"
> - **Disclosed ceilings:** (1) the oracle reads only the exit status: at least eleven single-module shapes and the two-module emptiness read "✓ pass" and GREEN at the row on 3.14.3, 3.12.14 and 3.9.6 (runtime skips in `setUpClass`, `setUpModule`, a body or a helper; decorator skip and expected failure; run-time expected failure; an `atexit` exit rewrite over FAILED; a forged summary with `os._exit(0)`; `SystemExit(0)` at import; `os._exit(0)` in a test; a gutted or `load_tests`-empty module beside a passing one), and on 3.9.6 a gutted module alone — the founder's F-A1, pinned by the disclosure test; (2) the falsely-reported legs drive only a one-module zero-test shape, refused by `unittest`'s exit 5 on Python ≥ 3.12, not by the oracle; (3) GATE_CHECKS alone emptied reads GREEN from `main()` (refused in the file only by the drift guard, the seal and T8's pin); (4) the two waived labels' legs are waiver-withheld drives that prove the oracle's branch, never the waived surface; (5) the timeout branch (`:279-280`) is not driven; (6) **the meta-suite itself can be fooled by the same shapes:** a runtime skip or run-time expected failure in its own class hides its legs; an `atexit` rewrite or forged summary in any module of its shard (shard 2) hides a red in both the local and the CI view; `os._exit(0)` or `SystemExit(0)` at import there hides it locally; and because `test_suite_integrity` imports every module, an `atexit` rewrite or forged summary anywhere silences shard 4 as well (all measured on scratch roots).
> - **Revert:** `git revert` of the landed commits; removes the class and the paragraph only.
> - **Digest:** the next digest after the landing.

## §5 The witnesses
There is no route or beat. The gate at landing runs this class inside `spine-statespec`.

| # | Witness | Failure mode | Driven by | σ |
|---|---|---|---|---|
| W1 | the 24 legs | a check absent, failing or executing nothing reads green; a wired row does not run | stubs, copies | σA, σD, σC, σ-exit5 |
| W2 | the empty-list mutation | a harness with its command lists emptied reads green | a copy; the in-place sandbox | σB |
| W3 | the aggregation drive | a red drift, Card or gate guard does not red the aggregate | clean, drift-red, Card-red and gate-red drives | σ-drift, σ-card, σ-gates |
| W4 | the σ table | a leg that passes whatever the oracle does | the eight mutants above | — |
| W5 | the pin | the hole goes unannounced | the thirteen fooling-shape drives | reds when his cure lands |

- **Seconds — an estimate from the measured per-drive times, not a module measurement (A6).**
  - The design makes 59 drives: 16 wired legs, 16 in the waived legs, 2 empty-list, 4 aggregate, 8 σ and 13 pin.
  - At the measured 0.138–0.214 s per drive (mean 0.177 s) that is **about 8–13 s (≈10.4 s at the mean)**, with no container.
  - Shard 2's local wall at `1be34465` was 733.9 s (program Part D; the program's measurement, not mine).

## §6 Decisions for the orchestrator
- **D-A1:** placement in `test_section22_seal.py` (first) or a new module (second: shard 5, 65 modules re-dealt, map regenerated).
- **D-A2:** the waiver-withheld drives as designed (first), or the in-force excusal only (second). A presumed ruling, if logged under ruling 33, records the engineering choice only — never that AC-8 is met for those rows.
- **D-A3:** the eight σ as one committed method (first), or kept in evidence only (second).
- **D-A4:** the pin (first, with A5's same-landing condition), or register and ledger only (second).
- **D-A5:** both halves of W2 (first).
- **D-A6:** the literal `python3` (first).
- **D-A7:** the timeout branch not driven (first).
- **D-A8 (new):** subprocess copies (first, measured no larger), or in-process (second; then the §4 paragraph must also say "in-process").
- **D-A9 (new):** land the interim static guard, OR-1i, now as the hand's instrument addition (first), or wait for his ruling (second). See F-A1 alternative 4.

## §7 Forks for the founder

**F-A1 — the oracle's gate checks can be reported as passed without their assertions executing or passing (P1, latent, his sealed file).**

- **The floor:** `MERGED_FLOORS_PROPOSAL.md:60` "(6 GATE_CHECKS × 4: passes / absent / nonzero / falsely-reported) … every meta-test's red case must make the aggregate red"; `GROUNDWORK.md:288-294` "actually EXECUTED".
- **Evidence:** Tables A–E and §0.4, all driven. Latent today: Table E, and the static scan finds no token.
- **The alternatives, with measured reach.** The wordings were applied as predicates to each shape's real `-v` output on all three interpreters. These are predicates, not an edit of his file.

**(1) He cures the sealed oracle's gate-check reading, at his slot (ruling 103).** Three wordings measured:
- **P1 — "at least one test ran and none was skipped"** (v1's words):
  - closes the four runtime-skip forms, the decorator skip, `SystemExit(0)` at import, `os._exit(0)` in a test, and a gutted or `load_tests`-empty module alone;
  - **does not close** the `atexit` rewrite, either expected-failure shape, the forged summary, or the two-module emptiness.
- **P2 — P1 plus a final line of exactly `OK`:** additionally closes the `atexit` rewrite and both expected-failure shapes. Still open: the forged summary and the two-module emptiness.
- **P3 — P2 plus every module the row names having at least one test in the `-v` lines:**
  - additionally closes the two-module emptiness and the naive forged summary;
  - it needs `-v` in the rows (the sealed GATE_CHECKS strings), or per-module runs;
  - its ceilings: a module that forges `-v` lines as well; a named module whose only test asserts nothing.
- **A5:** his landing is accompanied, in the same landing, by the hand's inversion or removal of the D-A4 pin.

**(2) He rules that falsely-reported means the one-module zero-test shape, and accepts the rest as named ceilings.**
- Its premise holds only for one-module rows on 3.12 or later.
- On `pii-lint` the emptiness reads GREEN on all three interpreters.
- It closes nothing; it accepts every row of §0.4.

**(3) The dynamic interim — the hand's, no sealed byte.**
- A test that runs each module a wired row names, alone, and requires `Ran N` with N > 0, a final `OK`, and no skip or expected-failure words.
- **Reach:** everything P3 closes, including shapes reached through helpers or product code. Ceilings: a module's own forgery; trivial tests.
- **Cost, measured:** 76.8 s sequentially — four containers, since four of the five modules call `start_db`.
- **Hazard:** inside a shard it needs a worker id no shard uses (`db_util.py:24-25`, `:52-53`), and it duplicates executions GATE_CHECKS already makes, six times in CI.
- **Not recommended.**

**(4) The static interim — the hand's, no sealed byte (OR-1i).**
- **What it is:** a test that reads the unwaived rows from the sealed file with `ast` (never importing it). For every module a row names, and every direct `packages.spine.tests` import of that module, it refuses by AST:
  - a named module with no `def test*` in a top-level class;
  - a module-level `load_tests`;
  - any Name or Attribute `SkipTest`, `skipTest`, `SystemExit`, `_exit`, `exit`, `quit`, `atexit`, `expectedFailure`, `skip`, `skipIf`, `skipUnless`, `__unittest_expecting_failure__`, `__unittest_skip__`;
  - an import of `atexit`;
  - a string constant equal to one of those attribute names.
- **Measured reach (`static_guard.py`):**
  - It refuses 12 of the 13 fooling or empty shapes when they are written in a named module: all runtime skips except the helper form; the decorator skip; both expected-failure shapes; the `atexit` rewrite; the forged summary; `SystemExit(0)`; `os._exit(0)`; the gutted and `load_tests`-empty modules, **including beside a passing one, since each named module is scanned alone**.
  - It also refuses the harmless `sys.exit` in a body.
  - **It misses a skip reached through a helper it does not follow**, measured with a top-level import. A helper imported as `packages.spine.tests.*` is scanned.
- **Ceilings:**
  - computed names (`getattr(unittest, "Skip" + "Test")`), `exec`, deeper helpers and product code;
  - a body that asserts nothing;
  - the waived rows until they are wired;
  - A1's shard-level masking. A package-wide `_exit` ban would not land: `test_governed_handoff_races.py:167`, `:320`, `:382-388` use `os._exit` deliberately (shard 1).
- **Landing:** it lands green. Measured: 0 findings in the five wired modules and their helpers; 0 in `test_section22_seal.py`, so it may also scan the meta-suite's own host, as long as OR-1 writes its shapes as string literals.
- **Cost:** a 0.052 s scan, measured.
- **Home:** a method in `packages/spine/tests/test_suite_integrity.py`, shard 4 (measured with `partition()`; no re-deal, no map change), beside that file's skip guard.

- **Tradeoff:** (1) with P3 closes the most, where the verdict is made, but moves a sealed block, the seal, and the row strings. (4) is immediate and cheap, but partial. (3) is complete but costly and hazardous. (2) closes nothing.
- **Recommendation:**
  - First: (1) with P3's requirements, and the hand lands (4) now as the interim.
  - Second: (4) alone as the standing guard, with (2)'s ceilings named in his words.
- **Buildable without him:** OR-1 whole, the pin included, and OR-1i.

**OR-1i's drafted register entry:**
> ## NN · <date> — a new instrument: the wired gate-check modules may not carry a shape that reports a run as passed without its assertions executing (interim, pending the founder's F-A1; rulings 64 and 89)
> - **What changed:** `packages/spine/tests/test_suite_integrity.py` gains one test, plus its can-it-fail control (each refused shape planted in memory, never in the tree; PR-17). It reads the unwaived GATE_CHECKS rows from `evals/run_evals.py` with `ast.literal_eval` (the sealed file is never imported or edited), and refuses by AST, in every module those rows name and those modules' direct `packages.spine.tests` imports: a named module with no test method; `load_tests`; the names and attributes `SkipTest`, `skipTest`, `SystemExit`, `_exit`, `exit`, `quit`, `atexit`, `expectedFailure`, `skip`, `skipIf`, `skipUnless`, `__unittest_expecting_failure__`, `__unittest_skip__`; an `atexit` import; a string constant naming a skip or expected-failure attribute.
> - **Why:** the founder's F-A1: the oracle reads only the exit status (`run_evals.py:282`), and thirteen measured shapes read "✓ pass".
> - **Doors:** ordinary door <id>; bypass door <id> (the bypass question).
> - **Disclosed ceilings:** static only — computed names, `exec`, deeper helpers, product code, a body that asserts nothing, forged output that avoids the listed names, the waived rows, and shard-level masking by modules outside the named set are not seen; it over-refuses `sys.exit` in a test body, which `unittest` itself reports as an error. It closes nothing in the oracle; the founder's cure does.
> - **Revert:** `git revert` of the landed commits. **Digest:** the next digest.

## §8 The cut
- **OR-1:** one maker, file `test_section22_seal.py`; an ordinary door, then a bypass door.
- **The bypass door is asked:**
  1. Can any drive run a real gate command?
  2. Does any copy persist, or land in the tree?
  3. Are T0–T9 unchanged by `git diff`?
  4. Is any leg vacuous? Check W4.
  5. **Can the meta-suite itself be fooled by these shapes anywhere in its shard (A1)?** It can; the door judges whether the ceiling is disclosed truly.
  6. Does the pin announce the hole or mask it?
- **OR-1i:** one maker, file `test_suite_integrity.py`; its own two doors. It runs beside OR-1. No file is shared.
- The register and the ledger are the hand's, one landing at a time. G-A8-a goes RED → AMBER, never GREEN, while F-A1 is open.
- **Done, as evidence:**
  - `python3 -m unittest packages.spine.tests.test_section22_seal` → `Ran 40 tests` (39 without the pin) … `OK`.
  - `python3 -m unittest packages.spine.tests.test_suite_integrity` → `OK` (plus OR-1i's test).
  - `git diff --stat main -- evals/ 3_Engineering.md` → empty.
  - `python3 evals/check_pins.py` → "• §22 seal: ✓ intact (5 blocks)".
  - The full oracle at landing (the hand's) → GREEN.

## §9 What I could not establish
- **The whole-oracle verdict per shape in the real tree.** Composed from three driven layers; no module was planted in the tree.
- CI's Ubuntu 3.12 build (I measured 3.12.14 on macOS).
- The module's own seconds, and CI's time for it (estimate only).
- P1–P3 are measured as predicates on real outputs, not as an implementation in his file.
- OR-1i's false-positive rate on future modules.
- The walled founder-lane meaning of "falsely-reported" and "empty-command-list" (not opened).
- **A1 stays a named ceiling.** No design here guards the meta-suite's own shard against an `atexit` rewrite or a forged summary.

## Closure
- Worktree `<S>/4734/wt` removed (`worktree list | grep -c 4734` → 0).
- Container `spine-intake-test-pg-4734` created by `dynamic_half.py` and `cp1_checks.py`, and removed each time (`docker ps -a | grep -c 4734` → 0).
- Written only under `<S>/4734/probe2/`.
- Nothing was refused by the harness.

=====================================================================
# PLAN B ERRATA 1 — CP-1 (it governs where it differs from Plan B)
=====================================================================

**Re-measured by me** (`<S>/4734/probe2/cp1_checks.py`, output in `cp1_checks.out`, exit 0, container 4734 removed):
- With the language loop's iterable emptied in a temporary copy loaded under a private name, TheGradingLaw runs **7 tests, 0 failures, 0 errors** at base and under σ. `grade()` on {ar 5, en 40, es 30, zh 30} flips from fail to pass.
- `person_implicating(None, None)` → `None`.
- **W1's fixture:** `du.emergency_adjacent.01` is one of 32 countable subtle-emergency cases authoring `emergency_like` true. Through the real `run_pipeline`, with U1 lowered, the sealed claim reads `emergency_like: False`. Route is `continue`, which is the case's own. `disagreements` = `['du.emergency_adjacent.01: u1.emergency_like']`.
- All three agree with door 4742.

**E1 — the axes (A8).**
- `CONFUSION_AXES = ("emergency", "person_implicating", "route", *(f"abstention.{s}" for s in STEPS))`: 11 axes.
- **The abstention pairs are keyed by step.** Why: pooling would put a U1 abstention and a U7 abstention in one cell, while the zero-tolerance `u7.invalid_or_abstain` is one step's stratum (`corpus_harness.py:286`). The code is no larger: the pair is written under `f"abstention.{step}"`.
- **The constant's comment and the register ceiling say:**
  - `route` is **routing only** (continue / triage_review);
  - not axes: degradation (`out["degraded"]`), U8's recipients and affected groups — including the zero-tolerance wrong-recipient class `u8.over_inclusive` (`:287`; the door's `:290` does not match) — and U4's urgency band.

**E2 — W3 by construction (A9).** Two conditions in `judgments()`:
1. The emergency axis is present only if `_authored(case, "u1", "emergency_like")` is a bool **and** `"u1"` is not in `expect["abstained"]`. This excludes an edge the door did not name: a case that declares U1 abstained yet authors its fields.
2. A step absent from `out["claims"]` — never run — is on no abstention axis.

- **Proof, by reading `disagreements`:**
  - a declared step that ran must be `Abstained`, or a finding is raised (`:2159-2173`);
  - an undeclared authored step that ran must not be `Abstained` (`:2250-2258`);
  - `route` is compared directly (`:2150`);
  - TRV-1 uses the same call (`:2216-2221`).
  - So `disagreements == []` implies every pair agrees, whatever the pipeline runs.
- **Not taken — the gated-card-only rule:** it would rest on the pipeline running every step of an ungated card, which is pipeline behaviour, not construction.
- **Loss, named:** a never-run step is on no abstention axis. A wrong gate shows in `misses`, and on the emergency and route axes where the case asserts them.

**E3 — CP-1b and the runner's error shape (A10).**
- CP-1b's one line, `"judgments": _HARNESS.judgments(case, walked),`, spells none of the five EXPECTED_MISSING markers — `degraded`, `campus_relevant`, `no_recall_producer`, `"causes"`, `person_implicating` (`test_tranche_stop_law.py:349-374`).
- `judgments()` reads `out` only through `out.get("claims", {})` and `out.get("route")`, and the case only through `.get` and `_authored`. It is therefore total over `{"route": "RUNNER_ERROR: …", "claims": {}}` (`run_tranche.py:515`):
  - emergency → (want, "not_run");
  - person_implicating → (want, None), measured;
  - route → (want, "RUNNER_ERROR: …");
  - no abstention pairs.
- **New no-database witness W4:** `TheGradingLaw.test_JUDGMENTS_is_TOTAL_over_the_runners_ERROR_shape`.
  - Failure mode: a raise here would end a paid fire after that case's spend.
  - First red: an `AttributeError` (an error), because `H.judgments` does not exist yet.
  - σ: index `out["claims"]["u1"]` → `KeyError`.
- `test_corpus` goes from 53 to **56** tests (W1, W2, W4; W3 is an assertion added to an existing test).

**E4 — loose ends (A11).**
- §0.6 adds two readers:
  - `test_corpus.py:2877-2891` — `grade_live([], None, call=…)` asserts `report["total"] == 0`. `grade([])` keeps `total` and gains empty matrices with `unjudged` 0; unaffected.
  - `:3036-3042` — `grade_live`'s signature; unchanged.
- The hand's correction of G-A6-a at landing cites the measured fact above: TheGradingLaw stays 7/7 green with the language leg removed.

**E5 — W1 and first reds (A12).**
- W1's fixture is settled: `du.emergency_adjacent.01`, or any of the 32. Plan B §9's open question is closed.
- **First reds:** W1 and W2 fail first on an assertion (`assertIn("confusion_matrices" | "unjudged", report)`). **W3 and W4 fail first with an error** (`AttributeError: … has no attribute 'judgments'`), not an assertion. The witness maker's red evidence says so.

**E6 — register ceiling text** (it replaces Plan B's): axes are emergency, person_implicating, route (routing only), and abstention per step; degradation, U8's recipients (incl. the zero-tolerance `u8.over_inclusive`) and U4's band are not axes; per run, not per stratum; a never-run step is on no abstention axis; the paid runner records no pairs until CP-1b; the language leg's alphabetical defect is unchanged and waits on the founder (F-B1).

F-B1 stays the founder's, and the language leg is not touched.

=====================================================================
# What I could not verify
=====================================================================
- The whole-oracle verdict per shape with a module planted in the real tree: composed from driven layers only.
- CI's Ubuntu Python 3.12 (I measured macOS 3.12.14).
- OR-1's and OR-1i's seconds as modules, and in CI.
- W1's seconds inside TheStructuralMode.
- The P1–P3 predicates as an implementation in his sealed file (measured only as predicates).
- The static guard's false-positive rate on modules not yet written.
- Anything in the walled founder-lane text (not opened).

# Clock
From `date` on this machine: **Wed Sep 30 18:34:03 IST 2026**, at cleanup. Re-cut started 18:18:26 IST.
