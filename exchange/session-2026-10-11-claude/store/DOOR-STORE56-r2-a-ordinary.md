*Saved verbatim by the orchestrating hand from worker 5015's SubagentHandback message (DOOR-STORE56-r2-a, the ordinary door over STORE's round-2 delta; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:08 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5015: ordinary door over the round-2 delta of `claude/store-native56-4965` (`1c3493671..ec14db437`)

**Checker:** worker 5015 (Claude Opus 5.5). I built none of this, and I edited, committed, pushed and fetched nothing. **Subject worktree (W):** `/Users/deepankerseth/Work/.libration-platform-worktrees/store-native56-4965`. **Clock (`date`, IST):** started Sun Oct 11 16:57:09 2026, ended Sun Oct 11 17:06:04 2026.

## Measured opening

| check | before | after |
|---|---|---|
| `git -C W rev-parse HEAD` | `ec14db437a58dd98a3955be79516e13b640fa83c` (16:57:09) | `ec14db437a58dd98a3955be79516e13b640fa83c` (17:06:04) |
| `git -C W status --porcelain \| wc -l` | `0` | `0`; with `--ignored` also `0` (I did not take an `--ignored` count before) |
| `docker ps -a --filter name=5015 --format '{{.Names}}' \| wc -l` | `0` (16:59:03) | `0` (17:06:04) |
| scratch `/private/tmp/claude-501/5015` | absent, then created | deleted: `ls: /private/tmp/claude-501/5015: No such file or directory` |

