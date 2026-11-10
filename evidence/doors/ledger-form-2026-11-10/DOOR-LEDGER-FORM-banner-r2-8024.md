*Saved verbatim from the report of door 8024 on 2026-11-10; nothing below this line is added or removed.*

#8024 — DOOR (banner, the signing door): LEDGER-FORM's dry package on main 477305100, tip 8bf496e1c — nothing blocks; the code does what its texts say, the cut only deletes, and every text, save and run checks out

PACKAGE 9ac5853ca3d2dc4b

Worker 8024, the signing door in stream L under root 6319. I built none of this unit and judged no earlier round of it. Before I read the brief, `shasum -a 256` of it printed the value I was given. STARTED records 2026-11-09T23:38:07Z, so my mandatory stop is 03:38:07Z. Every time here is UTC from the system clock.

Notation. W is the reviews folder and E is root's folder `landing-ledger-6319`. H is the hand's checkout, which I only read. `<S>` is my scratch folder `scratchpad/8024` in the session scratchpad. `<D>` is my fresh clone of origin there (`<S>/dryclone`, at main), and `<G>` is my merged tree (`<S>/merged`). TIP is `8bf496e1c5be78b351b181036e2b11f5d6aa04a5`. MAIN is `4773051004353b43886a56cd9a52ea9c5c6dd847`. MB is `2f2f1ef9f`, the merge base and the manifest's base. T is `18f60aee6`, the head doors 7282 and 7283 read, and T0 is `5ea06af77`, the head precheck 8006 read. Scripts are under `W/8024/scripts/` and captures under `W/8024/evidence/` and `W/8024/runs/`. Where a script copies an earlier door's, its first line says so; most come from door 7295, re-pointed by `sed` to my worker id and TIP. Under ruling 241 I name a failing run only by where it is and how long it is, never by its words.

## 0. What I read, and main

