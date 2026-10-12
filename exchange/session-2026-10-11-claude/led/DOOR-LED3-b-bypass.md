# DOOR-LED3-b: third-vantage bypass door (ruling 64(b)) over `claude/led3-shadow-refusal-4873`. Worker 4885

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. The commit and edits this door saw appear in the worktree are the LED-3 cure the hand sent to the maker while this door was reviewing — the hand's error; the door judged b51c980b from an archive by sha.*

----

**I did not try to save the file.** The harness tells sub-agents not to write report `.md` files, and that outranks the brief's "also try". This text is the whole report, for the root to save at `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/led/DOOR-LED3-b-bypass.md`. Clock: 2026-10-11 05:03 IST (`date`).

**Subject.** BEFORE is `5394d7f0e`; AFTER is `b51c980b42ba5fc1ce6d0d0cdfbce445c9e74a90`. `git diff --name-status` over that range touches 6 paths: `M tools/stranger.py`, `M packages/spine/tests/test_stranger.py`, and 4 new files under `exchange/led3-shadow-refusal-2026-10-11/`. Nothing else in the checker set changed: `git diff --quiet` over `evals/ scripts/ .github/ stranger_capture.py tools/session.py tools/stranger_sources.json tools/stranger_ceremony.py tools/ledger_disposition.py test_capability_ledger.py verifier/` exited 0.

**W moved during my run, and not by me.** My commands against W were only `archive`, `diff`, `show`, `grep`, `log`, `status` and `rev-parse`. By the end, `git -C W rev-parse HEAD` gave `8f5acd95a`, a commit at 05:01:30 +0530 titled "…the drift witness names its refusal (door 4886 B1)". Three `exchange/led3-…/REGISTER*` files also showed as modified and uncommitted. I judged only `b51c980b4`, from an archive taken by sha. I did not review `8f5acd95a`.

**Method.** I made `git archive` copies of both shas. The walled paths were excluded, and `grep -c` of each tar listing for walled patterns gave `0`. BEFORE got LED-2's forward diff and AFTER got LED-3's; `git apply` returned 0 for each, and `cmp` against each postimage returned 0. Each sabotage ran in its own `cp -Rc` clone under `<scratchpad>/4885/`. Every run used `python3 -I -B`, except two: the stranger-child and verifier stdlib-shadow drives ran as scripts under `-B`, to reproduce their real `sys.path[0]`. The module runs for `capability_ledger` used `-B -P`, because psycopg is installed in the user site. Python 3.14.3, macOS. Controls: `test_stranger` gives BEFORE `Ran 34 … OK` and AFTER `Ran 35 … OK`; `check_source` gives `OK; files bound: 15` in both.

## 1. Before and after

**`check_source`** (BEFORE line → AFTER line, `tools/stranger.py`):

| id | check | lines | status |
|---|---|---|---|
| S1 | `required_ids == capture.REQUIRED` | 134 → 135 | unchanged |
| S2 | register keys equal the hard-coded coverage set (15) | 137-150 → 138-151 | unchanged |
| S3 | per-file sha256 | 151-153 → 152-154 | unchanged |
| S4 | re-check after replay; `validate_child` re-reads | 185, 237 → 199, 251 | unchanged |
| N1 | any `tools/__init__*` → `source is shadowed: tools/<f>` | — → 160-162 | **new** |
| N2 | a directory `<bound minus .py>/` exists | — → 165 | **new** |
| N3 | `find_spec` is None or has no origin | — → 164-165 | **new** |
| N4 | resolved origin ≠ resolved `root/name` | — → 166-167 | **new** |
| X | the verifier is exempt from N2–N4 | — → 163 | **new exemption** |

- **AST check.** `stranger.py` is AST-equal BEFORE vs AFTER once the new clauses and `import importlib.util` are removed (`astcmp.py`: `True`).
- **Hole the new clauses close:** door 4868's A1, a package, extension or `tools/__init__` shadow while every digest matches. Driven: `tools/Ledger_Disposition/` gives `Refused: source is shadowed: tools/ledger_disposition.py`. The maker's four plants hold.
- **What remains:** §2.

**`test_stranger` assertion statements.** I counted with an AST walk (`asserts.py`) over `assert*`/`fail*` calls and `assert` statements. BEFORE has 99 in 34 tests; AFTER has 103 in 35. The diff is 0 removed and 4 added, all `assertEqual` in `test_neither_the_checker_nor_a_bound_module_is_shadowed`:
- three in-process checks: `stranger.__file__` is the root's (:357), no `tools/__init__*` (:358), no directory beside any register name (:359);
- one assertion over four `subTest` plants (:380): the extension, `tools/__init__.py`, `tools/ledger_disposition/__init__.py` and `tools/ledger_disposition/README`.

