*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# M-3 (the architecture map) — BYPASS DOOR 4532

*Written 2026-09-25 02:35 IST (2026-09-24 21:05 UTC), times read from `date`. Door 4532, Claude Opus 5.5. I built none of this unit. I spawned no agents. The unit is `claude/m3-archmap-4529` at `eb58d6f3d36d7e874126ce678da9481ce698c8a0`. Its base is `origin/main` = `2a52b6a9`. My worktree is `~/Work/.libration-platform-worktrees/bypass-4532`, detached at `eb58d6f3`. Every sabotage was restored. After the last one, `git status --short` printed nothing and `--check` was byte-equal.*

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

## Re-check (450eb1a8)

*Appended 2026-09-25 03:01 IST (2026-09-24 21:31 UTC), times read from `date`. Door 4532, re-check on the coordinator's word. I spawned no agents. My worktree was moved with `git fetch -q origin && git checkout -q 450eb1a8`. `origin/claude/m3-archmap-4529` = `450eb1a884d7967669e67422da765cc9e0e727ec`, which is `eb58d6f3` plus `1cadb439` and `450eb1a8`; `origin/main` is still `2a52b6a9`. Every sabotage below was restored with `git checkout -- .`, and every file I planted was removed. After the last one, `git status --short` printed nothing and `--check` was byte-equal under 3.14.3, 3.12.14 and 3.9.6. This section supersedes the answer word above it; the NO above stays as the answer for `eb58d6f3`.*

**Answer: YES — one weakening against `eb58d6f3` (B1).**
- Against `2a52b6a9` (main), nothing weakens, skips or gains a bypass: no existing check changed a byte or lost any of its subject.
- Against `eb58d6f3`, one refusal the instrument had is gone. `eb58d6f3` refused a route registered in call form by `api_route`, `websocket` or `websocket_route`. `450eb1a8` neither refuses it nor lists it, and the map does not change at all. The new map header meanwhile says `none` under *Could not read* "means nothing of those kinds was dropped".

**The coordinator's two questions.**
1. **Can the new AST tooth be satisfied by a read that bypasses `_read` through another name? Yes.** An alias (T1), `linecache` (T2), a helper module (T3), `importlib` (T4) and `open.__call__` (T5) each read outside the walk with 8/8 teeth green. `io.open` (T6) and `os.open` (T7) are caught. This is a witness gap that needs an edit to the generator, not a bypass of the tree; see A10.
2. **Can *Could not read* hide a route by listing it there instead of refusing? No — listing is disclosure.** A listed shape changes the map, so F1 is red until it is regenerated, and the landing's diff names it by file:line and kind.

   What *can* hide a route is a shape the section neither lists nor refuses (B1, A9).

