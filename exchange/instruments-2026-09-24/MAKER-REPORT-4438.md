# MAKER REPORT — worker 4438 — curing door 4430 on `3d713137` (the register's tracked-tree subject)

Maker: Claude Opus 5.5, worker id 4438. Maker ≠ checker: I judged nothing. Every claim below is
something I ran, with its result pasted. One follow-up commit on `claude/instruments-2026-09-24`,
on top of `2330b722`. That commit's sha is in the hand-back, because a commit cannot carry its own
sha. No landing, no pull request, no push to `main`, no force-push, no rebase.

## 0 · Start state and what I read

- `git status` in `…/instruments-4424` gave `nothing to commit, working tree clean`. `HEAD` was
  `2330b7226aeb6fab8214df89b9a3096f0fe29f6d` on `claude/instruments-2026-09-24`, even with its
  remote.
- I read the register whole at `HEAD` and as `git diff 50e5fd61 HEAD`, MAKER-REPORT-4424 §2, the
  door's report `scanner-cure-DOOR-4430.md` (REFUSED; B1 blocking; A1–A6 advisory; read-only)
  and its drives `drive-4430/closure.py`, `alt.py` and `claims.py` with their outputs, and ruling
  88's text in `exchange/RULINGS_2026-09-24.md` (SR-2(ii)).
- `origin/main` is `555d21e45d93a373c92f6ebf99b384982c6759fc`.
- **The checker bytes in this worktree equal `origin/main`'s.**
  `cmp <(git show origin/main:evals/check_landing.py) evals/check_landing.py` printed
  `check_landing.py: worktree == origin/main`. The same for `packages/spine/pii.py` printed
  `pii.py: worktree == origin/main`.
- Toolchain: Python 3.14.3 and git 2.50.1 (Apple Git-155). The only `GIT_*` variable in my
  process environment was `GIT_EDITOR`.
- Every Python run below used `PYTHONDONTWRITEBYTECODE=1`. `git status --porcelain --ignored`
  before and after my work shows the same ignored set (`diff` printed `ignored set unchanged`).

## 1 · Per finding: what I did and where

Line numbers are in `packages/spine/tests/test_fictional_register.py` as committed.

**B1 (blocking): the planted line on an added line.**
- `:1043-1051`: the test no longer retypes the fixture. It reads the other test's own `planted`
  by reference. It parses this module's AST, finds `test_a_PLANTED_violation_is_caught`, takes
  its one `planted = …` assignment and applies `ast.literal_eval`. That line (`:1465`) is
  byte-unchanged since `c8a34601`, so it is not an added line.
- No added line in the range carries a non-fictional shape.
- The docstring strikes *"no new number enters this file"* in place and says why it was not
  enough (`:1026-1032`).
- The fixture's class, never its value: an email at a non-register domain and a telephone
  number outside 555-01xx.

**A1: the closure rule.**
- `:810-818`: the `knobs` rule is withdrawn. Its comment is struck in place, with the date,
  the ruling and the counterexample that makes it false.
- `:837` and `:840`: the pre-cure rule is restored unchanged.
  `linked = (alias.get(f, set()) & defined) - imported` and `_reads(fns[f], defined)`.
  An AST comparison of the function body without its docstring against `50e5fd61` is `True`
  (§5, drive 1).
- `:828-836`: the pre-cure comment beside the rule is restored. One clause (`:832-835`) is
  struck and superseded: *"both walks legitimately read `pathlib`"* stopped being true when the witness took
  `_w_pathlib`.
- `:63-65`: the witness imports its own `os`, `pathlib` and `subprocess`, as `_w_os`,
  `_w_pathlib` and `_w_subprocess`. `:430` builds `_WITNESS_ROOT` from `_w_pathlib`.
  `:491-496` makes `_everything` call `_w_subprocess.run` and `_w_os.environ` / `_w_os.fsdecode`.
  The comment explaining why is at `:421-429`.
- `_CLOSES` (`:595-611`): I withdrew the two rows `3d713137` added and added the door's two lost
  shapes (§3).
