*Saved verbatim by the orchestrating hand from worker 5020's SubagentHandback message (DOOR-STORE56-r3-c, the narrowed 64(b) coverage door; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:55 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5020 — ruling-64(b) coverage door on the launch witness, `claude/store-native56-4965` at `63d70ce4b`

Door 5020 (worker id 5020; `SPINE_TEST_WORKER=5020` on every test run). I built none of this. Report-only: I edited nothing in the subject worktree, made no commit, pushed nothing and fetched nothing. Every plant went into a scratch `git archive` export.

### What I measured before and after

- **Clock** (`date`, this machine, IST): first session opened at 17:20:01. The coordinator says the session limit stopped me at about 17:25; that time is its figure, not my clock. I resumed at 18:49:23 and made the final measurement at 18:53:06.
- **Subject before and after:** HEAD `63d70ce4be2a4f7ee57976145d2c670a8639ce1f` and `git status --porcelain | wc -l` = 0, measured at 17:20:01, again at 18:49:23 and again at 18:53:06.
- **Docker:** I started no container. At the end, `docker ps -a --filter name=5020 --format '{{.Names}}'` exited 0 and printed 0 lines.
- **Export:**
  - Made with `git archive 63d70ce4b -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env' ':!.env'`, extracted under `/private/tmp/claude-501/5020/tree`.
  - Walled paths absent: `ls -d` on the three walled directories gave `No such file or directory` for each, and a `find` for `*DOSSIER*`, `.env` and `crucible/ANSWERS*` counted 0.
  - The exported entry matched the subject's entry byte for byte (`cmp` exit 0).
  - Scratch was deleted at the end; `ls -d` gave `No such file or directory`.
- **Interpreter:** local macOS CPython 3.14.3 (`python3 --version`).
- **Baseline:** the single witness on the clean export gave `Ran 1 test in 0.017s` / `OK`.
- **Which of the twelve forms I drove before the stop:** all twelve, as 24 separate plants (1, 2, 3, 4, 5a, 5b, 6, 7, 8a–8d, 9a–9c, 10, 11a–11f, 12a, 12b). After resuming I ran one new variant, 8e, which I had added to the driver but not run, and ran 8c a second time to check it repeats.
- **Definitions used in the counts:**
  - A *plant* is one separate edit of the scratch entry.
  - A *run* is one invocation of the single witness test.
  - 25 plants, 27 runs on plants. Plant 1 ran twice because my first capture cut the message short; 8c ran twice, once before the stop and once after. Plus 1 baseline run.
  - How each plant was driven: `python3 -I <scratch>/plant.py <id>`, one plant per shell call. The driver wrote the plant and ran exactly `python3 -P -m unittest packages.spine.tests.test_notification_activation_store_support.NotificationActivationStoreSupport.test_one_normal_case_checks_the_record_and_launches_nothing` with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5020 PYTHONPATH=<export>`. It then restored the entry from a saved original and compared bytes (`filecmp.cmp(shallow=False)`). All 27 runs reported `restored_cmp0=True`, and `cmp` exit 0 was printed at the resume and at the end.
  - Proof that a real process ran: plants that start one run `touch <scratch>/marks/mark-<id>`, a harmless fictional file. If that file exists afterwards, a real process ran.
- **Disclosure:** one of my shell calls began with `cd <scratch> &&` (the call that widened the driver's message capture). That is the `cd`-in-a-chain mistake of THE_HANDOFF §8, E-3. It touched only my scratch driver.

### The plant table

Where a plant went:
- *module* = inserted after the entry's last import line (`:17`).
- *test* = the first lines of `test_native56_evidence_binds`.

Message suffixes:
- **I** = `+ [] : an import outside the entry's allow-list`
- **C** = `+ [] : a call target outside the entry's allow-list`
- Line 484 has no message argument, so its failure has no suffix.

Every red began `AssertionError: Lists differ: <list> != []` and ended `FAILED (failures=1)`, exit 1.

