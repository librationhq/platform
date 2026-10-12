*Saved verbatim by the orchestrating hand from worker 5057's SubagentHandback message (DOOR-STORE56-py312, the Python 3.12 reproduction over STORE round 4; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:20 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5057: STORE round 4 (`claude/store-native56-4965` @ `b12c7bc71`). Does the unit behave the same under Python 3.12 as under 3.14?

Report only. I wrote nothing in W or in any repository. No fetch, no push, no gate. I built no plant, launcher form or bypass probe (batch item 33 is respected). Clock (`date`, local IST): opened Sun Oct 11 20:10:07 IST 2026, closed 20:18:21 IST.

**Short answer:** yes for the two STORE modules. Every spelling the witness compares is identical under 3.12.14 and 3.14.3. Both modules are green under both interpreters. The third module (`test_suite_integrity`) fails under local 3.12 only because that interpreter lacks psycopg, fastapi and three other packages. CI installs them. No blocking finding.

## Measured opening
- **W's state.** `git -C W log --oneline -1` printed `b12c7bc71 STORE native56: register entry 32's round-4 note answers both doors`. `rev-parse HEAD` printed `b12c7bc71eeb3a3b235a8f64ec3a50fd3a1ee43c` and the branch is `claude/store-native56-4965`. `git -C W status --porcelain` printed nothing (exit 0). It printed nothing again at 20:18:08 IST. `find W -newer <my export tar>` found no file changed during my runs.
- **The interpreters.**
  - `python3.12 -V` printed `Python 3.12.14`. It resolves to `/opt/homebrew/Cellar/python@3.12/3.12.14/Frameworks/Python.framework/Versions/3.12/bin/python3.12` (CPython, `3.12.14 (main, Aug 12 2026 …)`). `/opt/homebrew/bin/python3.12 -V` printed the same.
  - There is no `~/.pyenv/versions` (exit 1), and `uv` is not installed (exit 127).
  - 3.14 is `/opt/homebrew/bin/python3.14`, which resolves to `…/python@3.14/3.14.3_1/…/python3.14`, `Python 3.14.3`, CPython. `python3` resolves to the same file.
- **CI's version line.** `git show b12c7bc71:.github/workflows/ai-code-gates.yml` has `actions/setup-python@v5` at line 51 and `python-version: "3.12"` at line 53. The install step at lines 55–61 installs `psycopg[binary]==3.3.4`, `fastapi==0.141.1`, `uvicorn==0.52.0`, `procrastinate==3.9.0` and `httpx==0.28.1`. The matrix is `shard: [1, 2, 3, 4, 5, 6]` with `SPINE_SHARDS: 6`. `git diff --stat a2eed0dfb b12c7bc71 -- evals/statespec_shards.py evals/run_evals.py .github/workflows/ai-code-gates.yml` printed nothing: the branch does not touch the gate's instruments.

## Item 1: a local CPython 3.12
Found: `/opt/homebrew/bin/python3.12`, version 3.12.14, the version the maker reported. The commands and results are in the opening above.

## Item 2: the allow-sets and the extractor's output under 3.12 and 3.14, compared token for token
- **Export.** `git -C W archive -o S/b12c7bc71.tar b12c7bc71 -- . ':(exclude)sheets' ':(exclude)exchange/founder-lane' ':(exclude)exchange/sealed-lane' ':(exclude,glob)**/*DOSSIER*' ':(exclude,glob)crucible/ANSWERS*' ':(exclude,glob)**/.env' ':(exclude,glob)**/.env.*'` exited 0.
  - S is my worker scratch directory, `<session scratchpad>/5057`. See A3 for why it is not `/private/tmp/claude-501/5057/`.
  - The tar lists 2264 entries. A count-only grep over those names for walled paths matched 0. I printed no walled name.
  - `tar -xf … -C S/export` exited 0.
- **Command, once per interpreter:** `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=S/export <interp> -P -c "<print script>" S/export > S/out3xx.txt 2>&1`.
  - The script imports `packages.spine.tests.test_notification_activation_store_support` from the export. It prints, one sorted token per line, `ENTRY_IMPORTS`, `ENTRY_CALLS` and `ENTRY_NAMES`.
  - It then prints the output of `_entry_vocabulary()` over the entry's source, the differences in both directions, and the `ast.unparse` text of every `While` test in `_execute_normal_native56`. That last part covers the witness's two other `ast.unparse` string comparisons, at `test_notification_activation_store_support.py:1001-1002` and `:1038-1039`.
- **Result.**
  - 3.12 exited 0 and 3.14 exited 0.
  - `diff out312.txt out314.txt` printed nothing (exit 0). Both files are 144 lines, and both have sha256 `a3411d3ecc23fc6e43ce9537bd337945ece6d621de34e1563447ef704067f4b8`.
  - The allow-sets have 5, 20 and 42 tokens. The extraction gives the same 5, 20 and 42.
  - `OUTSIDE_IMPORTS []`, `OUTSIDE_CALLS []`, `OUTSIDE_NAMES []`, `UNUSED_IMPORTS []`, `UNUSED_CALLS []`, `UNUSED_NAMES []`. The allow-lists equal the extraction exactly under both interpreters.
- **The spellings most likely to drift came out identical.** They were `"body.split(b'```json\\n', 1)[1].split"`, `"bound['pins'].items"`, `'hashlib.sha256(body).hexdigest'` and `'Path(__file__).resolve().parents'`. Both While tests are also identical: `'acquisition_entered and (proc is None or proc.returncode is None)'` and `'True'`.
- **Encoding.** The entry's source is pure ASCII: `LC_ALL=C grep -n '[^ -~]' …/test_notification_activation_store.py` exited 1, no match. So the witness's `read_text()` without an encoding cannot depend on the locale.
- **No spelling differs between the interpreters.**

## Item 3: the three modules, run once each under both interpreters
Each run was its own shell call, with no `cd`: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5057 PYTHONPATH=W <interp> -P -m unittest packages.spine.tests.<module> > S/run-….txt 2>&1`.

