*Saved verbatim by the orchestrating hand from worker 5016's SubagentHandback message (DOOR-STORE56-r2-b, the 64(b) vantage over STORE's round-2 delta; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:06 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5016: the ruling-64(b) vantage on `claude/store-native56-4965`, round-2 delta `1c3493671..ec14db437`

**Measured opening**
- **Clock** (`date`, IST): Sun Oct 11 16:57:09 at the start, 17:05:01 at the last measurement.
- **Subject worktree** `/Users/deepankerseth/Work/.libration-platform-worktrees/store-native56-4965`:
  - branch `claude/store-native56-4965`;
  - `git rev-parse HEAD` printed `ec14db437a58dd98a3955be79516e13b640fa83c` before and after;
  - `git status --porcelain | wc -l` printed `0` before and after.
- **Docker:** `docker ps -a --format '{{.Names}}' | grep -c 5016` printed `0` at the end. I started no container. Fourteen containers with other names were present at the start; I did not touch them.
- **The delta** (`git log --oneline` / `git diff --stat 1c3493671 ec14db437`): 3 commits (`04a3ad30d`, `f152a086f`, `ec14db437`), 3 files, 55 insertions and 7 deletions.
  - `exchange/CHECKER_CHANGES.md` +42
  - `test_notification_activation_store.py` +7/−4
  - `test_notification_activation_store_support.py` +6/−3
- **Interpreter:** local CPython 3.14.3 on darwin. The default multiprocessing start method is `spawn`.
- **Walls:** the scratch export was `git archive ec14db437` with pathspec exclusions for `sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `**/*DOSSIER*`, `crucible/ANSWERS*` and `**/.env`. `tar -tf … | grep -cE '<those patterns>'` printed `0`. I opened no walled path, and my searches printed nothing from one.
- **Scratch:** `/private/tmp/claude-501/5016/` was deleted at the end; `ls -d` printed `No such file or directory`.

**Mandate 1: the enumeration (`1c3493671` → `ec14db437`)**
- **What I counted:**
  - every `ast.Call` whose callee name (attribute or bare name) begins with `assert` or `fail`;
  - collected with `ast.walk` inside each function definition, keyed by (def name, `ast.unparse(call)`);
  - defs named `test*` counted as tests, every other def counted as a helper;
  - a call inside a nested def is counted under both defs, by the same rule on both sides.
- **`test_notification_activation_store_support.py`:**
  - test defs 46 → 46, helper defs 76 → 76;
  - assert/fail calls in test bodies 197 → 197, in helpers 19 → 19;
  - multiset difference: exactly one removed and one added, both in `test_one_normal_case_checks_the_record_and_launches_nothing`. No helper call moved.
- **`test_notification_activation_store.py`:** test defs 1 → 1, helper defs 3 → 3, test calls 1 → 1, helper calls 0 → 0, difference empty.
- **The one changed check:**
  - Before: `launch.assert_not_called()`, where `launch` was `mock.patch("subprocess.Popen")`.
  - After: `self.assertEqual([name for name, launch in zip(launchers, launches) if launch.called], [])`, with `launchers = ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp", "os.fork")`, each patched through one `ExitStack`.
  - `subprocess.Popen` is still in the list and `.called` is `call_count > 0`, so the old check is kept in full and four names are added.
- **Nothing else moved:**
  - I compared `ast.dump` per definition. The only changed definitions in the support file are that test and its enclosing class; module-level non-def statements are equal.
  - The entry file's AST is unchanged; its diff is comment-only.
  - `packages/spine/tests/notification_activation_store_support.py` is unchanged.

**Mandate 2: the plants**
- **Method:**
  - Each plant is one statement inserted as the first line of the entry's `test_native56_evidence_binds`. Two are module-level, as marked below.
  - Each plant was alone in the export, and each run was one invocation of the single witness test, with `SPINE_TEST_WORKER=5016` and `PYTHONPATH=<export>`.
  - Each plant runs `/usr/bin/touch <scratch>/m/<name>`, so a marker file proves a real process ran.
  - After each run the entry was restored from a saved copy and compared with `filecmp`: equal every time.
  - The entry module is not among the record's 11 pins (I listed them from the record's JSON), so a plant cannot red through drift.