- `:781-787`: the `STILL OPEN` paragraph now names the older alias-mediated import hole.
- Measured on the shipped file with the unmodified rule: `shared []`. It stays `[]` with the
  alias branch's `- imported` stripped, so no exemption is doing the work (drive 3).

**A3: the test's git inherited the environment.**
- `:1055-1064`: every git command in the test goes through one nested `git(where, *args)`. It
  always passes `-C <dir>` and runs under an environment built from `os.environ` at call time:
  - every `GIT_*` variable removed;
  - `GIT_CONFIG_GLOBAL=os.devnull` (that is `/dev/null`);
  - `GIT_CONFIG_NOSYSTEM=1`;
  - `HOME` set to the temp dir;
  - `XDG_CONFIG_HOME` dropped as well, because git's user ignore file under it would route
    around `HOME`.
- `:343-346` (`_files`) and `:491-494` (`_everything`): each walk strips every `GIT_*` variable
  from its own git call, each spelled separately. The reason is in the `_files` docstring
  (`:328-333`).
- **The witness leg**: leg (5), at `:1066-1120`, docstring `:1034-1042`.
  - The test builds a scratch repository under `tempfile` and stages one file there. It records
    that repository's index bytes.
  - It runs legs 1–4 twice. The second pass runs under
    `mock.patch.dict(os.environ, {GIT_DIR: <scratch>/.git, GIT_INDEX_FILE: <scratch>/.git/index})`.
  - It then asserts that the scratch index is byte-identical.
  - The second pass also proves the walks' strip: leg 1 reds if either walk lists the exported
    index.
  - The legs stay in one method, so the count stays at 13.

**A5.** `_files` docstring, `:312-321`. I struck *"so the bytes scanned are the bytes a commit
carries and no others"* in place, with the date, ruling 88 and door 4430 A5. It now says exactly
this:
- the paths come from the index, and the bytes come from the working tree (`read_bytes()`);
- they agree only where the working tree matches the index: always in CI's fresh checkout, and
  under `land.sh` except for a FOUNDER_HELD path with a staged side;
