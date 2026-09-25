# M-3 (the architecture map) — BYPASS DOOR 4532

*Written __IST__ (__UTC__), times read from `date`. Door 4532, Claude Opus 5.5. I built none of this unit. I spawned no agents. The unit is `claude/m3-archmap-4529` at `eb58d6f3d36d7e874126ce678da9481ce698c8a0`. Its base is `origin/main` = `2a52b6a9`. My worktree is `/Users/deepankerseth/Work/.libration-platform-worktrees/bypass-4532`, detached at `eb58d6f3`. Every sabotage was restored. After the last one, `git status --short` printed nothing and `--check` was byte-equal.*

**My one question (ruling 64):** do any of the checks this tree's oracle runs get weaker, get skipped, or gain a bypass because of this unit?

**Answer: NO.**
- No existing check changed a byte. No existing check lost any of its subject.
- The new check (`test_archmap.py`) could not be made to pass on a stale map. I tried regeneration, environment variables, a skip, the partition, the locale, the working directory and arguments.
- A symlink does get past the generator's own `_read` wall. The resolving F3 witness then turns red, so the gate refuses.
- The weaknesses I found are in the new instrument's own teeth and wording. They are listed as advisories below, each with a command and its output. None of them turns a red gate green.
- In the door's standing vocabulary this verdict is SAFE. Following the brief, the file's last line gives the answer word.

## 0 · The unit's shape (checked first)

```
$ git log --oneline origin/main..eb58d6f3
eb58d6f3 test_archmap: a leak's failure message names the line and the class, never the matched text (M-3)
02e5664c ARCHITECTURE_MAP.md: the as-built map, generated — the drift guard goes green (M-3)
ca81aaf6 tools: the architecture map's generator and its drift guard — red first, no map committed yet (M-3)
$ git merge-base origin/main eb58d6f3  ->  2a52b6a9ca79782c3c930cbc2278f7b4e81d6197  (= origin/main)
$ git diff --name-status origin/main..eb58d6f3
A	ARCHITECTURE_MAP.md
A	packages/spine/tests/test_archmap.py
A	tools/archmap.py
$ git diff --name-status origin/main..eb58d6f3 -- . ':!tools/archmap.py' ':!packages/spine/tests/test_archmap.py' ':!ARCHITECTURE_MAP.md' | wc -l
       0
```

Three files are added and nothing else changes. `shasum -a 256 ARCHITECTURE_MAP.md` gives `d05920054de6401d…`, which matches the maker's claim.

## 1 · Every check, before and after

"Bytes" means `git diff origin/main..eb58d6f3 -- <path> | wc -c`. It printed **0** for each of the following:
- `evals/run_evals.py`, `evals/statespec_shards.py`, `evals/check_landing.py`, `evals/check_pins.py`
- `db/apply_harness.py`, `tools/session.py`, `tools/mirror_check.py`, `packages/spine/pii.py`
- `scripts/land.sh`, `.github`, `3_Engineering.md`, `CLAUDE.md`, `AGENTS.md`, `.gitignore`, `.gitattributes`
- `packages/spine/statespec`
- these tests: `test_door_files`, `test_fictional_register`, `test_pii`, `test_suite_integrity`, `test_statespec`, `test_section22_seal`, `test_gate_shards`, `test_check_landing`, `test_landing_control`, `test_console_notices`, `test_understand`, `test_policy_floors`

The whole-tree diff outside the three added files is 0 paths.

