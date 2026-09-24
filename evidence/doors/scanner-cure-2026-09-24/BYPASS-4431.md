*Model attribution, added by the orchestrator when this report was copied into the tree: worker 4431 was dispatched with `model: opus` (Claude Opus 5.5 at extra-high effort) under the founder's standing principle of 2026-09-24; the report's own text carries no model line.*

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

---
---

# ADDENDUM · 2026-09-24 · the same question, re-answered on `ebfd2216` (worker 4438's cure)

Everything above this line is unchanged and still describes `3d713137`. This addendum re-answers the question on the new tip, and **measures against `50e5fd61`**.

**Short answer:** the check I named, C1, is cured. The whole suite passes the unweakened predicate with `shared = []`. D2, D3 and D5 now RED.

The cure adds a new bypass relative to `50e5fd61`. Both walks now drop every `GIT_*` variable before they call git. `land.sh` does not; it passes the operator's environment straight through. So if `GIT_INDEX_FILE` is exported, `land.sh` stages and commits through that index while the register reads the default one. A new file that carries person-data then lands on the branch with the local gate green. In the same setting, `50e5fd61` and `3d713137` both RED.

CI's fresh checkout still REDs it, so it is not a route to `main`. The object-level channels are unchanged in kind from `50e5fd61`.

## A0 · Pinned

| item | value |
|---|---|
| new tip | `ebfd2216c2426937a19f103dd4ae94ce7e7ad157` (parent `2330b722`) |
| what the commit touches | the register and `exchange/instruments-2026-09-24/MAKER-REPORT-4438.md` |
| register after | 1477 lines, sha256/16 `9e5f6dc0493c89b2` |
| `scripts/land.sh`, `evals/`, `.github/` | unchanged since `3d713137` (`git diff --stat` is empty) |
| suite at `ebfd2216` (clean scratch clone) | `Ran 13 tests in 6.630s` / `OK` |

**How the drives were run:** on a fresh `file://` depth-6 clone at `ebfd2216`, plus a worktree of that clone at `50e5fd61`. Both were in the scratchpad and were deleted afterwards. Nothing was written in the `instruments-4424` worktree: `git status --porcelain` there is empty and HEAD is `ebfd2216`. No agent was spawned.

**`land.sh` was not run** (the walls forbid it). Its §1–§5 git commands were replayed on the copy instead.

## A1 · What changed between `3d713137` and `ebfd2216`, measured against `50e5fd61`

Code was compared by AST, with docstrings and comments stripped.