- **Baseline** (clean export): `Ran 1 test` / `OK`, exit 0.

- **The five listed launchers, each planted alone, all red and each naming itself. No marker was written:**
  - `subprocess.Popen` → `AssertionError: Lists differ: ['subprocess.Popen'] != []`
  - `os.system` → `['os.system'] != []`
  - `os.posix_spawn` → `['os.posix_spawn'] != []`
  - `os.posix_spawnp` → `['os.posix_spawnp'] != []`
  - `os.fork` → `['os.fork'] != []`
  - Each run ended `FAILED (failures=1)`, exit 1.

- **Launchers that route through a patched name: caught, red, no marker.**
  - **The stdlib, read:** in `lib/python3.14/subprocess.py`, `call` does `with Popen(...)` (:395), `run` does `with Popen(...)` (:554) and `check_output` returns `run(...)` (:472). Each looks up the module-global `Popen`, which `mock.patch("subprocess.Popen")` replaces.
  - `os.spawnl` → `spawnv` → `_spawnvef`, which calls `pid = fork()` (`os.py:898`), the module-global that `mock.patch("os.fork")` replaces.
  - `asyncio`'s `unix_events.py:844` calls `subprocess.Popen(`.
  - **The drives:**
    - `subprocess.call` → `['subprocess.Popen'] != []`.
    - `subprocess.run` and `subprocess.check_output` bare → red, but the message is `False is not true : the accepted native56 record does not bind this tree`. The mocked Popen makes the inner test error before the launcher assertion is reached (see A2).
    - Each wrapped in `try/except` → `['subprocess.Popen'] != []`.
    - `os.spawnl` bare → red with the same misattributed "record does not bind" message; wrapped → `['os.fork'] != []`.
    - `asyncio.create_subprocess_exec` (bare, and wrapped) → `['subprocess.Popen'] != []`.

- **Launchers that pass or escape the witness, each with a real process proven by its marker:**
  - `multiprocessing.Process(target=os.mkdir, …)`: `Ran 1 test` / `OK`, exit 0. On darwin the start method is spawn: `popen_spawn_posix` → `util.spawnv_passfds` → `_posixsubprocess.fork_exec` (`multiprocessing/util.py:519-523`), which uses no patched name.
  - `ctypes.CDLL(None).system(b"…")`: `OK`, exit 0 (libc `system` directly).
  - `os.execv` and `os.execvp`: no unittest output at all, exit 0. The test process is replaced by the exec'd program, so the witness never reports.
  - **Extras I added:**
    - `posix.system(…)` (the same C function under another module): `OK`, exit 0.
    - `os.forkpty()`: `OK`, exit 0.
    - `from subprocess import Popen as _P` at module level, then `_P([...])` in the test: `OK`, exit 0. This is a listed launcher bound before the patch window.
    - `subprocess.run` at module level (import time): `OK`, exit 0. `_normal()` imports the entry before the `ExitStack` opens.
  - Markers at the end: exactly these 8: `alias ctypes execv execvp forkpty import_time mp posix_system`.

- **Answer: "launches nothing" is true by list, not by construction.**
  - The witness is a deny-list of five module attributes.
  - It sees only call sites that look the name up through `subprocess.` or `os.` during the patch window.
  - It is blind to:
    - other entry points (`ctypes`, `posix.*`, `_posixsubprocess`, `forkpty`, the `exec*` family);
    - names bound at import;
    - code run at import time.

**Mandate 3: `native56_drift`**
- I extracted the function's source with `ast` at both revisions (lines 36–52 → 36–55) and ran `git diff --no-index --quiet`:
  - including comments: exit=1;
  - with comment-only lines removed: exit=0.
