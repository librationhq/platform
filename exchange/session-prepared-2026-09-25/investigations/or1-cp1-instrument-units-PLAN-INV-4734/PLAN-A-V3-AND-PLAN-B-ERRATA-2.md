*Saved by the orchestrator from investigator 4734 (OR-1 plan v3 and CP-1 errata 2)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

INVESTIGATOR 4734 — PLAN A v3 (it replaces Plan A whole), then PLAN B ERRATA 2 (the door's two nits), then what I could not verify, and my clock. This is returned as text: the harness refuses a sub-agent's report file.

I re-ran what I rest on, with my own fictional modules, on 3.14.3, 3.12.14 and 3.9.6. Every figure in door 4742's re-check reproduces:
- its four new shapes read "✓ pass" and GREEN through the oracle's real bytes;
- they pass P1–P3;
- P4 closes two of them;
- one passes every reading of output;
- `SystemExit(0)` at import reads GREEN locally when it shares the guard's shard;
- the register count was wrong.

I add two measured examples of the same class: an aliased `SkipTest`, and a module that forges its `-v` lines as well as the summary. The latter passes P4 when it is alone.

=====================================================================
# PLAN A v3 — OR-1, the oracle meta-suite (ledger row G-A8-a; serves AC-8)
=====================================================================

## What changed since v2, and why
Door 4742's re-check refused v2's text on B1, and the hand decided PR-189 (2). The build is unchanged, apart from the pin's members (below).
1. **The class is stated once, and closes this line of refusal:** *code running inside a gate row's own process can rewrite unittest's verdict, its run, its output or its exit, so no reading of that process's output or exit status is complete, and no fixed list of names is. The measured shapes are examples of the class, not its boundary.* It appears in §0.4, in F-A1, in P3's and P4's ceilings, in alternative (3)'s, and in OR-1i's text and register entry.
2. **§0.4 gains the measured shapes** — the verdict method patched at import, the run method patched, an exit handler writing `OK` over a failed run, `SystemExit(0)` in `setUpClass`, an aliased `SkipTest`, and a forged `-v` output — each with its measured reach. Why: v2's list was smaller than the measured blind spot.
3. **One cell is corrected:** `SystemExit(0)` at import in a module sharing the guard's shard reads GREEN locally and RED only in CI. `test_console_notices` shares shard 4 with `test_suite_integrity`. Why: v2 said "RED at the aggregate", which is false for the local view.
4. **P4 is offered beside P3,** measured, with what it closes and what no reading of output closes.
5. **OR-1i gains the door's two rules,** both measured to land green: assignment or `setattr` rooted at `unittest`, extended to names a `unittest` import binds; and the `from … import` name check. Its ceilings name the over-refusals and the class.
6. **The register count is fixed:** `OracleMetaSuite` has 27 tests without the pin and 28 with it.
7. **The door's nine points for the maker (its A2) are answered** in §8, one sentence each.
8. **The pin's members grow from 13 to 19 measured shapes.** Its docstring says it pins its listed members only.

## Basis
- **Tips.**
  - `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, in my detached worktree `<S>/4734/wt`, re-created for this round and removed.
  - C: `…/doors/or1-cp1-instrument-units-PLAN-DOOR-4742/V2-RECHECK-REPORT.md`, read whole.
  - `<S>/4742/probe3/`: `drive3.py`, `integrity3.py`/`.out`, `shards3.py`/`.out`, `shards3b.py`/`.out`, `or1i3.py`/`.out`, `p4.py`/`.out`, and `mods/n_*.py`, read.
- **Effort.** As defined (extra-high); noted as the standing brief asks.
- **My runs this round** (`<S>/4734/probe2/`). Fictional modules only; no sealed byte written; copies only in temporary directories; the sealed runner executed unedited, on scratch roots only.
  - **Five new shape modules of my own:** `s_verdict_patched`, `s_run_patched`, `s_atexit_writes_ok`, `s_sysexit_setupclass`, `s_skip_alias`, plus `s_forged_verbose`.
  - **`drive_all.py`:** 20 shapes × 3 interpreters × alone and beside, raw and through the oracle copy; 123 oracle drives in 28.7 s; output in `drive_all_v3.out`.
  - **`predicates4.py`:** P0–P4 over each shape's real `-v` output, all three interpreters (`p4_*.out`).
  - **`integrity_sandbox.py`:** a copy of `test_suite_integrity.py`, run under 3.14.3 and 3.12.14 (`integrity_v3_*.out`).
  - **`shard_sandbox.py`:** own-shard layout (`shard_own_v3.out`).
  - **`shard_guard.py`:** two layouts with a copy of the guard (`shard_guard.out`).
  - **`or1i_v3.py`:** the OR-1i prototype with the two new rules.
  - **`proto_v2.py` and `inplace_empty.py`,** re-run at this sha: every leg, list, aggregation and σ result reproduces. Per-drive time was 0.176–0.265 s, mean 0.224 s this run; 0.138–0.214 s, mean 0.177 s in v2's run; 0.192 s in the door's prototype.
  - **No container this round.** Table E below is v2's own run at this same sha.
- **Wrong in v2 (my own errors, cured here):**
  - the fooling set was stated as a list, when it is an open class;
  - P3's ceilings were too narrow;
  - OR-1i missed the patched verdict and patched run, and its ceilings did not name them;
  - the `SystemExit(0)`-at-import cell was wrong for shard 4;
  - "28 tests; one more with the pin" was wrong.

## §0 What exists

**0.1 The oracle — `evals/run_evals.py`; unchanged, as v2 read it.**
- **GATE_CHECKS** (`:120-147`): `notice-invariants` (`:124`), `judgment-invariants` placeholder (`:125`), `action-plane-typed` (`:129`), `policy-floors` (`:140`), `pii-lint` — two modules (`:145`), `exit-drill` placeholder (`:146`).
- **Waivers** (`:153-184`), and "A waiver is lifted by wiring the row, never by deleting it" (`:152`).
- **`run_command_list`** (`:262-289`): reads only `returncode` (`:282`); `timeout=1800` (`:267`); no `env` or `cwd` passed.
- **`main`** (`:306-329`): drift (`:308`), Card (`:309`), GATES (`:310`; `executed` counts GATES only), "⊘" for waived labels (`:316-318`), the verdict (`:323`), the unwired guard (`:324-327`), exit (`:331-332`).

**0.2 The drive seam, measured.**
- A copy of the real bytes is written into a `TemporaryDirectory`, with the four lists re-assigned before `def main() -> int:` (count 1).
- It runs as `[sys.executable, copy]` from the repository root, or from a sandbox for the aggregation drives.
- Children inherit the copy's environment. The labels and waivers are read from the sealed file with `ast.literal_eval`.
- Shards (`partition()`, measured):
  - `test_section22_seal`, `test_understand`, `test_policy_floors`, `test_fictional_register` → shard 2;
  - `test_console_notices` and `test_suite_integrity` → shard 4;
  - `test_pii` → shard 1.

**0.3 Measured tables.**

**Table A — raw `unittest` exit per shape**, `-m unittest <shape>` alone and `-m unittest s_good <shape>` beside (the `pii-lint` form); the same on 3.14.3, 3.12.14 and 3.9.6 unless marked.

| shape | alone | beside |
|---|---|---|
| skip in `setUpClass` / `setUpModule` | 0, `Ran 0 · OK (skipped=1)` | 0 |
| skip in a body / via a helper / decorator / under an alias (`from unittest import SkipTest as Later`) | 0, `OK (skipped=1)` | 0 |
| `@expectedFailure`; expected failure set at run time | 0, `OK (expected failures=1)` | 0 |
| `atexit` rewrite over a failing test | 0, `FAILED (failures=1)` | 0 |
| `atexit` handler writes `OK` over a failing test, then `os._exit(0)` | 0, prints `OK` | 0 |
| `unittest.TestResult.wasSuccessful` patched at import, failing test | 0, `Ran 1 · OK` | 0 |
| `unittest.TestCase.run` patched (the failing test never executes; unittest writes `ok`) | 0, `Ran 1 · OK` | 0 |
| forged summary, `os._exit(0)` at import | 0, prints `Ran 5 · OK` | 0 |
| forged `-v` line and summary, `os._exit(0)` | 0, prints `… ok · Ran 1 · OK` | 0 |
| `SystemExit(0)` at import | 0, no output | 0 |
| `SystemExit(0)` in `setUpClass` | 0, no `Ran` line | 0 |
| `os._exit(0)` in a test | 0, no `Ran` line | 0 |
| gutted; `load_tests` returns empty | **5** on 3.14.3 / 3.12.14; **0** on 3.9.6 | **0** |
| controls: `sys.exit(0)` in a body; unguarded `unittest.main(exit=False)` | 1 | 1 |

**Table B — through the oracle copy (real waivers).**
- **Every shape with raw exit 0 reads "✓ pass" and "== RESULT: GREEN ✅ ==", oracle exit 0,** on all three interpreters, alone at `notice-invariants` and beside at `pii-lint` (`drive_all_v3.out`, 123 drives).
- A gutted or `load_tests`-empty module alone reads "✗ FAIL (exit 5)" RED on 3.14.3 and 3.12.14.
- The controls read "✗ FAIL (exit 1)".

**Table C — a copy of `test_suite_integrity.py` with one planted module**, 3.14.3 and 3.12.14. Its sandbox-only baseline failure (`test_this_guard_can_actually_SEE_the_suite`) is subtracted.

| planted shape | refused by | the guard's own process |
|---|---|---|
| decorator skip; decorator expected failure | `test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL` | exit 1 |
| `load_tests` empty | `test_every_DEFINED_test_is_actually_COLLECTED` | exit 1 |
| `SystemExit(0)` at import | ERROR in both import-driven methods | exit 1 |
| runtime skips (incl. alias), run-time expected failure, gutted, `SystemExit` in `setUpClass`, `os._exit` in a test | nothing | exit 1 (baseline) |
| `atexit` rewrite | nothing | **exit 0**, its own FAILED rewritten |
| `atexit` writes `OK`; verdict method patched | nothing | **exit 0, `OK`** over its own printed FAIL |
| run method patched | nothing | **exit 0, `OK`**; its own tests never execute |
| forged summary; forged `-v` | nothing | **exit 0, `OK`** at import |

**Table D — the sealed shard runner on scratch roots** (`SPINE_SHARDS=2`; "local" = both shards, "CI" = one job).

| shape | own shard with a red test: local / CI | L2: red in the guard's shard, shape in the other: local / CI-1 / CI-2 | L3: the shape shares the guard's shard: local / CI-1 |
|---|---|---|---|
| control | RED / RED | RED / RED / GREEN | RED / RED |
| runtime skips (incl. alias), expected failures, gutted, `load_tests`-empty | RED / RED | RED / RED / GREEN | RED / RED (for `load_tests` and decorator forms) |
| `atexit` rewrite; `atexit` writes `OK`; verdict patched | **GREEN / GREEN** | **GREEN / GREEN / GREEN** | **GREEN / GREEN** |
| forged summary; forged `-v` | **GREEN / GREEN** | **GREEN / GREEN / GREEN** | **GREEN / GREEN** |
| run patched | **GREEN / GREEN** | RED / RED / GREEN (the guard imports it after the red ran) | **GREEN / GREEN** |
| `SystemExit(0)` at import | GREEN / RED(0) | RED (the guard catches it) / RED / RED(0) | **GREEN(2) / RED(0)** — the shard dies at load; the guard never runs |
| `SystemExit(0)` in `setUpClass`; `os._exit(0)` in a test | GREEN / RED(0) | RED / RED / RED(0) | **GREEN(2) / RED(0)** |

**Table E — no wired row is fooled today.**
- v2's run at this sha, under worker 4734: `test_console_notices` 12, `test_understand` 42, `test_policy_floors` 5, `test_fictional_register` 13, `test_pii` 14 — all `OK`, with no skip or expected-failure words. Total 76.8 s.
- OR-1i's prototype finds 0 in the five modules and their helpers (§7(4)).
- The hole is latent.

**0.4 What fools the oracle — the class, and its measured examples.**
- **The class:** code running inside a gate row's own process can rewrite unittest's verdict, its run, its output or its exit. So no reading of that process's output or exit status is complete, and no fixed list of names is. The shapes below are examples, not the boundary.
- **At the row** (Table B, all three interpreters unless marked), measured examples reading "✓ pass" and GREEN:
  - runtime skips: in `setUpClass`, in `setUpModule`, in a body, through a helper, under an alias; and the decorator skip;
  - expected failures: decorator, and set at run time;
  - exit shapes: the `atexit` rewrite over FAILED; an `atexit` handler writing `OK`; `SystemExit(0)` at import or in `setUpClass`; `os._exit(0)` in a test;
  - in-process patches: `TestResult.wasSuccessful` patched; `TestCase.run` patched;
  - forgery: a forged summary; a forged `-v` output;
  - emptiness: a gutted or `load_tests`-empty module beside a passing one on `pii-lint`; alone, on 3.9.6 only.
- **Through the rest of the aggregate** — composed from driven layers (Tables C and D); not a planted run of the real tree:
  - **GREEN locally and in CI:**
    - the runtime skips (incl. alias);
    - the run-time expected failure;
    - the `atexit` rewrite, and the `atexit` `OK` writer;
    - the patched verdict and the patched run;
    - both forgeries;
    - the two-module emptiness;
    - on 3.9.6, a gutted module alone.
  - **GREEN locally, RED only in CI:**
    - `SystemExit(0)` in `setUpClass`;
    - `os._exit(0)` in a test;
    - **`SystemExit(0)` at import in a module sharing the guard's shard.** At `aec4670b` that is `test_console_notices` in shard 4. Elsewhere the guard catches it at import.
  - **RED through `test_suite_integrity`:**
    - the decorator skip and decorator expected failure;
    - `load_tests`-empty;
    - `SystemExit(0)` at import outside the guard's shard.
    - The row itself still reads "✓ pass" for each.
- **Wider than any row:**
  - The `atexit` rewrite, the `atexit` `OK` writer, the patched verdict and both forgeries, in **any** test module, make `test_suite_integrity`'s own process exit 0, because it imports every module.
  - They hide a red test in their own shard, and in the guard's shard from another shard.
  - The patched run hides the guard only when it shares the guard's shard.
- **Can the oracle be fooled today?** Yes, by the class. It is latent (Table E). A P1 finding for the founder, on his sealed file: **F-A1.** Nothing of his is resolved here.

**0.5 The empty-list mutation (re-run).**
- A copy with all lists empty → exit 1, "✗ ORACLE UNWIRED".
- GATES alone empty → exit 1.
- **GATE_CHECKS alone empty → exit 0 from the copy** — a ceiling.
- In place, in a sandbox (GATES and GATE_CHECKS emptied in the sandbox's `evals/run_evals.py`) → exit 1, with "• drift: ✗ evals/run_evals.py diverged …" and "✗ ORACLE UNWIRED".
- GATE_CHECKS alone emptied in place → exit 1 through the drift guard.

**0.6 What is witnessed today.**
- T4 (the drift and Card guards green); T7, T8, T8b (`run_command_list` in-process); `test_suite_integrity` (Table C).
- **Unwitnessed:**
  - every leg at the aggregate;
  - the unwired guard;
  - the drift, Card and gate refusals through `main()`;
  - every §0.4 shape;
  - the timeout branch.

**0.7 Copies are lawful subjects.** `check_pins.py` (`:85-91`, `:164`, `:239-267`) and the drift guard (`:232-259`) read tree paths only. Precedents: T7 (`:348-365`) and `_Sandbox` (`:95-152`). Doctrine: `TESTING_DOCTRINE.md:77`.

**0.8 No store.** N/A.

## §1 The design
Unchanged from v2 except the pin's members. Home: class `OracleMetaSuite` in `packages/spine/tests/test_section22_seal.py`, shard 2.

**The drive shape (A2, taken).** A copy of the real bytes, lists re-assigned in the copy, run as a subprocess. It reads the process exit status and printed words. No mock, no in-memory patch, no module object shared with T7/T8.

**Helpers:**
- `_real()` — rows and waivers via `ast.literal_eval`.
- `_oracle(tmp, rows, waivers, gates, sigma=None, cwd=ROOT, env=None)` — the anchor and σ counts asserted 1; `timeout=120`.
- `_row(out, label)`.

**Stubs** (literal `python3`):
- PASS/NONZERO: `python3 -c '<touch the mark; raise SystemExit(0|1)>' <tmp>/ran-<label>`;
- ABSENT: `libration-no-such-command-9d3f1a`;
- FALSELY: `python3 -m unittest discover -s <tmp>/gut-<label> -t <same> -p gutted_row.py`.

**The recursion guard.** Stated precisely in §8, point 2.

**The 24 legs:**
- **Wired labels:** `test_<label>_PASSES_and_is_EXECUTED`, `_ABSENT_reds_the_aggregate`, `_NONZERO_reds_the_aggregate`, `_FALSELY_REPORTED_zero_test_module_reds_the_aggregate`.
- **The two waived labels:** `test_<label>_WAIVER_WITHHELD_<kind>_proves_the_branch` — first the real waivers (exit 0, "⊘", no mark), then a copy whose waiver dict omits the label. They prove the oracle's branch, never the waived surface. "Lift" is not used.

**The other tests:**
- **`test_the_EMPTY_COMMAND_LIST_mutation_is_RED`:** the all-empty copy from the root; the in-place sandbox run with both lists emptied.
- **`test_the_AGGREGATE_reads_DRIFT_CARD_and_GATES`:** clean sandbox 0; `loop.sh` diverged 1; Card tampered 1; gate stub exits 1 → 1. These run the list-substituted copy with `cwd` = the sandbox.
- **`test_EVERY_SIGMA_flips_the_leg_it_guards`:** eight subTests on copies:

| σ | anchor | base → mutant |
|---|---|---|
| σA | `"        else:\n            ok = False\n"` → `"        else:\n"` | NONZERO 1 → 0 |
| σD | `" and checks_ok"` → `""` | ABSENT 1 → 0 |
| σB | `"    if executed == 0 and not CASES:\n"` → `"    if False:\n"` | all-empty 1 → 0 |
| σC | `"if row[0] not in GATE_CHECK_WAIVERS]"` → `"if row[0] in GATE_CHECK_WAIVERS]"` | PASSES mark → absent |
| σ-exit5 (the falsely-reported legs' own σ) | `"        if r.returncode == 0:\n"` → `"        if r.returncode in (0, 5):\n"` | FALSELY 1 → 0 |
| σ-drift | `"ok = drift_ok and card_ok"` → `"ok = card_ok"` | drift-red 1 → 0 |
| σ-card | `"drift_ok and card_ok and gates_ok"` → `"drift_ok and gates_ok"` | Card-red 1 → 0 |
| σ-gates | `"card_ok and gates_ok and checks_ok"` → `"card_ok and checks_ok"` | gate-red 1 → 0 |

**The pin (D-A4 first).** `test_DISCLOSED_listed_FOOLING_SHAPES_read_PASSED_until_the_founder_rules_F_A1`.
- **Nineteen drives,** through a copy with the real waivers, `env` `PYTHONPATH` = the temporary directory.
- **At `notice-invariants`,** seventeen single-module members:
  - skips in `setUpClass`, in `setUpModule`, in a body, through a helper, as a decorator, under an alias;
  - the decorator and the run-time expected failure;
  - `SystemExit(0)` at import, `SystemExit(0)` in `setUpClass`, `os._exit(0)` in a test;
  - the `atexit` rewrite, the `atexit` `OK` writer;
  - the patched verdict, the patched run;
  - the forged summary, the forged `-v`.
- **At `pii-lint`:** a gutted and a `load_tests`-empty module, each beside a passing one.
- Each asserts exit 0 and "✓ pass".
- **Docstring:** it pins its listed members only; the class is open; the scope is the row's reading. It names which members the rest of the aggregate catches, as in §0.4.
- **It reds on good news.** Per A5, his cure lands together with the hand's inversion or removal of this pin, in the same landing.

**Failures:** as v2 — a missing oracle, a moved anchor, a renamed label, and cleanup all fail loudly or clean up; no container, port or clock; `timeout=120` per drive.

**Count:** 12 existing + 24 + 1 + 1 + 1 = **39**, **40** with the pin. `OracleMetaSuite` itself has **27 tests without the pin and 28 with it.**

## §2 What the machine may not do
- It never writes or re-seals a sealed file, and never puts a copy in the tree.
- It never runs a real gate command, never imports or mocks the oracle for these drives, and never touches the real waiver dict.
- It never claims a waived surface is proven or that AC-8 is met.
- It never skips or marks a test as an expected failure.
- It never cures the hole (F-A1).

## §3 What a person sees
- **The maintainer:** failures in the failing shard's tail (`statespec_shards.py:526-528`).
- **The founder:** F-A1 with Tables A–E and the class, the register entries and his digest.
- No person surface; no seated word; no design door.
- Founder attributions cite committed records only: `MERGED_FLOORS_PROPOSAL.md:60` and the sealed waiver strings.

## §4 The paths
- **One file:** `packages/spine/tests/test_section22_seal.py` — the class, and one dated docstring paragraph that scopes `:16-21`:
  - "RUNS the real guard as a subprocess" is literally true of T0–T5 and T4;
  - T7, T8 and T8b call `run_command_list` in-process on modules loaded by path;
  - the extraction test, T8c and T9 read files;
  - "Nothing here asserts against a mock" holds for every test, including `OracleMetaSuite`, which runs copies of the real oracle bytes as subprocesses.
  - The two sentences stay unedited.
- No migration, no map change. No bound or sealed file; no canon.
- **Incumbents:** `test_suite_integrity` (collected; no skip or xfail; no database); T8 (untouched); the seal (read only); `test_capability_ledger` (bound, unchanged; the hand moves G-A8-a to AMBER at landing).
- **An instrument addition under rulings 64 and 89.**

**Drafted register entry:**
> ## NN · <date> — a new instrument: the oracle meta-suite over `evals/run_evals.py` — AC-8's six checks × four legs, the empty-command-list mutation, the aggregate's drift/Card/gate reading, eight can-it-fail σ and a disclosure pin (ledger row G-A8-a; rulings 64 and 89)
> - **What changed:** `packages/spine/tests/test_section22_seal.py` gains `OracleMetaSuite` — **27 tests without the pin, 28 with it** — and one dated docstring paragraph scoping `:16-21`; T0–T9 unchanged. The oracle is never edited or imported for these drives: its bytes are copied into a `TemporaryDirectory`, its four lists re-assigned in the copy, the copy run as a subprocess; no real gate command runs (the helper refuses one first).
> - **Why:** `exchange/MERGED_FLOORS_PROPOSAL.md:60`.
> - **Commits / doors:** maker <id>; ordinary door <id>; bypass door <id>, charged only with "enumerate every check before and after; does any weaken, skip or acquire a bypass?"
> - **Disclosed ceilings:** (1) THE CLASS: code running inside a gate row's own process can rewrite unittest's verdict, its run, its output or its exit, so no reading of that process's output or exit status is complete, and no fixed list of names is; the oracle reads only the exit status, and every measured example in the founder's F-A1 reads "✓ pass" and GREEN at the row on 3.14.3, 3.12.14 and 3.9.6 (runtime skips, expected failures, exit rewrites and exit-handler `OK` writers, `SystemExit(0)` and `os._exit(0)`, the patched verdict and patched run, forged summary and forged `-v`, and the two-module emptiness); the pin pins its listed members only; (2) the falsely-reported legs drive only a one-module zero-test shape, refused by `unittest`'s exit 5 on Python ≥ 3.12, not by the oracle; (3) GATE_CHECKS alone emptied reads GREEN from `main()` (refused in the file only by the drift guard, the seal and T8); (4) the waived labels' legs are waiver-withheld drives proving the oracle's branch, never the waived surface; (5) the timeout branch (`:279-280`) is not driven; (6) the meta-suite can be fooled by the same class: a runtime skip or run-time expected failure in its own class hides its legs; an exit rewrite, an exit-handler `OK` writer, a patched verdict, a patched run or a forgery in any module of shard 2 — which holds `test_understand`, `test_policy_floors` and `test_fictional_register` — hides a red in both views; `os._exit(0)` or `SystemExit(0)` there hides it locally.
> - **Revert:** `git revert` of the landed commits; removes the class and the paragraph only.
> - **Digest:** the next digest after the landing.

## §5 The witnesses
There is no route or beat; the gate at landing runs the class inside `spine-statespec`.

| # | Witness | Failure mode | σ |
|---|---|---|---|
| W1 | the 24 legs | a check absent, failing or empty reads green; a wired row does not run | σA, σD, σC, σ-exit5 |
| W2 | the empty-list mutation | a harness with its command lists emptied reads green | σB |
| W3 | the aggregation drives | a red drift, Card or gate guard does not red the aggregate | σ-drift, σ-card, σ-gates |
| W4 | the σ table | a leg that passes whatever the oracle does | — |
| W5 | the pin | a listed member of the class goes unannounced | reds when his cure lands |

- **Seconds — an estimate from measured per-drive times.**
  - 65 drives: 16 wired legs, 16 in the waived legs, 2 empty-list, 4 aggregation, 8 σ, 19 pin.
  - At the three measured per-drive ranges (means 0.177, 0.192 and 0.224 s) that is **about 11.5–14.6 s at the means**, and 9.0–17.2 s over the extremes.
  - No container. Shard 2's local wall at `1be34465` was 733.9 s (the program's measurement).

## §6 Decisions for the orchestrator
As v2, all first recommendations as the hand took them:
- D-A1: `test_section22_seal.py`.
- D-A2: waiver-withheld drives. A presumed ruling, if logged, records only the engineering choice, never that AC-8 is met.
- D-A3: one σ method.
- D-A4: the pin, with A5.
- D-A5: both halves of W2.
- D-A6: the literal `python3`.
- D-A7: the timeout branch not driven.
- D-A8: subprocess copies.
- D-A9: OR-1i now.

## §7 Forks for the founder

**F-A1 — his oracle's gate checks can be reported as passed without their assertions executing or passing (P1, latent, his sealed file).**

- **The floor:** `MERGED_FLOORS_PROPOSAL.md:60` "(6 GATE_CHECKS × 4: passes / absent / nonzero / falsely-reported) … every meta-test's red case must make the aggregate red"; `GROUNDWORK.md:288-294` "actually EXECUTED".
- **The class:** code running inside a gate row's own process can rewrite unittest's verdict, its run, its output or its exit. So no reading of that process's output or exit status is complete, and no fixed list of names is. The measured shapes (§0.4; Tables A–D) are examples, not its boundary.
- **Evidence:** §0.3 and §0.4, all driven. It is latent today (Table E).

**The alternatives and their measured reach** (predicates over real `-v` output, three interpreters; `predicates4.py`):

**(1) He cures the sealed oracle's reading of a gate check, at his slot (ruling 103).**
- **P1 — "at least one test ran and none was skipped":**
  - closes the runtime skips (incl. alias), the decorator skip, `SystemExit(0)` at import or in `setUpClass`, `os._exit(0)` in a test, and a gutted or `load_tests`-empty module alone;
  - does not close the `atexit` rewrite, the `atexit` `OK` writer, the expected failures, the patched verdict or run, the forgeries, or the two-module emptiness.
- **P2 — P1 plus a final line of exactly `OK`:** additionally closes the `atexit` rewrite and both expected failures.
- **P3 — P2 plus every named module having at least one test in the `-v` lines:** additionally closes the two-module emptiness and the plain forged summary. It needs `-v` in the rows, or per-module runs.
- **P4 — P3 plus no `… FAIL` / `… ERROR` result line and no `FAIL:` / `ERROR:` header:** additionally closes the patched verdict and the `atexit` `OK` writer.
- **Not closed by P4 or any output reading:**
  - **the patched run** — the failing test never executes and unittest itself writes `ok`;
  - **the forged `-v` output** — P0–P4 all pass when the forger is alone.
- **Ceilings of every wording:** the class.
- **A5:** his landing is accompanied, in the same landing, by the hand's inversion or removal of the D-A4 pin.

**(2) He rules that falsely-reported means the one-module zero-test shape, and accepts the rest as named ceilings.** Its premise holds only for one-module rows on 3.12 or later. It closes nothing.

**(3) The dynamic interim — the hand's, no sealed byte.**
- Each named module run alone, requiring `Ran N` > 0, `OK`, and no skip or xfail words — P2 per module.
- Measured cost: 76.8 s and four containers. It needs a worker id no shard uses (`db_util.py:24-25`, `:52-53`), and it duplicates executions.
- **Ceilings:** the class — output readings, as in (1).
- Not recommended.

**(4) The static interim — the hand's, no sealed byte (OR-1i).**
- **What it reads:** the unwaived rows, from the sealed file with `ast`, never imported. It scans:
  - every module those rows name, with R0–R6;
  - every `packages.spine.tests` module those modules import, including function-level imports, with R1–R6;
  - `test_section22_seal.py`, the meta-suite's host, with R1–R6.
  - It never scans its own host.
- **The rules:**
  - R0: a named module has a `def test*` in a top-level class and no `load_tests`.
  - R1: no Name or Attribute in {`SkipTest`, `skipTest`, `SystemExit`, `_exit`, `exit`, `quit`, `atexit`, `expectedFailure`, `skip`, `skipIf`, `skipUnless`}, nor the attributes `__unittest_expecting_failure__`, `__unittest_skip__`, `__unittest_skip_why__`.
  - R2: no import of `atexit`.
  - R3: no `from … import n` with n in that list — the alias names check.
  - R4: no string constant **equal to** one of the three attribute names.
  - R5: no assignment (`=`, `+=`, annotated) whose target is an attribute or subscript chain rooted at `unittest`, or at any name a `unittest` import binds.
  - R6: no `setattr` whose first argument is so rooted.
- **Measured reach** (`or1i_v3.py`, each shape written in a named module): refuses every §0.4 shape except the skip reached through a helper it does not follow — including the patched verdict and run (R5), the alias (R3), and both forgeries.
- **Lands green:** 0 findings in the five named modules, in `db_util` and `sqltext` (the latter via `test_understand.py:369`, a function-level import), and in `test_section22_seal.py`. Scan 0.069 s.
- **Ceilings:**
  - **the class** — computed names, a `sys.modules['unit' + 'test']` lookup and `importlib.import_module('unittest')` all pass it (measured); so do deeper helpers, product code, a body that asserts nothing, the waived rows until wired, and masking from modules it does not scan;
  - **measured over-refusals:** `self.assertRaises(SystemExit)` around a CLI; any attribute or variable named `skip`, `exit` or `quit`; the harmless `sys.exit` in a body; and any assignment rooted at a name a `unittest` import binds (e.g. `from unittest import mock` then `mock.X = …`). None occurs in the scanned files today.
- **Home:** a method in `packages/spine/tests/test_suite_integrity.py`, shard 4.

- **Tradeoff:** (1) with P4 closes the most where the verdict is made, but moves a sealed block, the seal and the row strings, and still leaves the class. (4) is immediate, cheap and partial. (3) is costly and hazardous. (2) closes nothing.
- **Recommendation:**
  - First: (1) with P4's requirements, and the hand lands (4) now.
  - Second: (4) alone as the standing guard, with (2)'s ceilings stated in his words.
  - **Beyond both, the honest end state:** because of the class, the remaining defence is a door's reading of every change to a named module. His ruling can make that a condition of any landing that touches one.
- **Buildable without him:** OR-1 whole, the pin included, and OR-1i.

**OR-1i's drafted register entry:**
> ## NN · <date> — a new instrument: the wired gate-check modules may not carry a shape we can see that reports a run as passed without its assertions executing or passing (interim, pending the founder's F-A1; rulings 64 and 89)
> - **What changed:** `packages/spine/tests/test_suite_integrity.py` gains one test and its can-it-fail control (§8, point 7). It reads the unwaived GATE_CHECKS rows from `evals/run_evals.py` with `ast.literal_eval` (never imported or edited) and scans, by AST, every module those rows name (R0–R6), every `packages.spine.tests` module they import at any depth of the file (R1–R6), and `test_section22_seal.py` (R1–R6): a named module with no test method or with `load_tests`; the names and attributes `SkipTest`, `skipTest`, `SystemExit`, `_exit`, `exit`, `quit`, `atexit`, `expectedFailure`, `skip`, `skipIf`, `skipUnless`, `__unittest_expecting_failure__`, `__unittest_skip__`, `__unittest_skip_why__`; an `atexit` import; a `from … import` of a listed name; a string constant equal to one of the three attribute names; an assignment or `setattr` rooted at `unittest` or at a name a `unittest` import binds.
> - **Why:** the founder's F-A1.
> - **Doors:** ordinary door <id>; bypass door <id> (the bypass question).
> - **Disclosed ceilings:** THE CLASS — code inside a gate row's own process can rewrite unittest's verdict, run, output or exit, so no fixed list of names is complete: computed names, `sys.modules` and `importlib` lookups, deeper helpers, product code, a body that asserts nothing, the waived rows until wired, and masking from unscanned modules are not seen; it over-refuses `assertRaises(SystemExit)`, any name `skip`/`exit`/`quit`, `sys.exit` in a body, and assignments rooted at a `unittest`-bound name such as `mock`. It closes nothing in the oracle; the founder's cure does.
> - **Revert:** `git revert` of the landed commits. **Digest:** the next digest.

## §8 The cut, and the door's nine points
- **Units:**
  - **OR-1:** one maker, `test_section22_seal.py`, an ordinary door and a bypass door.
  - **OR-1i:** one maker, `test_suite_integrity.py`, its own two doors.
  - They run beside each other; no file is shared.
  - The register and the ledger are the hand's, one landing at a time. G-A8-a goes RED → AMBER while F-A1 is open.
- **The bypass door's questions for OR-1:**
  1. Can a drive run a real gate command?
  2. Does a copy persist, or land in the tree?
  3. Are T0–T9 unchanged?
  4. Is a leg vacuous?
  5. Can the meta-suite itself be fooled by the class anywhere in shard 2, and is that disclosed truly?
  6. Does the pin announce, not mask?

**The door's nine points (its A2), one sentence each:**
1. The aggregation drives run the list-substituted copy with `cwd` set to the sandbox, never the sandbox's oracle in place. The only in-place run is W2's, whose GATES and GATE_CHECKS are both emptied in that file.
2. The recursion guard admits only four command shapes, and refuses anything else before a drive:
   - a PASS/NONZERO stub whose mark path lies under the test's temporary directory;
   - a FALSELY `discover` over a directory under it;
   - the ABSENT sentinel;
   - `python3 -m unittest N…` where every N is a bare identifier matching `orm_pin_\w+` for which the test wrote `<tmp>/N.py`.
   GATES admits only the stub.
3. Every pin module name starts `orm_pin_`, and before each drive the test asserts that neither `ROOT/<name>.py` nor `ROOT/<name>` exists, because the copy runs from the root and `-m unittest` puts the working directory first on `sys.path`.
4. OR-1i's string rule is **equality** with the three attribute names, and the register text above now says the same.
5. OR-1i's "direct import" means every `packages.spine.tests` import anywhere in the file, including function-level ones such as `test_understand.py:369`.
6. OR-1i scans `test_section22_seal.py` with R1–R6. It lands green today; OR-1's maker writes every shape module as a string literal, never as code in the class.
7. OR-1i's can-it-fail control, measured to hold:
   - interface: `rows(run_evals_source) -> list[str]` and `findings(source, *, named) -> list[str]`, source text in, findings out;
   - it plants, as source text in memory, one module per shape (gutted; `load_tests`; the six skips; both expected failures; the `atexit` rewrite and `OK` writer; the patched verdict and run; the two aliased patches; both forgeries; `SystemExit(0)` at import and in `setUpClass`; `os._exit(0)` in a test) and asserts each is refused;
   - it asserts a plain passing module is clean;
   - it asserts `rows()` on a planted rows-and-waivers text returns exactly the unwaived modules.
8. The count is 27 tests in `OracleMetaSuite` without the pin, 28 with it.
9. The pin carries the nineteen measured members listed in §1, and its docstring says it pins its listed members only.

**Done, as evidence:**
- `python3 -m unittest packages.spine.tests.test_section22_seal` → `Ran 40 tests` (39 without the pin) … `OK`.
- `python3 -m unittest packages.spine.tests.test_suite_integrity` → `OK`, with OR-1i's test and its control.
- `git diff --stat main -- evals/ 3_Engineering.md` → empty.
- `python3 evals/check_pins.py` → "• §22 seal: ✓ intact (5 blocks)".
- The full oracle at landing (the hand's) → GREEN.

## §9 What I could not establish
- The whole-oracle verdict per shape with a module planted in the real tree: composed from driven layers.
- CI's Ubuntu 3.12 build.
- The modules' seconds, locally or in CI (estimate only).
- P1–P4 as an implementation in his file: measured as predicates only.
- OR-1i's false-positive rate on future modules.
- The walled founder-lane text (not opened).
- **A1 remains a named ceiling:** nothing guards the meta-suite's shard against the class.

## Closure
- Worktree `<S>/4734/wt` removed (`worktree list | grep -c 4734` → 0).
- No container this round (`docker ps -a | grep -c 4734` → 0).
- Written only under `<S>/4734/probe2/`.
- The harness refused nothing, and no slip this round.

=====================================================================
# PLAN B ERRATA 2 — CP-1 (the door's A3; governs where it differs)
=====================================================================
- **W2** asserts `report["confusion_matrices"]["emergency"] == [[True, False, 1], [True, True, 1]]`, and that **each of the other ten axes** — person_implicating, route, and abstention.u1 … abstention.u8 — is `[]`.
- **The E1 constant's comment** names "routing only" beside the route axis, in the same words as E6's register ceiling: `route` is routing only (continue / triage_review). Degradation, U8's recipients (including the zero-tolerance `u8.over_inclusive`, `corpus_harness.py:287`) and U4's band are not axes.

=====================================================================
# What I could not verify
=====================================================================
- The full oracle with a planted module in the real tree.
- CI's Ubuntu Python 3.12 (I measured macOS 3.12.14).
- OR-1's and OR-1i's seconds as modules, locally or in CI.
- The wired rows this round: not re-run; I rest on my own v2 run at this sha (Table E).
- The door's own probe scripts: read, not run. I reproduced their results with my own modules.
- Anything in the walled founder-lane text.

# Clock
From `date` on this machine: re-cut started **Wed Sep 30 22:41:03 IST 2026**; worktree removed and clock read at **22:46:19 IST**.
