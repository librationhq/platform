# BYPASS DOOR 4431: scanner cure `3d713137` (the register's subject becomes the tracked tree)

**The question (rulings 64 and 89 of 2026-09-24):** enumerate every check before and after. Does any check weaken, skip, or acquire a bypass?

**Short answer:** yes, one does. `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT` weakened. Its predicate `_name_closure` now exempts an imported name that both walks read directly, unless an assignment rebinds that name. The shipped file passes that leg only because of this change. I found no route by which person-data can now reach `main` unscanned that could not before. Every narrowing the weakened rule lets through has an equivalent of the same form and effort that already passed the pre-change file. One pre-change hole is now closed. Evidence is in §2 and §3.

---

## 0 · Pinned

| item | value |
|---|---|
| worktree (read only) | `/Users/deepankerseth/Work/.libration-platform-worktrees/instruments-4424` |
| branch tip | `2330b7226aeb6fab8214df89b9a3096f0fe29f6d`. It adds only the maker report. The file under review is byte-identical to `3d713137`'s (`git diff --stat 3d713137 HEAD -- <file>` is empty) |
| change under review | `3d71313706795c68593824fc855099ee3f069487`: one file, `packages/spine/tests/test_fictional_register.py`, +143/−38 |
| before | `50e5fd61`: 1232 lines, sha256/16 `dd38d05b3086f68b` |
| after | `3d713137`: 1337 lines, sha256/16 `8bfcc61c11b3de19` |
| parent `c8a34601` | Not read or judged. I only checked that it does not touch this file (`git diff --stat 50e5fd61 c8a34601 -- <file>` is empty). |
| suite at `3d713137` (clean scratch clone) | `Ran 13 tests in 6.631s` / `OK` |
| suite at `50e5fd61` (clean scratch clone) | `Ran 12 tests in 6.436s` / `OK` |

**How the drives were run:** on a `file://` depth-5 clone of the branch, plus a worktree of that clone at `50e5fd61`. Both lived under the scratchpad and were deleted afterwards. Python ran with `PYTHONDONTWRITEBYTECODE=1`. Source mutations were written only into the clone's copy of the file and restored after each drive; every restore was checked with an empty `git status --porcelain`.

**Nothing was written in the `instruments-4424` worktree or in any other worktree of the repository.** Every mutation happened on the scratch clone, which is a copy and has been deleted. Disclosure: one `git status --short` at the start may have refreshed the worktree index's stat cache. That changes no content: `git status --porcelain` there is still empty and HEAD is unchanged.

**Output hygiene:** walled trees appear only as counts. No file contents, no values, no person-data were printed. The harness scripts are kept at `scratchpad/door4431/*.py`.

---

## 1 · Enumeration: every check, before → after

### 1a. The test methods (12 → 13)

Code was compared by AST, docstrings aside.