| item | command, then result |
|---|---|
| refs on origin | `git ls-remote https://github.com/librationhq/platform.git` at 23:38Z: `main` `4773051004353b43886a56cd9a52ea9c5c6dd847`; `claude/ledger-form-cure-7269` `8bf496e1c5be78b351b181036e2b11f5d6aa04a5` (TIP, as briefed); `claude/ledger-form-7248` `18f60aee63cb9513bf4cd1946df7c73c84b8ad05`; `claude/wp0-prep-7238` `aea672e9a2943d569ff1df610240c5ae8e71ce32`. Section 10 has the reading at finish |
| main, read myself | MAIN is one commit over MB, `477305100 land: … GS1-EM2 … (#368)`, which changes 19 paths. Of this unit's five paths it touches only `exchange/CHECKER_CHANGES.md`. In `tools/landing` it touches only its own manifest, `gs1-em2.toml`. `merged.py`, `__init__.py`, `evals/` and the test module are blob-equal at MB and MAIN |
| the range | `git log MAIN..TIP` gives five single-parent commits: P `f9d79f4f2`, S `c2f408499`, T `18f60aee6`, T0 `5ea06af77` and TIP. `git merge-base MAIN TIP` prints MB |
| E's CHECK line | `CHECK: every pre-merge refusal passed for LEDGER-FORM on main at 477305100; register entry 46 is next; nothing written` |
| my `check` and `dry`, main's engine in `<D>`, the hand H (`scripts/dry.sh`) | `check` exit 0 with the same CHECK line. `dry` exit 0 with the PACKAGE line above: 76 banner lines + 1 blank, the six-line entry after the log's line 1801, a code PR of 85,734 bytes, `The records lane: 9 reports in 1 part(s).`, and `<D>` porcelain 0 (`evidence/check.txt`, `evidence/dry.txt`) |
| against root's | `files mine 10 root's 10 lists-equal yes`, then ten `cmp=0` lines, DRY-STAMP.json among them (`evidence/cmp-out.txt`). The manifest copy `E/ledger-form.toml` is byte-equal to TIP's: `cmp-manifest=0`. DRY-STAMP holds date 2026-11-10, base MAIN, tip TIP and final_maker `179079b1…` |

## 1. The change (mandate 1)

- **Only the unit's paths move.** `git diff --numstat --no-renames MB TIP` lists exactly five paths: `exchange/CHECKER_CHANGES.md` +11; `packages/spine/tests/test_landing_engine.py` +60 −1; `tools/landing/CATALOGUE_MAP.md` +2 −2; `tools/landing/manifests/ledger-form.toml` +290; `tools/landing/merged.py` +4 −1. These are the five the makers name. `--diff-filter=A` names the manifest alone, so **no Python test module is added**.
- **My merged tree.** Main's own `merge.merge` made it at entry 46 (`scripts/merged_8024.py`, `evidence/merged.txt`) as commit `fdec9f809` with one parent, MAIN, and porcelain 0. `archmap --check exit 0`. The register reads `main's file a byte prefix True addition follows it whole True`, then the generated note "lands as entry 46". `git diff --name-status MAIN <G>` gives the same five paths, and the four other than the register have TIP's blob ids.
- **The code.** In `merged.py`, `ledger` gains `git(t, "init", "-q")` and `git(t, "add", "-A", "-f")`, both run in the temporary copy `t`, and its docstring changes. The loop, its `WALLED` test, the module's command line and the refusal are unchanged. `tools/landing/__init__.py`, where `WALLED` is defined, has blob `bbb1c34e2` at MAIN and at TIP. `def test_` counted by AST over the test module is 125 at MAIN and 127 at TIP, and `skip` occurs twice at each, so no test is removed or skipped.
- **The AST equality, and which method I used.** `scripts/ast_8024.py`, written fresh, drops every docstring and compares ASTs (`evidence/ast.txt`): `tools/landing/merged.py 18f60aee6 -> 8bf496e1c | ast without docstrings equal: True` and the same for `packages/spine/tests/test_landing_engine.py`. A control that changes one code token in each file prints `equal: False`. So the code doors 7282 and 7283 judged at T is TIP's code, docstrings and comments aside. **I re-derived both properties with my own probe, and I carry the doors' rows only for the rest of the test module (section 6).**
- **My probe** (`scripts/probe_8024.py`, a copy of door 7295's probe; Python 3.14.3; throwaway clones of `fdec9f809`; `evidence/probe.txt`; the TIP `merged.py` sha256 16 hex `318e629983f1474f`):
  - *Reads what a fresh clone holds:* `fresh clone tracked 2112 | less WALLED 2069 | copy's index 2069 | files on disk in the copy 2069 | equal sets True`. The control reads `NOT REFUSED`, `Ran 3 tests`. The clone's HEAD, porcelain and index bytes are unchanged across the form: `True`.
  - *The wall stays as it was:* `tracked names WALLED matches 43 | of them in the copy's index 0`.
  - *The untracked-evidence rule bites in the copy:* one ledger row (line 127) cites a fictional evidence file. With the file untracked in the clone: `REFUSE: test_capability_ledger is red on the merged tree: ['FAILED (failures=1)']`, with 3 `not a tracked file` lines. With it tracked: `NOT REFUSED`. `the pair separates: True`, and the clone is restored to porcelain 0.
- **The witnesses bite** (`scripts/sab_8024.sh` and `scripts/sab2_8024.sh`, run in a throwaway clone of `fdec9f809` on Python 3.14.3; `evidence/sab.txt`, `evidence/sab2.txt`):
  - W1 and W2 at TIP: `Ran 2 tests in 106.799s`, `OK`, at 23:48:04Z, load 555.87.
  - With `merged.py` replaced by MB's bytes (the reversal row): `tools.landing.Refused: test_capability_ledger is red on the merged tree: …` and `FAILED (errors=1)`. W2 alone over MB's bytes: `OK`. So the error is W1's.
  - With TIP's `merged.py` and only the form's refusal disabled (`scripts/norefuse_8024.py`, `diff-over-head: 1 1`): W2 reads `AssertionError: Refused not raised` twice and `FAILED (failures=2)`.
  - The clone was restored each time, porcelain 0.
  - These three rows are what the register's Witnesses bullet says: the first test is red over the base's `merged.py`, and the second passes there and turns red when the refusal is removed.
- **WP0's prep** (`scripts/wp0_8024.sh` through `scripts/wrap_form_8024.py`, both door 7295's re-pointed; NOT OF RECORD). I checked and dried `claude/wp0-prep-7238` at `aea672e9a` in `<D>` at MAIN. The hand was byte copies of W/7238/saves (7 files, each `equal` by `cmp`), with Python 3.12.14 first on PATH.
  - Under TIP's engine (`git archive TIP tools/landing`, `merged.py` `318e629983f1474f`; `evidence/wp0-T.txt`): `CHECK: every pre-merge refusal passed for WP0-RECUT on main at 477305100`; `FORM-WITNESS: the ledger form passed`; `| unchanged: True`; `PACKAGE b2dd321cbabe6a95`; `dry exit=0`.
  - Under main's engine (`merged.py` `6766904f51b82965`; `evidence/wp0-M.txt`): `REFUSE: test_capability_ledger is red on the merged tree: ['FAILED (failures=4)']`, `dry exit=1`.
  - So WP0's prep dries under this tip's engine, and main's engine still refuses it. `<D>` read porcelain 0 after both runs.