| module | 3.12.14 | 3.14.3 |
|---|---|---|
| `test_notification_activation_store` | exit 0, `Ran 1 test in 0.009s`, `OK` | exit 0, `Ran 1 test in 0.004s`, `OK` |
| `test_notification_activation_store_support` | exit 0, `Ran 46 tests in 1.904s`, `OK` | exit 0, `Ran 46 tests in 1.751s`, `OK` |
| `test_suite_integrity` | exit 1, `Ran 6 tests in 48.924s`, `FAILED (failures=1)` | exit 0, `Ran 6 tests in 52.098s`, `OK` |

- **The 3.12 `test_suite_integrity` failure is a missing dependency, so I stopped that run and installed nothing.**
  - The failing test is `test_every_DEFINED_test_is_actually_COLLECTED`. The message reads "First list contains 122 additional elements", and the first is `test_access_matrix.py: defined but NEVER COLLECTED: [...]`. The rest of the diff (146,238 characters) was cut off.
  - What local 3.12 lacks: `fastapi`, `psycopg`, `httpx`, `pydantic`, `starlette`. I checked each with `importlib.util.find_spec`: all False under 3.12, all True under 3.14. `jsonschema` and `yaml` are absent from both, so they are not the cause.
  - A loader check under 3.12 shows the cause directly. `test_access_matrix` loads as `unittest.loader._FailedTest`, with the error `ModuleNotFoundError: No module named 'psycopg'`.
  - The same check shows the STORE modules collect cleanly under 3.12: `test_notification_activation_store` 1 test, `…_support` 46, `…_definer_catalog` 13, with no loader failures.
  - The STORE chain imports only the standard library. That chain is the entry, `notification_activation_store_support.py` (its imports at lines 6–13, plus local imports inside functions), and `packages/spine/tests/__init__.py` (which imports `ipaddress` and `socket`). `packages/__init__.py` and `packages/spine/__init__.py` are both 0 bytes.

## Item 4: the shard order at 6 shards (`evals/statespec_shards.py`, sealed, read only)
- **How it partitions.** `discover()` (lines 204–265) takes `sorted(TESTS.glob("test*.py"))`. `partition()` (lines 268–282) puts the `HEAVY` modules first, largest first, then the rest in alphabetical order, and deals them round-robin. `run_shard()` (lines 347–356) runs each shard as one `sys.executable -m unittest <modules in shard order>` process. CI runs one shard per matrix job.
- **Driven with the module's own functions.** I ran `discover()`, then `partition(mods, 6)`, then `check_complete` on the export, under 3.12 and under 3.14. The two outputs are identical: diff exit 0.
  - Result: 157 modules, and `check_complete` returned `[]`.
  - Positions below are 0-based.
  - `test_notification_activation_store_definer_catalog` is in **shard 1**, at index 14 of 27.
  - `test_notification_activation_store_support`, the witness, is in **shard 2**, at index 14 of 26. Its shard neighbours are `test_migrations` before it and `test_overlay_release` after it.
  - `test_notification_activation_store`, the entry, is in **shard 6**, at index 13 of 26. Its neighbours are `test_memberships` before it and `test_oidc_expiry` after it.