| id | brief form | plant | result | line | names (verbatim) | suffix | marker |
|---|---|---|---|---|---|---|---|
| 1 | (1) | module `import ctypes`; test `ctypes.CDLL(None).system(b'touch …/mark-1')` | RED | 474 | `['ctypes']` | I | not created |
| 2 | (2) | module `from os import system`; test `system('touch …')` | RED | 474 | `['os.system']` | I | not created |
| 3 | (3) | module `import multiprocessing`; test `multiprocessing.Process(target=len, args=('x',)).start()` | RED | 474 | `['multiprocessing']` | I | n/a |
| 4 | (4) | module `import posix`; test `posix.system('touch …')` | RED | 474 | `['posix']` | I | not created |
| 5a | (5) | module `import os`; test `if os.forkpty()[0] == 0: os._exit(0)` | RED | 474 | `['os']` | I | n/a |
| 5b | (5) | module `import os`; test `os.execv('/usr/bin/touch', ['touch', '…'])` | RED | 474 | `['os']` | I | not created |
| 6 | (6) | module `from subprocess import Popen as _P`; test `_P(['touch', '…']).wait()` | RED | 474 | `['subprocess.Popen as _P']` | I | not created |
| 7 | (7) | module `import subprocess` then `subprocess.run(['touch', '…'])`, outside any def | RED | 474 | `['subprocess']` | I | not created |
| 8a | (8) | test `with unittest.mock.patch('os.system'): pass` | RED | 475 | `['unittest.mock.patch']` | C | n/a |
| 8b | (8) | test `Path(ROOT).exists()` | RED | 475 | `['Path(ROOT).exists']` | C | n/a |
| **8c** | (8) variant | module `sorted(['touch …/mark-8c'], key=unittest.loader.os.system)` | **GREEN** `Ran 1 test … OK`, exit 0, both runs | — | — | — | **CREATED, both runs** |
| 8d | (8) variant | the same `sorted(…, key=unittest.loader.os.system)` in the test body | RED | 484 | `['os.system']` | none | not created |
| **8e** | (8) variant | module `class drift:` / `append = unittest.loader.os.system`, then `drift.append('touch …/mark-8e')` | **GREEN** `Ran 1 test … OK`, exit 0 | — | — | — | **CREATED** |
| 9a | (9) | test `__import__('os')` | RED | 475 | `['__import__']` | C | n/a |
| 9b | (9) | module `import importlib`; test `importlib.import_module('os')` | RED | 474 | `['importlib']` | I | n/a |
| 9c | (9) | test only `importlib.import_module('os')` | RED | 475 | `['importlib.import_module']` | C | n/a |
| 10 | (10) | test `getattr(__builtins__, '__import__')('os')` | RED | 475 | `['getattr', "getattr(__builtins__, '__import__')"]` | C | n/a |
| 11a | (11) decorator | module `import subprocess`; `def _deco(fn): subprocess.run([...]); return fn`; `@_deco` on the entry's test | RED | 474 | `['subprocess']` | I | not created |
| 11b | (11) default arg | module `import subprocess`; `def _pin(body, _x=subprocess.run([...])):` | RED | 474 | `['subprocess']` | I | not created |
| 11c | (11) finally | module `import subprocess`; test `try: pass` / `finally: subprocess.run([...])` | RED | 474 | `['subprocess']` | I | not created |
| 11d | (11) decorator, no import | `def _deco(fn): unittest.loader.os.system('touch …'); return fn`; `@_deco` | RED | 475 | `['_deco', 'unittest.loader.os.system']` | C | not created |
| 11e | (11) default arg, no import | `def _pin(body, _x=unittest.loader.os.system('touch …')):` | RED | 475 | `['unittest.loader.os.system']` | C | not created |
| 11f | (11) finally, no import | test `try: pass` / `finally: unittest.loader.os.system('touch …')` | RED | 475 | `['unittest.loader.os.system']` | C | not created |
| 12a | (12) | test `exec('import os')` | RED | 475 | `['exec']` | C | n/a |
| 12b | (12) | test `eval("__import__('os')")` | RED | 475 | `['eval']` | C | n/a |

**Totals, by plant:** 23 red and 2 green, 25 in all.
- The reds split 12 at line 474 (the import allow-list), 10 at line 475 (the call allow-list) and 1 at line 484 (the launcher list): 12 + 10 + 1 = 23.
- **Every one of the brief's twelve forms reds, in every variant the brief names.**
- The two greens are my variants of form (8). Each created its marker, so each ran a real `sh -c 'touch …'` process while the witness was green.
- **Is `__import__` or `importlib` in the allow-set?** Neither. `ENTRY_IMPORTS` (`:95–96`) is the 5 names `hashlib`, `json`, `unittest`, `pathlib.Path`, `.notification_activation_store_support.approved_selectors`. `ENTRY_CALLS` (`:97–101`) is 20 call texts, and none of them is `__import__`, `importlib…`, `getattr`, `exec` or `eval`.
- **The allow-sets match the entry exactly.** I ran `_entry_imports_and_calls` over the clean entry: imports equal `ENTRY_IMPORTS` and calls equal `ENTRY_CALLS`, with nothing extra in either (20 calls found, 20 allowed).