| Check | Where | Before (`2a52b6a9` bytes) | After (`eb58d6f3`) | Weakened / skipped / bypass? — the command |
|---|---|---|---|---|
| Oracle L0 drift guard | `evals/run_evals.py:232` | Same bytes, same canon. | `drift: ✓ .gitignore`, `drift: ✓ evals/statespec_shards.py` → `drift_ok True` | **No.** New files are not EXECUTABLE blocks. I called `run_drift_guard()` alone after loading the module by path. |
| Oracle L0.5 Card guard | `run_evals.py:215` | Same | `card: ✓ intact` → `card_ok True` | **No.** Same call. |
| GATES `canon-pins` | `evals/check_pins.py` | Same; `CANONICAL` (`:31-35`) names fixed root files, and the map is not among them | `python3 evals/check_pins.py` → exit 0: `floors pin ✓`, `§22 seal ✓ (5 blocks)`, `canonical set ✓ all present` | **No.** |
| GATES `spine-statespec` — runner discover/partition | `evals/statespec_shards.py:204-305` | discover **123**; `check_complete` clean; 6-way sizes `[21,21,21,20,20,20]` | discover **124**; `check_complete` clean; sizes `[21,21,21,21,20,20]`; `test_archmap` in **shard 4 of 6**; every pre-existing module still assigned exactly once | **No.** Nothing is dropped. The new module is swept by the `test*.py` glob. The partition was re-dealt: 114 of 123 modules changed shard (advisory A6). Measured with `git ls-tree … | grep -c test*.py` (123 / 124) and the runner's own `discover()/partition()/check_complete()`, loaded by path, never `main()`. |
| GATES `spine-statespec` — the 6 CI shard jobs + matrix-width step + `success-condition` | `.github/workflows/ai-code-gates.yml` | Same bytes; no `paths:`/`paths-ignore:` filter | Same | **No.** A PR that changes only the map still runs every shard. Read whole. |
| GATES `db-apply` | `db/apply_harness.py` | Same; subject `db/migrations/` unchanged | Same | **No** (bytes and subject unchanged). Not run: it needs a container, and none was given to me. |
| GATE_CHECKS `notice-invariants`, `action-plane-typed`, `policy-floors` | `test_console_notices`, `test_understand`, `test_policy_floors` | Same bytes; product subject unchanged | Same | **No.** None of them walks the tree (not in the `glob`/`rglob`/`ls-files` census below). Not run: they need the DB. |
| GATE_CHECKS `pii-lint` | `test_fictional_register` + `test_pii` | Register green (inside the 61 below) | Register green (inside the 65 below). The three new files are **in** its subject: `_files()` → `ARCHITECTURE_MAP.md True`, `tools/archmap.py True`, `test_archmap.py True` | **No.** The subject grows and no exemption covers the new paths. The exemption rows are path-keyed (`_SEALED_FOREIGN`, `_COMMIT_TRAILER` = `evidence/`, `_VERBATIM_RECORD`) and none matches. I ran `test_pii` after only — see the slip in §4. |
| GATE_CHECKS `judgment-invariants`, `exit-drill` (waived) | `run_evals.py:153-184` | Same waivers | Same | **No.** The waiver dict's bytes are unchanged. |
| Existing drift guards in `packages/spine/tests/` (DB-free): `test_door_files` (mirror), `test_statespec` (`TRANSITIONS.generated.md`, `:447`), `test_suite_integrity`, `test_fictional_register` | same | The three new files were removed from my worktree, which is exactly `origin/main`. `python3 -m unittest …door_files …fictional_register …suite_integrity …statespec` → **exit 0, `Ran 61 tests`, OK** | Restored with `git checkout -- .`. The same four plus `test_archmap` → **exit 0, `Ran 65 tests`, OK** (61 + 4) | **No.** Same modules, same 61 tests green, before and after. |
| Other drift/witness guards: `test_section22_seal`, `test_gate_shards`, `test_check_landing`, `test_landing_control`, `test_session_tool` | same | Same bytes | Same | **No.** Bytes unchanged. `test_gate_shards` copies only the runner into scratch roots (`:181`), never `test_archmap`. Not run. |
| Directory-walking checks that now see the new files | the `glob`/`rglob`/`ls-files`/`os.walk` census: `git grep -n -E "rglob\(\|\.glob\(\|ls-files\|os\.walk\|listdir\|scandir" -- evals tools scripts packages/spine/tests .github …` | Same | Same | **No.** Every `packages/`-wide scanner filters out `tests` and never reaches `tools/`. Examples: `test_console.py:926-929`, `test_human_act_actor.py:591-593`, `test_intake_interstitial.py:127-130`, `test_notice_templates.py:1769-1770`. The root-wide scan `test_corpus.py:2932` asserts an offender list is empty. So none of them makes a presence or count assertion that a new file could satisfy. New files can only add offenders, which is stricter. |
| Skip guard | `test_suite_integrity.py:218` | Same | **Bites on this module.** Sabotage S6: `@unittest.skip` on F1 → `test_archmap` alone `OK (skipped=1)`, while the integrity guard gives exit 1: `'…test_archmap.ArchitectureMapTest.test_the_committed_map_is_the_tree: SKIPPED'` | **No.** The skip vector against the new check is refused by an existing check. |
| `check_landing.py` — the five checks | `evals/check_landing.py` (the `door.yml` `checker` job) | n/a (checks a range) | `python3 evals/check_landing.py --base origin/main --head eb58d6f3` → **exit 0**, read directly: `sealed ✓`, `append-only ✓`, `trailers ✓ 3`, `digests ✓ 0 claim(s)`, `person-data ✓ clean over 1947 added line(s) in 3 file(s)`, `✓ all five checks clean` | **No.** The map's content cannot game checks 4 or 5 (row below). |
| Check 4 (digests) × the map | `check_landing.py:255, 726-764` | — | The map has **0** claim-shaped lines (`grep -cE '^[0-9a-f]{64}  [^ ]+$'` → 0) and **0** 64-hex tokens. Sabotage S5 used a module whose docstring's first line is an *indented* `<64 zeros>  README.md`: claims check 4 would read in the source = **0**, in the map = **1** | **No; this is stricter.** The map can only ADD claim lines for check 4 to check. It cannot remove any: the source's own added lines stay in the diff. |
| Check 5 (person-data) × the map | `check_landing.py:843-918` | — | `pii.non_fictional_pii(<whole map>)` → `[]`. Exemption prefix `evidence/` applies to `ARCHITECTURE_MAP.md`: **False** | **No.** The map is scanned with no exemption. |
| The model door's diff cap | `tools/door.py:167` (`MAX_DIFF_BYTES = 800_000`, refuse-whole, no truncation) | — | Map is 77,016 bytes; the unit's whole diff is 107,800 bytes | **No bypass** (it refuses over the cap and never truncates). Headroom note: A7. |
| Any other reader of the map | `git grep -n "ARCHITECTURE_MAP\|archmap" eb58d6f3 -- . <walls excluded> ':!ARCHITECTURE_MAP.md'` | — | Only `tools/archmap.py` (16 lines) and `test_archmap.py` (7 lines) | **No.** No gate trusts the map's content, so "regenerate to hide" has nothing to hide from. |
| **NEW — `test_archmap` F1 drift** | `packages/spine/tests/test_archmap.py:58` | absent | Green under 3.14.3 and 3.12.14; `--check` byte-equal under 3.14.3, 3.12.14 and 3.9.6 | **Could not be made to pass on a stale map.** See §2. |
| **NEW — F3 walk** | `:72` | absent | Green | **A symlink passes `_read`; F3 refuses it (red).** F3 is blind to `open()` (S4) — see A1, A2. |
| **NEW — F4 leaks** | `:93` | absent | Green | Scans the *generation*, not the committed bytes. F1 echoes committed lines — see A3. |
| **NEW — F5 imports** | `:118` | absent | Green; audit hook: **no network, subprocess or exec events** | **No.** See §3. |