- that gap predates this function, and `land.sh` declares it itself (*"THE HELD PATHS ARE ON DISK
  WHILE THE ORACLE RUNS"*).

**A6.** Each item is struck and superseded in place, with the date and ruling.
- `:78` *"REACH every tree"* now reads *every TRACKED FILE*.
- `:466-472` *"It shares NOTHING with the subject"* now reads: it shares no NAME, and it does
  share git's index, the `git` on PATH and `__file__`.
- `:476-488` *"reds the other way, on the untracked files only it can see"* now adds *"only where
  such a file exists"*. On CI's clean checkout, leg 1 of the tracked-tree test carries the
  widening.
- `:944-950` *"shares NO expression"* now says what is independent and what is shared by
  construction: one `git -C <root> ls-files -z` command, spelled twice.
- `:953-963` The stale figures naming `_trees()` are struck. The five mutations were re-driven on
  the tracked-tree subject and each is RED (§5, drive 5). Counts are left out, as the file's own
  rule requires.
- `:745` (the `knobs` comment) is handled under A1.

**A2 and A4: no code, per the brief.** Two sentences were added to the module header at
`:41-51`.
- The subject and witness now share git's index, as the `git` on PATH reads it. A narrowing
  there (a skip-worktree or sparse entry, or a shim on PATH) moves both sides. The `GIT_*` strip
  closes only the environment half.
- A local run before `git add` is blind to new files by the ruling's own definition. Check 5 of
  `evals/check_landing.py` is the second net on every pull request.

## 2 · The closure rule, before and after

`50e5fd61` (pre-cure) had:

```python
        linked = (alias.get(f, set()) & defined) - imported
        ...
        for name in (_reads(fns[f], defined) if f in fns else ()):
```

`3d713137` (withdrawn here) had:

```python
    knobs = defined - (imported - set(alias))
        ...
        linked = alias.get(f, set()) & knobs
        ...
        for name in (_reads(fns[f], knobs) if f in fns else ()):
```

This commit has `:837` / `:840`, which is the pre-cure rule byte for byte:

```python
        linked = (alias.get(f, set()) & defined) - imported
        ...
        for name in (_reads(fns[f], defined) if f in fns else ()):
```

Name closures of the shipped file under the restored rule (drive 3):
- subject: `['ROOT', '_SKIP_SUFFIX', '_VENDOR', '_scannable', 'os', 'pathlib', 'subprocess']`
- witness: `['_WITNESS_ROOT', '_WITNESS_SKIP', '_WITNESS_VENDOR', '_w_os', '_w_subprocess']`
- shared: `[]`

## 3 · `_CLOSES`, before and after

- Rows 1–15 (bare alias through two compounds deep) are byte-unchanged, and every one still
  matches its expectation under the restored rule (drive 4: `rows not matching their
  expectation: []`).
- Before, at `3d713137`: 17 rows. After: 17 rows.

**Withdrawn**, both added by `3d713137`:

```python
    ("an IMPORT read by both walks and never rebound — NOT a knob",
     "import subprocess\nROOT = subprocess\n_WITNESS_ROOT = subprocess", []),
    ("an IMPORT REBOUND at module scope — a knob from that line on",
     "import subprocess\nsubprocess = _BASE\nROOT = subprocess\n"
     "_WITNESS_ROOT = subprocess", ["_BASE", "subprocess"]),
```

- Why the first row goes: under the restored rule its label is false. An import that both walks
  read is a shared knob. It still read `[]`, but only because the alias branch subtracts imports.
  That would pin the known hole as required behaviour.
- Why the second row goes: it is RED under the restored rule (`its expect=['_BASE', 'subprocess']
  restored rule=[]`, drive 4). Its shape is that same alias-mediated hole, which I named under
  `STILL OPEN` (`:781-787`) rather than claimed.

**Added**, the door's two lost shapes, caught by construction:

```python
    ("a DRY collapse: both walks CALL one IMPORTED helper",
     "from shlex import split as _tracked\ndef ROOT():\n"
     "    return _tracked(1)\ndef _WITNESS_ROOT():\n    return _tracked(2)",
     ["_tracked"]),
    ("an `import … as` REBINDING of a name both walks read",
     "import subprocess\nimport shlex as subprocess\ndef ROOT():\n"
     "    return subprocess.run(1)\ndef _WITNESS_ROOT():\n"
     "    return subprocess.run(2)", ["subprocess"]),
```

Each added row is GREEN under the restored rule. It is RED under `3d713137`'s `knobs` rule and
RED under a strip of `defined |= imported`, which satisfies the table's own "RED for at least one
one-line strip" claim (drive 4).

## 4 · Files changed

| file | +/− vs `2330b722` | lines after | sha256/16 after |
|---|---|---|---|
| `packages/spine/tests/test_fictional_register.py` | +219/−79 (and +289/−44 vs `c8a34601`) | 1477 | `9e5f6dc0493c89b2` (was `8bfcc61c11b3de19`) |
| `exchange/instruments-2026-09-24/MAKER-REPORT-4438.md` (this file) | new | stated in the hand-back | stated in the hand-back |

The register's methods are the same 13 as before, by name (`grep -c "    def test_"` gives
`13`). No test was weakened, skipped or deleted. Every assertion of the tracked-tree test is kept
in both passes. Two leg messages were extended: leg 1 now also names the exported-index case, and
leg 5's message is new.

## 5 · Commands and their verbatim results

1. `python3 evals/check_landing.py --base c8a34601 --head HEAD` at `2330b722`, before any edit:
   `• person-data: ✗ REFUSED — the guard found person-data in 1 file(s). …` /
   `✗ packages/spine/tests/test_fictional_register.py: email, phone` /
   `check_landing: ✗ REFUSED — check(s) 5`, then `exit=1`. This is the door's B1, reproduced.
2. `python3 -m unittest packages.spine.tests.test_fictional_register` at `2330b722`:
   `Ran 13 tests in 6.782s` / `OK`.