**What I read:**
- `exchange/THE_HANDOFF.md` §8 and its index;
- the maker's round-2 report, which I treat as a claim;
- the two door reports (4994 and 4995, the hand's saves);
- the delta in full;
- the entry, the witness region and the support module's readers in W.

**Walls:**
- The sabotage export is `git archive ec14db437` with walled pathspecs excluded at archive time. The tree has 1899 tracked files (`git ls-tree -r --name-only ec14db437 | wc -l`); 43 are walled paths (count only, no names printed); the archive holds 1856.
- A `grep -c` over the archive listing for walled names gives `0`.
- No search printed a line from a walled path, and I opened no vault path.

**Disclosures:**
- **The one pipe that carried a verdict.** On the planted run I piped the output into `| tail -25`. I read the exit status from zsh's `${pipestatus[1]}` (`1`), not from `tail`.
- **Two commands failed.** Both used `ugrep`, which hit its complexity limit, and both printed nothing. I redid both readings in Python.

## (1) The delta, whole

- **Commits.** `git rev-list --count 1c3493671..ec14db437` → `3`. The parent chain is `ec14db437 → f152a086f → 04a3ad30d → 1c34936715d22d018d9937da0cbc490209aa2df0`.
- **Numstat** (`git show --numstat`):
  - `04a3ad30d`: `6 3` in `test_notification_activation_store_support.py`;
  - `f152a086f`: `7 4` in `test_notification_activation_store.py`;
  - `ec14db437`: `42 0` in `exchange/CHECKER_CHANGES.md`.
- **Files touched.** `git diff --name-only` names exactly those 3 files.
- **The pinned record is byte-untouched.**
  - `git diff --quiet 1c3493671 ec14db437 -- exchange/AUTHORITY-2026-10-11-STORE-NATIVE56.md` → `rc=0`.
  - At the tip the record measures `9331` B and sha256 `68086eb593f4b53dc5376552973df50f0447af788406e60e86433c6ba3586f32`. That equals `RECORD_PIN` at `test_notification_activation_store.py:21`.
- **The round-1 commits are unchanged.**
  - `git rev-list --first-parent 830c3c157..1c3493671` → `1c34936715d2…`, `db5adbcdac90…`, `f3d60c8328d3…`, `ad1460fbfbd2…`, `df23c2d5cea7…`. These are the five commits door 4994 enumerated, and `1c34936715d22d018d9937da0cbc490209aa2df0` is the full sha door 4994 recorded.
  - `git merge-base --is-ancestor 1c3493671 ec14db437` → `rc=0`.
- **No pin moved.** None of the three changed files is among the record's eleven pins. The pinned support file is `notification_activation_store_support.py`, not the `test_` witness module, and the pinned `test_notification_activation_store.py` is the source package's 131778 B copy under `exchange/…`. So the delta moves no pin.
- **The hand's instruction held: `native56_drift` is not widened.**
  - `ast.dump` of the entry before and after → `entry AST identical before/after: True`.
  - Non-comment changed lines in the entry's `-U0` diff → `0`.
- **The register change is an append.** Lines 738–779 of `CHECKER_CHANGES.md` (42 lines, file now 779 lines); entry 32's own lines are untouched.

## (2) The widened launch witness

**Before and after, read.** I read them from the diff (`test_notification_activation_store_support.py`, hunk `@@ -441,12 +441,15 @@`).
- Before: only `subprocess.Popen` was patched, followed by `launch.assert_not_called()`.
- After (`:444-452`): the five launchers `subprocess.Popen`, `os.system`, `os.posix_spawn`, `os.posix_spawnp` and `os.fork` are entered through an `ExitStack` (imported at `:12`). The witness then asserts `[name for name, launch in zip(launchers, launches) if launch.called] == []`. The rest of the method is unchanged: the `countTestCases()==1` check, the `native56_drift` wrap and `assert_called_once_with()`.

**Run in W:** `Ran 46 tests in 1.388s` / `OK`, exit=0.

**Plant, in the scratch export.**
- Baseline: `Ran 46 tests in 1.414s` / `OK`, exit=0.
- I inserted `import os` and `os.system("/usr/bin/true")` as the first statements of `test_native56_evidence_binds`, after saving a copy. The witness module then gave:
```
FAIL: test_one_normal_case_checks_the_record_and_launches_nothing (…)
  File "…/export/packages/spine/tests/test_notification_activation_store_support.py", line 452, …
AssertionError: Lists differ: ['os.system'] != []
Ran 46 tests in 1.424s
FAILED (failures=1)
pipestatus=1
```
- **Restore.** I restored the file from the saved copy. `cmp <export entry> <W entry>` → `cmp exit=0`, and the re-run gave `Ran 46 tests in 1.325s` / `OK`, exit=0.
- The witness reds and names `os.system`, as claimed.

## (3) The entry's ceiling comment: 158

The comment at `test_notification_activation_store.py:48-54` says "the record's eleven pins … The other 158 rows of the controller's MANIFEST (migrations 0001-0128 and 30 package files)". I measured it with `ast.literal_eval` of `MANIFEST` in W's `native/operate.py:78` (values are lists) against the record's JSON:
- MANIFEST rows: `161`.
- Rows also pinned by the record: `3`, namely `db/migrations/0129_notification_activation_store.sql`, `packages/spine/activation/__init__.py` and `packages/spine/activation/authority.py`.
- Unpinned rows: `158` = `128` migrations (numbers 1 to 128, contiguous: `True`) + `30` package files + `0` other.
- MANIFEST rows present on local `main` (`git cat-file -e main:<path>`): `158`. None of the three pinned rows is on `main`.
- All 161 rows against W's tree: drift `[]`.

So the figure is 158 by the definition the comment gives (128 + 30), and also by the "incumbent" definition. The comment is comment-only, as (1) shows.

## (4) The 42-line note (`CHECKER_CHANGES.md:738-779`), line by line

- **:739, heading.** It is dated, names maker 4965 and ruling 235, points back to entry 32 and says entry 32's lines are not edited. Holds by the append in (1).
- **:741, the doors line.**
  - Both quotes are verbatim:
    - `The maker's "161 manifest rows with 1 mismatch" is confirmed.` is in the note (`True`) and in door 4994's report (`True`, its line 68);
    - `No check was removed or changed silently.` is in the note (`True`) and in door 4995's report (`True`, its line 185).
  - Both reports end in `SAFE`. The paths are the hand's save paths.
  - The line says one ordinary door and one ruling-64(b) door are owed on this delta, and that neither may be maker 4965. Holds.
- **:742, 159 → 158 by a note.**
  - The count holds; see (3).
  - "The same "159" stands at line 5 of the record": line 5 reads `…The controller's 159 incumbent manifest rows (migrations 0001-0128 and the produ…`. Holds.
  - "`RECORD_PIN` covers that whole file": `native56_drift` reads the whole file (`body = _read(root / record)`, `:38`) and returns `[record]` unless `_pin(body) == record_pin` (`:39-40`). The pin's size, 9331, equals the file's full `wc -c`. Holds, so a correction must be a note and not an edit.
  - It corrects the round-1 report's figure too. Holds.
- **:743-750, the reading of ruling 239 and the cure.**
  - The hand's reading is stated: the eleven pins are what the ruling's "pinned input" names, and the 158 rows are a named ceiling where drift stays green while a re-run would refuse.
  - The drives are attributed correctly: 4994 drove `send.py`; 4995 drove `tenancy.py`, `0001`, `send.py` and a new `0130`.
  - The founder's word is pending (batch item 24), and `native56_drift` is not widened.
  - The five-line widening is named as the cure.
  - **The cure as measured.** I executed the five lines literally inside a copy of `native56_drift`, before `verdicts = bound["verdicts"]`:
    - with `ast` in scope: `[]` against W, which agrees with the note's "161 rows, 158 unpinned, drift `[]`";
    - **without it:** `NameError name 'ast' is not defined`. The entry does not import `ast` (`entry imports ast: False`). See A1.
- **:751-772, the launch witness quoted before and after.** I stripped the two-space list indent and searched for each quote as a contiguous span:
  - in `git show 1c3493671:` of the witness → `before quote is a verbatim contiguous span: True`;
  - in `git show ec14db437:` → `after … True`.
  - The red I reproduced is in (2). The note's statement that the old witness stayed `OK` under the plant is established by reading only: the old witness patched only `subprocess.Popen`, and `os.system` does not route through `Popen`. I did not run it.
- **:773, the authority.py re-pin (4995 A4).**
  - In `ad1460fbf^` → `ad1460fbf`, `operate.py` goes from old=2 rows `16942, '150ba9b0dee1547a` to new=2 rows `17671, 'c2edd67dc8a5c970`, and `case_caller.py` does the same (old=2 → new=2).
  - `CALLER_PIN` moves `[46925, '0aa2b6d0c…` → `[46925, 'f4ee8dd66…`.
  - `861a8117a^` measures `16942 150ba9b0dee1547a`; `861a8117a` measures `17671 c2edd67dc8a5c970`.
  - Holds.
- **:774, sorted order.**
  - `db5adbcda`'s message, line 5, says `in the approved inventory's order`.
  - Measured: `record verdict order == approved: False | == sorted: True | RUN order == approved: True`.
  - "The entry compares the names order-free": `sorted(verdicts) != sorted(approved_selectors())` at `:45`.
  - Holds.
- **:775, the two citations.**
  - `git cat-file -e`: `exchange/RULINGS_2026-10-11.md` and `exchange/session-2026-10-11-claude/store/INV-H-deadline-producer.md` are both absent at `ec14db437` and absent at `main` (`a2eed0dfb`).
  - The record cites the first (`"ruling"`, record line 99); entry 32's "Why" cites the second (`CHECKER_CHANGES.md:732`).
  - Landing them with R-2 and R-3 is stated as the hand's report. Holds as worded.
- **:776, old digests traced.**
  - **My own grep.** I ran `grep -c` of each record name (the source-package records, `contrasts/`, `deltas`, `.diff`, the three `authority/*.json` names, `authority-index`, `native-source`, `AUTHORITY-REPIN`, `STAGE-A-INTENT`) over four files:
    - `native/case_caller.py`: 0 hits.
    - The entry: 0 hits.
    - `native/operate.py`: only line 101, the `AUTHORITY_REFS` literal (prior paths `source/…/HANDOFF.md`, `doors/CODEX-…`), plus one `authority/` hit at `:115`, which is the error string `"complete preserved authority/provenance input set required"`, not a read.
    - The support module: `native-source` in `approved_selectors` `:36`, `_validate_native56_result` `:120` and `_execute_normal_native56` `:670`; `contrasts/` in `verify_normal_source` `:419`; `authority-index` in `normal_authority_refs` `:456` and `_execute_normal_native56` `:546`.
  - **The normal-mode claim holds.**
    - `normal_authority_refs` is called only at `:540` inside `_execute_normal_native56`, which is reached only through `run_installed56` (`:298`).
    - `git grep` over `packages evals tools scripts .github` finds callers of these only in the support module and its witness module.
    - The witness module mocks `normal_authority_refs` at `:1165`. Its direct `_execute_normal_native56` calls at `:685` and `:713` refuse `DEADLINE` before `:540`.
  - **The entry's reads.** Module-level code in the support module calls only `frozenset` and `Path`. The entry calls only `approved_selectors`, which reads `native-source.json` for selectors (`:35-43`).
  - **So the claim holds for the four files named.** For the gate-swept witness module, see A3.
  - **The intent's "after" values.**
    - `0aa2b6d0` (case_caller), `d4bad416` (operate) and `76cfa91b` (the witness module) all equal `df23c2d5c`: `True`. Against the tip: `False`.
    - `STAGE-A-INTENT` has 0 hits in the four files.
    - Holds.
- **:777, custody and the image.**
  - Custody is given as the location class only ("the campaign folder's private-evidence directory"), with no path, and marked hand-reported and unverified by the maker.
  - **The image, re-checked by me at 17:04:34 IST.** `docker image inspect sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2` (the id read from `native/operate.py:30`) → `Error response from daemon: No such image: …`, rc=1. `docker version` → `29.8.2 29.8.2`.
  - Holds.
- **:778, an error rather than a failure (4995 A5).** Holds by reading. `_read` returns `b""`; with an empty-file pin `:39` passes; `body.split(b"```json\n", 1)[1]` at `:41` then raises `IndexError`. It is disclosed, not cured, as the note says.
- **:779, the brief's pointers (4994 A7).** Holds.

**All nine items the hand listed are answered:**
1. 159 → 158;
2. the reading, with the cure named;
3. the witness quoted before and after;
4. the sorted order;
5. the citations;
6. the old digests;
7. custody;
8. the image;
9. the doors line.

Door 4995's A4 and A5 are answered as well.

## (5) Modules, in W, once each

All runs used `SPINE_TEST_WORKER=5015`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=W` and `python3 -P -m unittest`, on `/opt/homebrew/bin/python3`, Python 3.14.3.

| run | result |
|---|---|
| `test_notification_activation_store` | `Ran 1 test in 0.005s` / `OK`, exit=0 |
| `test_notification_activation_store_support` | `Ran 46 tests in 1.388s` / `OK`, exit=0 |
| `test_suite_integrity` | `Ran 6 tests in 50.192s` / `OK`, exit=0. The only other output was a `StarletteDeprecationWarning` from the user site's fastapi. |
| `python3 -B W/tools/archmap.py --check` (archmap finds its root from `__file__`, `archmap.py:43`) | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit=0 |

## (6) Person-data over the 55 added lines

I loaded `non_fictional_pii` from W's own `packages/spine/pii.py` and ran it per path over the `+` lines of `git diff --text -U0 1c3493671 ec14db437`, the same per-path joining as `evals/check_landing.py:888-903`:
- `exchange/CHECKER_CHANGES.md`: added 42, kinds `[]`;
- `test_notification_activation_store.py`: added 7, kinds `[]`;
- `test_notification_activation_store_support.py`: added 6, kinds `[]`;
- total: `55` added lines across `3` files.

## BLOCKING

**None.**

## Advisory

- **A1. The note's cure is not five lines: placed as written, it turns the entry into an ERROR, not a green.**
  - The five lines at `CHECKER_CHANGES.md:745-749` use `ast.parse` and `ast.literal_eval`, but `test_notification_activation_store.py` imports only `hashlib`, `json`, `unittest` and `Path` (`:12-15`).
  - Executed literally before `verdicts = bound["verdicts"]`, they raise `NameError name 'ast' is not defined`. With `ast` in scope they give `[]` against W, as the note says.
  - The failure is closed (red, never a silent green). But whoever applies the cure on the founder's word needs a sixth line, `import ast`.
  - The entry's `ponytail:` comment does not claim a line count, so only the note's wording is affected. It can be corrected by a later dated line pointing back.
- **A2. "Every way to start a process" overstates what the witness patches.**
  - The wording appears in the commit subject of `04a3ad30d` and in the comment at `test_notification_activation_store_support.py:444`.
  - **Caught, by reading:** `subprocess.run`, `call`, `check_output`, `os.popen` and asyncio's Unix transport all go through `subprocess.Popen`; `os.spawn*` on POSIX goes through `os.fork`.
  - **Not caught, by reading:**
    - `os.forkpty` and `pty.fork`;
    - `_posixsubprocess.fork_exec` called directly, which is multiprocessing's spawn route;
    - a launcher bound by name when the entry is imported, for example `from os import system`, because `_normal()` imports the entry before the patches are entered.
  - This weakens a witness, not the gate: the entry is an eleven-line file reader, which was door 4995's framing of A3. The honest wording is "the five common launchers". I did not run these plants; this is established by reading only.
- **A3. The old-digest trace is accurate for the four files it names, but two files and one gate-path module fall outside its words.**
  - **Two files carrying the digest are not named.** `git grep -l 150ba9b0dee1547a ec14db437` (walled excluded) lists 19 files. The note's list (11 source-package records and 3 `authority/*.json`) plus round-1 ceiling (v) (`native-source.json` and the contrasts `operate.py` and `case_caller.py`) covers 17. The two unnamed are both history:
    - `exchange/CHECKER_CHANGES.md` itself;
    - `exchange/store-gate-cures-2026-10-11/AUTHORITY-REPIN.md`, added by `861a8117a` and not on `main`.
  - **Reconciling the report's count.** The maker's report says "13 source-package records". That is the note's 11 plus the contrasts pair.
  - **The gate-swept witness module is a fifth gate-path file the trace did not grep.** `evals/statespec_shards.py` sweeps `test*.py`, so `test_notification_activation_store_support.py` runs in every gate.
    - It reads `native-source.json`'s `product_graph` as synthetic model input in `_structural_result` (`:149-158`), and that file carries the pre-F3 authority.py digest.
    - It also reads the `authority-index.json` bytes (`:151`, `:1039`).
    - It reads none of the note's listed records and no `authority/*.json` body unmocked.
  - **The controller's second hit.** Besides `:101` there is the `authority/` hit at `:115`, an error string and not a read. The maker's report says only `:101`.
  - Each of these is wording only. Any record that repeats "nothing on the gate path reads them" should scope it to "the listed records".

## Could not verify

- **The founder's batch items.** Whether batch items 24 and 25 exist, are numbered so, and are pending is the hand's word; I did not look.
- **The custody location.** Hand-reported; the maker did not verify it, and neither did I.
- **The R-2 and R-3 landings.** The plan to land the rulings file with R-2 and the session reports with R-3 is the hand's report.
- **The other four plants.** I did not re-run the maker's `subprocess.Popen`, `os.posix_spawn`, `os.posix_spawnp` and `os.fork` plants (the mandate names `os.system` only), and I did not run the old witness against the plant. Its staying `OK` is established by reading only.
- **CI's Linux and Python 3.12.** Not run; local macOS Python 3.14.3 only.
- **Docker at run time.** The record's `Docker Desktop 29.8.1` at run time is not established by me. I observed `29.8.2 29.8.2` at 17:04 IST.
- **The door reports' fidelity.** I read the hand's saves of doors 4994 and 4995. That they are byte-faithful to the doors' hand-backs is the hand's disclosure, not my observation.

SAFE