- **Does the gate import the entry before or after the witness?** Neither, within one process. At width 6 the entry and the witness sit in different shards, so they run in separate CI jobs. Shard 6's loader imports and runs the entry no matter what the witness does.
  - In shard 2 the loader never imports the entry. A whole-repo `git grep -F test_notification_activation_store -- '*.py'` (walls excluded) finds only the witness's `_normal()` as an importer inside the tests package. The other hits are frozen sources under `exchange/session-prepared-…` and a filename string at `notification_activation_store_support.py:420`.
  - `_normal()` is called by four witness tests. In the loader's order they are `test_a_changed_or_missing_record_is_refused` (position 0 of 46), `test_a_drifted_or_missing_pinned_input_is_refused_by_name` (1), `test_a_repinned_record_still_needs_56_passes_and_the_three_named_inputs` (2), and the witness's own `test_one_normal_case_checks_the_record_and_launches_nothing` (24).
  - So in shard 2, the entry is first imported by the sibling test at position 0, before the witness test. That is the same as a whole-module run.
  - At widths 1–6 the entry and witness share a shard only at widths 1 and 2.

## Item 5: containers and cleanup
- `docker ps -a --format '{{.Names}}'` exited 0, and `grep -c 5057` printed `0` (grep exit 1).
- `rm -rf S` exited 0. `ls -d S` and `ls -d /private/tmp/claude-501/5057` both print "No such file or directory".
- W's porcelain is still empty and HEAD is still `b12c7bc71`.

## BLOCKING
**None.**

## Advisory
- **A1. One clause of the witness's own comment is wrong at CI's width.** The comment at `test_notification_activation_store_support.py:489-491` says "in the gate the shard imports it first, so there the red comes after the run."
  - At CI's width of 6, the entry is in shard 6 and the witness in shard 2: different processes, different jobs. The witness's shard never imports the entry through its loader. The entry is first imported there by sibling `test_a_changed_or_missing_record_is_refused` (loader position 0), which matches the comment's whole-module sentence.
  - The conclusion still holds, and more strongly than written: at any width of 3 or more the entry runs in another job, so the witness can never refuse it before it runs. Only the stated mechanism is wrong. It is true only at widths 1 and 2.
  - This is the wording of the documented ceiling, not a change in behaviour. A cure is the maker's to make, if the hand wants one.
- **A2. The allow-lists leave no slack.** The extraction equals the three allow-sets exactly, in both directions, under both interpreters (all six `OUTSIDE_*`/`UNUSED_*` lists are empty). Any `ast.unparse` respelling in a future interpreter would therefore red loudly rather than pass silently. That is good as a false-green guard, and it is the false-red exposure this door was asked about. On 3.12.14 against 3.14.3 the exposure is zero.
- **A3. I departed from the brief on the export's location, and say so.** I put it under the session scratchpad's `5057/` subdirectory, not `/private/tmp/claude-501/5057/`. My standing scratch-files rule allows only `<session scratchpad>/<worker id>/`, and a brief may narrow that rule, never widen it. Both locations are confirmed absent at the end.

## Could not verify
- **`test_suite_integrity` under 3.12 with dependencies.** Local 3.12 lacks fastapi, psycopg, httpx, pydantic and starlette, so I stopped that run without installing anything.
  - I showed the cause for the first listed module (`test_access_matrix`: `ModuleNotFoundError: No module named 'psycopg'`) and that the three STORE modules collect under 3.12.
  - I did not establish that every one of the 122 uncollected modules fails only for a missing dependency, because the diff was cut off at 146,238 characters.
  - The same module is green under 3.14 (`Ran 6 tests`, `OK`).
- **CI's exact 3.12 patch release and Linux.** `setup-python@v5` with `"3.12"` takes the runner's current 3.12.x, which I did not observe. I measured macOS 3.12.14, not a Linux interpreter. That leaves unchecked the entry docstring's claim that it "runs the same on Linux 3.12", and whether a Linux checkout keeps the pinned bytes exact.
- **CI's merge ref.** I did not fetch. Local `main` is `a2eed0dfb`, and `merge-base --is-ancestor a2eed0dfb b12c7bc71` exits 0, so a merge onto that `main` has the tip's tree and the same 157-module partition. If the remote `main` has moved, the partition could shift; I did not observe it.
- **Bypasses.** Not examined, by the brief's halt (batch item 33).

SAFE