## 2 · The new check's bypass vectors, each driven

- **Regenerating to hide a hand edit is the intended flow, not a bypass.** Sabotage S1 changed map line 1148 `**50 routes**` to `**49 routes**` by hand.
  - F1: `FAIL … differs from the tree at line 1148` (exit 1). `--check`: exit 1.
  - `python3 tools/archmap.py > ARCHITECTURE_MAP.md` then gives `git diff --stat` **empty**, and `--check` is byte-equal.
  - Regeneration erases the hand edit. The map is a pure function of the tree. The only way to make it say something is to make the tree say it, and that change shows in the same diff.
  - Only the unit's two files read the map (last table row), so no gate's decision rests on its content.
- **Environment variables do nothing.** Each row gave `--check exit=0 (byte-equal)` and `test exit=0 OK`:
  - `PYTHONHASHSEED` = 0, 1, random
  - `LC_ALL=C`
  - `LANG=tr_TR.UTF-8 LC_ALL=tr_TR.UTF-8`
  - `PYTHONUTF8=0 LC_ALL=C LANG=C`
  - `LC_ALL=C PYTHONIOENCODING=ascii`
  - `PYTHONIOENCODING=latin-1`
  - `TZ=Pacific/Kiritimati`
  - `PYTHONPATH=<scratch>/fakeroot`, whose `packages/__init__.py` raises if imported. It was never imported.
  - `SPINE_TEST_WORKER=4532`

  The unit reads no environment variable: `git grep -n -E "os\.environ|getenv|environ|skip|SkipTest|expectedFailure|socket|urllib|…" eb58d6f3 -- tools/archmap.py …/test_archmap.py` found only the test's one `subprocess` import and call at `:128`, plus the docstring word "environment". Two of my first-pass rows were malformed (zsh does not word-split `$e`) and were re-driven with `${=e}`. The rows listed here are the re-driven results.