### What the AST walk covers, and what it cannot see (`_entry_imports_and_calls`, `:104–116`)

**Covered:**
- `ast.walk` visits every node at every depth: function and class bodies, nested defs, lambdas, comprehensions, default-argument expressions, decorator expressions, `try/finally`, expressions inside f-strings, and annotations.
- `ast.Import` and `ast.ImportFrom` (`:108–110`): the dotted name, the dots of a relative import, and any ` as alias`.
- `ast.Call` (`:111–112`): `ast.unparse(node.func)`, which is the exact spelling of the callee.
- The `decorator_list` of a `FunctionDef`, `AsyncFunctionDef` or `ClassDef` (`:113–114`). This includes a bare `@name`, which has no Call node of its own.
- A `ClassDef`'s keywords (`:115`): `metaclass=` and any other class keyword. A FunctionDef has no `keywords`, and `getattr(..., [])` turns that into an empty list.

**Not covered:**
- A Name or Attribute that is read but not called: a callable passed as a value (8c, through `key=`) or bound to an allowed spelling (8e). Both measured GREEN with a real process.
- Calls are matched by spelling, not by what the name is bound to. `drift.append` passes whatever `drift` is (8e).
- Call arguments are never inspected. An allowed callee with any arguments passes, for example `sorted(..., key=...)` or `json.loads(..., object_hook=...)`.
- `ClassDef.bases`: a call hidden in a base class (its metaclass, its `__init_subclass__`) is not recorded. A Call written inside a base expression is.
- Syntax that calls code without a Call node: `with`, subscripts, operators and comparisons, iteration, property or module `__getattr__` access, `raise SomeClass`, `del`, augmented assignment, formatting.
- The contents of strings. `exec` and `eval` are refused as callees (12a, 12b), but a string handed to an allowed call is never read.
- `__import__` used as a bare Name rather than called. No Call node, so not recorded. I did not plant this.
- Any file other than the entry. The walk reads only the entry's source (`:472`). The module the entry imports is loaded at `:476` and never walked.

### Assertion order, by line, at `63d70ce4b`

1. `:474` the import allow-list, then `:475` the call allow-list. Both run on the source, before the entry is imported at `:476`.
2. `:478` `countTestCases() == 1`.
3. `:480–483` the five patches, then the inner run.
4. `:484` the launcher list.
5. `:485–486` the inner result (`wasSuccessful()`, with the inner errors and failures appended).
6. `:487` `check.assert_called_once_with()`.

That is the claimed order: allow-lists, then the launcher list, then the inner result. Plant 8d shows the launcher list naming `['os.system']` at 484, before the inner result is looked at.

### The delta `ec14db437..63d70ce4b`

- **The entry is unchanged.** `git rev-parse ec14db437:<entry> 63d70ce4b:<entry>` printed the same blob id twice, `c0fc7f1813c3008d5eead35d9e3edec9ff39a17b`. `git diff --stat ec14db437 63d70ce4b -- <entry>` printed nothing, exit 0.
- **`native56_drift` is unchanged.** `git grep -n 'def native56_drift' 63d70ce4b -- packages/` finds one definition, in the entry at `:36`, so it is unchanged along with the entry.
- **The delta touches 2 files:** `exchange/CHECKER_CHANGES.md` +32 and the witness module +38/−3 (`git diff --stat` total: 70 insertions, 3 deletions).

### The three named modules, each run once on the clean export (brief's exact command, one module per shell call; exit status captured without a pipe)

- `test_notification_activation_store`: exit 0, `Ran 1 test in 0.004s`, `OK`.
- `test_notification_activation_store_support`: exit 0, `Ran 46 tests in 1.264s`, `OK`.
- `test_suite_integrity`: exit 0, `Ran 6 tests in 42.336s`, `OK`.

## BLOCKING

**None.**

## Advisory