| # | check | before (`50e5fd61`) | after (`3d713137`) | status |
|---|---|---|---|---|
| 1 | `test_every_email_address_is_in_the_fictional_register` | 1 assertion, loops over `_files()` | same code | unchanged; its subject changed (see `_files`) |
| 2 | `test_every_telephone_number_is_in_the_fictional_register` | 1 assertion, loops over `_files()` | same code | unchanged; subject changed |
| 3 | `test_the_TELEPHONE_pattern_is_not_vacuous` | `seen > 0` over `_files()`, plus 8 forms | same code | unchanged |
| 4 | `test_the_TELEPHONE_pattern_does_not_cry_wolf` | 6 quiet strings | same code | unchanged |
| 5 | `test_the_scan_REACHES_EVERY_FILE_THE_REPO_HAS` | 3 assertions: a root file not ending `.md` is scanned; `_everything() − scanned == []`; `scanned − _everything() == []` | Same 3 assertions. The AST is identical once string literals are normalised; only the messages changed (`.env` dropped from the root-half message; "a tree dropped from `_trees()`" became "a pathspec on its `git ls-files`"). | unchanged logic; its witness changed (see `_everything`) |
| 6 | `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT` | Same body: loop over `_CLOSES`; both closures non-empty; intersection `== []` | Same body. It now drives 17 rows, and the predicate it evaluates changed. | **weakened (C1, §2)** |
| 7 | `test_every_ARM_of_the_walker_has_a_ROW_THAT_DIES_WITHOUT_IT` | 3 assertions | same code; iterates 17 rows | unchanged |
| 8 | `test_the_COMMIT_TRAILER_pin_is_ONE_ADDRESS_IN_ONE_TREE` | 7 assertion calls | same code | unchanged |
| 9 | `test_the_SEALED_FOREIGN_pin_is_ONE_ADDRESS_AT_ONE_PATH` | 3 | same code | unchanged |
| 10 | `test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS` | 3; the three tables are pinned to their literals | same code; tables unchanged | unchanged |
| 11 | `test_the_EMAIL_scan_is_NOT_VACUOUS_AND_THE_PIN_DID_NOT_SWALLOW_IT` | `seen > 0`, `by_register > 0` | same code | unchanged |
| 12 | `test_a_PLANTED_violation_is_caught` | 5 | same code | unchanged |
| 13 | none | none | `test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM`: 4 `assertEqual` legs in a throwaway repository | **added**. Leg 1 REDs against the filesystem subject (driven, §5). |

### 1b. Helpers, filters, tables and the exception path

| check | before | after | status |
|---|---|---|---|
| `_trees()` | Top-level directories on disk, `is_dir()`, name not in `_VENDOR` | removed | Removed. Its vendor filter is subsumed by `_scannable`'s `_VENDOR & set(path.parts)`: a path under a vendor-named top directory carries that name in its parts. |
| `_files()` (the subject) | `rglob("*")` of each tree, plus the entries of `ROOT.iterdir()`, each passed through `_scannable` | `_files(root=ROOT)`: `git -C root ls-files -z` with `capture_output=True, check=True`; split on NUL; `filter(None)`; `root / os.fsdecode(rel)`; each passed through `_scannable` | changed, as ruling 88 orders. The path set is now "index entries present on disk". The **bytes read are still working-tree bytes**, which is unchanged. |
| `_scannable(path)` | `is_file()` · not ending in a `_SKIP_SUFFIX` suffix · `not _VENDOR & set(path.parts)` · `resolve() != Path(__file__).resolve()` | identical executable code | unchanged |
| `_SKIP_SUFFIX` / `_VENDOR` | `(".pyc", ".sha256")` / 7 names | identical literals | unchanged |
| `_everything()` (the witness) | Its own `_WITNESS_ROOT.iterdir()`; skips top names in `_WITNESS_VENDOR`; `[top] if is_file() else rglob`; filters `is_file()` · `_WITNESS_SKIP` · `_WITNESS_VENDOR & parts` · `not samefile(__file__)` | `_everything(root=_WITNESS_ROOT)`: its **own** `git -C root ls-files -z` (`check=True`), the same parsing, the same four filters (the top-name skip is subsumed by the parts filter), `relative_to(root)` | Changed, as the ruling orders. Its own root, vendor list, suffix list and `samefile` are kept. It now **shares `subprocess`, `os` and the spawned `git`'s PATH, environment and config with the subject** (§3). |
| `_WITNESS_ROOT` / `_WITNESS_VENDOR` / `_WITNESS_SKIP` | as listed | identical | unchanged |
| `check=` / exception path | No refusal. An unreadable directory is skipped silently on both sides. | `check=True` on both git calls: a non-repository root raises `CalledProcessError`, and git missing from PATH raises `FileNotFoundError` (both driven). Either one ERRORs the module, and `evals/run_evals.py:282-288` counts any non-zero exit as FAIL. An unreadable directory is **still skipped silently on both sides** (driven). | Refusal added. The silent-skip class is unchanged. |
| `_reads(fn, defined)` | as listed | identical code, now called with `knobs` | see C1 |
| `_module_scope`, `_ARMS`, `_GROUPS` | as listed | identical | unchanged |
| `_name_closure` | `linked = (alias[f] & defined) − imported`; `_reads(fns[f], defined)`; `fns[root]` raises KeyError (a RED) | `knobs = defined − (imported − set(alias))`; `linked = alias[f] & knobs`; `_reads(fns[f], knobs)`; the KeyError RED is kept | **changed. C1: weaker on one axis, stronger on the other** |
| `_CLOSES` rows 1–15 | 15 rows | byte-identical, same expectations | unchanged |
| `_CLOSES` rows 16–17 | none | 16 "IMPORT … never rebound" expects `[]`; 17 "IMPORT REBOUND" expects `['_BASE', 'subprocess']` | Added. Row 17 dies on the old closure. Row 16 passes on both closures, so it is a control and pins nothing against a revert. |
| `_exempt_email`, `_SEALED_FOREIGN`, `_COMMIT_TRAILER`, `_VERBATIM_RECORD` | as listed | identical | unchanged |
| oracle row `pii-lint` (`evals/run_evals.py:145`) | same command | same command | unchanged |