3. The same after the cure, on the committed bytes: `Ran 13 tests in 6.493s` / `OK`.
4. The oracle's row, `python3 -m unittest packages.spine.tests.test_fictional_register
   packages.spine.tests.test_pii`, was **not run whole**. `test_pii.PiiPipelineTest.setUpClass`
   calls `db_util.start_db()`, which is `docker run`, and the walls forbid containers.
   - I ran the row minus that class:
     `python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii.PiiDetectorTest`
     gave `Ran 22 tests in 6.313s` / `OK`.
   - `test_pii.py` and `pii.py` are untouched (`git diff --quiet HEAD -- …` printed
     `test_pii.py and pii.py unchanged vs HEAD`), and `test_pii.py` does not import the register.
5. Pre-commit person-data check of the register's lines added since `c8a34601`, using `pii.py`
   with check 5's own join: `added lines vs c8a34601: 289 kinds on their join: []` and
   `per-line kinds: []`.
6. The checker on a **provisional commit object** holding the register change and this commit's
   exact message. It was made with `git commit-tree`, with no ref moved:
   `python3 evals/check_landing.py --base c8a34601 --head 7a22975fe85614d06ed4ba822bf0a865f3b58e51`
   ```
   check_landing: base c8a34601  head 7a22975fe856  3 commit(s)  2 path(s)
   • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
   • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
   • trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
   • digests: ✓ 0 claim(s) added, 0 checkable against the tree
   • person-data: ✓ clean over 668 added line(s) in 2 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

   check_landing: ✓ all five checks clean
   ```
   It exited `0`.
   - On the pushed commit, which adds this file, the same command
     (`--base c8a34601 --head HEAD`) is run after the commit. Its check-5 line and exit status
     are stated in the hand-back.
   - That output names the new commit's own sha, so it cannot be written here.
7. `git interpret-trailers --parse` on the commit message parses exactly three trailers:
   - `Landing-Basis: unattended · ruling 88 · exchange/RULINGS_2026-09-24.md (work branch, not a landing)`
   - `Co-Authored-By: Claude Opus 5.5 <the attribution address>`
   - `Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc`

   The attribution address is not written in this file, because the register admits it only
   under `evidence/`.

**Drives.** I wrote my own script (scratchpad `maker-4438/drive.py`). It loads the module from
the committed bytes, and from `50e5fd61` and `3d713137` for comparison, and executes them in
memory. Nothing is written to the worktree. Its output, verbatim:

```
1. _name_closure body minus docstring == 50e5fd61's: True
2. the door's four closure cases:
   DRY collapse: both walks CALL one imported helper                restored=['tracked']    pre-cure=['tracked']    3d713137=[]
   DRY collapse: both walks call one module-local helper (control)  restored=['tracked']    pre-cure=['tracked']    3d713137=['tracked']
   import-statement rebind of a name both walks read                restored=['subprocess'] pre-cure=['subprocess'] 3d713137=[]
   assignment rebind of a name both walks read                      restored=['subprocess'] pre-cure=['subprocess'] 3d713137=['subprocess']
3. shipped closures: subject ['ROOT', '_SKIP_SUFFIX', '_VENDOR', '_scannable', 'os', 'pathlib', 'subprocess']
                     witness ['_WITNESS_ROOT', '_WITNESS_SKIP', '_WITNESS_VENDOR', '_w_os', '_w_subprocess']
                     shared  []
   the same with `- imported` STRIPPED (no exemption doing the work): shared []
   3d713137's rule on this file: shared []
   the pre-cure module's rule on this file: shared []
4. _CLOSES rows: 17 | rows not matching their expectation: []
   'a DRY collapse: both walks CALL one IMPORTED helper': expect=['_tracked'] rule=['_tracked'] 3d713137=[] strip(defined|=imported)=[] pre-cure=['_tracked']
   'an `import … as` REBINDING of a name both walks read': expect=['subprocess'] rule=['subprocess'] 3d713137=[] strip(defined|=imported)=[] pre-cure=['subprocess']
   withdrawn 3d713137 row 'an IMPORT read by both walks and never rebou': its expect=[] restored rule=[]
   withdrawn 3d713137 row 'an IMPORT REBOUND at module scope — a knob f': its expect=['_BASE', 'subprocess'] restored rule=[]
   STILL-OPEN alias-mediated import shape: restored rule [] (named, not closed)