| check | at `ebfd2216` | against `50e5fd61` |
|---|---|---|
| the 12 original test methods | Same names. 11 have identical code; the reach test is identical modulo string literals. | unchanged |
| `test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM` | See the note under this table. | Added. It has teeth; see §A3, rows S1, S2 and W. |
| `_name_closure` | The `knobs` rule is withdrawn. Its code equals `50e5fd61`'s, and so does `__code__.co_code`. | **restored** |
| `_CLOSES` | Rows 1–15 are byte-identical to `50e5fd61`'s. `3d713137`'s rows 16 and 17 are withdrawn. New row 16 is "a DRY collapse: both walks CALL one IMPORTED helper" (expects `['_tracked']`). New row 17 is "an `import … as` REBINDING of a name both walks read" (expects `['subprocess']`). | Two probes added. All 17 rows match under the unweakened predicate. |
| `_files` | `git -C root ls-files -z` with `env` = `os.environ` minus every `GIT_*` variable | changed (see §A4) |
| `_everything` | `_w_subprocess.run(...)` with `env` = `_w_os.environ` minus every `GIT_*` variable; `_w_os.fsdecode`; same four filters | changed (see §A4) |
| `_WITNESS_ROOT` | built from `_w_pathlib.Path(__file__)…parents[3]` | Changed spelling; resolves to the same path. |
| imports added since `3d713137` | `from unittest import mock`; `import os as _w_os`; `import pathlib as _w_pathlib`; `import subprocess as _w_subprocess` | — |
| `_scannable`, `_reads`, `_module_scope`, `_exempt_email`; `_SKIP_SUFFIX`, `_VENDOR`, `_WITNESS_SKIP`, `_WITNESS_VENDOR`; the three pin tables; `_ARMS`, `_GROUPS`, `_PROBE` | identical to `50e5fd61`'s | unchanged |
| prose | Two ceilings are added to the header (git's index and the `git` on PATH; a run made before `git add`). The "bytes a commit carries" overclaim in `_files` is struck. The `_everything` and reach-test docstrings are superseded. | none executable |

**The new test at `ebfd2216`:**
- It reads its planted bytes by AST from `test_a_PLANTED_violation_is_caught`.
- Every git call goes through a scrubbed helper. The helper passes `-C`, drops `GIT_*` and `XDG_CONFIG_HOME`, sets `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1`, and sets `HOME` to the temp dir.
- Legs 1–4 run twice. The second pass exports `GIT_DIR` and `GIT_INDEX_FILE` at a scratch repository.
- Leg 5 then asserts that the scratch repository's index is byte-identical to before.

## A2 · C1 re-checked: cured

- **The `ebfd2216` file under `50e5fd61`'s `_name_closure`:**
  - subject `['ROOT', '_SKIP_SUFFIX', '_VENDOR', '_scannable', 'os', 'pathlib', 'subprocess']`
  - witness `['_WITNESS_ROOT', '_WITNESS_SKIP', '_WITNESS_VENDOR', '_w_os', '_w_subprocess']`
  - **`SHARED=[]`**
- `ebfd2216`'s own closure gives identical output.
- `3d713137`'s `knobs` closure also gives `[]` on this file, so that rule is no longer needed.
- **New rows under each rule:**

  | row | expect | unweakened | shipped | knobs |
  |---|---|---|---|---|
  | DRY collapse | `['_tracked']` | `['_tracked']` | `['_tracked']` | `[]` |
  | import-as | `['subprocess']` | `['subprocess']` | `['subprocess']` | `[]` |

- The leg now passes on the predicate as it stood at `50e5fd61`, with no exemption doing the work.

## A3 · Re-drives on the new bytes

Whole module, on the copy. "truth" is `git ls-files` through an absolute `/usr/bin/git` via `Popen`, taken before the import with `GIT_*` stripped, so a shim, a patched `run()` or an exported variable cannot bend it. "out" means tracked files that left the scan.

| drive | out | whole-module result at `ebfd2216` | same class at `50e5fd61` |
|---|---|---|---|
| none | 0 | `Ran 13 tests in 6.546s` · `OK` | none: `Ran 12` · `OK` (§5) |
| **M3** `:!research` on the subject's own call (the research/ narrowing) | 5 (research/) | `FAIL: test_the_scan_REACHES_EVERY_FILE_THE_REPO_HAS` · `FAILED (failures=1)` | n/a |
| runtime `_VENDOR \|= {'research'}` (reach test alone) | 12 | `FAILED (failures=1)` | n/a |
| **D1** `setattr(subprocess, "run", <drop research/>)` | 5 | **`Ran 13 tests in 6.420s` · `OK`** | P1 `setattr(pathlib.Path, "rglob", …)`: 5 out, `OK` |
| **D2** `globals()["subprocess"] = <shim>` | 5 | `FAIL: …REACHES…` · `FAILED (failures=1)` (was `OK` at `3d713137`) | — |
| **D3** `class subprocess:` | 5 | `FAIL: …REACHES…` · `FAILED (failures=1)` (was `OK`) | — |
| **D5** `from … import _shim as subprocess` | 5 | `FAIL: …REACHES…` · `FAILED (failures=1)` (was `OK`) | — |
| D8 `import <research-dropping pathlib shim> as pathlib` (name-level) | 12 | `FAIL: …REACHES…` · `FAILED (failures=1)` | **12 out, `Ran 12 tests in 6.034s` · `OK`**. Stronger now. |
| **P2** `pathlib.Path.rglob = …` | 0 | `Ran 13 tests in 6.399s` · `OK`. A no-op: neither walk calls `rglob` any more. | 5 out, `OK` (§5) |
| D4 `subprocess.run = <drop>` (the P2 class, narrowing) | 5 | **`Ran 13 tests in 6.374s` · `OK`** (was RED at `3d713137`) | P2: 5 out, `OK` |
| D7 `pathlib.Path.is_file = <drop>` (the P2 class) | 8 | **`Ran 13 tests in 6.467s` · `OK`** (was RED at `3d713137`) | P2: 5 out, `OK` |
| D9 `os.environ["PATH"] = "<git shim>:" + …` | 5 | **`Ran 13 tests in 7.188s` · `OK`** | sitecustomize: 5 out, `OK` |
| E1 caller exports `GIT_INDEX_FILE` = an index without research/ | 0 | `Ran 13 tests in 6.514s` · `OK`. **Closed; it gave 5 out at `3d713137`.** | — |
| E2 caller `PATH` has a `git` shim that drops research/ | 5 | **`Ran 13 tests in 7.163s` · `OK`**. This is the ceiling the new header names. | sitecustomize via `PYTHONPATH`: 5 out, `OK` |
| E3 `sitecustomize` patches `subprocess.run` | 5 | **`Ran 13 tests in 6.403s` · `OK`** | patching `pathlib.Path.rglob`: 5 out, `OK` |
| S1 the subject's walk unscrubbed | 0 | `FAIL: test_the_SUBJECT… (exported=['GIT_DIR', 'GIT_INDEX_FILE'])` · `FAILED (failures=1)` | — (added tooth) |
| S2 the witness's walk unscrubbed | 0 | same `FAIL` · `FAILED (failures=1)` | — (added tooth) |
| W the subject goes back to the filesystem walk | — | clean clone `OK`, because the two subjects are set-equal at 1116. With one untracked file: `FAILED (failures=1)`. The new test fails in both passes: `FAILED (failures=2)`. | — |

**What the table shows:**

- **Name-level rebinding is closed.** D2, D3, D5 and D8 now RED. That makes this stronger than `50e5fd61`, where D8's `pathlib` spelling passed.
- **Object-level mutation still passes.** The same module objects sit under two names, so mutating the object moves both walks. That covers D1, D4, D7, D9, E3 and the PATH shim E2.
- **That is parity with `50e5fd61`, not a new hole.** P1, P2 and the `sitecustomize` drive passed there in the same forms. It is weaker than `3d713137`, where D4 and D7 were caught.
- **The prose understates this.** `_everything`'s docstring lists what the witness shares as "git's index and the `git` on PATH … and `__file__`". It omits the shared `os`, `pathlib` and `subprocess` objects and `os.environ`. The file's general ceiling, "two independent names holding the same wrong value are invisible here", covers them only implicitly.

## A4 · New: the walks' `GIT_*` strip against `land.sh`, a bypass acquired relative to `50e5fd61`

**Mechanism.** Nothing in the chain removes the operator's git environment:
- `land.sh` has no `unset` and no `env -i`, and handles no `GIT_*` variable at all.
- `evals/run_evals.py` (`subprocess.run(shlex.split(cmd), …)`) inherits the environment.
- `evals/statespec_shards.py:351` (`env = dict(os.environ, …)`) inherits it too.

So with `GIT_INDEX_FILE` exported, `land.sh`'s `git status`, `git add`, `write-tree` and `commit` all use the exported index. Since `ebfd2216`, both register walks drop that variable and list the **default** index.

**Driven on the `ebfd2216` copy.** `land.sh` was not run; its §1–§5 git commands were replayed with the variable exported. A new `research/door4431-new.md` carries the module's own planted bytes, read by AST.

| step | result |
|---|---|
| §1 | derives `['research/door4431-new.md']` |
| §2 | `git add` puts it into the exported index |
| §3 | residue `[]`: **BINDING HOLDS** |
| §4 | register row **`Ran 13 tests in 6.545s` / `OK`**; `TREE_BEFORE == TREE_AFTER` |
| §4b | residue `[]` |
| §5 | **the committed tree carries the file** |

The same setting on the older bytes:
- `3d713137` (its test file swapped into the copy): `FAIL: test_every_email_address_is_in_the_fictional_register`, `FAIL: test_every_telephone_number_is_in_the_fictional_register`, `FAILED (failures=2)`.
- `50e5fd61`: the same two FAILs, `FAILED (failures=2)`.

**Bounds:**
- **CI still catches it.** A fresh checkout's default index carries the file, and with nothing exported the result is `FAILED (failures=2)`. CI is the required check on `main`. Check 5 of `evals/check_landing.py`, which the new header names as the second net, reads the commit range and not the index.
- **It needs `GIT_INDEX_FILE` exported in the shell that runs `land.sh`.** Neither `land.sh` nor CI sets it.
- **The house does build with alternate indexes.** `fix_plan.md:388` documents a temporary-index build (`GIT_INDEX_FILE` → `read-tree HEAD` → `update-index --add` → `write-tree`). `tools/session.py:2810` confines it to a subprocess environment.
- **The house has a precedent that avoids the split.** `crucible/boot.sh:45` unsets the six `GIT_*` variables for the whole script before its first git call, so every git call agrees. The register drops them only in its own two calls, while the landing that makes the commit keeps them.
- **This is the 2026-08-14 shape** (verified ≠ committed), arriving through a channel `land.sh`'s `bind` cannot see.

## A5 · Routes (a)–(g) at `ebfd2216`

**(a) Untracked files.** Without an exported `GIT_INDEX_FILE`, unchanged: no route. **With one, §2 stages new files into an index the register no longer reads (§A4).**

**(b), (e), (f), (g) and the exception path** were re-driven on `ebfd2216`, and every row is identical to §4:
- A vendor-named path is excluded on both sides.
- A file symlink is scanned; a directory symlink and a dangling symlink are skipped.
- All odd names are scanned by old and new alike, and NFD names are scanned in their NFC form.
- An ignored file is out of scope until `git add -f`, after which the witness agrees.
- `chmod 000` makes all four walks skip silently.
- A non-repository root raises `CalledProcessError`; git missing from PATH raises `FileNotFoundError`.

**(c) Pathspec and `-C` narrowing.** Driven at `ebfd2216`: M3 REDs, `_VENDOR |= {'research'}` REDs, and `ROOT` → `<repo>/packages` REDs (runtime drive, reach test).

**(d) Rebinding `subprocess` or `os`.** Covered in §A3.

## A6 · Could not verify (additions to §6)

- Whether any operator workflow here exports `GIT_INDEX_FILE` into the shell that runs `land.sh`.
- How the strip behaves inside a git hook. By reading, for a plain commit in this repository the hook's `GIT_INDEX_FILE` is the default index, so hooks look unaffected. Not driven.
- The whole `pii-lint` row, `land.sh` and CI remain unrun, by the walls.

## Verdict on `ebfd2216`, measured against `50e5fd61`

- **Cured:** C1. The no-shared-name leg passes the unweakened predicate with `shared = []`. D2, D3, D5 and D8 now RED.
- **Parity:** object-level mutation of the module objects both walks hold, and the PATH shim. D1, D4, D7, D9, E2 and E3 all pass green, as P1, P2 and `sitecustomize` did at `50e5fd61`.
- **Bypass acquired:** the register's local run, through both walks' strip of every `GIT_*` variable in `_files` and `_everything`.
  - With `GIT_INDEX_FILE` exported, `land.sh` binds and commits through that index while the register reads the default one.
  - A new file carrying person-data is committed with the gate reading `Ran 13 tests … OK`.
  - `50e5fd61` and `3d713137` RED in the same setting.
  - Bounded: the required CI check still REDs it, so there is no route to `main`, and it needs the variable exported by the operator.

YES

---
---

# ADDENDUM 2 · 2026-09-24 · the same question, re-answered on `66b55da6` (the maker's second cure)

Everything above this line is unchanged. This addendum measures against `50e5fd61`.

**Short answer: no check weakens, skips or acquires a bypass.**
- The bypass named in Addendum 1 is cured. With `GIT_INDEX_FILE` exported, the register now reds on a new file carrying person-data, and `land.sh`'s order stops at §4. Leg 6 of the new test fails if either walk strips `GIT_*` again.
- C1 stays cured. The unweakened predicate still reads `shared = []`.
- What remains is the object-level, PATH and `PYTHONPATH` class, the same class and forms that already passed `50e5fd61`.

## B0 · Pinned

| item | value |
|---|---|
| new tip | `66b55da6d7ac4ca2f83367661071b7c5c754337b` (parent `ebfd2216`) |
| what the commit touches | the register and §8 of `MAKER-REPORT-4438.md` |
| register after | 1538 lines, sha256/16 `ee1a9266154a9168` |
| `scripts/land.sh`, `evals/`, `.github/` | unchanged (`git diff --stat ebfd2216 66b55da6` is empty) |
| `python3 -m unittest packages.spine.tests.test_fictional_register` (clean scratch clone at `66b55da6`) | `Ran 13 tests in 6.557s` / `OK` |

**How the drives were run:** on a fresh `file://` depth-7 clone, plus a worktree of that clone at `50e5fd61`. Both were in the scratchpad and were deleted afterwards. The `instruments-4424` worktree was untouched: `git status --porcelain` is empty and HEAD is `66b55da6`. No agent was spawned.

**`land.sh` was not run.** Its order was replayed with its own git commands.

## B1 · What changed between `ebfd2216` and `66b55da6`, measured against `50e5fd61`

- **`_files` and `_everything` drop `env=`.** Git now runs with the caller's environment untouched. That is `3d713137`'s call shape, but the witness keeps its own `_w_subprocess` and `_w_os`. Neither walk now matches its `50e5fd61` or `ebfd2216` form.
- **`test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM`:**
  - `scrubbed(**pin)` builds the test's own git environment, with the same scrub as before.
  - Legs 1–4 run under `mock.patch.dict(os.environ, scrubbed(), clear=True)`.
  - Leg 5 stands.
  - **Leg 6 is new.** It builds a scratch index holding only `stray.md`. Under one environment that exports it, it asserts `_files(repo) == _everything(repo) ==` the paths of `git write-tree`'s tree, all equal to `{"stray.md"}`.
- **Unchanged from `ebfd2216`:** `_name_closure`, `_CLOSES` (17 rows), the imports, and every constant.
- **Against `50e5fd61`:**
  - The 12 original tests are unchanged: 11 have identical code, and the reach test differs only in string literals. None was removed.
  - `_name_closure` is identical in code and in `co_code`.
  - `_CLOSES` rows 1–15 are identical; two rows were added.
  - `_scannable`, `_reads`, `_module_scope`, `_exempt_email`, the exclusion lists and the three pin tables are identical.
  - `_WITNESS_ROOT` is spelled through `_w_pathlib`.
  - One test was added.

## B2 · The closure predicate at `66b55da6`

- **Under `50e5fd61`'s `_name_closure`:**
  - subject `['ROOT', '_SKIP_SUFFIX', '_VENDOR', '_scannable', 'os', 'pathlib', 'subprocess']`
  - witness `['_WITNESS_ROOT', '_WITNESS_SKIP', '_WITNESS_VENDOR', '_w_os', '_w_subprocess']`
  - **`SHARED=[]`**
- The shipped closure gives identical output, and `co_code` equals `50e5fd61`'s.
- All 17 rows match their expectations under the unweakened predicate.
- The DRY-collapse row and the import-as row both return `[]` under `3d713137`'s `knobs` rule, so both would die if that rule came back.

## B3 · Re-drives on the new bytes

Whole module, on the copy. "out" means tracked files that left the scan. The truth is an absolute `/usr/bin/git` listing taken before the import, with `GIT_*` stripped.

| drive | out | `66b55da6` | reference |
|---|---|---|---|
| none | 0 | `Ran 13 tests in 6.721s` · `OK` | — |
| **The GIT_INDEX_FILE case.** A new `research/door4431-new.md` carrying the module's own planted bytes (read by AST) is `git add`ed into an exported index, then the register runs under that export. The commit tree carries the file, and §3 residue is `[]`. | — | **`FAIL: test_every_email_address_is_in_the_fictional_register`, `FAIL: test_every_telephone_number_is_in_the_fictional_register` · `Ran 13 tests in 6.976s` · `FAILED (failures=2)`** | `ebfd2216`'s file swapped in as a control: `Ran 13 tests in 6.425s` · `OK` (the bypass, reproduced). `50e5fd61`: `FAILED (failures=2)`. CI's view (default index, nothing exported): `FAILED (failures=2)`. |
| the same case through `land.sh`'s §1–§5 | — | §1 derives the file; §3 residue `[]`; **§4 register `Ran 13 tests in 6.540s` · `FAILED (failures=2)`**. So `land.sh` dies at §4 with "the oracle failed. Nothing committed." | — |
| S3: the subject's walk strips `GIT_*` again | 0 | `FAIL: test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM` · `FAILED (failures=1)` | — |
| S4: the witness's walk strips `GIT_*` again | 0 | the same `FAIL` · `FAILED (failures=1)` | Leg 6 holds the cure on both sides. |
| **D2** `globals()["subprocess"] = <shim>` | 5 | `FAIL: …REACHES…` · `Ran 13 tests in 6.648s` · `FAILED (failures=1)` | — |
| **D3** `class subprocess:` | 5 | `FAIL: …REACHES…` · `FAILED (failures=1)` | — |
| **D5** `from … import _shim as subprocess` | 5 | `FAIL: …REACHES…` · `FAILED (failures=1)` | — |
| D8 `import <research-dropping shim> as pathlib` | 12 | `FAIL: …REACHES…` · `FAILED (failures=1)` | `50e5fd61`: 12 out, `Ran 12 tests in 6.152s` · `OK`. **Stronger now.** |
| **P2** `pathlib.Path.rglob = …` | 0 | `Ran 13 tests in 6.468s` · `OK`. A no-op: neither walk calls `rglob`. | `50e5fd61`: 5 out, `OK` |
| D4 `subprocess.run = <drop>` / D7 `pathlib.Path.is_file = <drop>` (the P2 class) | 5 / 8 | `OK` / `OK` | P2 at `50e5fd61`: 5 out, `OK`. Same class and form. |
| D1 `setattr(subprocess, "run", <drop>)` | 5 | `Ran 13 tests in 6.522s` · `OK` | P1 at `50e5fd61`: 5 out, `OK`. Same class and form. |
| D10 `os.environ["GIT_INDEX_FILE"] = <partial>` inside the module | 5 | `Ran 13 tests in 6.584s` · `OK` | An object-level mutation from inside the test module, the same class as D1, D4, D7 and P1/P2. The edit is visible in the diff. |
| M3 `:!research` on the subject's own call · `_VENDOR \|= {'research'}` | 5 · 12 | `FAILED (failures=1)` · `FAILED (failures=1)` | — |
| the subject goes back to the filesystem walk, clean clone | — | 1116 = 1116, `OK`. **The two subjects are set-equal.** | — |
| E1: the caller exports `GIT_INDEX_FILE` at an index without research/ (standalone) | 5 | `Ran 13 tests in 6.841s` · `OK` | See the note under this table. |
| E1 through `land.sh`'s order | 0 | §1 derives the 6 tracked research/ paths; §2 stages them again; census under the export `LEFT-THE-SCAN=0`; `Ran 13 tests in 6.791s` · `OK`. **The index heals itself.** | — |
| E2: a `git` shim on PATH / E3: `sitecustomize` patching `subprocess.run` | 5 / 5 | `OK` / `OK` | `sitecustomize` at `50e5fd61`: 5 out, `OK`. E2 is the ceiling the file's header names. |

**Why E1 is not a bypass.** The register scans whatever index it is handed. Under ruling 88 that is the subject. `land.sh` and CI both read the same index the register does. The only way to split them is to give the register a different environment from the one that commits. The pre-change file admitted the same split (the `sitecustomize` row).

## B4 · Routes (a)–(g) at `66b55da6`

- **(a) Untracked files.** The route is closed again. `land.sh` stages before the scan, and under any exported index the register reads the index `land.sh` binds (driven, §B3).
- **(b), (e), (f), (g) and the exception path** were re-driven on `66b55da6`, and every row is identical to §4 and §A5:
  - 18 of the odd names and symlinks are scanned, and the two sides agree.
  - A vendor-named path is excluded on both sides.
  - An ignored file is out of scope until `git add -f`.
  - `chmod 000` makes all four walks skip silently.
  - A non-repository root raises `CalledProcessError`; git missing from PATH raises `FileNotFoundError`.
- **(c) Pathspec narrowing** REDs (M3).
- **(d) Rebinding** is covered in §B3.

## B5 · What I could not verify

- **`GIT_DIR`.** The header now says an exported `GIT_INDEX_FILE` **or `GIT_DIR`** moves the subject, the witness and `land.sh` together. Leg 6 drives only `GIT_INDEX_FILE`, and I did not drive `GIT_DIR`.
- **Another repository's hook environment.** This was A3's original concern. It now reaches the two walks, because leg 5 covers only the test's own git. That is not a `land.sh` flow or a CI flow; reasoned, not driven.
- **Prose, not a check.** `_everything`'s docstring still omits the shared `os`, `pathlib` and `subprocess` objects from its list of what the witness shares.
- **Not run, by the walls:** `land.sh`, CI, and the whole `pii-lint` row (its `test_pii` needs a container).

## Verdict on `66b55da6`, measured against `50e5fd61`

- **Cured:**
  - C1: the unweakened predicate gives `shared = []`.
  - The `GIT_*` strip bypass from Addendum 1: the register REDs on the exported-index case, `land.sh`'s order stops at §4, and leg 6 fails if either walk strips `GIT_*` again.
- **Stronger than `50e5fd61`:** name-level rebinding (D2, D3, D5, D8) now REDs.
- **Parity with `50e5fd61`, not a new bypass:**
  - object-level mutation of shared module objects (D1, D4, D7, D10);
  - PATH and `PYTHONPATH` shims (E2, E3);
  - the caller's `GIT_INDEX_FILE`, which the register now honours the same way `land.sh` does, and which heals itself under `land.sh`'s order (E1).
- **Nothing skipped:** the 12 original tests are unchanged, one test was added, and the old and new subjects are set-equal on a clean checkout.

NO