- **A skip is refused by an existing check** (S6 in the table).
- **The partition cannot drop it.**
  - It is discovered (124), assigned exactly once (`check_complete` clean), and sits in shard 4 of 6.
  - CI's matrix-width step and the `success-condition` aggregate are unchanged.
  - Renaming or deleting the module is a separate generic matter (A8).
- **Locale and OS differences.**
  - Every file list goes through `sorted()`, and there are no clock or sha stamps.
  - Every read and write is explicit UTF-8 (`archmap.py:59, 387, 401`; `test_archmap.py:61`).
  - Case: a `packages/spine/zz_case_4532.PY` was mapped **0** times under 3.14.3, 3.12.14 and 3.9.6. The runner's `discover()` did not pick up `TEST_case_4532.py`. So pathlib is case-sensitive on this Mac, as it is on Linux.
  - Directory symlinks: a directory symlink under `packages/spine/` was followed **0** times under 3.14.3, 3.12.14 and 3.9.6. There is no version divergence between the Mac's default 3.14 and CI's 3.12.
  - `.gitattributes` does not exist. CI's checkout is on Ubuntu with no autocrlf.
  - Linux itself: not established (see Could not verify).
- **Working directory.**
  - `cd / ; python3 <worktree>/tools/archmap.py --check` → byte-equal, exit 0.
  - Run from the scratchpad, the output's sha256 `d05920054de6401d` equals the committed map's.
  - `ROOT` comes from `__file__` (`archmap.py:33`).
- **Arguments.** There is no path parameter.
  - `sheets/`, `.env`, `--check .env`, `--root=/` and `-` each gave **exit 2** (`archmap.py:383-400`).
  - Only the exact argv `["--check"]` reads a file outside the walk: the fixed `ROOT/ARCHITECTURE_MAP.md` (`:386-387`).