- **Three environments the scoped no-write sentence does not name** (`scripts/envprobe_8024.py`, written fresh; TIP's engine; a small fictional clone per variable; `evidence/envprobe.txt`). Each variable was set to the clone's own path, and I compared the clone's index bytes, HEAD, status, config and working-tree names before and after:
  - `GIT_COMMON_DIR`: `NOT REFUSED`, all five `True`.
  - `GIT_WORK_TREE`: `REFUSE (git init -q exited 128 …)`, all five `True`, so it fails closed, as door 7283's A7 found.
  - `GIT_OBJECT_DIRECTORY`: `NOT REFUSED`, all five `True`.
  - So the sentence "run with neither GIT_DIR nor GIT_INDEX_FILE set, the form leaves the clone's index, HEAD and working tree as they were" held in each case. That includes `GIT_COMMON_DIR`, which door 7282's A2 had left unmeasured.

Ruling 64's question, from my own measures: no check is weakened, no check is skipped, and no check acquires a bypass that a path in this tree reaches. Before the change, the ledger step refused every landing that staged the ledger. After it, the step gives the module's own verdict on exactly what a fresh clone holds, less the wall. The one remaining exposure is environment-only and was measured by doors 7282 and 7283: `GIT_DIR` or `GIT_INDEX_FILE` set to the clone's own repository or index lets the forced add write the clone's index. It is scoped out of every no-write sentence, and since the cut it is no longer described in the register (A1).

## 2. The cut (mandate 2)

`git diff 5ea06af77 TIP` (`--stat`: four files, +19 −69) and `--word-diff=plain`, read whole:
- `exchange/CHECKER_CHANGES.md` +0 −7. The removed lines are the italic maker line, the "What tracked means" bullet, the three environment sub-bullets and the "Left for the landing" bullet. Nothing is added.
- `packages/spine/tests/test_landing_engine.py` +2 −2. Both changes are narrowings: "reads the checkout's index and writes nothing there" becomes "reads the checkout's index", and the H32 section comment loses its clause after the tag. `merged.py` +1 −1 narrows its docstring to end at "excluded".
- `tools/landing/manifests/ledger-form.toml` +16 −59. Every added fragment falls in one of three kinds:
  - a removed line with spans deleted;
  - the one joined line, where the final-maker sentence now ends at "this manifest.";
  - the two fields the cut maker's brief names (W/8018/BRIEF.md:70-71): `final_maker`, which now names `M-LEDGER-FORM-cut-8018-report.md`, and the lane row for `M-LEDGER-FORM-prep-7298-report.md` at `89604261…`.
- **No new sentence of prose is added.** Over TIP's four code and text files, `grep -cF` finds 0 occurrences of each of the precheck's blocking spans: the records paragraph's opening (B1), the unscoped no-write clause (B2), the failure tails and the environment ceilings (B3), the "tracked" bullet (B4) and the branch paragraph (B5).
- **Each BLOCKING row of the precheck is answered at TIP:**
  - B1, the records paragraph, is deleted whole.
  - B2, "and writes nothing there", is cut.
  - B3 is answered at its four sites: the "with either one pointing" tail in `what_it_does_not_do` is cut; reg:3262's last sentence is gone with its bullet; reg:3266-3268 are deleted; and the six dispositions now end "left with the hand".
  - B4, the reg:3262 bullet, is deleted.
  - B5, man:7-14, is deleted.

## 3. The bridge paragraph (mandate 3)

`shasum -a 256 W/6319/tools/bridge_a44.py` prints `27b94fe59ce5eeda60b54622f03ec8246908efbcfba6e46b9fc92449d6b3468c`, the sha the brief names. I read its admission checks and the `disclosure` expression (`:163-170`), and I read the sources of its fields:
- The tree is the run stamp's, bound to the clone's `write-tree`.
- The capture name and digest belong to the one capture file.
- The web line is a `Tests N passed (N)` match, refused unless both numbers agree.
- The paragraph is written only when the one red leg is gate `spine-statespec` `✗ TIMEOUT`, with the four named legs present.
- It is also written only when `evals/run_evals.py` and `evals/statespec_shards.py` equal `029dfb7f1`'s.

At `029dfb7f1`, MAIN and `<G>`, those two blobs are `0ee6f54f5…` and `26c4e1e4b…` in all three. `evals/run_evals.py:267` holds `timeout=1800`. `.github/workflows/ai-code-gates.yml` sets `shard: [1, 2, 3, 4, 5, 6]` (`:46`), `python-version: "3.12"` (`:53`) and `SPINE_SHARDS: 6` (`:88`, `:106`). The unit changes 0 paths under `evals/`, `scripts/` and `.github/`.

Sentence by sentence for this unit:
- The bridge and its date: true whenever the paragraph exists.
- "this exact tree … every leg passed, or was waived as on main, except one …": `read_capture` enforces it before writing.
- "CI's six-shard spine-statespec run": the workflow at MAIN.
- The doors, the records door and green CI still required: a rule, and the bridge merges nothing.
- The capture's name and digest, and the web figures: measured fields.
- The last sentence: true of what completes before merge. It reads two ways, since the local gate starts statespec on 3.14 (A4).

**I read it, and no sentence of it would be false for this unit.** `scripts/bridged_8024.py` evaluates the installed file's own expression with stand-in fields (my merged tree, a zero digest) and printed `disclosure chars 807 sentences 8 bridged lines 95 trailer lines 3 paragraph at line 91`. Its screens are in section 5.

## 4. The texts (mandate 4)

I read every hand sentence in E/out (the landing message's "in the hand's words" fields and the 33 dispositions, the banner, the log entry and the four READMEs' hand fields), the manifest whole, the register entry, the test module's added docstrings and comments, `merged.py`'s docstring, catalogue line 11 and row H32. These are the claims my verdict rests on, each re-derived:
- **The ledger check before and after** (what_it_is, banner, log entry): main's engine refuses WP0 with `FAILED (failures=4)`, and TIP's passes it (section 1). The copy loop, the wall and the module are unchanged, by the diff and the blob ids in section 1.
- **what_it_does_not_do:**
  - Item 1: TIP's engine differs from MAIN's in `merged.py`'s `ledger` alone (`diff -r` of the two `tools/landing` trees names `merged.py`, the catalogue and the two manifests).
  - Item 2: scoped, and true in each environment I drove (section 1).
  - Item 3: the unit's five paths do not include `exchange/CAPABILITY_LEDGER.md`, and `ledger` runs only when that file is staged (`merged.py:88-89`).
  - Item 4: the manifest is the one added path, and the register merge reads `main's file a byte prefix True`.
- **checker_moves and the register's checker-moves bullet:** 2 `def test_` added, 125 to 127, `skip` 2 and 2. Catalogue row H32 names both tests.
- **Count line 11:** my own recount (an inline script over TIP's tables, each row by its disposition, and a witness counted unless its cell opens with `—`) gives `rows 148 {'implemented': 116, 'generated away': 31, 'dropped': 1}` and `implemented 116 witness cell starts with a dash 24 other 92`. The 24 include B5, H20, I1, I2, I3 and I8. That matches the line's 116 · 31 · 1 — 148, 92 and 24, and its "6 of the 24".
- **The register's first bullet:** at MB, `git grep -il capability_ledger` under `tools/landing/manifests` gives 0, and 0 at MAIN too. `git log e8f0f0e6b..MB -- exchange/CAPABILITY_LEDGER.md` gives 0 commits, where `e8f0f0e6b` is the commit that added `merged.py`, and 0 to MAIN. MB's commit date is 2026-11-05.
- **The register's What-changed bullet:** the diff, and `__init__.py` blob-equal.
- **The Witnesses bullet:** the test code and section 1's sabotage rows.
- **The remaining ceiling** (the executable bit): `shutil.copyfile` copies contents and no mode, and git records the copy as an ordinary file. Maker 7258 measured `100755` in the clone and `100644` in the copy's index (W/7258/FINAL.md:122, row E). The heading "measured and not fixed" is therefore true of the one item under it.
- **"What it does not do" in the register:** scoped to an environment without the two variables. Both new git calls run with `-C t`, the copy.
- **Revert:** in the reviewed-reversal form, in the register, the `revert` field and msg:89. The reversal row in section 1 shows that restoring MB's `ledger` turns W1 red.
- **The merge note:** its rules are what msg:21 and my merged tree show.
- **The dispositions** are history and rows against their own advisories. Where one makes a claim about behaviour, I checked it:
  - "the engine refuses to run a package whose date has moved": `tools/landing/__main__.py:116-117` at MAIN.
  - "the engine's dry reads the glob afresh and refuses any name it matches that this table does not name": `tools/landing/checks.py:128-136` at MAIN.
  - "a ceiling under one git setting that nothing in this tree supplies": every `core.quotePath` in TIP's code is a per-call `-c` or a comment. `git grep -in quotepath TIP -- '*.py' '*.sh' '*.yml' tools scripts` finds none that writes a configuration.
  - "the real-tree call stands in the test": `merged.ledger(REPO)` at tle:3065.
  - 7295 A3's "the guard passes it": main's `carry.guard` passes 7269's carried form (section 7).
- **The manifest's header:** the final maker is the report of the maker whose commit heads the branch and is the last to touch the manifest (TIP is 8018's and touches it). The save-form sentence holds over all ten saves (section 7).
- **No hand sentence asserts main's state after the base.** The hand's sentences name MB by sha and date, and the only words naming MAIN are the engine's generated "This landing's base is main at 477305100".

Narration the engine or a carried record already holds is kept to the dispositions' history, and each disposition is true against its row. No text is false.

## 5. Ruling 241 (mandate 5)

The instrument is `W/6509/scripts/r241_6509.py`, sha256 16 hex `52c7294d196ffd55` (shipped), run as `--textfile <file> <D> MAIN`. In `--textfile` mode its corpus and landed text come from the copy's own M line. So I also ran an M-set copy whose M line alone is MAIN (`diff`: one line; byte-equal by `cmp` to W/8018/scripts/r241_6509_msetM1_8018.py; 16 hex `ad803aae5d3e149d`). Runner `scripts/screens_8024.py` (door 7295's, re-pointed to E/out, README-records-1-doors.md added, HEAD MAIN), capture `evidence/screens.txt`. The items:
- every text in E/out, 10 files, `dry/land-msg.txt` among them;
- the joined wrapped banner;
- E's manifest copy;
- the bridged message and its paragraph alone;
- the ten saves raw and carried;
- the five commit messages MB..TIP.

Result: `DONE rows 78 00:17:52Z`: 39 items under each of the two copies. Every row exited 0, every row read 23 founder files, and every row gave a result line. **No row reads NEW.** The non-PRIOR rows are `[]`, and the two copies give equal classes for every item. The manifest, the bridged paragraph alone, the log entry and DRY-STAMP.json read `{}`. The landing message, its dry copy and the bridged message read `{'PRIOR': 2}`. The banner, the wrapped banner, the joined banner and the four READMEs read `{'PRIOR': 1}`. The saves and messages read PRIOR only.

## 6. Run (mandate 6)

GATE-ACTIVE was absent and the oracle count printed `0` at 23:41:15Z and 23:42:33Z. The test-agent count was 7, under 12. The runner (`scripts/run1_8024.py`, door 7295's re-pointed) polls both every 5 s and never wrote `evidence/gate-waits.txt`. Worker 8024 ran serially on macOS with `PYTHONDONTWRITEBYTECODE=1` on my merged tree `fdec9f809` (`scripts/modules_8024.sh`). The load is the 1-minute average at each start (`runs/loads.txt`).

| module | interpreter | tree | start | load | result |
|---|---|---|---|---|---|
| test_capability_ledger | Python 3.14.3 | `<G>` | 23:42:39Z | 438.21 | `Ran 3 tests in 8.963s` `OK` |
| test_landing_engine (its one class, `LandingEngine`, whole) | Python 3.14.3 | `<G>` | 23:43:07Z | 451.37 | `Ran 127 tests in 2381.296s` `OK` |
| test_capability_ledger | venv Python 3.12.14 | `<S>/merged312`, a shared clone of `fdec9f809` | 00:09:02Z | 577.86 | `Ran 3 tests in 15.276s` `OK` |
| test_landing_engine, whole | venv Python 3.12.14 | `<S>/merged312` | 00:09:48Z | 597.80 | `Ran 127 tests in 1538.106s` `OK` |
| test_capability_ledger | venv Python 3.12.14 | `<G>` | 00:22:53Z | 476.41 | `Ran 3 tests in 6.031s` `OK` |

- **The ledger check's class.** Every test of test_landing_engine is in one class, `LandingEngine`, so I ran the module whole on both interpreters, the unit's two tests among them. On 3.14 both read `... ok` (log lines 56-57 and 153-154), and on 3.12 both read `ok` as well. That leaves nothing of the module carried from doors 7282 and 7283 beyond their sabotage rows.
- **The 3.12 runs and the clock.** To fit the clock, I ran the 3.12 pair (`scripts/par312_8024.sh`) in a second shared clone of the same commit, beside the serial 3.14 runner.
- **The duplicate I stopped.** The serial script (`scripts/modules_8024.sh`) then began its own 3.12 run of test_landing_engine in `<G>`. After the parallel 3.12 run had finished green, I stopped that duplicate at 00:36:05Z by its own process ids. I had confirmed the working directory was mine. It had reached 50 tests with no failure, and it is not counted.
- **No red, so nothing owed.** There was no red, so no re-run and no run at main was owed.
- **After the runs.** `<G>` and `<S>/merged312` read porcelain 0. I created no container (`docker ps -a` names holding 8024: 0).

## 7. The saves and the guard (mandate 7)

`scripts/saves_carry_8024.py` (door 7295's) uses main's `carry` from `<D>` (`evidence/saves-carry.txt`):
- `named outside the glob []`, `glob matches 10 names 10 lane 9 held 0 final M-LEDGER-FORM-cut-8018-report.md`, `glob - rows [] rows - glob [] final in glob True final exists True`.
- For each of the ten saves: the header opens with the save words and ends with the not-added-or-removed clause (`head-pattern True`), the second line is empty (`blank True`), and the rest equals its writer's W FINAL.md (`body==FINAL True`).
- Each lane save's sha256 equals its row (`pin True`). Each door row's `last` equals what `carry.report` reads (`row last … True`).
- The final maker's save is 32,757 bytes, sha256 `179079b1ed165d9bdee6f060a83079cfb939da2e3908fad58f66706e0992d800`, equal to DRY-STAMP's `final_maker`.
- **Every carried form passes main's `carry.guard`.**

**Person data and private references** (`scripts/priv_8024.py`, door 7295's re-pointed; 37 items: E/out's ten texts, the manifest, the ten saves raw and carried, the five messages and the bridged message; `evidence/priv.txt`):
- `carry.guard` refuses only five raw saves. Each is refused for the account's home path, 9 occurrences in all, the engine's own count ("5 carried records … 9 substitutions in all"), and their carried forms pass.
- `email total 0`, `phone10 total 0`, `tmp total 0`.
- The `phone7` shape hits twice, in 7295's and 7269's saves (and their carried forms). Both are the branch name `wp0-r241-6945`, by the prefix before each match, not a telephone number.
- One leading-tilde path stands in 7269's save and carried form (A6).
- **Fictional data only:** the unit's fixtures are fictional repositories whose identity is `fixture@example.edu` (tle:40-41). My probes' evidence file and repositories are fictional too, with the identity `probe@example.edu`.

**The revert line** is in the reviewed-reversal form at msg:89, in the `revert` field and in the register's Revert bullet. `grep -c 'git revert'` over E/out's texts and the manifest: 0.

## 8. KEEP-BRANCH (mandate 8)

`scripts/hexids_8024.py` (door 7295's) ran after `git fetch origin` in `<D>` (`evidence/hexids.txt`):
- `resolving 34`, `NO ORIGIN HEAD in a text, manifest or unit file: []` and `NO ORIGIN HEAD, saves only: []`.
- The merge is `--no-ff --no-commit` and one commit follows, so P, S, T, T0 and TIP stay off main's ancestry. Origin holds them:
  - P, S and T are on `claude/ledger-form-7248` and `claude/ledger-form-cure-7269`;
  - T0 and TIP are on `claude/ledger-form-cure-7269`.
- Every other commit the saves name is on main, `claude/wp0-prep-7238`, `claude/gs1-prep-7225`, `claude/fd1-prep-7226` or a `claude/records-parts-*` head.

## 9. What the cut maker left standing, driven first (mandate 9)

Each item below is judged as a sentence entering main.
- **`tools/landing/CATALOGUE_MAP.md:11`.** Its figures equal my recount (section 4). Read alone, the unchanged follow-up sentence "recounted these figures" names figures the follow-up did not set. The added closing sentence says the ledger form's unit moved 91 and 25 to these figures and that the parenthesis's rounds recounted earlier ones. Read whole, the line is true. **Not a ground.** No cut cures the two-way reading without leaving the follow-up sentence unqualified (A2).
- **The method name at tle:3047 and catalogue row H32.** `…writes_nothing_in_the_clone` names what the test asserts about its fixture clone `w`: `self.assertEqual(state(), before, …)` over that clone's index bytes, HEAD and status. That is true within the test, and a code token, so no cut reaches it. The row's cell describes the test as it is. **Not a ground.**
- **"both" in 7295 A1's disposition.** "the records table names the reports of both prechecks and both code doors". A1's own text names two prechecks, 7262 and 7279, and two code doors, 7282 and 7283, and the lane holds all four with a decisions row for each of their advisories. So "both" is true against the advisory it answers. Precheck 8006 is outside the record by root's ruling of 2026-11-10 02:53 IST. **Not a ground** (A2).
- **The ceilings heading in the register.** "Ceilings, measured and not fixed:" stands over the one remaining item, the executable bit. Maker 7258 measured it (W/7258/FINAL.md:122) and it is not fixed, so the heading is true. **Not a ground.** Should a reader want rule 3 read strictly, the cure is a narrowing cut of "measured and not fixed", leaving "Ceilings:".

## BLOCKING

**None.**

## Advisory

- **A1. The environment ceilings now live only in the carried records.** The cut removed the register's `GIT_DIR` and `GIT_INDEX_FILE` rows (precheck 8006 B3).
  - The behaviour is unchanged. With either variable set to the clone's own repository or index, the forced add writes the clone's index. Maker 7258 measured it (W/7258/FINAL.md:120-121), and doors 7282 and 7283 did too.
  - Every no-write sentence that stays is scoped to an environment without the two variables, and is true there.
  - The disclosure stays in the carried reports and in the generated advisory headings at msg:61, :62, :69, :70 and :75.
  - This is the trade-off precheck 8006's A1 named. A cure that closes it (strip the `GIT_*` variables for the form's calls) would be new code with new doors.
- **A2. Two sentences that read two ways, each true when read whole.**
  - Catalogue line 11's follow-up sentence is the one door 7282 A1 named.
  - "both" in 7295 A1's disposition could be read by someone who knows precheck 8006 exists. A cut-only cure would be to delete the two "both"s, but that would widen the sentence to every precheck. I would leave both as they stand.
- **A3. One save header names a date where the others name the unit.** 7295's save opens "…of door 7295 on 2026-11-10; …", while the other nine say "on LEDGER-FORM". The manifest's save sentence ("names the report's writer by role and number") holds for all ten, `carry.report` reads it, and the guard passes it.
- **A4. The bridge paragraph's last sentence reads two ways**, as precheck 8006's A12 said. It is the installed tool's text, signed by door 7290, not this unit's, and so it is root's to settle.
- **A5. The final maker's carried report names local commits** that origin does not hold: its stand-in mains and its merged trees. They are described there as local stand-ins and witnesses. Every branch commit the texts name is on origin (section 8).
- **A6. 7269's carried report keeps one leading-tilde path**, as door 7295's A3 found. The disposition's statement that the guard passes it is true by my run.
- **A7. The host was very loaded.** The 1-minute load average stood between 380.27 (23:41Z) and 609.01 (00:00Z) during my runs (`sysctl -n vm.loadavg`, `runs/loads.txt`). Every timing here is slower for it.

## Could not verify

- CI's verdict, and Linux Python 3.12. My 3.12 rows ran in a macOS venv. I did not run the full suite, statespec, or any module beyond the two the brief names.
- The bridged paragraph's real fields at the coming gate: I used stand-ins (my merged tree, a zero digest).
- Doors 7282's and 7283's sabotage rows (X0-X6 and S8). I carry them on the AST equality in section 1 and did not re-run them, beyond my own three rows.
- Environments other than the three I drove and the two the sentences scope out.
- That no close paraphrase of a ruling stands in the texts: the screens see shared runs, not meaning.
- Units held only in local clones, for whether any other unit's dry changes.

## Slips, disclosed

1. zsh's `:t` modifier: my first `git show $T:tools/…` ran unbraced, and git refused the mangled name. I re-ran it with braced refs. Nothing was written.
2. My first W2 sabotage's anchor matched twice, so its own assertion stopped it, and the run that followed tested TIP's unchanged file and read `OK`. That run is not counted. A second edit broke the shell quoting and ran nothing. I then moved the sabotage into `scripts/norefuse_8024.py`, and only that run is reported.
3. One read-only listing used an unset variable, so `ls` printed the names in the shell's working directory, `/tmp`. Nothing walled, and nothing was opened.
4. One read-only chain used `echo ======`, which zsh reads as an equals expansion. It exited 1 after its first `cat` had printed (the slip doors 7295 and 8006 disclosed). I read the rest with a plain separator.
5. My clones hold whole trees, walled names included. I opened none. Tree-wide searches used `git grep` with the brief's walls excluded, or named paths.
6. I wrote nothing in E or in H. My clones, merged tree and scratch files are in `<S>`, and my scripts and captures are in W/8024. Nothing was pushed, and I created no container.

## 10. At finish

At 00:36:14Z, `git ls-remote` read `main` `4773051004353b43886a56cd9a52ea9c5c6dd847`, `claude/ledger-form-cure-7269` `8bf496e1c5be78b351b181036e2b11f5d6aa04a5`, `claude/ledger-form-7248` `18f60aee6…` and `claude/wp0-prep-7238` `aea672e9a…`, as at the start. So the base and the tip I judged stand. GATE-ACTIVE was absent at every read, and the runner never waited, so the total gate wait is 0 s. Under both copies, the saved form of this report (its header line, a blank line, then these bytes) reads PRIOR rows only, with no NEW row.

SAFE