5. reach test (test_the_scan_REACHES_EVERY_FILE_THE_REPO_HAS):
   clean                                                      GREEN         scanned=1115 witness=1115 missing=0 extra=0
   _VENDOR |= {'research'} (runtime)                          RED(failure)  scanned=1103 witness=1115 missing=12 extra=0
   _VENDOR |= {'sheets'} (runtime)                            RED(failure)  scanned=1082 witness=1115 missing=33 extra=0
   _SKIP_SUFFIX += ('.py',) (runtime)                         RED(failure)  scanned=877 witness=1115 missing=238 extra=0
   _SKIP_SUFFIX += ('.md',) (runtime)                         RED(failure)  scanned=672 witness=1115 missing=443 extra=0
   pathspec '-- packages' on the subject's own git call       RED(failure)  scanned=227 witness=1115 missing=888 extra=0
   import <research-filtering shim> as subprocess             RED(failure)  scanned=1110 witness=1115 missing=5 extra=0
   import <packages/-aiming shim> as pathlib                  RED(failure)  scanned=228 witness=1115 missing=1115 extra=228
6. test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM:
   clean                                                GREEN  failures=0 errors=0
   the TEST's git unscrubbed (env inherited)            RED  failures=1 errors=1
   the SUBJECT's walk unscrubbed                        RED  failures=1 errors=0
   the WITNESS's walk unscrubbed                        RED  failures=1 errors=0
   process GIT_* at drive time: ['GIT_EDITOR']
```

- **Drive 2** records that **the restored rule catches all four of the door's shapes**. They
  are the door's own four sources, byte for byte from `drive-4430/closure.py`.
- The `import … as subprocess` shim in drive 5 is the door's M6 shape, spelled as an import line.
  It was GREEN at `3d713137` and is RED here, because the witness no longer reads the subject's
  import names.
- In drive 6, the three RED lines have the following first failures:
  - The unscrubbed test git: the leg-5 index assertion (`b'DIR…\x03…' != b'DIR…\x01…'`: the
    scratch index went from one entry to three), plus `CalledProcessError` from `git ls-files` in
    a repo whose `init` was sent elsewhere.
  - Each unscrubbed walk: leg 1 in the subject's case and leg 3 in the witness's. Each lost
    `kept/note.md`.

**The door's A3 demonstration, re-run on the cure** (scratchpad `maker-4438/a3demo.sh`, all in
scratch). It builds a scratch repository with a linked worktree, stages two files, and exports
`GIT_DIR`/`GIT_INDEX_FILE` at that worktree's gitdir, exactly as git does for a hook there. Then
it runs this one test:

```
scratch wt index BEFORE: a.txt b.txt seed.txt
1894600b7fc0fe3f
Ran 1 test in 0.305s