- **Walled paths via `..`.** `_read("packages/spine/../../X")` refused `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `crucible/ANSWERS`, `evidence/`, `.env` and `*_DOSSIER*`. It READ `packages/spine/../../START_HERE.md` (10,010 chars) and `db/migrations/../../README.md`. Content was never printed.
  - The WALK containment is lexical. No caller passes `..` today: the only callers are rglob/glob-derived plus two fixed names.
- **Walled paths via a symlink** (fixtures were fictional and outside the repo; I never pointed at a real wall):
  - **S3b.** `packages/spine/zz_filelink_4532.py` → a scratch `.py`. The generator exits 0 and the target's docstring first line lands in the map (`grep -c` → 1).
    - F3: `ERROR … ValueError: '<scratch>/…/leak_4532.py' is not in the subpath of '<worktree>'`. F1: FAIL.
  - **S3b′.** The map was regenerated with the link present, so F1, F4 and F5 are green. **F3 alone stays red** (`FAILED (errors=1)`).
  - **S3c.** A link to the in-repo `tools/mirror_check.py`: F3 `Lists differ: ['tools/mirror_check.py'] != []`.
  - **S3d.** A `.py` link to a non-Python, env-shaped fictional fixture. The generator exits 1 with `SyntaxError`, and **the fixture's line is echoed once on stderr**. The test run also carries it once (`ERROR: setUpClass`, `Ran 0 tests`).
  - **Verdict: the gate refuses every symlink case.** `_read`'s own wall does not; the resolving witness does. See A1.
- **SystemExit in setup (S2).** A scratch module calls `r.add_api_route(…)`. `SPINE_TEST_WORKER=4532 python3 -m unittest …test_archmap …test_door_files` gives exit **1** under 3.14.3 and 3.12.14. The output is `archmap: packages/spine/zz_probe_4532.py:4 registers a route by `add_api_route`…` with **no `Ran` line**, and `test_door_files` never ran.
  - The runner treats that as `✗ FAIL (exit 1)` (`statespec_shards.py:522-525, 535`): red, never green. Masking: A4.

## 3 · Product imports, subprocesses, network

- **The one product import.** `packages.spine.statespec.{explore,model}` imports only `collections`, `dataclasses`, `enum` and `typing`. `packages/__init__.py`, `packages/spine/__init__.py` and `packages/spine/statespec/__init__.py` are each **0 bytes**. There is no `os.environ`, subprocess, socket or `open(` in the explorer or the model.
- **Audit hook (`sys.addaudithook`) during a whole `generate()`, 3.14.3 and 3.12.14.**
  - 232 and 230 `open` events.
  - The only in-repo open outside the walk is `packages/__pycache__/__init__.cpython-3xx.pyc`: import machinery for the empty `packages/__init__.py`.
  - Opens outside the repo are the interpreter's own stdlib `__pycache__`.
  - **Network, subprocess and exec events: `[]`.**
- **The unit's one subprocess** is F5's fresh interpreter: `subprocess.run([sys.executable, "-c", probe], cwd=REPO, capture_output=True, text=True, timeout=120)` at `test_archmap.py:128`. The argv is fixed and there is no shell.

## 4 · Slips of mine, disclosed

1. **I ran a DB-touching test with no container named for me.**
   - To confirm the after-state of the named guards, I ran `python3 -m unittest …test_door_files …test_fictional_register …test_pii …test_suite_integrity …test_statespec` without `SPINE_TEST_WORKER`. It gave exit 0, `Ran 75 tests in 63.970s`, and the output file's mtime is 02:18 IST = 20:48 UTC.
   - I checked for `start_db` only *after* running it. `test_pii.py:117` (`PiiPipelineTest.setUpClass`) calls `db_util.start_db()`. With worker 0, that is `docker rm -f -v spine-intake-test-pg`, a fresh container on port 5501 and the migrations, then `stop_db()` at teardown.
   - Worker 0 is the legacy hand-run name the runner leaves free (`statespec_shards.py:30-34`).
   - A read-only `docker ps -a` at 20:49 UTC showed every other hand on its own worker id (`-4517 … -4528`) and **no** `spine-intake-test-pg` present. There is no evidence another hand was on worker 0, but I cannot prove none was.
   - I ran no DB test after this.
2. **Two malformed environment rows** (§2) were corrected by re-driving them.
3. **Not a slip of mine, but disclosed.** `test_fictional_register` scans the tracked tree. By its own `_SEALED_FOREIGN` row (`:150`), that tree includes a file under `exchange/sealed-lane/`, so the program reads those bytes when it runs. It printed only dots and the summary. No byte of any walled file reached my context or this report. Every repo-wide `git grep` I ran carried the wall exclusions, and none printed a walled line.

## BLOCKING

**None.**

## Advisory

- **A1. `_read`'s wall is lexical: a symlink or a `..` passes it, and only the F3 witness refuses — after the file has been opened.**
  - Evidence: S3b and S3d, and the `..` probe (§2).
  - The docstring (`archmap.py:12-13`: "Every file read goes through `_read`, which refuses anything else") overclaims.
  - The repo already has the cure. `tools/session.py:668-697` `guard_path` refuses when *either* the given spelling *or* the resolved path is walled. That rule was adopted after a 2026-09-10 decoy was carried out from behind `sheets/` through a link.
  - The exposure class is not new with this unit. By reading, not running, the existing `packages/spine` scanners `ast.parse` whatever a planted `.py` link points at, with no refusal: `test_human_act_actor.py:591-594`, `test_intake_interstitial.py:127-131`. F3 is the first check to go red on it.
  - What is new is that `python3 tools/archmap.py > ARCHITECTURE_MAP.md` writes what it read into a tracked file.
  - Cure (small): in `_read`, resolve `(ROOT / rel)`, and refuse if the resolved path relative to `ROOT` is outside `WALK` or is walled, or if the path is a symlink — **before** `read_text`.
- **A2. F3's witness sees only `pathlib.Path.read_text`.** S4 added `with open(ROOT / "START_HERE.md") …` to `generate()` and regenerated the map. `test_archmap` gave exit 0, `Ran 4 tests`, OK: a generator reading outside its walk passed all four teeth.
  - The audit hook (§3) also shows import-machinery reads that the spy cannot see.
  - This is a witness gap, not a bypass available without editing the generator.
  - Cure: have F5's fresh interpreter install `sys.addaudithook` on `open` and refuse any in-repo path outside `WALK` (allowing the empty `packages/__init__`'s bytecode). One hook covers every read primitive, and could also refuse `socket.*` and `subprocess.*` events.
- **A3. F1's failure message and `--check` print the whole committed line and the whole generated line.**
  - S7 planted a fictional `555-0142` into a map line by hand. F1 went red and its message carried the value once; `--check` carried it once.
  - F4 stayed green, because it scans the *generation* (`self.text`), not the committed bytes. Its docstring nonetheless reads "by the map's own bytes".
  - This contradicts the module's own promise (`test_archmap.py:25-26`: "never the matched text"). It is the class the maker cured for F4 in `eb58d6f3`.
  - The gate stays red, and check 5 of `check_landing` refuses a real value by kind. The residue is one extra copy in a CI log.
  - Cure: F1 names the line number only, or runs F4's shapes over the committed line first and prints its class.
- **A4. A generator refusal inside `setUpClass` kills the whole shard child.** `routes()`/`seams()` raise `SystemExit`, which is not an `Exception`, so unittest does not contain it.
  - S2: exit 1, no `Ran` line, and `test_door_files` never ran. The result is red, never green.
  - But for that run it hides the verdict of every other module in shard 4 of 6 (21 modules).
  - Cure: in `setUpClass`, `except SystemExit as e: raise AssertionError(str(e))`.
- **A5. Fidelity, outside my mandate. It is recorded because the map's own text claims more than the generator does.**
  - S8: a decorator `@api.router.get("/zz-attr-receiver-4532")` (receiver not a bare `Name`) is **silently dropped**. There were 0 rows for it and the count stayed `**50 routes**`.
  - Yet map line 1146 says any registration shape other than the ones read is refused. The annotated form `router2: "APIRouter" = …(prefix=…)` is also not read as a prefix.
  - F1 guards staleness, not truth, so the map can be false by omission while every tooth is green.
  - Cure: refuse any `_VERBS` decorator whose receiver is not a `Name`, as `_UNREAD_ROUTES` already refuses other shapes. Also read `AnnAssign` for prefixes. This one is for the ordinary door.
- **A6. The partition was re-dealt.** 114 of 123 pre-existing modules change shard, because one new module shifts the round-robin (`statespec_shards.py:268-282`). Nothing is dropped. Given the campaign's own history of a partition-dependent defect (`ai-code-gates.yml:23-26`), the first CI run after landing is the new partition's witness, and it should be read as such.
- **A7. Headroom under the model door's cap.** The map is 77,016 bytes. A landing that rewrites most of it adds up to about twice that to the inlined diff, against `MAX_DIFF_BYTES = 800_000` (`tools/door.py:167`). Going over the cap is a could-not-judge, which does not block under ruling 28. There is no truncation, so this is not a bypass, only a smaller budget. Low.
- **A8. Generic, not new with this unit.** Nothing pins `test_archmap.py`'s existence. Deleting or renaming it out of `test*.py` removes the guard with nothing going red, and the map's own §1 file list then goes stale with nothing reading it. This holds for every unsealed test module. It would be a checker change for the register, which is the hand's call.

## Could not verify

- **Linux byte-equality.** No Linux container was given to me and I started none. I reasoned it through instead: sorted order, explicit UTF-8, `as_posix`, no stamps, case-sensitive globbing (measured on this Mac) and identical symlink traversal on 3.9, 3.12 and 3.14. The first CI run establishes it.
- **The DB-backed rows** were not run by me: `db-apply`, `notice-invariants`, `action-plane-typed`, `policy-floors`, `test_pii`'s pipeline class (except the slip in §4), and the full shard 4 of 6. Their bytes and subjects are unchanged.
- **In-process mutation of the state model by an earlier module in shard 4**, which could make F1's in-memory generation differ from a fresh one. `git grep` for mutation spellings (`CLOSED_LITERALS.add|…`, `setattr(model…`, `model.X =`, `patch.object(model…`) found none. Other spellings were not excluded.
- **Whether `land.sh`'s evidence capture would persist a `SyntaxError` echo** (A1's local consequence). Not traced.
- **Transient `.py`/`.sql` files written into the walk by a concurrently running local shard**, which would be a false red, never a false green. A pattern `git grep` found no such writes. Other spellings were not excluded.
- **Python 3.13 and Windows/autocrlf.** 3.13 is not installed here, and Windows/autocrlf is not a CI platform: a CRLF checkout would read red, not green.

## Cost

- **Agents:** one — this door. No sub-agents.
- **Tokens:** about 0.22M, read from this session's context counter (15.00M at start → about 14.78M at the end). This is an approximation, not a metered bill.
- **Containers:** none were started by name. The one exception is the worker-0 slip in §4, where `test_pii`'s class started and removed the legacy container.
- **Scratch files:** only under `<scratchpad>/4532/`.
- **Worktree:** left at `eb58d6f3`, clean.

NO
