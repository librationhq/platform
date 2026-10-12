*Saved verbatim by the orchestrating hand from worker 4896's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:00 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

# M-LED4: maker 4896. Witnesses for S1, S2, S4 and A2, plus `samefile`, stacked on LED-3

**I did not save the report file.** My harness tells sub-agents not to write report `.md` files, and that outranks the brief's "also try". I did not attempt the save to `…/led/M-LED4-report.md`. This text is the whole report. Clock: 2026-10-11 05:58 IST, read with `date`.

## Subject
- **Worktree (W):** `/Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873`, branch `claude/led3-shadow-refusal-4873`.
- **Built on:** `a0b48b8a85ac95f665510397c832ba4a3d88eb2a`.
- **Tip:** **`9279bf3629089b90815330e01347cfee24c6604e`**, local only. **NOT PUSHED**: `refs/remotes/origin/claude/led3-shadow-refusal-4873` does not exist (rc 1).
- **W is clean:** `git status --porcelain --ignored | wc -l` gives 0, and there are 0 `__pycache__` directories.
- **Environment:** Python 3.14.3 on macOS (APFS). Every run used `PYTHONDONTWRITEBYTECODE=1` and `-B`.
- **Scratch:** `<scratchpad>/4896/`. Every copy is a `git archive` with the walled paths excluded; the walled-pattern `grep -c` over each listing printed `0`. Commands ran through a cwd driver (`scripts/runin.py`), with one slip disclosed under concerns.

## Commits (numstat)
1. **`931db784a71ee30f20a88374694f79f76f66a539`** "LED-4: witness the source contract's selection, coverage, re-check and register digest (doors 4885 A1, 4889 A2)": `82 0 packages/spine/tests/test_stranger.py`
2. **`445101d7c84220b16a11cb81e8d61d60b2f13c0d`** "LED-4: any spelling of the import root is the import root, by samefile (door 4889 A1)": `28 0 packages/spine/tests/test_stranger.py`, `6 5 tools/stranger.py`
3. **`9279bf3629089b90815330e01347cfee24c6604e`** "LED-4: re-prepare the register re-binding after the samefile change": `52 0 HANDOFF.md`, and `1 1` for each of `REGISTER-POSTIMAGE.json`, `REGISTER.forward.diff` and `REGISTER.inverse.diff`.