- `ast.dump` sha256 prefix: `70797f8ad0f73c47` at both revisions.
- `git log -L :native56_drift:…` over the delta shows only commit `f152a086f`, and only `# ponytail:` comment lines (4 removed, 7 added).
- **So the function's code is unchanged; its text is not.** The comment sits inside the function, so a literal `git diff --quiet` on the function's span is not quiet, because of that comment.

**Mandate 4: the runs** (worktree, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5016 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.<module>`, once each)
- `test_notification_activation_store`: `Ran 1 test in 0.005s` / `OK`, exit=0.
- `test_notification_activation_store_support`: `Ran 46 tests in 1.433s` / `OK`, exit=0.
- `test_suite_integrity`: `Ran 6 tests in 46.412s` / `OK`, exit=0.

## BLOCKING

**None.** No check was removed or weakened:
- The only assertion that moved replaces `assert_not_called` on `subprocess.Popen` with a list check that still includes `subprocess.Popen`.
- `native56_drift`'s code is AST-identical.
- The 8 bypasses I drove all existed under the round-1 witness too, which patched only `Popen`. The delta adds no bypass; it closes four names.

## Advisory

- **A1. The new comment and the commit subject claim a completeness the witness does not have.**
  - The comment is `# Every way the entry could start a process (door 4995's A3).` (`packages/spine/tests/test_notification_activation_store_support.py`, in `test_one_normal_case_checks_the_record_and_launches_nothing`). The commit subject of `04a3ad30d` reads "the launch witness patches every way to start a process". The register note quotes the comment verbatim.
  - Mandate 2 drove 8 plants that ran a real process with the witness green, or that escaped it with exit 0.
  - The commit message is history. The comment is the place to fix it: a five-name deny-list, honest about being one.
  - A by-construction alternative of comparable size: an `ast` allow-list of the entry module's imports (today `hashlib`, `json`, `unittest`, `pathlib.Path`, and `.notification_activation_store_support.approved_selectors`). The support module is already one of the record's pins, so a launch would have to come through the entry's own text, which such a check reads.
  - The entry today is 61 lines that read files only. As door 4995 said, this weakens a witness, not the gate.
- **A2. A launcher that makes the inner test error is reported as record drift.**
  - `self.assertTrue(result.wasSuccessful(), "the accepted native56 record does not bind this tree")` runs before the launcher assertion (this ordering predates the delta).
  - So the bare plants of `subprocess.run`, `subprocess.check_output` and `os.spawnl` are red with a false diagnosis: the record binds; the mocked launcher made the inner test raise.
  - Widening the patch set makes this path more reachable (for example, `os.spawnl` now errors on the mocked `fork`).
  - Asserting the launcher list first, or folding `result.errors` into the message, would make it name the launcher. The maker discloses the related ERROR-versus-FAILURE point (4995 A5).
- **A3. An `exec*` in the entry escapes the witness by ending the process with the exec'd program's status.**
  - In my drives the unittest process exited 0 with no `Ran` line.
  - `evals/statespec_shards.py:522` judges a shard by `proc.returncode == 0`, and `:535` requires only the total across shards `> 0`.
  - I did not establish whether any other floor refuses a shard that ran zero tests (see Could not verify). This is outside the delta and predates it.

## Could not verify

- I did not run any drive on Linux or CPython 3.12, which is what CI runs.
  - By reading, Linux 3.12's default multiprocessing start method `fork` routes through `os.fork` (`multiprocessing/popen_fork.py:70`, `self.pid = os.fork()`), so the `multiprocessing` bypass may be platform-dependent. That is not established by any drive.
- Whether the gate or CI refuses a shard whose process was replaced by an `exec` and exits 0 with zero tests. I read two lines of `statespec_shards.py`; I ran neither the oracle nor `land.sh` (never-line).
- I did not re-drive the maker's claim that the round-1 witness gave `OK` against a planted `os.system`; it was not in my mandate.
- These belong to the ordinary door's lane, and I did not check them:
  - the comment's figures ("158 rows", "30 package files", "eleven pins"; I confirmed only that the record has 11 pins);
  - the register note's other 41 added lines, beyond grepping them for launch claims.

SAFE