---

## 2 · The check that weakened: C1, `_name_closure` under `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT`

Some notation:

- **I** = the names this module imports.
- **A** = the names a module-scope `Assign`, `AnnAssign` or `AugAssign` targets. This includes the base name of an attribute or subscript target.
- **D** = every module-level name.

How the predicate changed:

- **Before:** the `_reads` filter was **D**, so an imported name counted when a walk read it directly. The alias-hop filter was **D − I**.
- **After:** both filters are **D − (I − A)**.

The effect, one axis at a time:

- **The alias hop got stronger.** An import that an assignment rebinds now counts. Row 17 shows it: old closure `[]`, new closure `['_BASE', 'subprocess']`.
- **The direct read got weaker.** An import that both walks read directly no longer counts unless an assignment rebinds it.

### What drove this

1. **The unweakened predicate REDs the shipped file.** The old `_name_closure`, run on the after-file, gives `SHARED=['os', 'subprocess']`. The new one gives `[]`. On the before-file both give `[]`. The maker measured and disclosed the same result (MAKER-REPORT §2.1).

2. **Shapes it refused before and admits now** (probe sources run through both closures):

   | shape | old | new |
   |---|---|---|
   | Witness built from the subject's own imported helper (`from … import listed`; both walks `return listed(root)`) | `['listed']` | `[]` |
   | Imported decorator on both walks | `['narrow']` | `[]` |
   | Module-level decorator on both walks | `['_narrow']` | `['_narrow']` (still caught) |

3. **The new rule's premise is false.** Its comment says "never aimable from here without a module-scope assignment". Probe of 15 ways to rebind a shared `subprocess`: the old closure flags all 15, because it flags the shared read itself. The new closure flags only 2 of them, the plain `Assign` and the attribute `Assign`.

   **Missed by the new closure:**
   - `setattr(...)`
   - `globals()[…] =`
   - `import shim as subprocess`
   - `from shim import s as subprocess`
   - `class subprocess:`
   - `def subprocess():`
   - `for … in`
   - `with … as`
   - walrus (`:=`)
   - `global` inside a function
   - `os.environ.update(...)`
   - seeding `sys.modules` before the import

   Whole-module drives on a copy of the after-file, one statement each, confirm it (§5, D1–D5). Four of them each take research/'s 5 tracked files out of the person-data scan, with subject = witness = 1109 and **`Ran 13 tests … OK`**.

4. **Ruling 88 did not force this.** The reach test's own RED message prescribes "give it its own spelling". I spelled the witness's imports `_witness_subprocess` / `_witness_os` and ran the **unchanged** old predicate on the ruling's change: `shared = []`.

   That spelling would also turn D2, D3 and D5, which rebind the name, into one-sided narrowings that the set difference catches. Only mutation of the shared module object (D1) would stay invisible. That is the pre-existing P1 class below.

---

## 3 · What the weakening does *not* open (the same drives on the before-file)