Every message ends with the unbroken paragraph `Claude-Session: libration-phase-1-784211` / `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Files at the tip (sha256 first 16 hex; lines)
- `tools/stranger.py` (bound): `616ab94653dbba7175fef2d2416f21f99a8f5f65de505bf2af93cf2f90a402d9`, 336 lines
- `packages/spine/tests/test_stranger.py` (unbound): `8b828fa65db75c432088357a9f9ad7a29098c317c52cf30c60a326fb3e200517`, 859 lines
- `HANDOFF.md`: `b36a4a0ab9d931bd`, 230 lines
- `REGISTER-POSTIMAGE.json`: `e888bba85de2a977`, 28 lines
- `REGISTER.forward.diff`: `0bb14cd49ac64c1f`, 21 lines
- `REGISTER.inverse.diff`: `b88ccf17e1151073`, 21 lines

**What did not change:** no other path, no sealed file, and no edit to `tools/stranger_sources.json`.

## What was built
**Test count.** "Ran N tests" counts test methods. It is now 38: the 35 existing methods plus 3 new ones (`source_tree` is a helper). Door 4889's `asserts.py` (AST) gives 106 → 114 assertion calls, 0 removed. No skip, try or except was added (the `grep` count over the added lines is 0).

**The new tests**
- **`test_a_clone_register_with_another_selection_coverage_or_digest_refuses`** (S1, S2, A2).
  - An honest clone is admitted first, as a control.
  - Four subTests then each tamper with the clone's register, and each asserts its exact message:
    - another selection → `source contract has another selection`;
    - the guard dropped → `source contract coverage changed`;
    - a 16th name added → `source contract coverage changed`;
    - the guard's digest tampered while the file is intact → `source differs from reviewed contract: tools/ledger_disposition.py`.
- **`test_a_source_drift_after_the_first_check_is_refused_by_the_child_and_the_parent`** (S4).
  - **No database worker runs.** `child()` runs for real. These stand-ins replace parts of the replay:
    - `check_source.__defaults__` points at a clone, so the real function checks the clone;
    - `TestLoader.loadTestsFromNames` returns an empty suite;
    - `run_suite` is replaced by a stand-in that writes the drift;
    - `Capture.complete_exports` returns `{}`.
  - Child outcomes:
    - no drift → `(0, None)`;
    - the guard drifted → `(1, 'Refused: source differs from reviewed contract: tools/ledger_disposition.py')`;
    - drifted and re-pinned → `(1, 'Refused: source changed during replay')`.
  - Parent: `validate_child` over a completed synthetic child is admitted under the honest clone, then refuses `source differs … tools/ledger_disposition.py` after the drift.
- **`test_another_spelling_of_the_import_root_is_the_import_root`** (item 2).
  - Each case is a fresh `-I -B` child that imports the scratch tree.
  - The root is passed as a symlink and, where the filesystem folds case, as `TREE`.
  - For each spelling: the honest run prints `admitted`, and the `.so` plant refuses `source is shadowed: tools/ledger_disposition.py`.

**`tools/stranger.py`**
- The condition `root.resolve() == ROOT` became `root.samefile(ROOT)`.
- The origin compare became `not Path(spec.origin).samefile(root / name)`.
- The `ponytail:` comment was updated.

**Why the origin compare changed too (driven).**
- With the condition alone, the honest case-variant tree was falsely refused: `FAILED (failures=1)`, `('', [... 'packages/spine/tests/__init__.py'])` for `('admitted\n', [...])`. The resolved strings still differ in case.
- I also tried comparing against `(ROOT / name).resolve()`. That passes, but it turns "B1 restored" (`if True:`) green.
- With `samefile`, B1 restored still bites, so I kept `samefile`.

**A non-existent root never reaches `samefile`.** The register read fails first. Driven: `FileNotFoundError: [Errno 2] No such file or directory: '<scratch>/absent-root/tools/stranger_sources.json'`.

## Red and green (verbatim)
**Red protocol:** a scratch copy with the register applied, the clause gutted, the register re-pinned to the gutted bytes, and `test_stranger` run whole.

**Baseline.** At `a0b48b8a8` without my tests, each of S1, S2, S4-child, S4-parent, S3-against-ROOT and S3-skip-guard gave `Ran 35 tests … OK`.

**Commit 1 tree (37 tests):**
- S1 `if False:` → `FAILED (failures=1)`, case='selection', `AssertionError: Refused not raised`
- S2 → `FAILED (failures=2)`, 'coverage dropped' and 'coverage added', both `Refused not raised`
- S4 child (`:203` → `if False:`) → `FAILED (failures=2)`:
  - `Tuples differ: (0, None) != (1, 'Refused: source differs from reviewed[35 chars].py')`
  - `… != (1, 'Refused: source changed during replay')`
- S4 parent (`:255` reads the register unchecked) → `FAILED (failures=1)`, `Refused not raised`
- **A2:**
  - S3 compared against ROOT's bytes → `FAILED (failures=2)`: 'guard digest' (`Refused not raised`), and 'file and register' (`(1, '…source differs … tools/led[15 chars].py') != (1, 'Refused: source changed during replay')`).
  - S3 exempting the guard → `FAILED (failures=3)`: 'guard digest', 'file', and the parent.
- S3 full → `FAILED (failures=4)`, including the existing drift test.
- Green: `Ran 37 tests` / `OK`.

**Commit 2, red first.** The new test against the unchanged checker: `FAILED (failures=1)` (spelling='TREE'), `AssertionError: Tuples differ: ('admitted\n', []) != ('admitted\n', ['packages.spine.tests.stranger_capture.Re[52 chars]py'])`. That reproduces door 4889's A1. Green: `Ran 38 tests` / `OK`.

**Every sabotage on the final bytes (all `rc 1`):**

| sabotage | result |
|---|---|
| S1 | failures=1 |
| S2 | failures=2 |
| S3 | failures=4 |
| S3 against ROOT's bytes | failures=2 |
| S3 exempting the guard | failures=3 |
| S4 child | failures=2 |
| S4 parent | failures=1 |
| samefile → `resolve() ==` | failures=1 (TREE) |
| origin compare → old resolve compare | failures=1 (TREE) |
| origin compare off | failures=3 |
| **find_spec clause** (condition `False`) | failures=3 (link, TREE, the `.so` plant) |
| **B1 restored** (`True`) | failures=4, errors=2; the drift test reads `'source is shadowed: packages/spine/tests/__init__.py' != 'source is shadowed: tools/ledger_disposition.py'` |
| **N1** (`tools/__init__` clause off) | failures=1 (plant `tools/__init__.py`) |
| **N2** (directory clause off) | failures=2 (the README plant, and the drift test `Refused not raised`) |

**The case-variant drive (door 4889's `drv.py`, re-typed)**
- At `a0b48b8a8`, `.so` plant with the root as `X_SO_BASE`: `check_source OK; files bound: 15 | import-root branch (samefile): True | resolve ==: False`.
- Final, the same drive: `Refused: source is shadowed: tools/ledger_disposition.py | … resolve ==: False`.
- An honest variant gives `check_source OK; files bound: 15` at both.

**The four LED-3 plants through the frozen caller (final applied tree):**
- control: `check_source OK; files bound: 15`, rc 0
- `.cpython-314-darwin.so`: `…Refused: source is shadowed: tools/ledger_disposition.py`, rc 1
- `tools/__init__.py`: `…Refused: source is shadowed: tools/__init__.py`, rc 1
- `tools/ledger_disposition/__init__.py`: `…source is shadowed: tools/ledger_disposition.py`, rc 1
- `tools/ledger_disposition/README`: the same line, rc 1

**Modules.** Run on a copy of `445101d7c` with the new forward diff applied (`apply --check` 0, `apply` 0, `cmp` 0), plus `git init` and `git add -A`:

| module | result |
|---|---|
| test_stranger | `Ran 38 tests in 6.563s` / `OK` |
| test_stranger_ceremony | `Ran 14 tests in 58.566s` / `OK` |
| test_stranger_namespace | `Ran 14 tests in 0.014s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 40.399s` / `OK` |
| test_capability_ledger | `Ran 4 tests in 5.106s` / `OK` |

**Unapplied, at `445101d7c`:**
- caller: `Refused: source contract coverage changed`;
- `test_stranger`: `Ran 38 tests` / `FAILED (failures=9, errors=46)`. Every failure and error reads `source contract coverage changed`, one cause.

**The final commit `9279bf36`** was archived and given its own forward diff (`apply` 0, `cmp` 0): caller `check_source OK; files bound: 15`, `test_stranger` `Ran 38 tests` / `OK`.

## The new postimage
- **Recipe check:** LED-2's recipe first reproduced the previous three files byte for byte from the previous postimage. That check printed `True True`.
- **`REGISTER-POSTIMAGE.json`:** 2706 bytes, **`e888bba85de2a977fe7ced0e39858b01d681dcaeda27dbf8c4b2475b3a2bdc30`**
- **forward diff:** 1869 bytes, `0bb14cd49ac64c1f6f0f484a09d555057d1e1cbda208665f85780dcf8c38c54e`
- **inverse diff:** 1869 bytes, `b88ccf17e11510732613fdf22ebb6b909d61fc244c636f37ee6cc95e0bd62c3a`
- **What moved:** one value, `tools/stranger.py` `e8e8c995…` → `616ab946…`. All 15 digests equal their HEAD blob.
- **Against `288e0021…`:** three values differ: `test_capability_ledger`, the guard (new), and `stranger.py`.
- **Inverse:** applying it gives back `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`.
- **HANDOFF.md:** a dated section ("LED-4 of 2026-10-11 (05:56 IST …)") was appended; 0 lines were removed.

## Not done, and why
- **No push, no landing, register not applied in W:** the brief, and ruling 194 is the hand's.
- **No report file:** the harness forbids it (see the top).
- **S4 does not run the real replay**, which needs a database worker. It runs `child()`'s own control flow and both real `check_source` calls, with stand-ins for the loader, the replay and the export.
- **Not run:** the full oracle, CI, Linux and Python 3.12.

## Open concerns (for the orchestrator)
1. **On a case-keeping filesystem (Linux CI) the `TREE` subTest does not run.** Only the symlink spelling runs there, and `resolve()` also passes it. So the samefile-revert and origin-compare sabotages are witnessed only on a case-folding host such as the local `land.sh` on macOS. The hole does not exist on Linux. A `ponytail:` comment in the test names this.
2. **`Path(spec.origin).samefile(...)` raises `OSError` rather than `Refused`** when an origin is not an existing file (a fake `__spec__` from `sys.modules` injection, or a meta-path finder). That still fails closed, but the exception type differs. I did not drive it.
3. **The S4 test patches `unittest.TestLoader.loadTestsFromNames` at class level** for the duration of one `with` block. The test runs serially.
4. **Command slip:** one command chain began with `cd /dev/null 2>/dev/null;`. It failed, because the path is not a directory, and changed nothing. It is the §8 E-3 species, so I disclose it.
5. **Door 4885's A2 routes are unchanged:** pyc poisoning, a stdlib shadow in `tools/`, a guarded `packages/__init__.py`, and `sys.modules` injection.

## Revert
- **The register, after application:** `git apply exchange/led3-shadow-refusal-2026-10-11/REGISTER.inverse.diff`
- **LED-4 only:** `git revert 9279bf362 445101d7c 931db784a`
- **Unpushed:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873 reset --hard a0b48b8a8` is an option for the orchestrator only; I did not run it.

**Branch sha (local, not pushed): `9279bf3629089b90815330e01347cfee24c6604e`.**
