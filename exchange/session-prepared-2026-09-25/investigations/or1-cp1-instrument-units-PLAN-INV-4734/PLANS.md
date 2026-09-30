*Saved by the orchestrator from investigator 4734 (the plans for OR-1 and CP-1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

INVESTIGATOR 4734 — two plans, returned whole as text (the harness refuses a sub-agent's report file). Worktree removed; no container was used; the only files I wrote are the probe scripts under `<S>/4734/probe/`.

Four things need your attention first:
1. **OR-1: the oracle can be fooled today (P1, latent, his file).** Through a wired gate-check row, a unittest module whose tests all skip at run time exits 0. The row prints "✓ pass" and the aggregate prints GREEN, with no assertion executed. Measured on 3.14.3, and the exit code on 3.12.14 (CI's version). No wired module contains a runtime skip today. See F-A1.
2. **CP-1 risk 9 is confirmed by a run.** `grade()` binds the language floor to the three language codes that sort first alphabetically. Which three the floor means is not in any permitted source, so that is a fork for the founder (F-B1). CP-1 builds the confusion matrices and leaves the language leg alone.
3. **The paid-fire runner never calls `grade()`.** It keeps its own `wilson` copy and a per-stratum pass/wilson summary, so no grading-law verdict leg is ever applied to a paid fire's record.
4. **Program errors for OR-1.** PROGRAM-PHASE-1 lists OR-1 as a database unit at about +40 s. It needs no database; I estimate about 5 s.

=====================================================================
# PLAN A — OR-1, the oracle meta-suite (ledger row G-A8-a; serves AC-8)
=====================================================================

## Basis
- **Tips read.**
  - `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, in a detached scratch worktree `<S>/4734/wt` (removed).
  - Records checkout C at `61a18f7f`. Read there: `PROGRAM-PHASE-1.md` Parts B–G, a grep of `PRESUMED_RULINGS.md` (no presumed ruling touches OR-1), and the headings of rulings 150–153 in `RULINGS_2026-09-30.md`. Those four rulings are not on `main` and none bears on this unit.
  - The r17 integration branch `8255e63d`, by `git diff --name-status` only. It touches no file this plan names (it changes only `ARCHITECTURE_MAP.md`) and adds no test module, so its partition is `main`'s: 153 modules.
- **Effort.** Run as defined (extra-high). The founder asked for high; noted as the standing brief asks.
- **Measurements.** Pure Python: no container, no network, no paid call, nothing edited.
  - The sealed oracle's own `run_command_list` and `main()` were loaded read-only from the scratch worktree and driven with substitute commands (`<S>/4734/probe/probe_oracle.py`, `probe_discover.py`). `main()` ran the real drift and Card guards against the real canon.
  - `unittest` exit codes were measured on three interpreters:
    - `python3` on PATH: 3.14.3;
    - `/opt/homebrew/bin/python3.12`: 3.12.14, the minor version CI pins at `ai-code-gates.yml:53`;
    - `/usr/bin/python3`: 3.9.6.
  - The runner's own `discover()` and `partition()` for placement.
  - The unit brief permits a run for CP-1 only. I extended the same class of run (pure Python, scratch worktree) to OR-1's questions, and disclose it here.
- **Wrong against the bytes.**
  1. The brief (and program Part E, `PROGRAM-PHASE-1.md:934`) cites `run_evals.py:152-189` for the two waived checks.
     - The waiver dict is `:153-184`; its comment opens at `:149`.
     - `:185-189` is a blank line, the Layer-2 header and `_example_case`.
     - `:120-147` (`GATE_CHECKS`) and `:267` (`timeout=1800`) are right.
  2. The program lists OR-1 as a database agent in W3 at "+40 s" (`PROGRAM-PHASE-1.md:643-647`, `:780`). No database is needed: every drive substitutes the commands. Estimate about 5 s (§5).
  3. The brief's gloss of falsely-reported ("prints success while exiting nonzero") is one of two readings. The oracle is not fooled by that shape. It is fooled by another (§0.4, F-A1).

## §0 What exists

**0.1 The six GATE_CHECKS, as `evals/run_evals.py` defines them (`:120-147`):**
- `("notice-invariants", "python3 -m unittest packages.spine.tests.test_console_notices")` `:124`
- `("judgment-invariants", "<schema test: every adverse judgment carries authority citation + bounds-check + reason + appeal path>")` `:125`
- `("action-plane-typed", "python3 -m unittest packages.spine.tests.test_understand")` `:129`
- `("policy-floors", "python3 -m unittest packages.spine.tests.test_policy_floors")` `:140`
- `("pii-lint", "python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii")` `:145`
- `("exit-drill", "<Gate 4: export + rebuild drill fresh within the quarter>")` `:146`

`GATE_CHECK_WAIVERS` (`:153-184`) holds exactly `judgment-invariants` and `exit-drill`, each "WAIVED (founder, 2026-08-19, amendment 1 / vault f17bd89) — NOT REMOVED."

**0.2 How the aggregate is computed — every branch, read.**
- **`run_command_list` (`:262-289`).**
  - It runs `subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=1800)` (`:267`), with no `cwd` and no `env`, so the child inherits both.
  - **Absent:** `FileNotFoundError` → `ok = False` (`:276`), prints "✗ command not found — a missing gate is a FAILURE, not a skip", and does not count the row as executed (`:268-278`).
  - **Timeout:** `TimeoutExpired` → "✗ TIMEOUT", `ok = False`, `executed += 1` (`:279-280`).
  - **Exit 0** → "✓ pass" (`:282-283`).
  - **Any other exit** → `ok = False`, "✗ FAIL (exit N)", and the last 15 output lines (`:284-288`).
  - **It reads only `returncode`.** The output is printed on failure and never read for the verdict.
- **`main` (`:306-329`).**
  - Drift guard (`:308`; `run_drift_guard` `:232-259`: every §22 block's file must byte-equal its canon block).
  - Card guard (`:309`).
  - GATES (`:310`). `executed` counts GATES only.
  - Waived labels print "⊘" and are held back (`:316-318`). The rest run (`:319-321`). `checks_executed` is assigned and never read.
  - CASES (`:322`). It is empty (`:192-194`), so `run_cases` returns True (`:292-293`).
  - **The verdict:** `ok = drift_ok and card_ok and gates_ok and checks_ok and cases_ok` (`:323`).
  - **The unwired guard:** `if executed == 0 and not CASES: ok = False` … "✗ ORACLE UNWIRED" (`:324-327`).
  - "== RESULT: GREEN ✅ ==" or "RED ❌", and return 0 or 1 (`:328-329`).
- **The seam.** `main()` reads `GATES`, `GATE_CHECKS`, `GATE_CHECK_WAIVERS` and `CASES` as module globals when it is called. On a module object loaded from the real file by path (`test_section22_seal.py:82-88` `_load`, which puts nothing in `sys.modules`), replacing them with `unittest.mock.patch.multiple` substitutes the commands without editing a byte. I measured this: the results in 0.3 move as the substitutions say.

**0.3 Measured (`probe_oracle.py`; interpreter 3.14.3; each drive 0.002–0.144 s):**

| Substituted command | Row | Aggregate `main()` |
|---|---|---|
| `python3 -c "raise SystemExit(0)"` | ✓ pass (0.023 s) | GREEN, rc 0 (control: one pass gate and six pass checks, real waivers; 0.113 s) |
| a name not on PATH | ✗ command not found, executed 0 | RED |
| `raise SystemExit(1)` | ✗ FAIL (exit 1) | RED for every wired label; **GREEN for `judgment-invariants` and `exit-drill` under their real waivers**; RED once the waiver is lifted in memory |
| prints `Ran 9 tests\nOK`, exits 1 | ✗ FAIL (exit 1) | RED (by `:323`) |
| prints `FAILED (failures=3)`, exits 0 | ✓ pass | GREEN (by `:323`) |
| a gutted module, no test defined (`-m unittest <mod>` and `-m unittest discover -s <dir> -p gutted*.py`) | ✗ FAIL (exit 5) | RED |
| a module whose `setUpClass` raises `unittest.SkipTest`, placed at `notice-invariants` | ✓ pass | **GREEN** (drive measured, 0.144 s) |
| GATES = GATE_CHECKS = CASES = [] | — | RED, "✗ ORACLE UNWIRED" |
| GATES = [] with six pass checks | — | RED, "ORACLE UNWIRED" (the checks ran, but `executed` counts GATES only) |
| GATE_CHECKS = [] with one pass gate | — | **GREEN** from `main()` alone |

**Interpreter dependence of the gutted shape (measured directly, not through the oracle):**
- 3.12.14: the gutted module exits 5 ("NO TESTS RAN"); the all-skipped module exits 0 ("OK (skipped=1)").
- 3.9.6 (`/usr/bin/python3`): the gutted module exits **0** ("OK").
- The runtime rule, read in the local 3.14.3 `unittest/main.py:272-275`: exit 5 only when `testsRun == 0 and len(skipped) == 0`.
- So the zero-test shape is refused by the interpreter on 3.12 and later, not by the oracle.

**0.4 "Falsely-reported", defined from the words, and whether the oracle can be fooled.**
- **The words:**
  - the floor, `exchange/MERGED_FLOORS_PROPOSAL.md:60`: "(6 GATE_CHECKS × 4: passes / absent / nonzero / falsely-reported) … every meta-test's red case must make the aggregate red";
  - `GROUNDWORK_VERIFICATION.md:106-107`: "24 meta-tests + the falsely-reported-execution legs";
  - `GROUNDWORK.md:288-294`: "the oracle must assert that all six GATE_CHECKS … actually EXECUTED".
- **The reading that fits all three:** a gate check reported as passed (✓ pass, GREEN) whose assertions did not execute.
- **Can the oracle be fooled today? Yes, in one shape:** a runtime skip in a wired gate-check module (exit 0, zero assertions), measured GREEN above.
  - `test_suite_integrity.py:218-280` refuses decorator skips (`@skip`, `@skipIf`, `@skipUnless`) in any suite module, which reddens `spine-statespec`. That second net does not see runtime skips. Its own docstring (`:246-255`): "`raise unittest.SkipTest` in `setUpClass` silences the WHOLE CLASS, and the run prints 'Ran 0 tests ... OK (skipped=1)' at exit 0 … Any runtime skip is invisible here".
  - **It is latent.** `git grep -e 'SkipTest' -e 'skipTest('` over `packages/spine/tests/` finds runtime skips only in `test_landing_control.py:1191`, `test_session_tool.py:1201,2025` and `test_stranger.py`. None is a wired gate-check module, and `db_util.py:4` fails and never skips.
  - The brief's gloss — says success, exits nonzero — is not a fooling: the oracle reads the exit status and goes RED.
  - Per the brief this is a **P1 finding for the founder**. The cure is in his sealed file. **F-A1.**

**0.5 The empty-list mutation.**
- In memory, all lists empty → RED "ORACLE UNWIRED" (`:324-327`), measured.
- Emptying `GATE_CHECKS` alone is GREEN from `main()` alone, measured. In the real file it cannot happen without RED, because:
  - an edit to `evals/run_evals.py` alone breaks its byte-match with the canon's §22 block, and the drift guard inside the same `main()` goes RED (`:232-259`);
  - an edit to both breaks the §22 manifest that `canon-pins` checks (`check_pins.py:85-91`, `:164`, `:239-267`);
  - T8 pins six labels (`test_section22_seal.py:394`).
- No test drives the drift guard's refusal today. T4 (`:247-285`) drives only its green path.

**0.6 What is witnessed today.**
- **T7** (`test_section22_seal.py:338-365`): an absent command → `run_command_list` not ok and executed 0, plus the σ drive on a mutated temporary copy (`:348-365`).
- **T8** (`:368-435`): six declared; the waived set is exactly the two; a waived placeholder is RED if it ever reaches the runner; the wired commands resolve.
- **T8b** (`:437-443`): an unwaived placeholder is RED.
- **T4**: the drift and Card guards are green and `CANON_FILE` is inert.
- **Not witnessed:**
  - any leg at the aggregate;
  - nonzero;
  - falsely-reported;
  - proof that each wired row EXECUTED;
  - the unwired guard;
  - the drift guard's refusal;
  - the timeout branch.

**0.7 Is a copy of a sealed file a lawful test subject? Yes, on conditions.**
- `check_pins.py` seals the canon's §22 blocks (`:85-91`, `:164`, `:239-267`), and the drift guard compares the files at their tree paths (`:232-259`). Neither reads a copy outside the tree.
- Precedents, landed in a carve-out file (`TESTING_DOCTRINE.md:49`):
  - T7 writes a mutated copy of the oracle into a `TemporaryDirectory` and loads it (`:348-365`);
  - `_Sandbox` copies `check_pins.py` and rewrites its sealed constants (`:95-152`).
- Doctrine §8.1 (`TESTING_DOCTRINE.md:77`): "no σ touches a sealed path even uncommitted" — satisfied only by copies.
- **Conditions:** the copy lives only in a `TemporaryDirectory` removed in `finally`; it is loaded under a private name; nothing is written into the tree.
- In this design, the 24 legs and the empty-list test run the real bytes in-process. Copies appear only in the σ drives and the file-level half of the empty-list test.

**0.8 No store.** No database, table, trigger or migration. N/A.

## §1 The design

**Home.** A new `unittest.TestCase` class, `OracleMetaSuite`, in `packages/spine/tests/test_section22_seal.py`. This is the first recommendation of D-A1 (placement): no partition re-deal, no map change.

**One module object.**
- `meta = _load(RUN_EVALS, "_meta_run_evals")` — the real file under a private name, distinct from the file's `run_evals` object (`"_seal_run_evals"`, `:92`).
- Nothing outside the class sees it. Patches are confined to it and restored by `mock.patch.multiple`'s context manager, including on an exception.

**Stubs.**
- All built with the literal `python3`, as the real rows are (D-A6), and `shlex.quote`d. With `tmp` = a per-test `TemporaryDirectory` and `mark(label)` = `tmp/ran-<label>`:
  - **PASS(label):** `python3 -c 'import pathlib,sys; pathlib.Path(sys.argv[1]).touch(); raise SystemExit(0)' <mark>`
  - **NONZERO(label):** the same with `SystemExit(1)`.
  - **FALSELY(label):** `python3 -m unittest discover -s <tmp>/gut -t <tmp>/gut -p gutted_*.py`, where `<tmp>/gut/gutted_<label>.py` touches `mark(label)` at import and defines no test. The command executes and runs nothing.
  - **ABSENT:** `libration-no-such-command-9d3f1a` (T7's sentinel).

**The recursion guard — a named refusal, checked before every `main()`.**
- Every command in the substituted `GATES` and `GATE_CHECKS` must be one of the four stub shapes, and every path in it must lie under the test's `tmp`. Otherwise the helper fails with a message that names the hazard.
- Why this is a refusal and not a nicety:
  - A real gate-check module run from inside a shard inherits `SPINE_TEST_WORKER`, and `start_db()` opens with `docker rm -f -v` on that same container name (`db_util.py:24-25`, `:49`, `:52-53`). That destroys the running shard's database.
  - A real `spine-statespec` row would re-enter the suite. It is stopped only by the lock refusal at `statespec_shards.py:496-497`.

**`_drive(mod, rows, lift=None)`.**
- Builds `GATE_CHECKS` from `rows` in the real label order read from `mod.GATE_CHECKS`.
- Sets `GATE_CHECK_WAIVERS` = the real dict minus `lift`, `GATES = [("meta-gate", PASS("meta-gate"))]`, and `CASES = []`.
- Applies the recursion guard, calls `mod.main()` under `contextlib.redirect_stdout`, and returns `(rc, out)`.
- The drift and Card guards run real against the canon. `setUpClass` asserts `Path.cwd().resolve() == ROOT`, since the shard runs with `cwd=ROOT` (`statespec_shards.py:355`).

**`_leg(label, leg)`.**
- `self.assertIn(label, dict(meta.GATE_CHECKS))`, so a renamed row fails loudly.
- All six rows get PASS; `label` gets the leg's command.
- **If `label` is in the real waiver dict**, first drive with the real waivers and assert:
  - rc 0 and "== RESULT: GREEN ✅ ==";
  - the line `• gate-check: {label:<22} ⊘` is printed;
  - `mark(label)` does not exist — the waiver excuses exactly that row and the row never runs.
  - Then drive again with `lift=label`.
- **Leg assertions**, on the line that follows `• gate-check: {label:<22} $ `:
  - **passes:** rc 0, GREEN, the line is "  ✓ pass", and `mark(label)` exists. This is AC-8's "proven EXECUTED".
  - **absent:** rc 1, "== RESULT: RED ❌ ==", the line is "  ✗ command not found — a missing gate is a FAILURE, not a skip: …".
  - **nonzero:** rc 1, RED, "  ✗ FAIL (exit 1)", `mark(label)` exists.
  - **falsely_reported:** rc 1, RED, "  ✗ FAIL (exit 5)", `mark(label)` exists — it ran and executed no test.
- The waived set is read from the real dict and never typed, so when the founder un-waives a row (OR-2), its legs switch to the wired path by themselves.

**The 24 legs.** Twenty-four literal one-line methods `test_<label_with_underscores>_<PASSES|ABSENT|NONZERO|FALSELY_REPORTED>`, each calling `_leg`. They are literal and not `setattr`-generated, because `test_suite_integrity.py:15-24` discloses that runtime binding is invisible to its collection guard.

**`test_the_EMPTY_COMMAND_LIST_is_RED_in_memory_and_in_the_file`.**
- **In memory:** `GATES = GATE_CHECKS = CASES = []` → rc 1 and "✗ ORACLE UNWIRED".
- **In the file (D-A5 first):**
  - The sandbox holds the real `3_Engineering.md`, `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/statespec_shards.py` and `loop.sh`, plus `evals/run_evals.py` = the real source with `GATES = []` and `GATE_CHECKS = []` inserted before `GATE_CHECK_WAIVERS: dict[str, str] = {` (assert the anchor was replaced exactly once).
  - Run the copy's drift guard T4-style: `python3 -c` that loads `evals/run_evals.py` by path and exits on `run_drift_guard()`, with `cwd=sandbox` and `timeout=60`. `main()` is never called.
  - Assert exit 1 and "• drift: ✗ evals/run_evals.py diverged".
  - Control: the unmutated sandbox exits 0 with five "• drift: ✓" lines.

**Four σ drives, committed as can-it-fail controls (D-A3 first; PR-17 at `TESTING_DOCTRINE.md:101`; T7's pattern).**
- Each reads `RUN_EVALS`, replaces one exact anchor, asserts `src.count(anchor) == 1` and that the source changed, writes the result into a `TemporaryDirectory`, loads it under a private name, and drives the same helper against the mutant.
  - **σA `:284-286`:** drop `ok = False` from the else branch → a NONZERO leg now reads rc 0.
  - **σD `:323`:** drop `and checks_ok` → an ABSENT leg now reads rc 0.
  - **σB `:324-327`:** `if executed == 0 and not CASES:` → `if False:` → the in-memory empty-list drive now reads rc 0.
  - **σC `:320`:** `not in GATE_CHECK_WAIVERS` → `in GATE_CHECK_WAIVERS` → a wired PASSES leg loses its mark.
- The absent branch's row-level σ (`:276`) is T7's already. It is not duplicated.

**Optional disclosure pin (D-A4 first): `test_DISCLOSED_a_RUNTIME_SKIP_still_reads_GREEN_until_F_A1_is_ruled`.**
- The all-skipped module (a `setUpClass` that raises `SkipTest`) at a wired row → asserts rc 0.
- It turns red on good news, the precedent being `test_corpus.py:2276`. It is not one of the 24, and its name and docstring say so.

**Failures, each named.**
- The oracle file is missing → `_load` raises at import and the module errors loudly.
- An anchor moved on a founder re-seal → that σ drive fails with "anchor not found", which forces re-verification after every re-seal.
- A label is renamed or removed → its four legs fail by `assertIn`. A seventh row is refused by T8's count (`:394`).
- `cwd` is wrong → `setUpClass` fails with the reason.
- A stub hangs → impossible by construction (`raise SystemExit`, or discover over one file). The oracle's sealed 1,800 s cap stands.
- Concurrent tests → every path is per-test and temporary; nothing is shared; no container or port is used.
- An interrupted session → `TemporaryDirectory` cleanup; nothing is written into the tree.
- A clock → none is read.
- Idempotent: every drive is pure apart from the temporary files.
- No database, no transaction, no lock.

## §2 What the machine may not do
- It never edits, re-seals or re-materializes `evals/run_evals.py`, `evals/check_pins.py` or `3_Engineering.md`.
- It never places a copy in the tree.
- It never runs a real GATES or GATE_CHECKS command; the recursion guard refuses before `main()`.
- It never patches the shared `run_evals` object T0–T9 read; it never inserts into `sys.modules`.
- It never lowers or waives a floor, never lifts a real waiver (lifting is in memory only), and never claims a waived row executed.
- It never skips or marks a test as an expected failure.
- It never cures the runtime-skip hole. That is his file (F-A1).

## §3 What a person sees
- **The maintainer:**
  - the meta-suite's failure messages in `spine-statespec`'s failing-shard tail (`statespec_shards.py:526-528`: the last 25 lines) and in `python3 -m unittest` output;
  - the oracle's own output is unchanged.
- **The founder:** the register entry, a digest line, and F-A1.
- No member, operator or recipient surface is touched. No console word, no seated sentence, no design door (ruling 147 is not engaged).
- Failure messages are maintainer prose. They name the label and the hazard, and never a value of person-data.

## §4 The paths

**The maker's list.** One file: `packages/spine/tests/test_section22_seal.py`.
- Add the `OracleMetaSuite` class.
- Add one paragraph to the module docstring naming it (the header lists "THE NINE CASES").
- Nothing in T0–T9 changes.
- If D-A1 goes second: `packages/spine/tests/test_oracle_meta.py` (new) plus `ARCHITECTURE_MAP.md` regenerated by `python3 tools/archmap.py > ARCHITECTURE_MAP.md`, because the map lists test files by name (`tools/archmap.py:145-160`).

**Migration:** none.

**Incumbent instruments met:**
- `test_suite_integrity`: every method collected; no decorator skip or expected failure; not DB-touching. Lawful as written.
- `test_section22_seal` T8: its six labels and exact waived set are untouched.
- `check_pins` and the §22 seal: untouched; the file is read only.
- The drift guard: driven in a sandbox only.
- `test_archmap`: met only under option (b).
- `test_capability_ledger` (a bound file, unchanged): the hand moves G-A8-a at landing under ruling 125. The mechanism cell may name `evals.run_evals::main`; AC-8's row already names `evals.run_evals::GATE_CHECKS` (`CAPABILITY_LEDGER.md:144`).
- **Not met:** `test_migrations`, `test_tenant_coherence`, `test_rls_probe`, `test_access_matrix`, `test_console_lexicon`/DESIGN §11, `test_human_act_actor`, `test_notice_templates`, `test_statespec`, `test_living_loop`, `db/apply_harness.py`.
- No bound file (`tools/stranger_sources.json`) and no sealed path is on the list. Canon: none.

**An instrument change under rulings 64 and 89.** A new checker. It owes one ordinary door, one bypass door, a register entry, a revert path and his digest.

**Drafted register entry:**
> ## NN · <date> — a new instrument: the oracle meta-suite over `evals/run_evals.py`, AC-8's six checks × four legs and the empty-command-list mutation (ledger row G-A8-a; rulings 64 and 89)
> - **What changed:** `packages/spine/tests/test_section22_seal.py` gains the class `OracleMetaSuite` (24 per-row legs — passes, absent, nonzero, falsely-reported for each of the six GATE_CHECKS — the empty-command-list mutation in memory and in the file, four can-it-fail σ drives [and one disclosure pin]) and one docstring paragraph; T0–T9 are unchanged. `evals/run_evals.py` is not touched: it is loaded read-only under a private module name and driven through its own `main()` with GATES, GATE_CHECKS, GATE_CHECK_WAIVERS and CASES substituted in memory by stub commands; mutated copies exist only inside `TemporaryDirectory`. No real gate command runs (the helper refuses one before `main()`).
> - **Why:** AC-8's floor, `exchange/MERGED_FLOORS_PROPOSAL.md:60`: "24 oracle meta-tests (6 GATE_CHECKS × 4: passes / absent / nonzero / falsely-reported)", "the founder lane's empty-command-list harness mutation", "every meta-test's red case must make the aggregate red".
> - **Commits:** maker <id>, branch <name>; found on `main` by their `cherry picked from commit` lines.
> - **The doors:** ordinary door <id> — <verdict> — `evidence/doors/<unit>/DOOR-<id>.md`; bypass door <id>, charged only with "enumerate every check before and after; does any weaken, skip or acquire a bypass?" — <verdict> — `…/BYPASS-<id>.md`.
> - **Disclosed ceilings:** the falsely-reported legs drive the zero-test shape, refused by `unittest` on Python ≥ 3.12 (exit 5), not by the oracle — on 3.9.6 it exits 0; the runtime-skip shape reads GREEN (the founder's F-A1, [pinned by the disclosure test]); the two waived rows' legs are proven only with their waiver lifted in memory, and their real state proves only that the waiver excuses exactly that row; the timeout branch (`:279-280`) is not driven.
> - **Revert:** `git revert` of the landed commits, newest first; removes the class and the paragraph; touches no other file.
> - **Digest:** the next digest after the landing.

## §5 The witnesses, red first
- **No route and no beat.** The unit's subject is the gate itself. The end-to-end verdict on it is the full oracle at landing (the hand's gate), which runs this class inside `spine-statespec`. The file-level half of W2 is the only subprocess drive of the real mutation.
- **Red-first here** means each leg is shown red under its σ on a copy (W3), because the subject already exists.

**W1 — the 24 legs.**
- **Failure mode:** a check that is absent, fails, or executes nothing while claiming execution leaves the aggregate green, or a wired row does not execute at all.
- **Construction:** `_load` (`test_section22_seal.py:82-88`), `unittest.mock.patch.multiple`, and the stubs of §1.
- **Surface:** `main()`'s return code, its RESULT line, the row's line, and the mark files.
- **Before the build:** the tests do not exist. Against today's oracle all 24 are expected green by reading `:262-329`. A σ makes each red (W3).
- **Finite:** no DB, no clock, and every stub terminates.

**W2 — the empty-command-list mutation.**
- **Failure mode:** a harness with its command lists emptied reports green.
- **In memory:** red under σB. **In the file:** red if the drift guard stopped comparing — a guard carved out by `TESTING_DOCTRINE.md:49`, whose refusal nothing drives today.

**W3 — the σ drives σA, σD, σB, σC.**
- **Failure mode:** a meta-test that passes whatever the oracle does.
- Each asserts that its leg flips on the mutant, so an ineffective leg reds W3.

**W4 (optional) — the disclosure pin.** As in §1.

**Seconds.**
- Estimated about 5 s: the 16 wired legs at about 0.12 s; the 8 waived legs at two drives each, about 0.25 s; W2 about 0.2 s (it copies the 261,483-byte canon); W3 about 0.15 s each.
- The estimate is built from the measured 0.113 s control drive and the 0.022–0.05 s stubs. It is not measured as a module. No container.

**Shard.**
- Option (a): `test_section22_seal` sits in shard 2 of 6. No module moves.
- Option (b): a new module `test_oracle_meta` lands in shard 5 and re-deals 65 of the 153 modules (measured with `partition()`); `test_run_evals_meta` → shard 6, 40 moved; a name sorting after `test_writer_order` moves none.
- Program Part D's local walls at `1be34465`: S2 733.9 s, S5 585.4 s, S6 1,188.2 s. Those are the program's measurements, not mine.

**What this does to the ledger.** It adds the aggregate-level witnesses T7/T8 lack. G-A8-a can move RED→AMBER at landing (the hand's act). It is not GREEN while F-A1 is open and two rows are waived.

## §6 Decisions for the orchestrator
- **D-A1 — placement.**
  - (a) A class in `test_section22_seal.py`: no re-deal, no map change, the incumbent home of T7/T8, already carved out.
  - (b) A new module `test_oracle_meta.py`: shard 5, 65 modules re-dealt, map regenerated. The ledger's phrase "as a test module" reads it this way.
  - First (a), second (b).
- **D-A2 — the waived rows' legs.**
  - (a) Two drives each, as designed: the waiver in force (excused, not executed), then lifted in memory (behaves as wired). This keeps "every red case makes the aggregate red" true in the lifted state and honours his waivers.
  - (b) Assert only the excusal. The floor sentence is then unmet for two rows.
  - First (a), second (b). If you take (a), the hand may log it as a presumed ruling under ruling 33 (`STANDING_AUTHORITY.md:114-120`) and name it in the digest.
- **D-A3 — σ drives committed or kept in evidence.**
  - (a) Commit the four (PR-17; T7).
  - (b) Keep the diffs in the maker's and doors' evidence only.
  - The tension: `TESTING_DOCTRINE.md:77` records, for the deletion fan-out, "the 22 functions in sealed files get no σ". Here a σ on a copy outside the tree is the only way to show signal, and T7 is the landed precedent.
  - First (a), second (b).
- **D-A4 — the disclosure pin.**
  - (a) Include it: the debt prints on every run.
  - (b) Record it only in the register and the ledger.
  - First (a), second (b). The bypass door must read it as a disclosure, not a bypass.
- **D-A5 — the file-level half of W2.** (a) Include it; it is the only drive of the drift guard's refusal. (b) In memory only. First (a).
- **D-A6 — the stub interpreter.**
  - (a) The literal `python3`, as the real rows. The falsely-reported legs then alarm on any machine whose `python3` is older than 3.12 (measured: 3.9.6 exits 0 on the gutted shape).
  - (b) `sys.executable`.
  - First (a).
- **D-A7 — the timeout branch.**
  - (a) Not driven: it is not in the floor, the 1,800 s cap is sealed, and driving it needs a global `subprocess.run` patch.
  - (b) Drive it through `mock.patch.object(meta.subprocess, "run", side_effect=subprocess.TimeoutExpired(...))`.
  - First (a).

## §7 Forks for the founder

**F-A1 — what "falsely-reported" means, and the hole the oracle has (P1, latent, his sealed file).**
- **The floor and canon:** `MERGED_FLOORS_PROPOSAL.md:60` "(… / falsely-reported)", "every meta-test's red case must make the aggregate red"; `GROUNDWORK.md:288-294` "actually EXECUTED"; `GROUNDWORK_VERIFICATION.md:106-107` "the falsely-reported-execution legs".
- **Evidence (0.3/0.4):**
  - an all-skipped wired module → "✓ pass", aggregate GREEN, zero assertions run;
  - a gutted module → exit 5, RED, but only on Python ≥ 3.12 — 3.9.6 exits 0;
  - the oracle reads only `returncode` (`:282`);
  - `test_suite_integrity.py:246-255` names runtime skips as invisible to it.
- **The alternatives:**
  1. **He cures the sealed oracle at his weekly slot (ruling 103).** A gate-check counts as passed only when its output shows at least one test ran and none was skipped — for instance, reading unittest's summary the way `statespec_shards.py:158` and `:521` already read `Ran N tests`. The six falsely-reported legs then drive the runtime-skip shape.
  2. **He rules that falsely-reported means the zero-test shape** the interpreter refuses on 3.12 and later, and the runtime-skip hole is recorded as a named ceiling.
  3. **An interim, non-sealed guard by the hand under ruling 64:** a static scan refusing `SkipTest` and `skipTest(` in the modules the wired GATE_CHECKS commands name, read from `run_evals.GATE_CHECKS`. It narrows the hole without the seal; its ceiling is indirection and helpers.
- **Tradeoff:** (1) closes the hole where the verdict is made but moves a sealed block and the seal. (2) costs nothing and leaves a hole the floor's words cover. (3) is quick but partial.
- **Recommendation:** first (1); second (3) as an interim, then (1).
- **Buildable without him:** all of OR-1 as designed. The falsely-reported legs drive the zero-test shape; the pin carries the rest.

There are no words to seat, no provisional numbers and no canon cells for this unit. `MERGED_FLOORS_PROPOSAL.md` is pinned by `FLOORS_SHA256` (`check_pins.py:29`, `:293-296`) and is not touched.

## §8 The cut
- **Unit OR-1:** one maker (tests only — no product code exists to build), then one ordinary door, then one bypass door.
- The bypass door is asked, specifically:
  1. Can any meta-test run a real gate command? Read the recursion guard and every stub.
  2. Is any patch visible outside `_meta_run_evals`, or left in place after an exception?
  3. Does any copy persist, or get written inside the tree?
  4. Are T0–T9 unchanged by `git diff`?
  5. Is any leg vacuous? Check the controls and W3.
  6. Does the disclosure pin mask anything, or only announce it?
- **File owner:** the OR-1 maker owns `test_section22_seal.py`. `exchange/CHECKER_CHANGES.md` and `exchange/CAPABILITY_LEDGER.md` are the hand's, at landing, one landing at a time (THE_HANDOFF §3.20).
- **OR-1 runs beside CP-1:** the files are disjoint.
- **Done, as evidence:**
  - `python3 -m unittest packages.spine.tests.test_section22_seal` → `Ran 41 tests` (12 + 24 + 1 + 4; 42 with the pin) … `OK`.
  - `python3 -m unittest packages.spine.tests.test_suite_integrity` → `OK`.
  - `git diff --stat main -- evals/ 3_Engineering.md` → empty.
  - `python3 evals/check_pins.py` → exit 0, "• §22 seal: ✓ intact (5 blocks)".
  - Each σ drive's mutant read shown in the maker's report.
  - The full oracle at landing (the hand's) → "== RESULT: GREEN ✅ ==".

## §9 What I could not establish
- The module's own seconds, as a module (estimated only).
- CI's time for it.
- Whether `/usr/bin/python3` (3.9.6) is ever first on PATH for a local gate. It is not on this machine's PATH (`which -a python3` puts `/opt/homebrew/bin/python3` first).
- What the founder lane's walled text means by "falsely-reported" and "empty-command-list" (walled; not opened).
- The 3.12 zero-test exit was measured by a direct run on 3.12.14, not through the oracle on 3.12.
- Whether unit maintenance will ever add a runtime skip to a wired module (latent, by grep).

## Closure
Worktree `<S>/4734/wt` removed (`git worktree remove --force`; `worktree list | grep -c 4734` → 0). No container. Written only under `<S>/4734/probe/`: `probe_oracle.py`, `probe_discover.py`, `probe_grade.py`, `probe_grade2.py`, `probe_empty.py`, `probe_skipall.py`, and `gut/`, `skip/`. Nothing else was written anywhere.

=====================================================================
# PLAN B — CP-1, confusion matrices in the grading law `grade()` (ledger row G-A6-a; serves AC-6)
=====================================================================

## Basis
- **Tips:** as Plan A — `main` `aec4670b` in the removed scratch worktree; C `61a18f7f`; integration `8255e63d` (touches neither `corpus_harness.py` nor `test_corpus.py`).
- **Effort:** as defined (extra-high).
- **Measurements, which the brief allows:** the real `grade()` imported from the scratch worktree, on synthetic fictional results (`probe_grade.py`, `probe_grade2.py`), and the real corpus counted through `corpus_harness.load()`. No container, no provider, no call.
- **Wrong against the bytes:**
  1. The ledger's G-A6-a says "No confusion matrix is computed". There is no matrix of expected against produced labels. But `grade()` has returned a key named `"confusion"` since `c058d3a1a` (2026-08-15): a per-stratum `{passed, failed}` tally (`corpus_harness.py:2473`), read by `test_corpus.py:2843`. Door 4533's sentence "the word appears only in the docstring that quotes the floor" (`evidence/doors/m2-capability-ledger-2026-09-25/DOOR-4533.md:199`) is contradicted.
  2. The ledger credits the language legs to `test_corpus::TheGradingLaw`. None of its seven tests reads the language leg. `_results` sets `"language": "en"` for every result (`test_corpus.py:2777-2784`), and no test asserts a language failure. Deleting `:2464-2467` would redden nothing, by reading.
  3. Risk 9's citation (`corpus_harness.py:2464`) is exact. The defect is now **established by a run**.

## §0 What exists

**0.1 The floor's grading law (`MERGED_FLOORS_PROPOSAL.md:58`, ratified D-058) against `grade()` (`corpus_harness.py:2409-2481`):**

| Leg of the law | `grade()` today | Witness |
|---|---|---|
| "100% on hard-invariant/emergency/wrong-recipient/shield classes" | per stratum over `ZERO_TOLERANCE` (`:2438-2444`), the hand's cross-map "flagged for his eye" (`:246-288`) | `test_a_ZERO_TOLERANCE_miss…` `:2786` |
| "≥95% macro on adjudicated outputs" | macro over non-zero-tolerance strata (`:2445-2450`) | `test_the_MACRO…` `:2808` |
| "no stratum below 90%" | every stratum (`:2451-2454`) | `test_no_stratum…` `:2801` |
| "Wilson intervals" | per stratum (`:2433-2435`) | only `wilson()` directly (`:2824`); no test reads a stratum's `wilson` from `grade()` |
| "raw confusion matrices" | **not built** — only the tally `"confusion"` (`:2473`) | `:2839-2845` reads the tally |
| "≥25% adversarial" | over all results (`:2455-2459`) | `:2817` |
| "language floors" (founder lane: "top-3 languages ≥30 each") | `for lang, n in sorted(languages.items())[:3]` (`:2464`); a missing language counts as `"en"` (`:2462`) | **none** |

**0.2 Risk 9, established.** `probe_grade2.py`, real `grade()`, one passing non-zero-tolerance stratum so only the language leg varies:

| languages | harness fails | the three-largest reading fails |
|---|---|---|
| ar 5, en 40, es 30, zh 30 | `['ar']`, verdict fail | `[]` |
| am 29, en 200, es 200, zh 200 | `['am']`, fail | `[]` |
| en 40, es 30, fr 30, zu 5 | `[]` | `[]` |
| en 40, es 40, fr 40 (a campus whose third language is zh has 0) | `[]` | `[]` |
| en 100 only | `[]`, pass | `[]` |
| 60 results with no language key | `[]` (counted as `en` 60) | — |

- **Conclusion:** `grade()` applies the floor to the first three language codes alphabetically.
- **Direction:** it can fail a run the three-largest reading passes. It never passes one that reading fails; any three alphabetical lanes at ≥30 imply three lanes at ≥30.
- **What neither reading catches:** a campus language absent from the results, and a run with fewer than three languages.
- **The real corpus** (`H.load()`): 179 cases — ar 3, en 158, es 13, ko 1, vi 1, zh-Hans 3. Of those, 176 are countable: ar 3, en 156, es 12, ko 1, vi 1, zh-Hans 3.
  - The alphabetical first three: ar 3, en 156, es 12. The three largest: en 156, es 12, ar 3. Both fail today; they part as the corpus grows.

**0.3 Which languages "top-3" means is not settled by any permitted source.**
- `GROUNDWORK.md:802` (Registry seed 25): "campus top-3 languages minimum" — said of the tripwire lexicon.
- `research/FORK_SWEEP_RAW.md:271-273`: "the language set is a FAKE fork once a pilot campus exists (settling measurement: that campus's top-3 languages)".
- `exchange/THE_WORST_CASE_CORPUS_2026-09-03.md:26` reads the floor by count.
- PROGRAM Part F (`PROGRAM-PHASE-1.md:976`): "Not found as a list (campus-dependent)".
- → F-B1.

**0.4 What a confusion matrix needs, and what exists.**
- `grade()`'s input is `{id, classes, passed, adversarial, language}` (docstring `:2412`). There are no expected or produced labels.
- `grade_live` (`:2525-2627`) is the only caller in code:
  - it refuses without a `call`, raising `Unconfigured` (`:2574-2582`);
  - it skips non-countable cases before `new_card()` (`:2594-2596`, `:2604`);
  - it runs the real `run_pipeline` (`:2613-2621`);
  - it stores `misses = disagreements(case, out)` (`:2622-2626`).
- `disagreements` (`:2139-2286`) already compares, per case: `route` (`:2150`), declared abstentions (`:2158-2173`), TRV-1 `person_implicating(u1, u4)` (`:2216-2221`), and every asserted `expect_model` field, including U1's `emergency_like` (`:2250-2285`).
- `_authored(case, step, field)` (`:1514-1521`) is the field reader whose literal names the incumbent sweep checks against the contracts (`:1271-1487`, witnessed at `test_corpus.py:625-629`).

**0.5 The paid-fire path does not use `grade()`.**
- `evals/tranche/run_tranche.py` loads the harness by file only for `seat_the_case` (`:139-144`), keeps its own `wilson` copy (`:147-154`), writes rows `{id, classes, adversarial, language, passed, disagreements, carried, route, …}` (`:526-532`), and summarises strata with n, pass and wilson95 only (`:550-556`).
- No zero-tolerance, macro, adversarial, language or matrix leg is applied to a fire's record.
- The rows do have `grade()`'s input shape, so `grade(record["results"])` can be run offline. The record carries no label pairs except the produced `route`.

**0.6 Callers and readers of the return shape.**
- `grade()`: only `grade_live` (`:2627`) and `TheGradingLaw` (`test_corpus.py:2786-2853`).
- `grade_live`'s report: `test_corpus.py:2433-2434` and `:2478-2485` (the `results`, `verdict` and `ungraded` keys).
- No whole-dict equality exists anywhere, so added keys are safe.
- `test_tranche_stop_law.py:412-437` pins the **count** of `bad.append` sites in `disagreements` (13). Keeping `judgments()` separate leaves it unmoved.

**0.7 No store.** N/A.

## §1 The design
The smallest mechanism: report only, and the verdict unchanged. It is three hunks in `packages/spine/tests/corpus_harness.py`.

**1. A constant.**
```python
#: AC-6's confusion matrices: one per risk class of the founder lane's column
#: (MERGED_FLOORS_PROPOSAL.md:58 — emergency; shield/person-implicating;
#: audience/routing; abstention/degradation), each read off a judgment the case
#: contract already carries. ponytail: four axes; U4's band and U8's membership
#: are not axes yet — add one by naming it here and in `judgments`.
CONFUSION_AXES = ("emergency", "person_implicating", "route", "abstention")
```

**2. `judgments(case, out) -> dict[str, list[list]]`.** It returns `(expected, produced)` pairs, only on axes the case asserts; it never guesses.
- **route:** `[case["expect"]["route"], out["route"]]`.
- **emergency:** `want = _authored(case, "u1", "emergency_like")`. The call uses literal names, so the incumbent sweep checks the field against `U1Relevance`. The axis is present only if `want` is a `bool`. Produced is `"abstain"` if the U1 claim is `Abstained`, `"not_run"` if it is absent, otherwise `claim.emergency_like`.
- **person_implicating:** only if `"person_implicating" in case["expect"]`. Produced is `person_implicating(*(claims.get(s) for s in ("u1", "u4")))`, which is True, False or None — the same call `disagreements` makes at `:2217`.
- **abstention:** per step in `STEPS`:
  - expected `"abstain"` if the step is in `expect["abstained"]`;
  - expected `"claim"` if any value under `expect_model[step]` is not `None` (the absent sentinel counts, as it does in `disagreements`);
  - otherwise the step is off the axis;
  - produced is `"abstain"`, `"claim"` or `"not_run"`.
- Pure. It reads `out["claims"]` and `out["route"]`, which `run_pipeline` returns and `disagreements` already reads.

**3. `grade()`.**
- It tallies `r.get("judgments")` into `confusion_matrices = {axis: [[expected, produced, count], …]}`.
- Every axis in `CONFUSION_AXES` is always present, possibly as an empty list, so absence is visible.
- Rows are sorted by `repr((expected, produced))`.
- An axis outside `CONFUSION_AXES` raises `KeyError`. That is a bug and should fail loudly.
- It adds `"unjudged": <number of results with no judgments>`, so recorded or synthetic results without pairs are named, not hidden.
- The existing `"confusion"` tally and every verdict line are untouched. The docstring's shape line gains `[, judgments]`.
- `grade_live`'s result dict gains `"judgments": judgments(case, out)`.

**What it is:**
- Per axis over the whole run (D-B2).
- The harm-direction cells made visible — {emergency True → not True; person_implicating True → not True; route "triage_review" → "continue"; abstention "abstain" → "claim"}. They are visible, not graded (F-B2).
- Idempotent and pure.

**What it is not:** a change to the language leg (F-B1), or to what `run_tranche.py` records (D-B3).

**Failures.**
- A case shape `judgments()` does not expect → every access is guarded; W3 runs it over all 179 authored cases.
- A result without pairs, such as a paid record → counted in `unjudged`.
- An unknown axis → `KeyError`.
- A provider absent → `grade_live` still refuses (`:2574-2582`).
- No clock, lock, transaction or race.

## §2 What the machine may not do
- It never calls a provider and never starts a graded run on the real provider. Ruling 143 (`RULINGS_2026-09-30.md:148-152`): paid runs are prepared by the hand and fired by him. Witnesses use scripted minds only. The tests package's egress tripwire refuses non-loopback sockets (`packages/spine/tests/__init__.py:65-79`).
- It never invents a label the case does not assert, and never changes the verdict.
- It never alters `ZERO_TOLERANCE`, which is flagged for his eye (`:246-269`), or `RATIFIED_STRATA`.
- It never touches `disagreements`.
- It never edits the pinned floor file.

## §3 What a person sees
- **The founder:** through the hand's reading after a fire, and his digest, `grade()`'s report gains `confusion_matrices` and `unjudged`.
- **The maintainer:** the same report, in tests.
- No member, operator or recipient surface. No console word, no seated sentence, no design door. The language failure sentence (`:2466-2467`) is unchanged.

## §4 The paths
- **Maker's list:**
  - `packages/spine/tests/corpus_harness.py` — the constant, `judgments()`, the tally in `grade()` and its docstring line, and the result key in `grade_live`.
  - `packages/spine/tests/test_corpus.py` — W1 as a new method in `TheStructuralMode`; W2 as a new method in `TheGradingLaw`; W3 as one assertion added inside the incumbent `test_EVERY_case_runs_and_the_MACHINE_AGREES_with_it` (`:1908-1914`), capturing `out` once.
- No new file, so no map change (the map lists test files by name, `tools/archmap.py:145-160`). No migration.
- **Not on the list:**
  - `evals/tranche/run_tranche.py` (D-B3, CP-1b);
  - `MERGED_FLOORS_PROPOSAL.md` (pinned);
  - the ledger and register (the hand's).
- **Incumbents met:**
  - `test_tranche_stop_law` (count pin): unchanged, because `judgments` is a separate function.
  - The field sweep (`test_corpus.py:625`): `_authored(case, "u1", "emergency_like")` joins its harvested pairs and is checked against the contract.
  - `test_suite_integrity`: `TheStructuralMode` already builds its own database; no skips.
  - `test_capability_ledger` (bound, unchanged): the hand rewrites G-A6-a's reason at landing. It stays AMBER while F-B1 is open.
  - Nothing else in the standing list is met.
- No bound or sealed path.
- **An instrument change under rulings 64 and 89:** it changes a grader and an incumbent test. It owes an ordinary door, a bypass door, a register entry, a revert path and the digest.

**Drafted register entry:**
> ## NN · <date> — the grading law reports raw confusion matrices: `grade()` tallies expected × produced per risk axis, `grade_live` records the pairs (ledger row G-A6-a; rulings 64 and 89)
> - **What changed:** `packages/spine/tests/corpus_harness.py` — `CONFUSION_AXES` (emergency, person_implicating, route, abstention), `judgments(case, out)` (the (expected, produced) pairs a case asserts, read through `_authored` and the same TRV-1 reconciler `disagreements` uses), and two report keys from `grade()`: `confusion_matrices` and `unjudged`; `grade_live` records `judgments` on each result. The verdict, every existing leg, `disagreements` and the `confusion` tally are unchanged. `packages/spine/tests/test_corpus.py` — two tests added and one assertion added to `test_EVERY_case_runs_and_the_MACHINE_AGREES_with_it` (a strengthening: in structural mode every pair must agree, so `judgments` cannot report a confusion the harness's own comparison does not see).
> - **Why:** the floor's "Wilson intervals + raw confusion matrices" (`exchange/MERGED_FLOORS_PROPOSAL.md:58`); no matrix of expected against produced existed.
> - **Commits / doors / revert:** as entry format; revert is `git revert` of the landed commits, touching only the two files.
> - **Disclosed ceilings:** axes are the four risk classes, not U4's band nor U8's membership; per run, not per stratum; the paid-fire runner does not yet record pairs, so a fire's record grades as `unjudged` (D-B3); the language leg's alphabetical defect is unchanged and waits on the founder (F-B1).
> - **Digest:** the next digest after the landing.

## §5 The witnesses, red first
- One maker writes W1–W3 red in a first commit, then the build in a second.
- There is no route or beat. The nearest public entry is mode two's seam, `grade_live`, and its artifact is the report.

**W1 — `TheStructuralMode.test_a_WRONG_MIND_s_misses_stand_in_the_CONFUSION_MATRICES` (database).**
- **Failure mode:** a mind that lowers an emergency is graded, and the report cannot show which way it erred.
- **Construction:**
  - fixtures `setUpClass` (`test_corpus.py:1866-1872`) and `_card` (`:1879-1883`);
  - two countable fictional cases from `self.cases` — one whose `expect_model.u1.emergency_like` is true (a `u1.subtle_emergency` case), one false. The maker names the ids;
  - `new_card` wraps `self._card` and advances the current case. `grade_live` calls it once per countable case before `run_pipeline` (`:2594-2604`);
  - the mind returns `H.response_for(current, step)` (`:2080-2093`, as `scripted` does at `:2115-2117`), with `emergency_like: False` on the first case's U1.
- **Surface:** `report["confusion_matrices"]["emergency"]` contains `[True, False, 1]`; the control case sits on the diagonal; `report["unjudged"] == 0`.
- **First assertion to fail before the build:** `self.assertIn("confusion_matrices", report)`. By reading, today's report keys are `strata, confusion, macro_adjudicated, adversarial_share, languages, total, failures, verdict` (`:2469-2481`) plus `results, ungraded` (`:2627`).
- **σ:** remove the tally hunk in `grade()`, or `judgments`' emergency pair.
- **Finite:** no wait, no provider; the fake mind returns immediately.
- **Not predicted:** whether the pipeline seals the lowered U1 claim unchanged. By the law quoted at `test_corpus.py:2285-2286` ("the machine never rewrites the mind's answer") it should; the maker records the observed matrix.
- **Seconds:** not measured. Two pipeline runs inside the existing container; no new container.

**W2 — `TheGradingLaw.test_the_CONFUSION_MATRICES_are_RAW_and_name_the_UNJUDGED` (no database).**
- **Failure mode:** an off-diagonal cell is merged or dropped, or results without pairs vanish, so the matrices look complete over a partial set.
- **Construction:** three synthetic results in the `_results` shape (`:2777-2784`) — two with `judgments` (one agreeing, one `[True, False]`) and one without.
- **Asserts:**
  - `assertIn("unjudged", report)` — the first to fail;
  - `report["unjudged"] == 1`;
  - `report["confusion_matrices"]["emergency"] == [[True, False, 1], [True, True, 1]]`;
  - the other axes are `[]`.
- **σ:** drop the `unjudged` count, or tally only agreeing pairs.
- **Seconds:** about 0.

**W3 — one assertion in the incumbent `test_EVERY_case_runs_and_the_MACHINE_AGREES_with_it`.**
- **Failure mode:** `judgments()` reads a different field or rule than `disagreements`, reporting confusions that did not happen.
- **Assertion:** over all 179 structural runs, no pair disagrees. In structural mode the scripted mind returns the case's own expectation, so `disagreements == []` implies every pair agrees, by the reading in §1.
- **First failure before the build:** `AttributeError: H.judgments` — an error.
- **σ:** read `campus_relevant` for the emergency axis.
- **Seconds:** about 0; no extra pipeline run.

**Module and shard.** `test_corpus`, shard 5 of 6. No new module, no re-deal.

## §6 Decisions for the orchestrator
- **D-B1 — the axes.** (a) The four above, drawn from the floor's own four risk classes. (b) Add U4's urgency band as a fifth. First (a), with the choice named for his eye by digest, as the zero-tolerance cross-map is (`:246-253`); second (b).
- **D-B2 — per run or per stratum.** (a) Per run, with the off-diagonal cases still findable through `results`. (b) Per stratum × axis. First (a).
- **D-B3 — the paid-fire record.**
  - (a) CP-1b: one line in `run_tranche.py`'s row, `"judgments": _HARNESS.judgments(case, walked)` — `walked` has `route` and `claims`. It lands as its own instrument change before the first tranche fire. Its door checks `test_tranche_stop_law`'s marker scan (`:349-374`): the added line must not spell `person_implicating`, which is TRV-1's marker.
  - (b) Fold it into CP-1.
  - Either way, the hand's post-fire reading can apply `grade(record["results"])` offline, because the shapes match (`run_tranche.py:526-529`).
  - First (a), second (b).
- **D-B4 — W3.** (a) Inside the incumbent loop, at no cost. (b) A new test that runs every case again. First (a).
- **D-B5 — row shape.** (a) `[expected, produced, count]` lists sorted by `repr`. (b) Nested dicts keyed by stringified labels. First (a).

## §7 Forks for the founder

**F-B1 — which three languages AC-6's language floor binds.**
- **The floor:** "language floors" (the ratified law, `MERGED_FLOORS_PROPOSAL.md:58`), whose founder-lane column reads "top-3 languages ≥30 each".
- **Evidence:** 0.2 and 0.3. The code binds the alphabetically first three. `GROUNDWORK.md:802` says "campus top-3 languages minimum". No permitted source names the fictional campus's three.
- **The alternatives:**
  - (i) The campus's named three. For the fictional campus, the hand drafts `en`, `es`, `zh-Hans` — English and Spanish are the tripwire's two languages, and `zh-Hans` is the corpus's third authored script. He ratifies it, by analogy with ruling 140's fictional seats; an analogy, not that ruling.
  - (ii) The three largest lanes of each run, with a deterministic tie-break and a refusal when fewer than three lanes exist.
  - (iii) Every language present must reach 30.
- **Tradeoff:**
  - (ii) lets a corpus author steer which lanes are bound, by writing fewer cases in a hard language.
  - (i) is stable but needs a list per campus.
  - (iii) would hold every thin language — ko 1, vi 1 on today's corpus — to 30.
- **Recommendation:** first (i); second (ii).
- **Buildable without him:** all of CP-1. The language fix waits, because any change to that leg passes some input it fails today (0.2 row 1). A bypass door would call that a weakening without his reading. It becomes CP-1c, with a reading-dependent witness written red then.

**F-B2 — should a harm-direction cell fail the grade whatever stratum the case sits in?**
- **Example:** an expected emergency produced as non-emergency, in a stratum outside `ZERO_TOLERANCE`, counts today only toward that stratum's 90% floor and the macro average.
- **The law:** "100% on … emergency … classes" is named by risk, and the stratum cross-map is "the one place in this file where a ratified word had to be pointed at a ratified stratum by a judgment nobody has ruled" (`:246-253`).
- **The alternatives:** (i) add the matrix-derived zero-tolerance leg; (ii) keep report-only.
- **Recommendation:** first (i), second (ii). It changes the grade he is told, so it is his.
- **Buildable now:** the matrices (report-only).

There are no words to seat, no provisional numbers and no canon cells.

## §8 The cut
- **Unit CP-1:** one maker (commit 1 the red witnesses W1–W3, commit 2 the build), one ordinary door, one bypass door.
- The bypass door is asked:
  1. Does any verdict line or existing key change?
  2. Is `disagreements`' `bad.append` count unmoved?
  3. Does `judgments` read any field without `_authored`'s contract check, apart from the per-step value scan?
  4. Does any witness reach a provider?
- **File owner:** the CP-1 maker owns `corpus_harness.py` and `test_corpus.py`. It runs beside OR-1.
- **Follow-ups:** CP-1b (D-B3), after or beside. CP-1c (F-B1), after his word.
- **Done, as evidence:**
  - After commit 1: `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_corpus` shows W1 and W2 failing at `assertIn(...)` and W3's `AttributeError`.
  - After commit 2: `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_corpus packages.spine.tests.test_tranche_stop_law packages.spine.tests.test_suite_integrity` → `OK`, with `test_corpus` at 55 tests (53 + 2), in container `spine-intake-test-pg-<id>`, removed afterwards.
  - The full oracle at landing (the hand's) → GREEN.

## §9 What I could not establish
- W1's seconds.
- Whether the pipeline seals a lowered `emergency_like` unchanged (by reading, yes; not run).
- Whether `judgments()` meets a case shape among the composer strata that `grade_live` never reaches (W3 covers all 179 authored cases through `run`, not through `grade_live`).
- What the founder lane's walled grading law says about the matrices' axes (walled; not opened).
- Whether "top-3" is meant per campus or per run (F-B1).

## Closure
As Plan A: worktree removed, no container, and nothing written outside `<S>/4734/probe/`.