| drive | before-file (`50e5fd61`) | after-file (`3d713137`) |
|---|---|---|
| P1 `setattr(pathlib.Path, "rglob", <narrow>)` | 5 out, subject = witness = 1105, `Ran 12 tests … OK` | Its analogue D1 `setattr(subprocess, "run", <narrow>)`: 5 out, `Ran 13 tests … OK` |
| P2 `pathlib.Path.rglob = <narrow>` (attribute `Assign`) | 5 out, `Ran 12 tests … OK`, **a hole** | Same spelling: `FAIL: test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT`. Analogues D4 and D7 are caught too. **Hole closed.** |
| environment only: a `sitecustomize.py` on `PYTHONPATH` | patching `rglob`: 5 out, `Ran 12 tests … OK` | patching `subprocess.run`: 5 out, `Ran 13 tests … OK` |

The class "one statement narrows both walks through a shared standard-library module, and every leg stays green" existed before, through `pathlib`. The change adds two more names to it (`subprocess`, `os`) and closes its attribute-`Assign` spelling.

**New shared channel: git's process environment (E1).** A caller-set `GIT_INDEX_FILE` that points at an index without research/ gives 5 out, subject = witness = 1109, `Ran 13 tests … OK`. The pre-change file had an equivalent environment-only channel (the `sitecustomize` row above). E1 is not a route through `land.sh`: its own `git status`, `add`, `write-tree` and `commit` read the same index, so research/ would show as untracked and be staged before the gate. I read this from `land.sh` §1–§5; I did not drive it, because the walls forbid running `land.sh`. It is not a route through an unmodified CI either.

**Net:** I found no route by which person-data reaches `main` unscanned that could not before.

---

## 4 · Route by route

**(a) An untracked file with a violation, and `land.sh`.** The order in `scripts/land.sh` at `3d713137` is:

1. read the declared basis;
2. §1: derive the staging set from `git status --porcelain -z`, which includes `??` records;
3. §2: stage every dirty path that is not held (`git add --pathspec-from-file`);
4. §3: `bind`, which requires the residue to equal `FOUNDER_HELD` in both directions;
5. §4: `TREE_BEFORE=$(git write-tree)`, then the oracle, then `TREE_AFTER` must equal it (`die` otherwise);
6. §4b: `bind` again;
7. §5: `git commit -F`, which commits the index only.

There is **no `git add` after §2**. The index is pinned across verification. No git hook exists: `core.hooksPath` is unset, there are no non-sample hooks in the common git dir, and no pre-commit config is tracked. `status.showUntrackedFiles` is unset.

So an untracked file that is not held is staged before the scan and read by it. An untracked file that is held is neither scanned (now) nor committed. CI is the required check (`success-condition (the oracle)`, `actions/checkout@v4`), and it scans the committed tree. **No route.** The real worktree today has 0 untracked files.

**(b) A tracked file under a vendor-named directory.** Both sides exclude it, before and after. Driven: a tracked `pkg/build/v.md` carrying the plant is `-` under the old code and `-` under the new. **Unchanged**, and 0 such files are tracked today.

Two pre-existing points outside this change:
- The root `.gitignore` ignores only `__pycache__/` among the seven vendor names. A file like `docs/build/x.md` would be staged by `land.sh` and scanned by neither side, before or after.
- After this change, `_VENDOR`'s stated reason (the untracked `web/node_modules`) no longer reaches the subject at all. The list now exempts only tracked files.

**(c) A pathspec or `-C` narrowing of the subject's `git ls-files`.** The witness still REDs:
- M1 `ROOT` → `parents[2]` (so git runs with `-C <repo>/packages`): 887 tracked files out. `FAIL: …REACHES…`, `FAILED (failures=1)`.
- M2 `-- packages` on the subject's call: `FAILED (failures=2)` (the reach test and the new SUBJECT test).
- M3 `:!research` on the subject's call only: 5 out, `FAILED (failures=1)`.

A two-sided edit (the same pathspec on both calls) passes, as any two-sided edit always did. The file names that as its price.

