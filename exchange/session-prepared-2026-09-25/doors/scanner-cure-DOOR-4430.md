# DOOR 4430 — the fictional register scans the tracked tree (`3d713137`)

Checker: Claude Opus 5.5, worker id 4430. I built none of this. Report-only. 2026-09-24.
Under ruling 89 only a BEHAVIOUR or SECURITY finding blocks; everything else here is advisory.

## 0 · Tip pinned

- **Reviewed:** `3d71313706795c68593824fc855099ee3f069487` on `claude/instruments-2026-09-24`. Its parent is `c8a34601` (the D10 guard, not reviewed). The pre-cure bytes are at `50e5fd61`.
- **The worktree is not at `3d713137`.** `…/instruments-4424` HEAD is `2330b722` (the maker report, a child of `3d713137`). `git diff --stat 3d713137 2330b722` shows one file, `exchange/instruments-2026-09-24/MAKER-REPORT-4424.md` (+379). The register's bytes are identical at `3d713137`, at `2330b722` and on disk: blob `74db2951` (two `git rev-parse` calls plus `git hash-object`). The pre-cure blob is `c15284d9`, which is also `c8a34601`'s. sha256/16 of the reviewed file is `8bfcc61c11b3de19`, the maker's figure. Every run below used the worktree as I found it. Its tracked tree is `3d713137`'s plus that one report, 1117 paths against 1116.
- **Main:** `origin/main` = `555d21e4`, one commit past `50e5fd61`. `git diff 50e5fd61 origin/main` is empty for the register, `pii.py`, `evals/check_landing.py`, `scripts/land.sh`, `evals/run_evals.py` and `.github/workflows/`. In the worktree, `check_landing.py`, `pii.py` and `tools/session.py` are byte-identical to main's.
- **Toolchain:** Python 3.14.3, git 2.50.1 (Apple Git-155).

## Verdict in one screen

- **BLOCKING: 1.** B1 (behaviour): main's deterministic checker refuses this commit on check 5. The new test adds a line that carries the planted email and phone fixture. Reproduced with main's checker bytes: `check(s) 5`, exit 1.
- **The scanner cure itself behaves correctly.** The index is the right subject for both CI and `land.sh`. `_scannable` and the witness's own exclusions apply on both sides. `sheets/` stays in scope (33 files) and no value is printed. A non-repository root is refused. The witness goes RED on all six narrowings I re-drove. The widening direction goes RED through the new test. Nothing that can reach `main` escapes the two nets.
- **Advisory: 6.** The main one is A1: the name-closure change stops catching two collapse shapes that the pre-cure closure caught. A3: the new test writes outside `tempfile` when git location variables are in the environment (demonstrated in scratch).

---

## 1 · Behaviour

### 1a · Is `git ls-files -z` (the index) the right subject?

- **CI: yes.** `.github/workflows/ai-code-gates.yml:7-11` runs on `pull_request` and on `push`, for `main` only. `:48` is `actions/checkout@v4` with no sparse, LFS or `container:` option. `:96` runs `python evals/run_evals.py` on the runner. The `pii-lint` row (`evals/run_evals.py:145`) runs through `run_command_list` (`:262-267`, `subprocess.run(shlex.split(cmd))`, inheriting the cwd). A fresh checkout has index = working tree = the tree under test (the PR merge ref). The statespec shards also run this module, with `cwd=ROOT` (`evals/statespec_shards.py:353-355`), so they see the same repository and index. `test_gate_shards`' scratch roots carry only scratch modules, never the register.
- **`scripts/land.sh`: yes.** §1 (`:381-399`) takes every dirty path from `git status --porcelain -z`: modified, deleted and untracked-not-ignored. §2 (`:401-404`) stages all of them except FOUNDER_HELD. §3 `bind` (`:406-444`) refuses unless the working-tree-versus-index residue equals FOUNDER_HELD exactly. §4 pins `TREE_BEFORE=$(git write-tree)` (`:506`) and runs the oracle (`:537`). It refuses if `TREE_AFTER` (`:540`) differs, then binds again (`:554`). §5 `git commit -F` (`:569`) records that index. So while `pii-lint` runs, `git ls-files` lists exactly the path set the commit records.
- **States where a file that WILL be committed is not in the index at scan time:**
  1. **Under `land.sh`: none, for paths.** There is one divergence, and it is in **bytes**. A FOUNDER_HELD path whose index side was already staged (`MM`) passes the binding, because the residue contains the held path. It is listed by `git ls-files`, but its bytes are read from **disk**. So its committed bytes are not the scanned bytes. This predates the change: the old walk also read disk, and `land.sh:66-78` names it. It makes the `_files` docstring claim at `:293-295` too strong (A5).
  2. **Commit hooks.** `land.sh` does not pass `--no-verify`, so a pre-commit hook that stages files would add paths after the gate. None is installed: `core.hooksPath` is unset and the common git dir holds no non-sample hook. This is a `land.sh` ceiling, not the scanner's, and CI re-scans the commit.
  3. **Outside `land.sh`.** Take a hand or a script that runs the register **before** `git add` and then commits the new file. That file was not in the index at scan time. The old walk would have seen it. A concrete case: `evidence/briefs/free-tree-window-arch.sh` copies files in with `cp` (`:110-274`) and then, at `:789`, runs the register "before the gate does". That early check is now blind to exactly the files it just copied. `land.sh` (which stages first), CI and check 5 still catch them later (A4).
  4. **CI: none.**