The rest of the module is AST-equal (`True`). Every other assertion is unchanged **as code**, but one has lost its bite (B1).

## 2. Bypass hunt (AFTER = register applied)

| case | `check_source` AFTER | same at BEFORE |
|---|---|---|
| `__pycache__/ledger_disposition.cpython-314.pyc`, timestamp+size matched, poisoned | `OK; files bound: 15 \| guard POISONED: True \| dont_write_bytecode: 1 isolated: 1` | identical: pre-existing |
| the same as an unchecked hash-based pyc (PEP 552) | identical line | pre-existing |
| `tools/json.py` (loads the real json, then injects `sys.modules['tools.ledger_disposition']`), run as a script in `tools/` | `SHADOW tools/json.py executed` / `check_source OK; files bound: 15 \| guard POISONED: True` | identical: pre-existing |
| in-process `sys.modules` injection (stands in for an earlier module in the shard) | `check_source OK … guard POISONED: True` | pre-existing |
| injection appended to unbound `packages/__init__.py` | `OK … POISONED: True`; `test_stranger` turns red only by accident (the `.so` plant); with the injection skipped when the root is named `tree`: `Ran 35 … OK` | pre-existing |
| `.pth` / `sitecustomize` | named only, not planted | — |
| bound file → relative symlink, absolute symlink outside the tree, hardlink | `check_source OK` ×3 (same bytes at check time) | identical |
| hardlink, edited through the other name | `Refused: source differs … tools/ledger_disposition` | identical |
| `tools/Ledger_Disposition/__init__.py` (case variant, APFS) | `Refused: source is shadowed` (Python imports the real `.py`: `POISONED False`) | `OK`: not a shadow to Python |
| `verifier/verify_libration_export/` and `verifier/__init__.py` | `OK` (exempt); a run by path prints 0 SHADOW lines; the oracle's :359 goes red | — |
| `verifier/json.py`, verifier run by path (as `stranger_capture.py:413`) | `check_source OK`; the run prints `SHADOW verifier/json.py executed` | pre-existing (verifier and invocation unchanged) |
| one byte of the guard + register re-pinned in the same tree (A3 route) | `check_source OK` | `OK`: unchanged |
| register drops `tools/ledger_disposition.py` | `coverage changed`; `test_stranger` gives `failures 4 errors 44` (all four plants red) | — |
| careful checker shadow `tools/stranger/__init__.py` that skips the guard digest + an edited guard | `OK`; `test_stranger` `FAILED (failures=1)`, the new :357 | `Ran 34 … OK`: **hole closed** |

**Oracle flags.** `evals/statespec_shards.py:351-356` spawns `[sys.executable, "-m", "unittest", …]` with `env = dict(os.environ, SPINE_TEST_WORKER=…)`. It sets no `-B`, no `-I` and no `PYTHONDONTWRITEBYTECODE`. Neither would stop the pyc route: the poisoned pyc loaded under `-I -B`.

## 3. Discovery

- `statespec_shards.py:140` reads `GLOB = "test*.py"`.
- `git diff --name-status … -- packages/spine/tests/` gives only `M packages/spine/tests/test_stranger.py`. The test directories are `corpus` and `golden` at both shas, so no subpackage was added.
- The new test (:351-380) has no skip, `expectedFailure`, `SkipTest` or `try`/`except`. The module-wide `grep -c` for those patterns gives 11 BEFORE and 11 AFTER.
- The plants run `-I -B`, at :365: `caller = [sys.executable, '-I', '-B', '-c', 'import sys; sys.path.insert(0, sys.argv[1]); '`.

## 4. Nothing red turned green

**The LED-2 doors' sabotages, `check_source` (BEFORE = AFTER, verbatim):**
- one byte of the guard: `source differs from reviewed contract: tools/ledger_disposition.py`
- gutted guard (`validate_disposition = lambda **kw: []` appended): the same line
- `_refusals` edited (renamed, as a stand-in for the early return): `source differs … test_capability_ledger.`
- register entry removed: `source contract coverage changed`
- 16th key added: `source contract coverage changed`

**Each `check_source` clause gutted, register re-pinned, then `test_stranger`:**

| gut | BEFORE | AFTER |
|---|---|---|
| S1 | `Ran 34 … OK` | `Ran 35 … OK` |
| S2 | `OK` | `OK` |
| S4 | `OK` | `OK` |
| **S3 (digest loop → `if False:`)** | **`FAIL … test_source_drift_and_loader_error_refuse_before_execution \| AssertionError: Refused not raised` / `Ran 34 failures 1`** | **`Ran 35 failures 0 errors 0 OK`** |

## BLOCKING