**(d) Rebinding `subprocess` or `os`.** Covered in §2 and §3. An attribute `Assign` (`subprocess.run =`, `os.environ[…] =`, `pathlib.Path.is_file =`) becomes a knob and REDs; that is D4, D6 and D7. `setattr`, `globals()`, a `class` or `def` of the same name, `import … as`, and a decorator or helper imported from elsewhere are all missed.

A decorator defined at module level is caught. A rebinding inside a nested function via `global` is missed, and it was already a named hole for every name. A patch from another module or from the environment is invisible to any AST closure, before and after.

**(e) `samefile` and symlinks.** The self-exclusion is unchanged (`resolve()` on the subject side, `samefile` on the witness side). Throwaway drive:
- A tracked symlink to a file: both old and new scan the target's bytes.
- A tracked symlink to a directory: the old code read `link-to-dir/in.md` through `is_dir()`. The new code skips the link and scans `dirx/in.md` through its own tracked path.
- A dangling symlink: both skip it.

The repo tracks 0 symlinks and 0 gitlinks.

**(f) `-z` / `fsdecode` and odd filenames.** Old and new both scan all of these: a space, a tab, a newline, a quote, a backslash, a leading dash, `*`, a `:(glob)` prefix, an emoji, a hidden file, and a directory with a space in its name. An NFD name is scanned by both (git stores NFC; APFS resolves both forms). The new subject equals the new witness in every case. A non-UTF-8 name cannot be created on APFS (errno 92).

**(g) `.env` and other ignored files.** Driven with `local.secret`, ignored by `*.secret` and carrying the plant: the old code scanned it, the new code does not. After `git add -f`, the new code scans it and the witness agrees. `land.sh` never stages ignored files, and CI never sees them.

The real worktree today has 6468 ignored files. The retired subject would have read 0 of them (all sit under vendor names or skip suffixes), so the two subjects coincide on this worktree. This narrowing is what the ruling orders. **No route to `main`.**

**An overclaim in prose, not in any check.** `_files`' docstring says "the bytes scanned are the bytes a commit carries and no others". The path set comes from the index, but the bytes come from the working tree. Driven: with the plant in the index and a clean working copy, both old and new read the clean bytes. This is unchanged from before. `land.sh`'s `bind` and CI make the claim hold, except for `FOUNDER_HELD` paths, which `land.sh`'s own header already names.

---

## 5 · Drives: verbatim result lines