- **`_scannable` still applies to the subject.** Its body at `:285-287` is unchanged and it is called at `:314`. The witness applies its own `_WITNESS_SKIP`, `_WITNESS_VENDOR` and `samefile` (`:441-443`, sets at `:385-388`).
  - `git ls-files | grep -E '(^|/)(node_modules|\.next|dist|build|\.venv|__pycache__|\.git)/'` is empty: no tracked file sits under a vendor-named component.
  - One tracked file is suffix-excluded: `exchange/sealed-lane/MANIFEST.sha256`.
  - `git ls-files -s` shows no tracked symlink (mode 120000) and no gitlink (mode 160000).
- **`sheets/` is still in scope.** `git ls-files sheets/ | wc -l` gives `33`. The cured subject holds 33 `sheets/` paths. `_VENDOR |= {'sheets'}` goes RED with 33 missing. No value is printed: the register legs print `rel` only (`:794-798`, `:811-814`) and the new test prints no value. I opened nothing under `sheets/`.
- **A non-repository root is refused.** Both `_files(<scratch non-repo>)` and `_everything(<scratch non-repo>)` raise `CalledProcessError exit 128`. That is correct: the scan refuses rather than scanning nothing.
- **The witness is still independent.** It has its own `git` call (`:437-438`), its own root (`_WITNESS_ROOT` as a default argument), its own sets and `samefile`. The shipped closures (driven): subject `['ROOT', '_SKIP_SUFFIX', '_VENDOR', '_scannable']`, witness `['_WITNESS_ROOT', '_WITNESS_SKIP', '_WITNESS_VENDOR']`, shared `[]`. The shared-nothing result holds under the **new** import rule (see A1).
- **Drives.** I re-drove all of the maker's §2.3 drives, plus four more. The reach test (`test_the_scan_REACHES_EVERY_FILE_THE_REPO_HAS`) ran in memory against the worktree, one mutation per run, with no bytes written to the worktree. Script: `scratchpad/doors/drive-4430/drive.py`, output in `drive-out.txt`. Verbatim:

  ```
  M0 clean 3d713137                                     GREEN         scanned=1115 witness=1115 missing=0 extra=0
  M1 _VENDOR |= {'research'} (runtime)                  RED(failure)  scanned=1103 witness=1115 missing=12 extra=0
  M1b _VENDOR |= {'sheets'} (runtime)                   RED(failure)  scanned=1082 witness=1115 missing=33 extra=0
  M2 ROOT parents[3]->parents[2] (source, subject only) RED(failure)  scanned=227 witness=1115 missing=1115 extra=227
  M3 pathspec '-- packages' on _files' own git call     RED(failure)  scanned=227 witness=1115 missing=888 extra=0
  M4 _SKIP_SUFFIX += ('.py',) (runtime)                 RED(failure)  scanned=877 witness=1115 missing=238 extra=0
  M4b _SKIP_SUFFIX += ('.md',) (runtime)                RED(failure)  scanned=672 witness=1115 missing=443 extra=0
  M5 WIDENED back to iterdir()/rglob (this worktree)    GREEN         scanned=1115 witness=1115 missing=0 extra=0
  M5 widened, the NEW throwaway-repo test               RED(failure)
  M5 widened vs cured witness, throwaway repo           scan-witness=['stray/x.md'] witness-scan=[]
  M6 shared-import rebind (subprocess -> filtering shim) GREEN        scanned=1110 witness=1110 missing=0 extra=0
  ```

- **The widening direction still goes RED.** It does so deterministically through the new test's leg 1. Against the cured witness it goes RED wherever an untracked file exists (`['stray/x.md']`). On a clean checkout the reach test alone stays GREEN (M5), because there is no untracked file for the witness to see. So in CI the new test, not the witness, carries the widening direction.
- **Census.** I executed the pre-cure `_files` in memory against this worktree: old walk 1115, cured subject 1115, no difference in either direction. Tracked paths number 1117; the gap is the `.sha256` manifest and the register module itself.
- **Consumers of the changed module.** `evals/check_landing.py` loads the register and reads only `_COMMIT_TRAILER` (`:783-790` on main), which is unchanged. The module-level code runs no git. `python3 -m unittest packages.spine.tests.test_check_landing`, which carries the cured register into bench repos, gives `Ran 85 tests in 41.231s` / `OK`. Nothing references the removed `_trees` (`git grep` at `3d713137`).

### 1b · B1: see BLOCKING below

---

## 2 · The disclosed narrowing

- **Before** (`50e5fd61`): the subject was the **filesystem**. It took every regular file that `rglob("*")` found under each top-level directory of ROOT not named in `_VENDOR`, plus every regular file directly in ROOT. It excluded `.pyc`/`.sha256`, any path with a `_VENDOR` component, and the module itself.
- **Now:** the subject is **index entries** that exist as regular files, with the same exclusions.
- **Scanned before, not scanned now:**
  - untracked, not-ignored files anywhere under ROOT: new files not yet staged, untracked FOUNDER_HELD files, stray scratch files;
  - ignored files outside a vendor-named component: `.env` and similar, `.claude/`, logs, tool caches, editor debris;
  - other hands' worktrees and scratch clones nested inside the checkout, which was the ruling's cause;
  - files removed from the index but still on disk (`git rm --cached`).