**B1. The oracle's only witness of the digest comparison is weakened: gutting S3 was red at BEFORE and is green at AFTER.**
- **The witness.** `test_source_drift_and_loader_error_refuse_before_execution` copies the bound files to a temporary clone, tampers with one, and asserts only `with self.assertRaises(capture.Refused): stranger.check_source(clone)` (`test_stranger.py:428-429`). The message is not checked.
- **Why it no longer bites.** N3/N4 compare in-process `find_spec` origins, which sit under the real root, with `clone/…`, so an untampered clone now refuses for another reason. The maker's open concern 1 names this mechanism.
- **Driven by `clonecheck.py`, verbatim:**
  - BEFORE: honest → `returned contract`; tampered → `Refused: source differs from reviewed contract: …test_journey_1_member_reports.py`.
  - AFTER: honest → `Refused: source is shadowed: packages/spine/tests/__init__.py`.
  - AFTER with the digest loop gutted: honest **and tampered** → `Refused: source is shadowed: packages/spine/tests/__init__.py`.
- **So the assertion now passes with no digest check at all.** `test_stranger` reads `Ran 35 … OK`.
- **No other witness catches it.**
  - Only `test_stranger.py` and `test_stranger_ceremony.py` reach `check_source` (`git grep -l` over `*.py`).
  - Under the same gut, `test_stranger_ceremony`, `test_stranger_namespace` and `test_suite_integrity` stayed green. The only failures were 4 in `test_capability_ledger`, from its missing git index, identical in the unsabotaged control.
- **What it means.** A bound-file edit that `check_source` no longer refuses can now land with the gate green, provided the register is re-pinned for `tools/stranger.py`.
- **Suggested cure, for the orchestrator to dispatch; I did not drive it:** assert the refusal text (`source differs from reviewed contract: packages/spine/tests/test_journey_1…`), or run the clone check in an `-I -B` child with the clone on `sys.path`, as the new test does. The commit that appeared in W naming "door 4886 B1" may be this cure. It needs its own door.

## Advisory

- **A1. S1, S2 and S4 have no witness in `test_stranger`, BEFORE or AFTER (§4). This is pre-existing, not a weakening.** S3 was the only clause with one, and that is the one B1 takes away.
- **A2. Every route in the maker's concern 2 is open at AFTER and was open at BEFORE (§2, all driven except `.pth`/`sitecustomize`).**
  - `.gitignore:5-6` ignores `__pycache__/` and `*.pyc`, so a pyc reaches a clone only by `git add -f`.
  - An unchecked hash-based pyc would load in any fresh clone. A timestamp pyc would not match a checkout's mtime. That rests on reasoning; I did not try it in a fresh clone.
  - A stdlib shadow in `tools/` can also replace the primitives the new clauses use (`importlib`, `pathlib`; neither is preloaded at startup, measured), for the child only.
  - The new tracked path is the door's net.
- **A3. N4's `.resolve()` on both sides makes a symlinked bound file invisible.** The bytes digested equal the bytes imported at check time, so this is not a content bypass. It is the same at BEFORE. The maker states that `.resolve()` has no witness; I did not re-drive that.
- **A4. On case-insensitive filesystems, N2 refuses a case-variant directory that Python never imports.** It fails closed. On Linux neither check fires.
- **A5. The verifier exemption holds for a directory or package.**
  - The verifier is run by path (`stranger_capture.py:413`, checked at :334/:352). `git grep` finds no import by name.
  - The oracle's :359 refuses `verifier/verify_libration_export/` while `check_source` accepts it. That is inconsistent but harmless.
  - The pre-existing gap is a stdlib sibling: `verifier/json.py` executes because the verifier runs without `-I`.
- **A6. The register's bytes are pinned nowhere in code.**
  - `git grep -l stranger_sources` over code finds only `stranger.py` and `test_stranger.py`. The two `exchange/LEDGER_*.json` hits are prose.
  - `reviewed_base` is read by no `.py` (`git grep` exit 1).
  - Door 4868's A3 same-tree re-pin route is unchanged: `check_source OK` in both trees.
  - The new test reads its names from the register, but a dropped name trips S2, and all four plants go red.
- **A7. A naive injection in `packages/__init__.py` reddens the new test only by accident, through the `.so` plant.** A guarded one stays green (§2).

## Could not verify

- I ran no full oracle, CI, Linux or Python 3.12.
- I did not re-run T14 (`test_capability_ledger`) at AFTER. Its bytes and the guard's are unchanged (`diff --quiet` exit 0), and it fails 4 tests in my git-less copies, identically in the control.
- I drove the "early return" sabotage only as a rename of `_refusals`.
- I did not drive the B1 cure.
- I did not review `8f5acd95a` or the uncommitted register edits now in W.
- I planted no `.pth` or `sitecustomize`.
- The fresh-clone pyc mtime behaviour rests on reasoning.
- Scratch clones are left under `<scratchpad>/4885/` for re-check.

REFUSED