OK
scratch wt index AFTER : a.txt b.txt seed.txt
1894600b7fc0fe3f
```

The door's run of the pre-cure test in the same setting gave `FAILED (failures=1)` and an index
that had gained `README.md` and `kept/note.md`.

**Two premises in my prose, checked rather than borrowed:**
- A pre-commit hook in a scratch linked worktree dumped `GIT_DIR=<S>/outer/.git/worktrees/wt` and
  `GIT_INDEX_FILE=<S>/outer/.git/worktrees/wt/index`. Under `commit -a` the second became
  `…/index.lock`. Both are absolute.
- With `GIT_DIR` exported, `git -C <inner> init` printed
  `Reinitialized existing Git repository in …/outer/.git/`. It printed `inner/.git exists? no`,
  and a following `git -C <inner> add b.md` gave `outer after: a.md b.md`.

## 6 · What I did NOT do, and why

- **I did not run `test_pii.PiiPipelineTest`.** It starts a Postgres container, and the walls
  forbid containers. The other 22 tests of the row ran (§5 item 4).
- **The two walks do not pin `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_NOSYSTEM` or move `HOME`.** Only the
  test's own git does that. The walks strip every `GIT_*` variable, which is the threat A2 and A3
  name, because those variables are what aim `-C <root>` elsewhere. Pinning the config off there
  gains nothing: no global or system setting narrows `ls-files -z`. It would also cost something
  real, because `safe.directory` is honoured only from global and system config. A checkout owned
  by another user would then fail with a false RED. The walks have no temp dir for `HOME`.
- **I did not close the alias-mediated import hole.** An example is `ROOT = <imported name>` on
  both sides. The brief said to restore the pre-cure rule unchanged, and the rule's `- imported`
  is that hole. I named it under `STILL OPEN` and recorded it as older than 3d713137. On the
  shipped file it is no longer reachable one-sidedly, because the two roots are built from
  `pathlib` and `_w_pathlib` (drive 5, the `pathlib` shim is RED).
- **I did not use the door's split-fragment idiom for B1.** The brief prescribes reuse by
  reference, which is what `:1043-1051` does.
- **I touched no other file.** That rules out:
  - `test_check_landing._git_env`, which the door notes carries the same A3 exposure;
  - THE_HANDOFF §4.9's *"scans the working tree"*, which maker 4424 §2.5 flagged;
  - the door's note that the `_trees()` retirement is a struck summary rather than the verbatim
    docstring. That was not in my brief.
- **I ran no oracle, `scripts/land.sh` or `crucible/boot.sh`, and no container.** I did not
  `pkill`, did not open or merge a PR, did not push to `main`, and did not force-push or rebase.
- **Walls.** I opened nothing under `sheets/`, `exchange/founder-lane/` or
  `exchange/sealed-lane/`, no `*DOSSIER*`, no `crucible/ANSWERS*` and no `.env`. I printed no key
  and wrote no person-data here: the fixture is named only by its class. Only two paths changed:
  the register and this report.

## 7 · Revert

`git revert <this commit's sha, named in the hand-back>`. The register then returns to `3d713137`'s
bytes (`8bfcc61c11b3de19`) and this report is removed. Nothing else on the branch depends on this
commit.

## 8 · Addendum, the same day: the second commit (the bypass door on `ebfd2216`)

This section is appended, per the append-only rule. Nothing above it was edited. It supersedes
three statements above:
- the A3 bullet in §1 that says "each walk strips every `GIT_*` variable";
- the bullet saying the second pass "also proves the walks' strip";
- the second bullet of §6, "The two walks do not pin …".

The walks now strip nothing. The second commit's sha is in the hand-back.

**What the bypass door found.** The coordinator relayed it; the ordinary door re-checked
`ebfd2216` as SAFE. The walks' `GIT_*` strip was a new local bypass relative to `50e5fd61`:
- `scripts/land.sh` passes the operator's environment straight through. It has no `GIT_DIR` or
  `GIT_INDEX_FILE` handling, which `grep` confirms. It binds with `TREE_BEFORE="$(git
  write-tree)"` (`:506`) and commits with `git commit -F` (`:569`).
- So with `GIT_INDEX_FILE` or `GIT_DIR` exported, land.sh binds one index while a stripped walk
  scanned another.
- CI's fresh checkout still catches it, so it is not a route to `main`.

**What changed.** Everything is in `packages/spine/tests/test_fictional_register.py`; line numbers
are as committed.
- `:357-358` and `:506-507`: both walks call git with no `env=`, which is the operator's environment,
  untouched. The coordinator allowed pinning the config variables where that changes nothing
  about which index is read; I took his "if in doubt, pass it through untouched".
- `:333-347`: the `_files` paragraph on the strip is struck and superseded, and kept so the next
  hand does not put it back. The module header (`:46-53`), `_everything`'s docstring
  (`:483-486`, `:491-492`) and the reach test's independence list are struck or superseded the
  same way.
- The test's own git: `scrubbed(**pin)` (`:1080`) builds the environment at call time with the
  same full scrub as before. `git(where, *args, **pin)` (`:1091`) runs every git command of the
  test with `-C` under it.
- **Leg 5 stands.** `GIT_DIR`/`GIT_INDEX_FILE` are exported at a scratch repository around the
  test's own `init`/`add`, and that repository's index must stay byte-identical.