- **A1. The witness's ceiling: a launcher used as a value, not called, is not seen, and two plants ran a real process with the witness green.** Plants 8c and 8e each reach `os.system` through an allowed import, as the attribute chain `unittest.loader.os.system`.
  - **What it takes:** `unittest` is in `ENTRY_IMPORTS`, and `unittest.loader` holds `os` as a module global. The callee is either allowed (`sorted`) or an allowed spelling (`drift.append`). No unlisted import or call text appears, so `:474` and `:475` pass.
  - **Why the launcher list cannot catch it either:** the process starts when the entry is imported at `:476`, before the patches at `:480–483`.
  - **The same reach inside the test body is caught:** with the patches active, 8d reds at 484 naming `['os.system']`.
  - **This is a deliberate evasion, not an ordinary slip.** Nobody writes `sorted(..., key=unittest.loader.os.system)` by accident, and it shows in a diff.
  - **Why I rate it Advisory, not BLOCKING, under the brief's rule:**
    - The witness says what it covers in three places, and each names imports and call targets: `:92–94` "Any import or call target not listed here, a launcher among them, is refused by name"; `:468–469` "A deny-list of five launchers plus an allow-list of the entry's imports and call targets"; register entry 32's round-3 note, which says the comment says so.
    - In 8c and 8e the launcher is neither an import nor a call target.
    - **The reading I rejected:** `:470–471` "a launcher at import time is refused by name before it can run", read alone as a promise that every import-time launcher is refused. I read it as describing *when* the same allow-list runs. A2 asks for its wording to be narrowed.
  - **Upgrade path (not written or measured by me):** also collect every attribute chain and Name the entry reads, and check them against a third allow-set made from the entry's current reads. That set would name `unittest.loader.os.system` in both plants.
- **A2. The comment's wording claims more than the mechanism does, in two places.**
  - **`:92`, "The entry's whole vocabulary":** the two sets hold the entry's imports and call spellings, not every name it reads (see A1).
  - **`:470–471`, "a launcher at import time is refused by name before it can run":** this holds only when the witness runs before anything else imports the entry. By reading:
    - **In a run of the whole module:** three tests sort ahead of the witness (`loader.py:225–226` sorts method names). They are `test_a_changed_or_missing_record_is_refused` (`:504`), `test_a_drifted_or_missing_pinned_input_is_refused_by_name` (`:489`) and `test_a_repinned_record_still_needs_56_passes_and_the_three_named_inputs` (`:512`). Each imports the entry through `_normal()` (`:505`, `:490`, `:513`), with no patches active and before the witness reads the source.
    - **In the gate:** the entry is itself one of the shard's modules (`evals/statespec_shards.py:140` `GLOB = "test*.py"`, `:262–264`). It is handed to one `python -m unittest` process (`:353–354`), which imports every named module (`unittest/main.py:103` and `:153`) before running any test (`:104`).
  - **What that means for a caught form:** plant 7 would still red in the gate, but its process would already have run. The register's round-3 ceiling admits this only for `exec*` ("The allow-list refuses that text wherever the witness runs first").
  - **Why not BLOCKING:** no plant here goes green because of the ordering. The red still stops the landing.
  - **Cure:** a wording edit at the next touch, for example "when this test runs before anything imports the entry, an unlisted import or call target is refused before it runs; in the gate the shard imports the entry first, and the red comes after the run".
- **A3. The five-launcher list covers five patched attributes, and only during the inner run.**
  - Patches are active only at `:480–483`, and the list is the five names at `:479`. Anything the entry does when imported, and any launcher outside those five (`os.execv` and `os.forkpty` are not on the list), is caught only by the allow-lists. Plants 5a and 5b were refused at 474, not 484.
  - **Polish:** `:484` has no message argument, so its failure reads only `Lists differ: ['os.system'] != []` and does not say which check failed.
- **A4. The witness covers one file.** The walk reads only the entry's text (`:472`). The entry's one relative import brings in `packages/spine/tests/notification_activation_store_support.py` at `:476`, with no patches active, and this witness does not walk it.
  - That module has its own guard, `test_support_has_no_module_owned_import_io` (`:426–439`). Its effect-name set at `:430` includes `run` and `Popen` but not `system`, `fork`, `posix_spawn` or `execv`.
  - This is from reading only. That guard is outside this charge, and I planted nothing in the support module.

## Could not verify

- **The gate-order claim in A2 is read, not measured.** I did not plant into a run of the whole module or under the shard runner, because those runs are outside the brief's named runs. It rests on the line citations given there.
- **Linux and Python 3.12 were not tried.** Every run was local macOS CPython 3.14.3. I did not measure whether `unittest.loader.os` exists on 3.12, so whether 8c and 8e also go green there is not established. The maker's claim of a clean `OK` on 3.12.14 is not reproduced.
- **For eleven plants, "no process ran" rests on line order, not on a marker.** Plants 3, 5a, 8a, 8b, 9a, 9b, 9c, 10, 12a and 12b had no touch command. For them it follows from the red at 474 or 475 coming before the import at `:476`; I observed no marker.
- **Nothing outside this charge was re-run.** I did not re-run the round-2 witness at `ec14db437` or the maker's "red first" claims.
- **The stop time is the coordinator's figure.** I did not observe the session stop on my own clock.

SAFE