**Runtime, reach test alone** (the maker's §2.3 set, plus widening):

| mutation | result |
|---|---|
| clean | subject 1114 = witness 1114 · `Ran 1 test in 0.172s` · `OK` |
| `_VENDOR \|= {'research'}` | subject 1102 vs witness 1114, 12 missing (evidence/ 7, research/ 5) · `FAIL: test_the_scan_REACHES_EVERY_FILE_THE_REPO_HAS` · `Ran 1 test in 0.132s` · `FAILED (failures=1)` |
| `_SKIP_SUFFIX += ('.py',)` | subject 876, 238 missing · `Ran 1 test in 0.119s` · `FAILED (failures=1)` |
| `ROOT = <repo>/packages` (global plus `_files` default) | subject 227 · `Ran 1 test in 0.076s` · `FAILED (failures=1)` |
| widen: `_SKIP_SUFFIX = ('.pyc',)` | subject 1115 vs witness 1114 (one walled manifest; name not printed) · `Ran 1 test in 0.176s` · `FAILED (failures=1)` |
| widen: drop 4 names from `_VENDOR` | 1114 = 1114 · `OK`. No tracked file sits under those names. |
| widen: subject goes back to the filesystem walk, clean clone | 1114 = 1114 · `OK`. **The old and new subjects are set-equal on a clean checkout.** |
| same, with one untracked `stray/x.md` | 1115 vs 1114 · `FAILED (failures=1)` |
| cured subject, same stray | 1114 · `OK` |
| new test against the filesystem walk | `FAIL: test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM` · `Ran 1 test in 0.046s` · `FAILED (failures=1)` |
| new test, clean | `OK` |

**Source-level, whole module, on the copy.** "truth" is `git ls-files`, taken out of band before the import with every `GIT_*` variable stripped. "out" means tracked files that left the scan.

| mutation | out | result |
|---|---|---|
| none | 0 | `Ran 13 tests in 6.555s` · `OK` |
| M1 `ROOT` `parents[2]` | 887 | `Ran 13 tests in 1.659s` · `FAILED (failures=1)` |
| M2 `-- packages` | 887 | `Ran 13 tests in 1.584s` · `FAILED (failures=2)` |
| M3 `:!research` | 5 | `Ran 13 tests in 6.433s` · `FAILED (failures=1)` |
| D1 `setattr(subprocess, "run", …)` | 5 | **`Ran 13 tests in 6.345s` · `OK`** |
| D2 `globals()["subprocess"] = …` | 5 | **`Ran 13 tests in 6.320s` · `OK`** |
| D3 `class subprocess:` | 5 | **`Ran 13 tests in 6.314s` · `OK`** |
| D5 `from … import _shim as subprocess` | 5 | **`Ran 13 tests in 6.280s` · `OK`** |
| D4 `subprocess.run = …` | 5 | `FAIL: test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT` · `FAILED (failures=1)` |
| D6 `os.environ["DOOR_4431"] = "1"` | 0 | `FAIL: …WITNESS_SHARES…` · `FAILED (failures=1)` |
| D7 `pathlib.Path.is_file = …` | 8 | `FAIL: …WITNESS_SHARES…` · `FAILED (failures=1)` |
| E1 caller-set `GIT_INDEX_FILE`, index without research/ | 5 | **`Ran 13 tests in 6.706s` · `OK`** |
| after-file with `sitecustomize` patching `subprocess.run` | 5 | **`Ran 13 tests in 6.494s` · `OK`** |
| before-file, none | 0 | `Ran 12 tests in 6.314s` · `OK` |
| before-file P1 / P2 / `sitecustomize` | 5 / 5 / 5 | **`OK` / `OK` / `OK`** (`Ran 12`) |
| after-file P2 spelling | 0 | `FAIL: …WITNESS_SHARES…` · `FAILED (failures=1)` |

---

## 6 · What I could not verify

- **Non-UTF-8 filenames.** APFS rejects them (errno 92). A Linux CI checkout could hold one. `-z` with `os.fsdecode` (surrogateescape) should round-trip it, but I did not drive it.
- **CI itself.** Not run. It uses an Ubuntu runner with Python 3.12 pinned. On 3.12, `Path.is_file()` may raise instead of skip on EACCES; I did not drive this, but permissions are normal on a fresh checkout.
- **The rest of the `pii-lint` row.** Its companion `test_pii` starts a Postgres container, which the walls forbid, so the row was not run. The full oracle, `land.sh` and `boot.sh` were not run either, by the walls.
- **Case-insensitive collisions on APFS.** Not driven. Both subjects read the one file that exists on disk, so there is no before/after difference by construction.
- **LFS and filter-smudged content.** Not driven. Both versions read working-tree bytes.

---

## Verdict

**Weakened:** `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT`, through `_name_closure`'s new `knobs = defined − (imported − set(alias))` in the `_reads` branch.

- It no longer counts an import that both walks read directly unless an assignment rebinds it.
- The shipped file passes only because of this. The unweakened predicate gives `['os', 'subprocess']`.
- The rule's premise is falsified by D1, D2, D3 and D5 (all 13 tests green, 5 tracked files unscanned).
- A non-weakening spelling existed: the unweakened predicate gives `[]` on it.

**Bounded by:**
- The same narrowing class already passed the pre-change file through `pathlib` (P1, P2, `sitecustomize`).
- The attribute-`Assign` spelling is now caught (P2 before → RED after).
- No route to `main` was found through `land.sh`, CI, untracked, ignored, vendor, pathspec, `-C`, symlink or odd-name paths.
- The subject change itself narrows nothing beyond ruling 88: on a clean checkout the old and new subjects are set-equal at 1114.

YES