- **On this worktree the set is empty.** Old and new are both 1115, with zero difference.
- **Does anything that can reach `main` escape? No.** A byte reaches `main` only inside a commit in a PR range, and two nets cover that range.
  - **Net 1: the oracle in CI.** It runs on every PR to `main` and every push to `main` (`ai-code-gates.yml:7-11/48/96`), on a fresh checkout. There the cured subject is the whole tracked tree of the commit under test, minus vendor components, `.pyc`/`.sha256` and the register module.
  - **Net 2: check 5** (`evals/check_landing.py:889-904`, main). It runs `pii.non_fictional_pii` over every added line of every path in `git diff --name-only base head` (`:1017`). It applies no vendor, suffix or self exclusion, only the `_COMMIT_TRAILER` row (`:783-790`). It refuses any path git will show only as binary (`:833`). It therefore reaches even the paths the register exempts. B1 proves this on the register module itself.
  - What the narrowing removes (untracked and ignored files) is absent from every such commit by construction.
  - What escapes both nets is unchanged by this commit: person-data split across lines or escaped (the register's declared NOT-CHECKED list, `:34-40`), and content in register-exempt paths that predates check 5 (check 5 sees added lines only).
- **Off `main`.** Work and evidence branches pushed without a PR get neither net. Gates CI triggers on `main` only, and the checker job runs on PRs only. That predates this change, but those branches lose the incidental coverage that a pre-staging local run used to give (A4).

---

## 3 · Security

- **No new write by the scanner.** `_files` and `_everything` run only `git ls-files -z`, which is read-only. `core.fsmonitor` is unset.
- **The new test writes only under `tempfile.TemporaryDirectory()`** (`:948`): `git init` (`:950`), `mkdir`/`write_bytes` (`:951-958`) and `git add` (`:954-955`) all act inside `repo`, which is removed on exit. That holds in every flow this house runs: CI, `land.sh`, direct `unittest`, the statespec shards, and `crucible/boot.sh`, which unsets the git location variables at `:45-46`. It does **not** hold unconditionally (A3, demonstrated).
- **No network.** Only local git subcommands run.
- **No injection.** Every call is an argv list with no `shell=True` (`:310`, `:437`, `:950`, `:954`). Output is framed by `-z` NULs and decoded with `os.fsdecode` (surrogateescape). Paths never re-enter a shell or a git argv.
- **No escape from ROOT.** `git -C <root> ls-files` emits only relative, `..`-free paths under `<root>`, and git refuses anything else in the index. No symlink or gitlink is tracked. A tracked symlink pointing outside ROOT would be followed by `is_file()`/`read_bytes()`, exactly as the old `rglob` walk followed it; the value is never printed.
- **Fictional bytes only.** The new test's only non-trivial bytes are the house's existing planted fixture (the same bytes as `:1325`) and one clean README line. They are fictional by design, but that line trips check 5 (B1).

---

## 4 · Tests

Run from the worktree root with `PYTHONDONTWRITEBYTECODE=1`, verbatim:

- `python3 -m unittest packages.spine.tests.test_fictional_register` gives `Ran 13 tests in 7.976s` / `OK` (exit 0).
- `python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii` gives `Ran 27 tests in 22.075s` / `OK` (exit 0).
  - This run needs a database. I set `SPINE_TEST_WORKER=4430` so that `test_pii`'s Postgres container got an isolated name. It was created and removed by the test; none is left.

**Methods (AST of both versions).** 12 methods before, 13 after. Removed `[]`, added `['test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM']`, pre-existing order preserved.

**Every changed assertion, diffed:**
- In the reach test, both predicates are byte-unchanged (`:902-905`, `:915-931`). Two **message** strings changed:
  - `.env` is dropped from the root-half message. That is correct: `.env` is ignored, so it is out of scope by the ruling.
  - "a tree dropped from `_trees()`" becomes "a pathspec on its `git ls-files`".
- `_CLOSES` goes from 15 to 17 rows; no existing row was edited.
- No other assertion text changed.

**One assertion's instrument did change.** `_name_closure` (`:742-771`) moved `- imported` from the alias branch into a shared `knobs` predicate that `_reads` also applies. That is stronger for one shape: the rebound-import-through-alias row fails on the old closure and passes on the new one (verbatim: `old=[] new=['_BASE', 'subprocess'] expect=['_BASE', 'subprocess'] -> old DIES, new passes`). It is **weaker for two shapes** (A1). So no assertion was weakened in text, but the closure behind `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT` was weakened for two shapes.

---

## 5 · The maker's claims (§2.1–§2.4)

| Claim | Status |
|---|---|
| +143/−38, 1337 lines, sha256/16 `8bfcc61c11b3de19` | **Held** |
| `_trees()` retired, docblock kept struck with date and ruling | **Held in substance.** `:246-250` is a struck one-line summary, not the verbatim docstring. |
| `_files(root=ROOT)` reads the index, filtered by the unchanged `_scannable`; `check=True` refuses | **Held** (drives M0–M4; exit 128) |
| `_everything` runs its own git; "the pair still shares no name" | **Partial.** True only under the new import rule. Under the pre-cure rule the pair shares `['os', 'subprocess']`, which the maker measured and I reproduced. |
| Announcing sentences struck and superseded in place | **Partial.** The four listed are done; stale siblings remain (A6). |
| `_name_closure` "completes its own stated rule"; needed because the pre-cure rule gives `['os', 'subprocess']` | The measurement is **held**. "Completes" is **not held** as a no-loss change: two shapes are lost (A1), and the new comment's premise at `:745` is false. |
| Two `_CLOSES` rows (17 vs 15); the second dies on the old closure | **Held**, reproduced verbatim |
| Imports added: `os`, `subprocess`, `tempfile` | **Held** |
| The twelve methods survive plus one new; "every existing tooth is retained" | Names **held**. Tooth retention is **partial** (A1). |
| `_VENDOR`/`_SKIP_SUFFIX` still apply; nothing tracked sits under a vendor name | **Held** |
| `sheets/` (33) stays in scope | **Held** |
| §2.2 new-test description | **Held** (the code matches) |
| §2.2 "no new number enters this file" | **Held literally.** The value already sits at `:1325`, but the new line carrying it is what check 5 refuses (B1). |
| §2.3 five drives on this tree; widening in a throwaway repo gives `['stray/x.md']` | **Held**, all reproduced |
| §2.3 "the two subjects coincide on a clean checkout" | **Held** at this tip (1115/1115). The `50e5fd61` figures (1112/1110) were not reproduced at that tip. |
| §2.4 `Ran 13 … OK`, `Ran 27 … OK`, shipped closures | **Held** |
| §2.4 `Ran 12 … OK` at `50e5fd61` | **Not re-run** (see could-not-verify) |

---

## BLOCKING findings

**B1 · BEHAVIOUR: main's deterministic checker refuses this commit (check 5).**

- **Command** (the worktree's checker, whose bytes equal `origin/main`'s): `python3 evals/check_landing.py --base c8a34601d2176c43641ef81ef9c7c68029fafaf7 --head 3d71313706795c68593824fc855099ee3f069487`. It exits **1**. Checks 1–4 print ✓. Then, verbatim:

  ```
  • person-data: ✗ REFUSED — the guard found person-data in 1 file(s). THE VALUES ARE NOT PRINTED, here or anywhere.
    ✗ packages/spine/tests/test_fictional_register.py: email, phone
  check_landing: ✗ REFUSED — check(s) 5
  ```

- **Cause.** Of the commit's 143 added lines, exactly one carries a non-fictional kind under `packages/spine/pii.non_fictional_pii`: **`packages/spine/tests/test_fictional_register.py:947`**, the new test's `planted = …` line, giving `['email', 'phone']`. The same bytes already sit at `:1325`, but that line is not added in this range. That is why the maker's "no new number enters this file" is literally true and still not enough. Check 5 (`evals/check_landing.py:889-904`, main) reads **added lines**, applies only `_COMMIT_TRAILER`, and has no self-exclusion for the register module; the register's `_scannable` gives itself one.
- **Why it blocks.** Ruling 89 requires green CI, "the oracle and the deterministic checker", for every landing, and instrument changes need that plus a door. Ruling 28 (quoted at `.github/workflows/door.yml:32-40`) says a checker that judges and refuses always blocks, with no override below him. Any PR that carries this line is refused.
- **Cure** (the maker's or orchestrator's choice; no ruling needed for the first two):
  1. Build the fixture so that no added line carries a whole match. Adjacent bytes-literal fragments, split inside the address and inside the number, give identical runtime bytes and zero kinds on every line. Driven: `non_fictional_pii` returns `[]` on each fragment line and on their join, and `ast.literal_eval` equality is `True`. This is the house's own idiom for a literal a scanner must not match (`evals/run_evals.py:212-213`, `_CB`/`_CE`).
  2. Drop leg 2 and plant clean bytes. Leg 2 re-derives what `test_a_PLANTED_violation_is_caught` plus leg 1 already prove.
  3. A check-5 carve-out for the register module is the founder's call and widens the checker. Not recommended.

  After the cure, re-run the same command and expect `check(s)` none on this range.

---

## Advisory (non-blocking)

**A1 · The name closure lost two collapse shapes it used to catch.**

`knobs = defined - (imported - set(alias))` (`:749`) now drops every import from `_reads` unless it is rebound by assignment. Driven on hand-built sources (`drive-4430/closure.py`, `closure-out.txt`), verbatim:

```
DRY collapse: both walks CALL one imported helper                  pre-cure=['tracked']    cured=[]
DRY collapse: both walks call one module-local helper (control)    pre-cure=['tracked']    cured=['tracked']
import-statement rebind of a name both walks read                  pre-cure=['subprocess'] cured=[]
assignment rebind of a name both walks read                        pre-cure=['subprocess'] cured=['subprocess']
```

On the real file the pattern repeats. Adding `import shlex as subprocess` gives shared `[]`, and so does `from shlex import split as os`, while `subprocess = shlex` gives `['subprocess']`. The runtime equivalent is M6: the witness certifies GREEN with `research/` (5 tracked files) out of the scan.

The comment at `:742-748` says an import is "never aimable from here without a module-scope assignment". That is false: an `import … as subprocess` line aims it. The pre-cure closure was already blind to the alias-mediated form (adding `import shlex as pathlib` gives `[]`), so this extends a known class to direct reads.

Not blocking, for three reasons:
- the shipped scanner and witness are correct at this tip;
- each lost shape needs a future edit to this instrument, which passes its own bypass door under ruling 89;
- the alias form was already open.

Cure: keep the pre-cure closure and give the witness its own import names (`import subprocess as _w_subprocess`, `import os as _w_os`). Then the unmodified pre-cure rule reads `[]` with no exemption. Alternatively, limit the exemption to a plain `import <module>` bound once. Either way, add a `_CLOSES` row for each lost shape.

**A2 · Subject and witness now share one source: git's index and environment.**

A narrowing at that layer moves both sides, and the set difference cannot see it. Examples: `GIT_INDEX_FILE`/`GIT_DIR` in the environment, a `git` shim on `PATH`, or skip-worktree/sparse index state (files listed but absent are skipped by both). The old pair shared the filesystem in the same way, so this is an environment ceiling rather than a regression. `crucible/boot.sh:45-46` already unsets `GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_COMMON_DIR` for its own git calls. Naming this ceiling in the docstring, or scrubbing those variables, would close it.

**A3 · The new test can write outside `tempfile`.**

Its `git init` and `git add` inherit the environment. Git exports **absolute** `GIT_DIR` and `GIT_INDEX_FILE` to hooks in a linked worktree, which is this house's layout. I observed this with a scratch pre-commit env dump: `GIT_DIR=<scratch>/outer/.git/worktrees/wt` and `GIT_INDEX_FILE=<scratch>/outer/.git/worktrees/wt/index`; with `commit -a` it becomes `…/index.lock`. A non-worktree repo exports only a relative `GIT_INDEX_FILE=.git/index`.

Demonstrated entirely in scratch: I ran the new test with those two variables aimed at a scratch worktree. Verbatim:

```
scratch wt index BEFORE: a.txt b.txt
AssertionError: Lists differ: ['README.md', 'kept/note.md'] != ['README.md']
FAILED (failures=1)
scratch wt index AFTER : README.md a.txt b.txt kept/note.md
```

So in that context the test goes RED loudly, and it also stages the planted fixture into the enclosing repository's index and overwrites that index's `README.md` entry. No flow here sets those variables: there are no git hooks, and `crucible/boot.sh` unsets them. The house's `test_check_landing._git_env` (`:111-126`) has the same exposure. Cure: pass `env` without the six variables listed at `boot.sh:45-46`.

**A4 · Local runs made before staging are now blind to new files.**

This is the ruling's consequence, but it is worth saying where hands will meet it. The `evidence/briefs/free-tree-window-*.sh` pattern (copy, then run the register at `:789`, then `land.sh`) no longer catches person-data in what it just copied. Work and evidence branches pushed without a PR get no other net. Guidance: stage the files (or `git add -N` them) before a local run.

**A5 · `_files`' docstring overstates what is scanned** (`:293-295`: "the bytes scanned are the bytes a commit carries and no others").

The paths come from the index; the bytes come from the working tree. They agree only where the working tree matches the index. That holds in CI and under `land.sh` except for FOUNDER_HELD paths with a staged side (§1a.1).

**A6 · Stale or false prose left in place:**
- `:878-883` still reads "Re-driven at this tip … `_trees()` cut to three trees RED (198 files) · `_VENDOR |= {'research'}` RED (5) …". `_trees()` no longer exists; at this tip `research` gives 12 missing and `.md` gives 443.
- `:875` says the witness "shares NO expression", but both walks now call the identical `subprocess.run(["git", "-C", str(root), "ls-files", "-z"], …)`.
- `:421` says "every name this function reads is its own"; it reads `subprocess` and `os`.
- `:430-434` says the widening "reds the other way, on the untracked files only it can see". On a clean checkout none exist, and leg 1 of the new test carries it (M5).
- `:61` still says "REACH every tree".
- `:745`: see A1.

---

## Could not verify

- `Ran 12 … OK` at `50e5fd61`. That needs a checkout of that tip, and the pre-cure `_name_closure` reads its own `__file__` from disk, so an in-memory execution cannot reproduce that one leg faithfully. I verified the 12 names, the pre-cure walk and the pre-cure closure in memory.
- CI itself: no PR exists. B1 is reproduced locally with main's checker bytes, not observed on GitHub.
- The maker's `50e5fd61` census (1112 tracked / 1110 walked). I measured this tip instead: 1117 / 1115 / 1115.
- The full oracle, `land.sh` and `crucible/boot.sh` were not run, per the walls. The index analysis in §1a comes from reading `land.sh` §0–§5.
- Whether any tool on another machine runs the register with git location variables exported (A3) or with a pre-commit hook that stages files (§1a.2). A repo-wide grep found none.

## This door's footprint, disclosed

- **Worktree:** the tests ran with `PYTHONDONTWRITEBYTECODE=1`, and every mutation was an in-memory execution; nothing was edited. Two side effects:
  1. `test_check_landing`'s `py_compile` leg (`:269`) wrote `evals/__pycache__/check_landing.cpython-314.pyc`, which is ignored. I removed it and the directory I had created. A second `git status --porcelain --ignored` matched the pre-door snapshot exactly.
  2. Three plain `git status` calls may have refreshed the worktree index's stat cache (index mtime 05:14:37). Its entries are unchanged: `git diff --cached --quiet HEAD` holds.
- **Docker:** one Postgres container, `spine-intake-test-pg-4430`, was created and removed by `test_pii` itself.
- **Scratch:** everything else lives under `scratchpad/doors/` (the drive scripts, the run logs, and the scratch hook stand-in, which is now deleted).
- **Walls:** no walled path was opened, and no value was read or printed.

REFUSED

---
---

# ADDENDUM · 2026-09-24 · re-check of `ebfd2216` (same door, worker 4430)

Everything above this line is unchanged and stays the verdict on `3d713137`. This addendum judges only the follow-up commit.

## A.0 · Tip pinned

- **The branch:** `claude/instruments-2026-09-24` is at `ebfd2216c2426937a19f103dd4ae94ce7e7ad157`. Its parent is `2330b722`, and `3d713137` is unchanged beneath it.
- **The worktree** is at HEAD `ebfd2216` and clean. The register's blob `f99c5eab` is identical at `ebfd2216` and on disk. Its sha256/16 is `9e5f6dc0493c89b2`, as the maker reported.
- **What the commit changes:** `git diff --name-only 2330b722 ebfd2216` lists the register and `exchange/instruments-2026-09-24/MAKER-REPORT-4438.md`, which I read as a claim.
- **Main:** the checker, `pii.py` and `tools/session.py` in the worktree are byte-identical to `origin/main` (`555d21e4`).

## A.1 · B1: cured

- **The command, as asked:** `python3 evals/check_landing.py --base c8a34601d2176c43641ef81ef9c7c68029fafaf7 --head ebfd2216c2426937a19f103dd4ae94ce7e7ad157` exits **0**. Check 5, verbatim:

  ```
  • person-data: ✓ clean over 1026 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```

  Checks 1–4 also pass. The run covers 3 commits and 3 paths.
- **The register alone, against main's bytes:** its added lines from `origin/main` to `ebfd2216` number 289, with `non_fictional_pii` giving `[]` on their join and `[]` on every line. The file's flagged lines are the same 20 texts as on main, so this change adds no new person-data-shaped line.
- **How the fixture is now reached:** the new test reads `planted` by AST from `test_a_PLANTED_violation_is_caught`, whose line is not in the diff (`:1045-1051`). It fails closed:
  - if that `planted` is removed or renamed, `next()` raises and the test ERRORs;
  - if its bytes are made clean, leg 2 goes RED.

## A.2 · A1: cured

**The four closure shapes, re-driven.** These are my `closure.py` sources byte for byte (`drive-4430/drive2.py`, output in `drive2-out.txt`). Verbatim:

```
DRY collapse: both walks CALL one imported helper                ebfd2216=['tracked']     pre-cure=['tracked']     3d713137=[]
DRY collapse: both walks call one module-local helper (control)  ebfd2216=['tracked']     pre-cure=['tracked']     3d713137=['tracked']
import-statement rebind of a name both walks read                ebfd2216=['subprocess']  pre-cure=['subprocess']  3d713137=[]
assignment rebind of a name both walks read                      ebfd2216=['subprocess']  pre-cure=['subprocess']  3d713137=['subprocess']
```

**The closure is main's again:**
- The code of `_name_closure`, `_reads`, `_module_scope` and `_scannable`, docstrings aside, is AST-identical to `50e5fd61`'s: `True` for all four.
- `_ARMS`, `_GROUPS` and `_PROBE` are unchanged.
- `_CLOSES` has 17 rows. The first 15 equal main's 15, and none fails its expectation.
- The two new rows are RED under `3d713137`'s rule and GREEN under this one.
- On the shipped file, the subject reads `['ROOT', '_SKIP_SUFFIX', '_VENDOR', '_scannable', 'os', 'pathlib', 'subprocess']` and the witness reads `['_WITNESS_ROOT', '_WITNESS_SKIP', '_WITNESS_VENDOR', '_w_os', '_w_subprocess']`. They share `[]`.

**The witness's own imports turn a both-sided re-aim into a one-sided one.** Driven on the reach test:
- M6, the subject's `subprocess` re-aimed with a research-filtering shim: `RED … missing=5`. It was GREEN at `3d713137`.
- M6w, the witness's `_w_subprocess` re-aimed: `RED … extra=5`.
- M7, `import <packages/-aiming shim> as pathlib`: `RED … scanned=228 witness=1116`.
- M8, the same shim as `_w_pathlib`: `RED … witness=227`.

**R1, advisory: one shape `3d713137` caught is open again.** It is an import rebound by assignment and reached through an alias (`3d713137`'s withdrawn row 17): `ebfd2216=[]`, `3d713137-rule=['_BASE', 'subprocess']`, `pre-cure=[]`.
- Against **main** this is not a weakening; the rule is main's byte for byte.
- Against `3d713137`, which was never landed, it is a disclosed trade. It is named under STILL OPEN at `:781-787`.
- On the shipped file it takes two edits: both roots must first read one name.
- An optional one-line hybrid closes it: `linked = alias.get(f, set()) & (defined - (imported - set(alias)))`, with `_reads(fns[f], defined)` kept. I drove it (`drive-4430/hybrid.py`): every `_CLOSES` row stays GREEN, row 17 gives `['_BASE', 'subprocess']`, the two lost shapes give `['tracked']` and `['subprocess']`, and the shipped file still shares `[]`. I did not re-drive the arm test under it.

## A.3 · A3: cured, and the global/system-config residual

**What the cure does:**
- Every git call in the test goes through `git(where, …)` (`:1055-1064`). That helper always passes `-C`. It removes every `GIT_*` variable and `XDG_CONFIG_HOME`, sets `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1`, and points `HOME` at the temp dir.
- Both walks strip every `GIT_*` variable from their own git calls (`:343-346` and `:491-494`), each spelled separately.
- Leg 5 (`:1066-1120`) runs legs 1–4 a second time with `GIT_DIR`/`GIT_INDEX_FILE` exported at a scratch repository, then asserts that repository's index is byte-identical afterwards.

**Drives of the tracked-tree test, one mutation each** (`drive2-out.txt`):
- clean: `GREEN`;
- the test's `git()` inherits `os.environ`: `RED(failures=1 errors=1)`;
- the subject walk's strip removed: `RED(failures=1 errors=0)`;
- the witness walk's strip removed: `RED(failures=1 errors=0)`.

**My own A3 demonstration, re-run on the cure.** I exported `GIT_DIR`/`GIT_INDEX_FILE` absolute at a scratch linked worktree's gitdir, as git does for a hook there. Then I ran the **whole** module from the worktree root: `Ran 13 tests in 6.666s` / `OK`, exit 0. The scratch index held `a.txt b.txt` before and after, with sha256/16 `3ba26a841e0e6eab` both times. The temp dir was left empty.

**The residual: the walks keep global and system git config. It does not matter.**
1. **It cannot narrow the scan.** I pointed `HOME` at a scratch `.gitconfig` and tried 11 keys one at a time:
   - `core.worktree=<repo>/sub`, `core.sparseCheckout`, `index.sparse`, `status.showUntrackedFiles=no`, `core.quotePath`, `core.precomposeUnicode`, `core.ignoreCase`, `core.fsmonitor`, `core.untrackedCache`, `extensions.worktreeConfig`;
   - each left `git -C <repo> ls-files -z` byte-identical. Global `core.worktree` gave exit 0 with 2 of 2 entries: git ignores it at that scope.
   - A config can add no pathspec, and `ls-files` without `--sparse` expands a sparse index.
2. **Any config failure is loud.** `check=True` raises `CalledProcessError`, and the test goes RED.
3. **Switching config off would cost something real.** Under git's own different-owner simulation (`GIT_TEST_ASSUME_DIFFERENT_OWNER=1`):
   - with no `safe.directory`: exit 128, "detected dubious ownership";
   - with a global `safe.directory`: exit 0;
   - with the same, but global and system config switched off: exit 128.

   So pinning config off in the walks would turn a checkout owned by another user into a false RED. The maker's choice is right.

**R2, advisory nit.** The strip also drops `GIT_CONFIG_PARAMETERS`/`GIT_CONFIG_COUNT`, the environment form of `git -c`. A runner that passes `safe.directory` that way gets a loud RED, never a silent pass. The docstring's "read from nowhere else" (`:328-333`) leaves out the command-line scope.

## A.4 · A2, A4, A5, A6: prose cured

- **A2 and A4** are named as the module's two ceilings (`:41-51`): the shared index and `git` on `PATH`, the strip closing only the environment half, and the blindness of a run made before `git add`, with check 5 as the second net.
- **A5** is struck and superseded in place (`:312-321`). The claim was "the bytes scanned are the bytes a commit carries and no others". It now says the paths come from the index and the bytes from the working tree. Both agree always in CI's fresh checkout, and under `land.sh` except for a FOUNDER_HELD path with a staged side.
- **A6**, each superseded in place:
  - `:78` now reads "every TRACKED FILE";
  - `:466-472` now says the witness shares no NAME, and names what it does share;
  - `:476-488` adds "ONLY where such a file exists";
  - `:944-963` replaces "NO expression" with "no NAME", and the stale `_trees()` figures are struck with the re-drive named;
  - `:810-818` withdraws the false "never aimable" comment.

  The "Re-driven at this tip" lines left at `:516`, `:686` and `:759` are older records of closure drives. Ruling 88 did not make them stale.

## A.5 · Tests, and whether any tooth was weakened

**The requested run.** `python3 -m unittest packages.spine.tests.test_fictional_register`, from the worktree root with `PYTHONDONTWRITEBYTECODE=1`, gives `Ran 13 tests in 8.010s` / `OK` (exit 0).
- I did not re-run the `pii-lint` row whole. `test_pii.py` and `pii.py` are byte-unchanged from `3d713137` to `ebfd2216`, the register half is the run above, and my full row at `3d713137` was `Ran 27 … OK`.
- That saves starting a second container.

**Every method, code compared by AST with docstrings aside:**
- 13 methods, the same names as at `3d713137`.
- Eleven are identical to both `3d713137` and main.
- The reach test is identical to `3d713137`. Against main it differs only in the two message strings reported in §4 above.
- The tracked-tree test changed:
  - the leg 1–4 predicates are unchanged;
  - legs 1–4 now run twice, plain and with the variables exported;
  - leg 1's message is extended;
  - leg 5 is new.

  That is stronger, not weaker.

**`_CLOSES` and the rule:**
- Against main: 15 rows unchanged plus 2 added, and the rule is byte-identical.
- Against `3d713137`: the only loss is the row-17 shape (R1).

**Verdict on teeth:** no tooth is weakened against main; there is one disclosed trade against the never-landed `3d713137`.

**Reach test re-driven on `ebfd2216`** (`drive2-out.txt`):
- M0 clean: `GREEN 1116/1116`.
- M1 `research`, M1b `sheets`, M2 `ROOT`, M3 pathspec, M4 `.py`, M4b `.md`: all RED.
- M5 widened: GREEN on this clean worktree, and `RED(failures=2)` through the tracked-tree test, once per pass.
- M6, M6w, M7, M8: all RED.

## A.6 · The maker's claims (MAKER-REPORT-4438), spot-checked

**Held, each reproduced independently:**
- the file's sha256/16 `9e5f6dc0493c89b2`;
- check 5 clean;
- `_name_closure`'s code equal to `50e5fd61`'s;
- the four shapes;
- `_CLOSES` 17 rows, the first 15 unchanged, the new rows RED under `knobs`;
- the shipped closures;
- the reach and A3 drives;
- the hook re-run;
- `Ran 13 … OK`.

**Disclosed by the maker as not done:**
- `PiiPipelineTest` was not run (containers);
- the alias hole is not closed (R1);
- `test_check_landing._git_env` is untouched (the house exposure noted in A3 above).

## A.7 · This door's footprint in this round

- **Worktree:** nothing written. Every mutation was in memory, and every run used `PYTHONDONTWRITEBYTECODE=1`.
  - The untracked/ignored set is identical before and after, using `GIT_OPTIONAL_LOCKS=0` for status.
  - The index equals HEAD, and its mtime (05:53:17) is the commit's, so it was not touched.
- **Docker:** no container this round.
- **Scratch:** `drive-4430/drive2.py` and `hybrid.py`, with their outputs. The hook and config probes were created and then deleted.
- **Walls:** no walled path was opened. No value was read or printed. No agent was spawned.

**BLOCKING on `ebfd2216`: none.** B1 is cured. R1 and R2 are advisory.

SAFE

---
---

# ADDENDUM 2 · 2026-09-24 · re-check of `66b55da6` (same door, worker 4430)

Everything above is unchanged. This addendum judges `66b55da6` only.

**Tip.**
- The branch is at `66b55da6d7ac4ca2f83367661071b7c5c754337b` (parent `ebfd2216`), which is the worktree's HEAD. The worktree is clean.
- The register's blob `5c0660a5` is the same in the commit and on disk; its sha256/16 is `ee1a9266154a9168`.
- The commit changes two paths, not one: the register (+121/−60) and `exchange/instruments-2026-09-24/MAKER-REPORT-4438.md` (+99, an appended record).
- The checker, `pii.py` and `tools/session.py` are byte-identical to `origin/main`.

**Code that changed** (AST, docstrings aside):
- `_files` and `_everything` each lose their `env=` strip, so git now runs under the operator's environment. That is what `scripts/land.sh` does: it has no `GIT_*` handling (grep).
- `test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM`.

Nothing else changed: `_CLOSES`, `_PROBE`, `_name_closure` and the other 12 methods are identical, and the shipped closures still share `[]`.

**(1) My A3 demonstration, re-run.** I exported an absolute `GIT_DIR`/`GIT_INDEX_FILE` pointing at a foreign scratch linked worktree:
- **The tracked-tree test alone:** `Ran 1 test in 0.345s` / `OK`. The scratch index held `a.txt b.txt` with sha256/16 `522414b4c846ae0f`, before and after.
- **The whole module under the same foreign export:** `Ran 13 tests in 0.461s` / `FAILED (failures=3)`. The three failures are `test_the_EMAIL_scan_is_NOT_VACUOUS_AND_THE_PIN_DID_NOT_SWALLOW_IT`, `test_the_TELEPHONE_pattern_is_not_vacuous` and `test_the_scan_REACHES_EVERY_FILE_THE_REPO_HAS`.
  - This is intended. The walks now follow the exported foreign index, which lists nothing under ROOT, and the non-vacuity legs refuse the empty subject. The result is loud, never a silent pass.
  - The scratch index is unchanged (same sha).
- **Under this worktree's own hook-style environment** (absolute `GIT_DIR`/`GIT_INDEX_FILE` pointing at its own gitdir and index): `Ran 13 tests in 6.577s` / `OK`. The real index kept sha256/16 `56ef81d1cdc2632a` and mtime 08:47:18.

The enclosing repository's index was untouched in every case, for three reasons:
- the walks only read;
- the test's own `git()` keeps the full scrub;
- leg 6's `git write-tree` runs in the temp repo, under `mock.patch.dict(os.environ, scrubbed(GIT_INDEX_FILE=<tmp scratch index>), clear=True)`.

**(2)** `python3 -m unittest packages.spine.tests.test_fictional_register` gives `Ran 13 tests in 8.211s` / `OK` (exit 0).

**(3)** `python3 evals/check_landing.py --base c8a34601d2176c43641ef81ef9c7c68029fafaf7 --head 66b55da6d7ac4ca2f83367661071b7c5c754337b` exits 0. Check 5, verbatim:

```
• person-data: ✓ clean over 1186 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

**(4) Teeth: every changed assertion from `ebfd2216` to `66b55da6`.** Drives are in `drive-4430/drive3.py` and `drive3-out.txt`.
- **Legs 1–4.** Their predicates are byte-unchanged. They now run under a neutral environment (`scrubbed()`, `clear=True`) in both passes, and leg 1's message drops its "exported pass" clause.
- **One property reversed on purpose.** At `ebfd2216`, pass 2 of legs 1–4 proved that the walks *ignore* an exported `GIT_DIR`/`GIT_INDEX_FILE`. The bypass door found that `land.sh` binds under the operator's environment, so the walks must follow it; the property was reversed, not dropped.
- **Leg 6 (new, 3 assertions)** requires the new property: subject, witness and `git write-tree` all read the exported scratch index. It has teeth:
  - re-adding the strip to the subject walk goes RED on leg 6;
  - re-adding it to the witness walk goes RED on leg 6;
  - running leg 6 without the export goes RED.
- **Leg 5** (the enclosing index stays byte-identical) is unchanged. Letting the test's `git()` inherit `os.environ` gives `RED(failures=1 errors=1)` on it.
- No other assertion changed. **No tooth is weakened.** One property is reversed on purpose and has its own teeth.

**Advisory.**
- **R3.** The subject now follows the operator's git environment by design. An environment aimed at another repository or worktree scans that repository's index.
  - It is loud when that index lists nothing under ROOT (1b).
  - It is the index `land.sh` would bind under the same environment.
  - CI, where no `GIT_*` is exported, and check 5 remain the authoritative nets.
- **R2** of the previous addendum is moot: the walks no longer strip `GIT_CONFIG_PARAMETERS`.
- **R1** is unchanged: still open, still advisory.

**Footprint.**
- **Worktree:** nothing written. Every mutation was in memory under `PYTHONDONTWRITEBYTECODE=1`. The untracked/ignored set is identical, the index equals HEAD, and its sha and mtime are unchanged.
- No container was started, and no agent was spawned.
- The scratch hook probe has been deleted.

**BLOCKING on `66b55da6`: none.**

SAFE