- Legs 1–4 now run under `mock.patch.dict(os.environ, scrubbed(), clear=True)` (`:1117-1119`). That
  gives them a neutral environment, because the walks follow whatever environment they are handed.
- **Leg 6, new (`:1154` on).**
  - Setup: a scratch index that holds only `stray.md`, which the repo's own index does not list and
    which carries the planted fixture.
  - Under ONE environment that exports `GIT_INDEX_FILE` at that index, the leg asserts
    `_files(repo)` == `{"stray.md"}` == `_everything(repo)` == the paths of the tree `git
    write-tree` records. That tree is land.sh's bind.
  - So the subject, the witness and land.sh agree by construction.

**Files.** The register changed +121/−60 against `ebfd2216` (+350/−44 against `c8a34601`). It is
now 1538 lines, sha256/16 `ee1a9266154a9168`. This report gained this section only.

**Commands, with their verbatim results.**
- `python3 -m unittest packages.spine.tests.test_fictional_register` gave `Ran 13 tests in
  9.783s` / `OK`.
- The row minus the container-backed class gave `Ran 22 tests in 6.504s` / `OK`. `PiiPipelineTest`
  was still not run, because of the container wall.
- The added-line pre-check with `pii.py` gave `added lines vs c8a34601: 350 kinds on their join: []`.
- The checker on a provisional commit object (register only, no ref moved) was
  `python3 evals/check_landing.py --base c8a34601 --head 8dbc7e94d055dfa1613ec7d9cb047ccb60acf88f`,
  which exited `0`:
  ```
  • trailers: ✓ 4 commit(s), parsed by `git interpret-trailers --parse`
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 1087 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```
  Checks 1 and 2 were ✓ as well. The run on the pushed commit is in the hand-back, because its
  output names that commit's sha.

**Drives.** Scratchpad `maker-4438/drive2.py`. It runs in memory, plus one scratch COPY of this
worktree's index; the real index was verified untouched. Output, verbatim with the tempdir-bearing
lines trimmed:

```
1. test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM:
   clean                                                      GREEN  failures=0 errors=0
   the SUBJECT's walk strips GIT_* again                      RED  failures=1 errors=0
      · 'stray.md' : with `GIT_INDEX_FILE` exported the subject did NOT read that index, so it scans one index while `scripts/land.sh` binds another
   the WITNESS's walk strips GIT_* again                      RED  failures=1 errors=0
      · 'stray.md' : the witness read a different index from the subject under one environment
   BOTH walks strip GIT_* again (ebfd2216's walks)            RED  failures=1 errors=0
   the TEST's own git inherits the environment                RED  failures=1 errors=1
2. this worktree, GIT_INDEX_FILE exported at a scratch copy of its index minus one path:
   this commit's walks                  ARCHITECTURE.md scanned=False witnessed=False in-the-bound-index=False | scanned==bound(minus exclusions): True | reach test GREEN
   ebfd2216's walks (GIT_* stripped)    ARCHITECTURE.md scanned=True witnessed=True in-the-bound-index=False | scanned==bound(minus exclusions): False | reach test GREEN
   the worktree's own index untouched: True
```

- Leg 6 is RED for the stripped walks on either side, which is the bypass itself: `stray.md`, the
  file land.sh would bind, goes unscanned.
- Leg 5 is still RED when the test's own git inherits the environment. The scratch index went from
  one entry to three.

Re-run of the door's A3 setting (`maker-4438/a3demo.sh`): the whole test runs under
`GIT_DIR`/`GIT_INDEX_FILE` exported at a scratch linked worktree's gitdir, and it gave:
- `scratch wt index BEFORE: a.txt b.txt seed.txt`, then `f0e7b874e9e4e749`
- `Ran 1 test in 0.340s` / `OK`
- `scratch wt index AFTER : a.txt b.txt seed.txt`, then `f0e7b874e9e4e749`

**Revert.**
- `git revert <second commit's sha>` restores `ebfd2216`'s stripped walks.
- Reverting both commits, newest first, restores `2330b722`'s register.