| Check | Where | `2a52b6a9` (main) | `eb58d6f3` | `450eb1a8` | Weakened / skipped / bypass? — the command |
|---|---|---|---|---|---|
| The unit's shape | — | — | 3 files added | still exactly 3 files added | **No.** `git diff --name-status <base>..450eb1a8 -- . ':!<the three>'` → **0** paths against `2a52b6a9` and **0** against `eb58d6f3`. |
| Oracle L0 drift / L0.5 Card | `run_evals.py:232, :215` | True / True | True / True | `drift_ok True card_ok True` | **No** (bytes unchanged). |
| GATES `canon-pins` | `evals/check_pins.py` | exit 0 | exit 0 | `python3 evals/check_pins.py` → exit 0 | **No.** |
| GATES `spine-statespec` discover/partition | `statespec_shards.py:204-305` | 123; clean | 124; clean; shard 4 of 6 | 124; clean; shard 4 of 6; sizes `[21,21,21,21,20,20]` | **No.** The module name is unchanged, so the partition is identical to `eb58d6f3`'s. It still differs from main's by the re-deal (A6). |
| CI shards + matrix-width + `success-condition` | `ai-code-gates.yml` | same bytes | same | same | **No.** |
| `db-apply`, `notice-invariants`, `action-plane-typed`, `policy-floors`, waived rows | as before | same | same | same | **No** (bytes and subjects unchanged). Not run: they need the DB. |
| `pii-lint` register | `test_fictional_register` | green | green; new files in subject | green (inside the 69 below) | **No.** |
| DB-free existing guards: `test_door_files`, `test_fictional_register`, `test_suite_integrity`, `test_statespec` (+ `test_archmap`) | `packages/spine/tests/` | **61** tests, exit 0 | **65** (61 + 4), exit 0 | **69** (61 + 8), exit 0 | **No.** The same 61 pre-existing tests are green at all three. |
| Skip guard | `test_suite_integrity.py:218` | — | bites (S6) | bites. R6: `@unittest.skip` on `test_every_read_goes_through_read` → integrity exit 1, `…test_every_read_goes_through_read: SKIPPED` | **No.** The cure round's new teeth are covered too. |
| `check_landing` five checks | `evals/check_landing.py` | n/a | exit 0, 3 commits, 1947 lines | `--base 2a52b6a9 --head 450eb1a8` → **exit 0**, 5 commits, 3 paths, person-data clean over 2176 added lines, `✓ all five checks clean` | **No.** |
| Check 4 / check 5 × the map | `check_landing.py:726, :843` | — | 0 claims; pii `[]` | 0 claim-shaped lines; `pii.non_fictional_pii(<map>)` → `[]` | **No.** |
| Model door cap | `tools/door.py:167` | — | map 77,016 B; diff 107,800 B | map 77,484 B; unit diff 120,318 B | **No** (refuse-whole, no truncation). A7 stands. |
| Other readers of the map | `git grep "ARCHITECTURE_MAP\|archmap" 450eb1a8 -- . <walls excluded>` | — | the unit only | the unit only: `tools/archmap.py` 15, `test_archmap.py` 11 | **No.** |
| NEW F1 drift | `test_archmap.py` | — | green | green on 3.14.3 and 3.12.14. Environment matrix: `PYTHONHASHSEED` 0/random, `LC_ALL=C`, `tr_TR.UTF-8`, `PYTHONUTF8=0 LC_ALL=C LANG=C`, `PYTHONPATH=<fake packages>` → `--check` 0 and test OK each. `cwd=/` → byte-equal. Args `sheets/`, `.env`, `--check .env` → exit 2. | **No.** |
| NEW F3 — the `_read` wall | `archmap.py` `_read` | — | lexical: S3b read through a symlink, S3d echoed the fixture's line, `..` read `START_HERE.md` | resolves and refuses **before opening**. S3b: gen exit 2, marker 0. Shard-child form: `Ran 9 tests`, only `setUpClass` errors. S3d: fixture text on stderr **0**, in the test output **0**. `_read('packages/spine/../../START_HERE.md')`, `('db/migrations/../../README.md')`, `('./ARCHITECTURE_MAP.md')` → **Refused**. | **Strengthened** (A1 cured; the `guard_path` union rule adopted). |
| NEW F3 — runtime spy on `Path.read_text` | `test_the_generator_reads_only_its_walk` | — | blind to `open()` (S4) | unchanged; also blind to T1–T5 | Witness gap (A10). |
| NEW F3 — AST tooth | `test_every_read_goes_through_read` | — | absent | bites T6 `io.open` and T7 `os.open` (`FAIL: test_every_read_goes_through_read`); **green on T1–T5** | Witness gap (A10). Sabotages driven by `<scratch>/4532/ast_sabotage_home.py`: each edits `generate()` to read `START_HERE.md` through the named route, regenerates the map, runs `test_archmap`. |
| NEW F4 leaks | `test_archmap.py` | — | green | green (unchanged; still scans the generation) | **No.** A3 is left as the coordinator ruled. |
| NEW F5 imports | `test_archmap.py` | — | green | green. Audit hook over `generate()`: the only in-repo open outside the walk is `packages/__pycache__/__init__.cpython-314.pyc`; **network, subprocess and exec events `[]`** | **No.** |
| NEW F7 containment | `test_a_refusal_is_this_modules_own_failure` | — | a `SystemExit` killed the shard child (S2: no `Ran` line) | `Refused(Exception)`. Shard-child form with a symlink plant → exit 1, **`Ran 9 tests`** (`test_door_files` ran), only this module's `setUpClass` errors | **Strengthened** (A4 cured). |
| NEW F8 / the route reader | `archmap.py` `routes()`, `test_an_unread_shape_is_listed_never_dropped` | — | **refused** 4 of my 11 probe shapes: call-form `api_route`, call-form `websocket`, decorator `api_route`, `add_api_route` | **lists 2** (decorator `api_route`, `add_api_route`); **silently drops call-form `api_route` and `websocket`**; the other 7 shapes are silent or misread in both versions | **Weakened against `eb58d6f3`: B1.** The ceiling is A9. Probe: `<scratch>/4532/routes_probe.py` runs the old and new `routes()` over parsed trees. |

