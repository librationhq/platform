# M-LED3: maker 4873, the shadow refusal in the source contract

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**The report file was not written.** The harness tells sub-agents not to write report `.md` files, and that outranks the brief's "also try". So I did not attempt the save to `.../exchange/session-2026-10-11-claude/led/M-LED3-report.md`. This text is the whole report. Clock at the end: 2026-10-11 04:43 IST (`date`).

## Subject
- **Worktree (W):** `/Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873`, branch `claude/led3-shadow-refusal-4873`.
- **Built on:** `5394d7f0e3022df85c1394bbf85b1697bac66e2c` (LED-2's tip).
- **Branch tip:** `b51c980b42ba5fc1ce6d0d0cdfbce445c9e74a90`. **NOT PUSHED.**
- **W is clean:** `git status --porcelain --ignored` printed nothing.
- **Environment:** Python 3.14.3, `PYTHONDONTWRITEBYTECODE=1` and `-B` on every run.
- **Scratch:** copies were made with `git archive` (walled paths excluded; a `grep -c` of each listing for walled patterns printed `0`), and each got its own `git init`. Commands ran there through a cwd driver (`<scratchpad>/4873/run.py`, no shell `cd`). The clones are kept for re-check: 2.2G.

## Commits (numstat)
1. **`fe04c1db706a4503cff0d97facf6af27cf0247f5`** "LED-3: the source contract refuses a shadow of a bound module, and the oracle witnesses the checker's own"
   - `34 0 packages/spine/tests/test_stranger.py`
   - `14 0 tools/stranger.py`
2. **`b51c980b42ba5fc1ce6d0d0cdfbce445c9e74a90`** "LED-3: prepare, not apply, the register re-binding that supersedes LED-2's"
   - `138 0 exchange/led3-shadow-refusal-2026-10-11/HANDOFF.md`
   - `28 0 .../REGISTER-POSTIMAGE.json`
   - `21 0 .../REGISTER.forward.diff`
   - `21 0 .../REGISTER.inverse.diff`

## Touched files at HEAD (sha256, first 16 hex; lines)
- `tools/stranger.py`: `15656906308e3c53`, 331 lines
- `packages/spine/tests/test_stranger.py`: `aa3af0cbc078a10c`, 741 lines. Not a bound file: it is not among the 14 names in `tools/stranger_sources.json`.
- `REGISTER-POSTIMAGE.json`: `abda5c0613a20e79`, 2706 bytes
- `REGISTER.forward.diff`: `951a3b09b1013c5a`, 1869 bytes
- `REGISTER.inverse.diff`: `9624075e7c462dcb`, 1869 bytes
- `HANDOFF.md`: `c9d366a0c88504be`, 138 lines

## What was built
**`check_source`, after the digest loop:**
- It refuses `source is shadowed: tools/<file>` if any `tools/__init__*` exists. That covers `.py`, `.pyc` or an extension, which is wider than the brief's `tools/__init__.py`.
- For every bound file except the verifier, it refuses `source is shadowed: <name>` in three cases:
  - a directory `<name minus .py>/` exists;
  - `importlib.util.find_spec(<module derived from the path>)` is None or has no origin;
  - that origin, resolved, is not `root/name`, resolved.
- **Why the verifier is exempt:** it is run by path (`subprocess`, `spec_from_file_location`) and never imported by name, so a `verifier` package elsewhere on `sys.path` would cause a false refusal.
- `find_spec` imports only the parent packages, and those are already imported.
- A `ponytail:` comment names the ceiling: a root that this process does not import from refuses as shadowed. The upgrade is `PathFinder` over that root.

**The witness:** a new test, `test_neither_the_checker_nor_a_bound_module_is_shadowed`, in the existing `StrangerInstrument` class. It has no skip and no try/except.
- **In-process checks:**
  - `tools.stranger.__file__` resolves to `<root>/tools/stranger.py`, with the root computed from the test's own path;
  - there is no `tools/__init__*`;
  - no directory exists beside any bound name, with the names read from the register JSON, not from `check_source`.
- **Four plants, one per clause:** each goes into a temporary copy of the register plus its bound files, and each is run by a fresh `python -I -B`. The plants are an extension `tools/ledger_disposition<EXT_SUFFIX>`, `tools/__init__.py`, `tools/ledger_disposition/__init__.py`, and `tools/ledger_disposition/README`. The README plant is a bare directory, no shadow to Python, refused as the brief asks.

## Red and green, verbatim
In a scratch copy of `5394d7f0` with LED-2's `REGISTER.forward.diff` applied (`cmp` against its postimage exited 0):
- **(a) Control:** `check_source OK; files bound: 15` (exit 0).
- **(b) Before the change**, with `tools/ledger_disposition/__init__.py` planted (a copy of the guard): `check_source OK; files bound: 15` (exit 0).
- **(b) After the change**, in a copy of `fe04c1db7` with the LED-3 diff applied: `packages.spine.tests.stranger_capture.Refused: source is shadowed: tools/ledger_disposition.py` (exit 1). In the same tree, test_stranger gives `Ran 35 tests` / `FAILED (failures=1, errors=44)`:
  - the failure is the new test, `AssertionError: Lists differ: ['tools/ledger_disposition.py'] != []`;
  - all 44 errors end `Refused: source is shadowed: tools/ledger_disposition.py`.
- **(c) Before the change**, with `tools/stranger/__init__.py` planted (`check_source` returns `{'files': {}}`): `check_source OK; files bound: 0`.
- **(c) The new test against the unchanged checker:** `Ran 1 test` / `FAILED (failures=4)`, each failure `Lists differ: [] != ['packages.spine.tests.stranger_capture.Re[..].py']`.
- **(c) After, crude plant:** the caller still prints `check_source OK; files bound: 0`, because the shadow defeats the checker from inside. test_stranger gives `Ran 35 tests` / `FAILED (failures=1, errors=44)`. The new test fails with `AssertionError: Posix[145 chars]25bf7602d819/scratchpad/4873/c1-st/tools/stranger/__init__.py') != Posix[145 chars]25bf7602d819/scratchpad/4873/c1-st/tools/stranger.py')`. The 44 errors are `FileNotFoundError`s caused by the plant's own wrong `ROOT`.
- **(c) After, careful plant** (5394d7f0's checker as `tools/stranger/__init__.py` with `ROOT` corrected):
  - caller: `check_source OK; files bound: 15 ; checker loaded from c1-st2/tools/stranger/__init__.py`;
  - test_stranger: `Ran 35 tests` / `FAILED (failures=1)`;
  - only the new test is red: `AssertionError: Posix[146 chars]...c1-st2/tools/stranger/__init__.py') != Posix[146 chars]...c1-st2/tools/stranger.py')`.
- **(d) Plants removed** (the applied tree itself): `check_source OK; files bound: 15`. Every module ran with exit 0:

| module | result |
|---|---|
| test_stranger | `Ran 35 tests in 5.262s` / `OK` (34 before plus the 1 new) |
| test_stranger_ceremony | `Ran 14 tests in 56.311s` / `OK` |
| test_stranger_namespace | `Ran 14 tests in 0.012s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 35.182s` / `OK` |
| test_capability_ledger | `Ran 4 tests in 4.651s` / `OK` |

**Signal.** I sabotaged each clause and re-pinned the register to the sabotaged bytes, so only the clause differed. Each sabotage turned exactly its own plant red, every one with `FAILED (failures=1)`:

| clause removed | plant that turned red |
|---|---|
| `tools/__init__` check | `tools/__init__.py` |
| directory check | `tools/ledger_disposition/README` |
| `find_spec` check | the `.cpython-314-darwin.so` plant |

Dropping `.resolve()` stays green under the witness (`OK`). That clause has no witness. I kept it because, run through a symlinked `PYTHONPATH` (`/tmp` → `/private/tmp`, the door's own method), the no-resolve version prints `Refused: source is shadowed: tools/stranger.py` and the real code prints `check_source OK; files bound: 15`.

**LED-3's tip with the register NOT applied** (red by construction):
- caller: `Refused: source contract coverage changed`;
- test_stranger: `Ran 35 tests` / `FAILED (failures=4, errors=44)`;
- the 44 errors are LED-2's same 8 methods, and the 4 failures are the new plants, each reading `coverage changed`. One cause.

## The register
- **Postimage digests:** 15 of 15 equal `git show HEAD:<file> | sha256`.
- **Against LED-2's postimage (`6802d3fd…`):** it differs in one value only, `tools/stranger.py` `400c8970…` → `15656906308e3c534d535de5ecd49f1a892cc7b3d9c4d9e16152f84b763cfc92`.
- **Against the current register `288e0021…`:**
  - `test_capability_ledger.py` `dc209f8b…` → `66defa4a48d8d23f…`
  - `tools/ledger_disposition.py` is new, `b990539eb0d25c26…`
  - `tools/stranger.py` `e5bb2bbf…` → `15656906…`
  - the other 12 are the same.
- **Serializer:** it reproduced the current register byte for byte.
- **Diffs:** `git apply --check` and `apply` exited 0, and `cmp` exited 0 against the postimage. The inverse diff gives back `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`.
- **Check on commit 2:** an archive of `b51c980b4` with its own forward diff applied prints `check_source OK; files bound: 15`.
- **HANDOFF.md** says this postimage supersedes LED-2's when LED-3 lands with it, and that applying it is the hand's act under ruling 194 (`RULINGS_2026-09-30.md:444–446`) with ruling 123's conditions (`:15`). Whether the founder's permission rule exists today is marked not established. LED-2's files are untouched.

## Not done, and why
- I did not push, open a PR or land anything (the brief says so). I made no edit to `tools/stranger_sources.json` and wrote no `CHECKER_CHANGES.md` entry; both belong to the hand.
- I did not write the report file (the harness refuses it; see top).
- I did not run the full oracle, CI, Python 3.12 or Linux. On Linux the `.so` plant's suffix differs but is derived from `EXTENSION_SUFFIXES`; I did not run it there.
- I did not build a witness for `.resolve()` (see Signal).

## Open concerns (for the orchestrator; I dispatched nothing)
1. **Root semantics changed.** `check_source(root)` from a process that does not import from `root` now refuses as "shadowed". Door scripts that called `check_source(other_root)` in-process (for example door 4722's roots assembled from git objects) must now run from inside that root.
2. **Routes still open:**
   - a timestamp-matched `__pycache__/*.pyc` poisoning a bound module: the origin is still the `.py`;
   - a `tools/<stdlib-name>.py`, because the stranger child runs `tools/stranger.py` as a script, so `sys.path[0]` is `tools/`;
   - unbound `packages/__init__.py` and `packages/spine/__init__.py`, which execute before every bound test (the class the existing ponytail at `:147` names);
   - `sys.modules` injection, `.pth` and `sitecustomize` (door 4847 A3).
   A malicious package `__init__` that runs before the oracle can defeat any in-process check; the door reading the new tracked path remains the last net.
3. **Stack order.** If LED-2 lands alone first, this postimage must be regenerated against LED-2's register.

## Revert
- The register alone, after application: `git apply exchange/led3-shadow-refusal-2026-10-11/REGISTER.inverse.diff`.
- The branch, once on a landing branch: `git revert b51c980b4 fe04c1db7`.
- Unpushed, the branch can simply be abandoned: `git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree remove "/Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873"` (leaves the branch ref).

**Branch sha (local, not pushed): `b51c980b42ba5fc1ce6d0d0cdfbce445c9e74a90`.**