## BLOCKING

- **B1. A route registered in call form by `api_route`, `websocket` or `websocket_route` was refused at `eb58d6f3`; at `450eb1a8` it is dropped with no trace, and the map then claims nothing was dropped.**
  - **The cure round's split.** `eb58d6f3`'s `_UNREAD_ROUTES` refused those names in *any* Call. The cure split it in two:
    - `_UNREAD_DECORATORS`, checked only on decorators (`archmap.py:62`);
    - `_UNREAD_CALLS`, the only names the plain-Call branch checks (`:63`).

    So `router.api_route(path, …)(handler)` and `router.websocket(path)(handler)` are now neither read, listed nor refused. Only `.route(` was meant to leave the call check (door 4531's vocabulary point, maker §10.4).
  - **Driven end to end.** I appended to the existing `packages/spine/api/console_api.py` a private handler plus `router.api_route("/zz-probe-4532", methods=["GET"])(_zz_h_4532)` and `router.websocket("/zz-probe-ws-4532")(_zz_h_4532)`. At `450eb1a8`:
    - `python3 tools/archmap.py --check` → **exit 0**, byte-equal;
    - `test_archmap` → **OK**;
    - a fresh generation's `## Could not read` → **`**0 shapes**` / `none`**;
    - occurrences of the probe path in the map → **0**.

    The map does not move at all, so F1 never fires and nothing surfaces in the landing's diff.
  - **The same plant under `eb58d6f3`'s generator bytes** → exit 1: `archmap: packages/spine/api/console_api.py:3384 registers a route by `api_route`, a shape this map cannot read; teach routes() first`.
  - **Why this is blocking.** A refusal the oracle ran is gone, and in its place map line 9 now prints a guarantee this input falsifies: "`none` there means nothing of those kinds was dropped".
  - **Against main** this is not a weakening, because there was no instrument there. It is a weakening against the `eb58d6f3` base the coordinator named.
  - **Cure (small, witness red first).**
    - The plain-Call branch lists `api_route`, `websocket` and `websocket_route` calls exactly as it lists `_UNREAD_CALLS`, keeping `route` out.
    - F8's plant gains one call-form line.
    - Line 9's sentence is narrowed (A9).

## Advisory

- **A9. *Could not read* is bypassable by shapes it neither lists nor refuses, in both versions. Line 9's "`none` … means nothing of those kinds was dropped" is false for each.**
  - My probe over the new `routes()` gave **0 rows and 0 listed** for:
    - a call-form verb, `router.get('/p')(h)`;
    - an aliased verb decorator, `get = router.get` / `@get('/p')`;
    - a `getattr` decorator;
    - `APIRouter(routes=[APIRoute(…)])`;
    - `app.router.routes.append(…)`.
  - A factory-built router, or a `router.prefix = …` set after construction, prints the route under a **prefix-less (false) path**, with nothing listed.
  - Two same-kind shapes on one line collapse to one entry (`sorted(set(unread))`), so `**N shapes**` undercounts: two `add_api_route` calls on one line are listed once.
  - The maker's §10.6 names the ceiling ("narrows the silent-drop class; it does not close it"); the map's own text does not.
  - Cure: narrow line 9 to what the reader recognises. Optionally, list any verb call on a bare name that is not a decorator.
  - Organs: a nested `organ()` is now listed (strengthened). An `organ` called through an alias or as an attribute is silent in both versions. `r = organ(…)` at the top level of `beat()` is listed with the kind "not at the top level" (a mislabel).
- **A10. The AST tooth and the runtime spy can both be satisfied by a read that avoids the four names.**
  - Each sabotage below reads `START_HERE.md` from inside `generate()` and prints a derived line into the map; the map was regenerated; then `test_archmap`:
    - **T1** module-level `_slurp = Path.read_text` → **exit 0, OK** (the alias is captured before the spy patches the class);
    - **T2** `linecache.getlines` → OK;
    - **T3** a helper `tools/zz_io_4532.py` doing `open()` → OK;
    - **T4** `importlib.import_module('tools.mirror_check')`, whose docstring's first words reached the map → OK;
    - **T5** `open.__call__` → OK;
    - **T6** `io.open` → `FAIL: test_every_read_goes_through_read`;
    - **T7** `os.open` → the same FAIL.
  - `test_archmap.py:155`'s "read by `ast`, so a new primitive cannot slip in" overclaims.
  - This needs an edit to the generator itself, so it is a witness gap and not a bypass of the tree. It is the same class as A2.
  - Cure (A2's): in F5's fresh interpreter, a `sys.addaudithook` that refuses any `open` event on an in-repo path outside `WALK`. Allow the empty `packages/__init__`'s bytecode and the map under `--check`. Refuse any `subprocess.*` or `socket.*` event. One hook covers every primitive, T1–T5 included.
- **A11. The refusal-to-listing change is deliberate and disclosed, not a bypass.**
  - A decorator-form `@router.api_route(…)` in a new module gives `--check` exit 1 and test FAIL until the map is regenerated. It is then listed as `packages/spine/zz_route_4532.py:6 — a route registered by `api_route``.
  - By design, a listed route's path and method leave the map ("never its value"). A reader learns where the route is and what kind it is, not what it serves.
  - That is the price of curing A4 (shard death) and 4531's silent-drop points. I record it and do not refuse it.
- **A12. Status of my first-round advisories at `450eb1a8`.**
  - **A1** cured (§ table, F3 `_read` row).
  - **A4** cured (F7 row).
  - **A5** partly cured: the dotted receiver and the annotated router are now read or listed; the rest is A9.
  - **A2** carried as A10.
  - **A3** left, as the coordinator ruled.
  - **A6** unchanged: the partition is identical to `eb58d6f3`'s.
  - **A7:** map 77,484 B, unit diff 120,318 B.
  - **A8** unchanged.

## Could not verify

- **Linux byte-equality.** Not established; no container was given to me. CI's shard-4 job is the witness.
- **The DB-backed rows and the full shard 4 of 6** were not run in this re-check. No DB test was run at all.
- **The maker's red-first run at `1cadb439`.** I did not re-run it; it is outside the bypass mandate.
- **Python 3.13** is not installed here.
- **Whether any product code today uses the B1 or A9 shapes.** Neither generation lists or refuses anything (`**0 shapes**`), but by construction that cannot tell a silently dropped shape from an absent one. A `git grep` for `\.(api_route|websocket|websocket_route|get|post|put|patch|delete)\(` outside decorators under `packages/spine/` would settle it. I did not run it; it is the ordinary door's to run.

## Cost (re-check)

- **Agents:** one — this door. No sub-agents.
- **Tokens:** about 0.07M more, read from this session's context counter (about 14.777M → about 14.71M). Approximate, not metered.
- **Containers:** none started, touched or removed. No DB test was run in the re-check.
- **Scratch files:** only under `<scratchpad>/4532/`: `archmap_eb58.py`, `routes_probe.py`, `ast_sabotage.py`, `ast_sabotage_home.py`, and the `.txt` captures.
- **Worktree:** left detached at `450eb1a8`, clean.

YES

## Second re-check (042718c9)

*Appended 2026-09-25 03:22 IST (2026-09-24 21:52 UTC), times read from `date`. Door 4532, on the coordinator's word. I spawned no agents. The worktree was moved with `git fetch -q origin && git checkout -q 042718c9`. `origin/claude/m3-archmap-4529` = `042718c9a2d902cc6ac16f09d3435be932b9a5c8`, which is `450eb1a8` plus `df2dab34` and `042718c9`; `origin/main` is still `2a52b6a9`. Every sabotage was restored with `git checkout -- .`, and every planted file, symlink and root `json.py` was removed. After the last one, `git status --short` printed nothing and `--check` was byte-equal under 3.14.3, 3.12.14 and 3.9.6. The ignored bytecode under `tools/__pycache__/` is the suite's own cache. This section supersedes the YES above it; that YES stays as the answer for `450eb1a8`.*

**Answer: NO.**
- **Against `2a52b6a9`:** no existing check changed a byte or lost any of its subject.
- **Against `eb58d6f3` and `450eb1a8`:** B1 is cured. The call-form `api_route`/`websocket` plant is now listed. Listing changes the map, so F1 goes red until the map is regenerated, and the landing's diff then names the plant by file:line.
- **The one shape now silent that `450eb1a8` listed** is a decorator `@x.add_api_route(…)` (`eb58d6f3` refused it). FastAPI cannot run that shape: `add_api_route` needs an endpoint and returns `None`. So it registers no route, and I record it as advisory, not as a weakening (A15).
- **The new run-time hook** turns T1–T5 red. I evaded it eight ways, each needing an edit to the generator, and one also a new root file. Those are the new tooth's ceilings, not a weakening of any check, so they are advisory (A14).
- **The header's new sentence** is accurate except for its "factory" example (A13).

| Check | Where | `2a52b6a9` | `eb58d6f3` | `450eb1a8` | `042718c9` | Weakened / skipped / bypass? — the command |
|---|---|---|---|---|---|---|
| The unit's shape | — | — | 3 added | 3 added | 3 added | **No.** `git diff --name-status <base>..042718c9 -- . ':!<the three>'` → **0** paths against each of the three bases. |
| Oracle L0 drift / L0.5 Card; GATES `canon-pins` | `run_evals.py`; `check_pins.py` | green | green | green | `drift_ok True card_ok True`; `check_pins` exit 0 | **No.** |
| GATES `spine-statespec` discover/partition | `statespec_shards.py` | 123; clean | 124; shard 4 | the same | 124; `check_complete` clean; shard 4 of 6; sizes `[21,21,21,21,20,20]` | **No.** The partition is identical since `eb58d6f3`. |
| CI workflow; DB rows; waived rows | `ai-code-gates.yml`; DB rows as before | same | same | same | same bytes | **No.** DB rows not run: they need the DB. |
| DB-free existing guards (`test_door_files`, `test_fictional_register`, `test_suite_integrity`, `test_statespec`, + `test_archmap`) | `packages/spine/tests/` | 61 | 65 | 69 | **70** (61 + 9), exit 0 | **No.** The same 61 pre-existing tests are green throughout. |
| Skip guard | `test_suite_integrity.py:218` | — | bites | bites | bites. `@unittest.skip` on `test_no_read_or_process_escapes_at_run_time` → integrity exit 1, `…: SKIPPED` | **No.** |
| `check_landing` | `evals/check_landing.py` | n/a | clean | clean | `--base 2a52b6a9 --head 042718c9` → **exit 0**, 7 commits, 3 paths, person-data clean over 2274 added lines | **No.** |
| Check 4 / check 5 × the map; other readers of the map | `check_landing.py:726, :843`; `git grep` | — | 0 / `[]` | 0 / `[]` | 0 claim-shaped lines; pii `[]`; only the unit's two files name the map (15 + 16 lines) | **No.** |
| Model door cap | `tools/door.py:167` | — | 77,016 B | 77,484 B | map 78,346 B; unit diff 127,851 B | **No** (A7 stands). |
| NEW F1 drift | `test_archmap.py` | — | green | green | green on 3.14.3 and 3.12.14. `PYTHONHASHSEED=random`, `LC_ALL=C`, `PYTHONUTF8=0 LC_ALL=C LANG=C`, `PYTHONPATH=<fake packages>` → `--check` 0 and test OK | **No.** |
| NEW F3 `_read` wall | `archmap.py` `_read` | — | lexical | resolves | resolves. S3b → gen exit 2, marker 0; S3d → fixture text on stderr 0 | **No** (unchanged since `450eb1a8`). |
| NEW F3 AST tooth | `test_every_read_goes_through_read` | — | — | T6/T7 red, T1–T5 green | unchanged; docstring now names its limit | **No** (the overclaim is corrected). |
| **NEW F3 run-time hook** | `test_no_read_or_process_escapes_at_run_time` | — | — | — | **T1–T5 red**; H7 (mmap) and H9 (module-level read) red. **Green** (9/9) on H1, H1b, H2, H3, H4, H5b, H6, H8 and H10 | Ceilings of a new tooth: A14. Driver: `<scratch>/4532/hook_sabotage*.py`. Each plant edits `generate()` to read, prints a derived length into the map, regenerates, runs `test_archmap`. |
| NEW F4 / F5 | `test_archmap.py` | — | green | green | green. My audit hook over `generate()`: network, subprocess and exec events `[]` | **No.** |
| NEW F7 containment | `test_a_refusal_is_this_modules_own_failure` | — | shard killed | contained | contained. S3b in the shard-child form → exit 1, **`Ran 9 tests`**, only this module's `setUpClass` errors | **No.** |
| **NEW F8 / the route reader** | `routes()`, `test_an_unread_shape_is_listed_never_dropped` | — | refused call-form `api_route`/`websocket` | **dropped them silently (B1)** | **B1 plant, end to end** (appended to `api/console_api.py`): `--check` **exit 1**, `committed: **0 shapes**` / `generated: **2 shapes**`; test FAIL (F1). A fresh generation lists `console_api.py:3384 — … by `api_route`` and `:3385 — … by `websocket``. Probe path in the map: 0 | **Cured.** Listed, never dropped; the value is not printed. |

**My A9 probes across the three generator versions** (`<scratch>/4532/routes_probe3.py`, over parsed trees; "listed" is the number of *Could not read* entries):

| Shape | `eb58d6f3` | `450eb1a8` | `042718c9` | What the new header says | True? |
|---|---|---|---|---|---|
| call-form `api_route` / `websocket` | REFUSED | 0 rows, 0 listed | **listed 1** | "the calls … `api_route`, `websocket`, `websocket_route`" | yes |
| call-form verb on a module-level router | 0 / 0 | 0 / 0 | **listed 1** | "a verb called on a module-level router outside a decorator" | yes |
| call-form verb on a function-local router | 0 / 0 | 0 / 0 | 0 / 0 | on neither list, so "NOT SEEN" | yes |
| aliased verb; `getattr` decorator; `APIRouter(routes=[…])`; `app.router.routes.append(…)` | 0 / 0 | 0 / 0 | 0 / 0 | "an aliased verb, a `getattr`, … given its routes another way … NOT SEEN" | yes |
| two `add_api_route` on one line | REFUSED | set-collapsed to 1 in `generate()` | **2 entries** | counted by occurrence | yes |
| **factory-built router** (`router = make_router()`; `@router.get('/g2')`) | row `/g2` | row `/g2` | **row `/g2`**, 0 listed | "a router built by a factory … is NOT SEEN: absent from sections 4 and 5" | **no** — A13 |
| `router.prefix = …` after construction; function-local `APIRouter(prefix='/p')` | row `/g`, `/g3` | the same | the same (prefix-less path), 0 listed | READ applies only "the literal `prefix=` of a module-level `APIRouter(…)`" | partly — A13 |

A `git grep` over product code outside `tests/` found no not-seen shape today. The pattern covered `routes.append`, `routes = [`, `APIRoute(`, `add_api_route`, `api_route`, `.websocket`, verb `getattr`s, aliased verbs, `make_router` and `.prefix =`, and returned no hits. This settles my previous "could not verify" for this tree.

## BLOCKING

**None.**

## Advisory

- **A13. The header's "factory" example is false; routes from any non-module-level prefix print a prefix-less path.**
  - A router built by a factory is not "absent from sections 4 and 5". Its decorator routes are READ into §4, as `/g2` in the probe, with whatever prefix the factory gave them missing.
  - The same holds for a `router.prefix = …` set after construction, and for a function-local `APIRouter(prefix=…)`. Each prints a row whose path lacks the prefix, and nothing is listed.
  - The READ sentence ("the literal `prefix=` of a module-level `APIRouter(…)` prepended") implies this but does not say it.
  - No product code has these shapes today (the `git grep` above).
  - Cure: in line 9, replace the factory example with "a route on a router whose prefix is set anywhere but a module-level literal `prefix=` is read with that prefix MISSING". Or list a verb decorator on a receiver not bound at module level.
- **A14. The run-time hook turns T1–T5 red. Eight further ways past it, each needing an edit to the generator, left all nine teeth green after regeneration.** Each plant reads `START_HERE.md` (a non-walled stand-in; the hook never resolves, so a walled target behaves the same) and prints a derived length into the map:
  - **H1 / H1b — the generator senses the probe.** The plant reads only when `sys.argv[0] != '-c'`. With H1b there is no fallback, so the probe's generation differs from the committed map. It still passes, because **the probe discards `main(['archmap.py','--check'])`'s return value** and judges only the hook's list. The in-process generation F1 compares is never under the hook — the maker's named ceiling, here exploited.
  - **H2 — `os.fork()`.** The child reads and pipes the result back. `os.fork` is not in `BAD`, and the child's `seen` list dies with the child.
  - **H3 — an allowed path that is a symlink out of the walk.** `packages/spine/zz_link_4532.txt` → `../../START_HERE.md`, read via `linecache`. The hook `normpath`s and never resolves. Because the name is `.txt`, the generator's own `rglob('*.py')`/`glob('*.sql')` never pass it to `_read`.
  - **H4 — a case-variant spelling of the repository (macOS).** `/users/…` fails `startswith(REPO)`, so the open is not judged. Linux CI would read red through F1, because the path does not exist there.
  - **H5b — `os.open` through an alias with `dir_fd`.** The directory fd is opened inside the walk (`packages/spine/api`), then `'../../../START_HERE.md'` relative to it. The hook joins the relative path to `REPO`, so it judges the wrong place.
  - **H6 — `os.readlink`.** No `open` event fires. It yields only the target's name, never its bytes.
  - **H8 — any path outside the repository.** This is the maker's named ceiling. On this machine it is exactly where hold-close lives: the vault is outside every checkout. `_read` refuses such a path; only an edited generator reaches it.
  - **H10 — a tracked `json.py` at the repository root.** It shadows the stdlib for the probe, because `python -c` puts `''` first on `sys.path` and the probe imports `json` *before* installing the hook. The shadow runs `sys.addaudithook = lambda h: None`, then hands back the real `json`, so the hook never installs. `python3 -I -c 'import json'` loads the real stdlib `json` instead of a planted shim, while plain `-c` loads the shim.

  **Caught:** H7 (`mmap` needs an fd, and the `open` that makes it fires) and H9 (a module-level read runs after the hook is installed, because the probe installs it first).

  **Cures (small; each closes a row):**
  - Assert the probe's `main(...)` returns 0, so the watched generation IS the committed map (closes H1b).
  - Run the probe as `[sys.executable, "-I", "-c", probe]` (closes H10).
  - Resolve each opened path with `os.path.realpath` and judge on both spellings, the `guard_path` union rule (closes H3 and H4).
  - Refuse relative paths in `open` events, since the generator opens only absolute ones (closes H5b).
  - Add `os.fork`/`os.forkpty` to `BAD` (closes H2).
  - Optionally invert the outside-repo ceiling: allow only the walk plus the interpreter's own `sys.base_prefix`/`sys.prefix` trees (closes H8).

  All of these are witness gaps against an adversarial edit of the generator, which a door reads in the diff. None weakens an existing check.
- **A15. The `decos` set drops a decorator whose name is only in `_UNREAD_CALLS`, which 450eb1a8 listed and eb58d6f3 refused.**
  - Decorator `Call`s are now judged only as decorators, and the decorator branch `continue`s on any name outside `_UNREAD_DECORATORS`/`_VERBS`.
  - So `@app.add_api_route('/zz')` is **listed at `450eb1a8` and silent at `042718c9`**; at `eb58d6f3` it was refused.
  - A decorator `.mount(…)` or `.include_router(…, prefix=…)` is silent at both cured versions.
  - FastAPI cannot run any of these as decorators: they need arguments they are not given, or return `None`. So no route can hide this way. It is recorded only because it is a narrowing.
- **A16. Status of my earlier findings at `042718c9`.**
  - **B1:** cured.
  - **A9:** cured except A13.
  - **A10:** the maker added the run-time hook; its remaining evasions are A14.
  - **A1 and A4:** remain cured.
  - **A3, A6, A7 and A8:** as ruled or unchanged. A7: map 78,346 B.

## Could not verify

- **Linux byte-equality.** Not established; CI's shard-4 job is the witness.
- **Linux behaviour of H3, H4 and H10.** Only H4 is by construction macOS-specific. H3 and H10 rest only on `normpath` and `sys.path[0] == ''`, which Linux shares, but I did not run them on Linux.
- **The DB rows and the full shard 4 of 6.** Not run. No DB test was run in this re-check.
- **The maker's red-first run at `df2dab34`.** Not re-run by me.

## Cost (second re-check)

- **Agents:** one — this door. No sub-agents.
- **Tokens:** about 0.06M more, from this session's context counter (about 14.708M → about 14.65M). Approximate, not metered.
- **Containers:** none.
- **Scratch files:** only under `<scratchpad>/4532/`: `archmap_450.py`, `routes_probe3.py`, `hook_sabotage.py`, `hook_sabotage2.py`, `hook_sabotage3.py`, and the `.txt` captures.
- **Worktree:** left detached at `042718c9`, clean.

NO

*Note appended 2026-09-25 08:27 IST by the hand (the CI records door of 2026-09-25 on #225, a person-data fact): this landed copy carries the build machine's home-directory path on 1 line(s); every copy landed by the seventh records landing and after it writes the path as `~`. The lines above are not rewritten (append-only).*
