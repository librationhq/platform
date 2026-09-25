*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# M-3 — the architecture map generated from the tree — MAKER 4529

*Written 2026-09-25 02:08 IST (2026-09-24 20:38 UTC, read from `date -u`). Maker 4529, Claude Opus 5.5. I spawned no agents. I did not door this work.*

## 0 · The answer in five lines

- **Pushed branch:** `claude/m3-archmap-4529` at **`eb58d6f3d36d7e874126ce678da9481ce698c8a0`**. It has three commits on `origin/main` = `2a52b6a9`, which had not moved when I fetched.
- **Three files added, nothing else changed:** `tools/archmap.py`, `packages/spine/tests/test_archmap.py`, `ARCHITECTURE_MAP.md`.
- **Red first, then green.** At `ca81aaf6` there was no committed map, so the drift test failed on "file missing". At `02e5664c` the map was committed and the test passed. `python3 tools/archmap.py --check` confirms the committed map is byte-equal to regeneration under Python 3.14.3, 3.12.14 and 3.9.6 on this Mac.
- **`check_landing` is green** (exit 0, "all five checks clean").
- **Not done:** I did not run the full shard 4/6, because it builds a shared database container that the brief did not give me (§6). I did not write the register entry into the tree; the draft is in §8. Linux byte-equality is not established here; CI will establish it.

## 1 · Failure modes, enumerated before the code (doctrine §4)

| # | How it fails | Mitigation in the generator | Witness |
|---|---|---|---|
| F1 | The map goes stale: the tree moves and the committed file does not | — | `test_the_committed_map_is_the_tree`: regenerates in memory, demands byte equality and names the first differing line |
| F2 | Output is nondeterministic (dict/set/filesystem order, a clock, locale, Mac vs Linux) | `sorted()` on every file list and set; Path.`as_posix()`; `\n` joins; UTF-8 bytes on stdout; no clock, no sha | F1's test across machines (CI regenerates on Linux / 3.12). Checked locally with PYTHONHASHSEED 0/1/12345 and `LC_ALL=C` |
| F3 | The generator reads a walled path | Every read goes through `_read`, which refuses anything outside `WALK = ("packages/spine", "db/migrations")` and any `DOSSIER`, `.env`, `sheets/`, `exchange/{founder,sealed}-lane/`, `crucible/ANSWERS` or `evidence/` path | `test_the_generator_reads_only_its_walk`: spies on `Path.read_text` during a whole generation, asserts `WALK`, and asserts `_read` refuses 9 walled paths |
| F4 | A private symbol, a person-shaped value, an absolute path or a generation stamp leaks into the map | Only public symbols are listed; paths are printed relative | `test_the_map_leaks_no_private_symbol_person_shape_path_or_stamp`. Its failure message gives the line number and the kind of leak, never the matched text |
| F5 | Importing the source has side effects: `api/app.py` pulls in psycopg and FastAPI, and mounts the SPA only when a console build is on disk | Source is read by `ast`. The one import is the stdlib-only statespec explorer | `test_only_the_explorer_is_imported`: a fresh interpreter must end with exactly the five `packages.*` modules of the explorer, and no psycopg, fastapi, starlette or pydantic |
| F6 | The explorer is too slow to run inside a test | — | Measured, not tested: `explore()` takes 0.42–0.52 s at its defaults; a whole `generate()` takes 0.67–0.78 s (§5) |

## 2 · Files changed (at `eb58d6f3`)

| File | Lines | sha256 (16 hex) |
|---|---:|---|
| `tools/archmap.py` | 406 | `59b7d020938f21c8` |
| `packages/spine/tests/test_archmap.py` | 137 | `a401c8beb3da963c` |
| `ARCHITECTURE_MAP.md` | 1404 | `d05920054de6401d` |

`git diff --stat origin/main..HEAD` → `3 files changed, 1947 insertions(+)`

Commits:
- `ca81aaf6` — the generator and the test, with no map (red by design)
- `02e5664c` — the generated map (green)
- `eb58d6f3` — a failure-message fix, driven by sabotage S5. `assertIsNone(match)` printed the matched text, so a leak would have been repeated into the CI log. It is now `assertFalse(bool(...))`. This is a new commit, not an amend.

All three carry:
`Landing-Basis: unattended · rulings 64 89 · exchange/RULINGS_2026-09-24.md at c96283f3`
followed by the `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and `Claude-Session:` trailers.

The basis line is my reading. Ruling 64 is the instrument grant, ruling 89 the lighter process, and `c96283f3` is an ancestor of `origin/main` that holds both rulings. The hand sets the final basis at landing.

## 3 · Commands and their result lines, verbatim

```
$ git -C ".../Libration AI Platform" fetch origin; git rev-parse origin/main
2a52b6a9ca79782c3c930cbc2278f7b4e81d6197

$ git -C ".../Libration AI Platform" worktree add -b claude/m3-archmap-4529 ~/Work/.libration-platform-worktrees/m3-4529 origin/main
HEAD is now at 2a52b6a9 exchange: docket — door 4522's account (R-1 SAFE); U11i dispatched (4523)

# RED — the bytes of ca81aaf6, no ARCHITECTURE_MAP.md (ls: ARCHITECTURE_MAP.md: No such file or directory)
$ python3 -m unittest packages.spine.tests.test_archmap -v
F1: the committed bytes ARE a fresh regeneration, or RED. ... FAIL
F3: every file read during a generation is inside the walk, and ... ok
F4, by the map's own bytes. ... ok
AssertionError: False is not true : ARCHITECTURE_MAP.md is missing. regenerate: python3 tools/archmap.py > ARCHITECTURE_MAP.md
Ran 4 tests in 2.421s
FAILED (failures=1)
# the same, re-run after committing ca81aaf6:
Ran 4 tests in 2.360s
FAILED (failures=1)

# GREEN — 02e5664c
$ python3 tools/archmap.py > ARCHITECTURE_MAP.md; python3 tools/archmap.py --check
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
$ /opt/homebrew/bin/python3.12 tools/archmap.py --check        # Python 3.12.14
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
$ for s in 0 1 12345; do PYTHONHASHSEED=$s LC_ALL=C LANG=C python3 tools/archmap.py --check; done
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration   (×3)
$ env -i PATH=/usr/bin:/bin /usr/bin/python3 tools/archmap.py --check   # Python 3.9.6
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
$ python3 -m unittest packages.spine.tests.test_archmap
Ran 4 tests in 2.338s
OK
$ /opt/homebrew/bin/python3.12 -m unittest packages.spine.tests.test_archmap
Ran 4 tests in 2.006s
OK

# HEAD eb58d6f3
$ python3 tools/archmap.py --check
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
$ SPINE_TEST_WORKER=4 python3 -m unittest packages.spine.tests.test_archmap      # the runner's child command form, my module
Ran 4 tests in 2.519s
OK
exit 0
$ SPINE_TEST_WORKER=4 /opt/homebrew/bin/python3.12 -m unittest packages.spine.tests.test_archmap packages.spine.tests.test_door_files
Ran 13 tests in 2.079s
OK
exit 0

# THE SWEEP — the runner's own discover/partition/check_complete, loaded by path, at CI's SPINE_SHARDS=6
modules: 124 | check_complete: clean
test_archmap is in shard 4/6 (21 modules): test_console test_archmap test_cascade_wire test_console_approve test_console_instruction test_console_quarantine test_criteria_declared test_door_files test_full_loop_rehearsal test_intake_interstitial test_migration_release test_notify_dispatch test_pii test_proof_verify test_reassess test_runs_domain_separation test_send_worker test_stale_clock test_tenant_coherence test_tsa_charter test_worker_seams

$ python3 evals/check_landing.py --base origin/main --head HEAD      (exit 0, read directly — not through a pipe)
check_landing: base origin/main  head HEAD  3 commit(s)  3 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 1947 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean

# Beyond the brief (both read-only and DB-free; disclosed in §6)
$ python3 -m unittest packages.spine.tests.test_suite_integrity
Ran 6 tests in 28.719s
OK
$ python3 -m unittest packages.spine.tests.test_fictional_register
Ran 13 tests in 8.668s
OK

$ git push -u origin claude/m3-archmap-4529
 * [new branch]        claude/m3-archmap-4529 -> claude/m3-archmap-4529
$ git rev-parse HEAD origin/claude/m3-archmap-4529
eb58d6f3d36d7e874126ce678da9481ce698c8a0
eb58d6f3d36d7e874126ce678da9481ce698c8a0
```

## 4 · Does each test bite? Sabotages of `tools/archmap.py`, none committed, each restored with `git checkout`

For S4–S6 and S8–S9 I regenerated the map with the sabotage in place. That way the drift test stays green, and only the tooth under test can catch the sabotage.

| σ | The one-hunk sabotage | Result line |
|---|---|---|
| S1 (F1/F2) | Module list sorted in reverse (`sorted(…, reverse=True)`) | `FAIL: test_the_committed_map_is_the_tree` — `ARCHITECTURE_MAP.md differs from the tree at line 15:` |
| S2 (F3) | `generate()` also reads `START_HERE.md` | `FAIL: test_the_generator_reads_only_its_walk` — `Lists differ: ['START_HERE.md'] != []` |
| S3 (F3) | `_read` loses its walled-pattern guard | `ERROR: test_the_generator_reads_only_its_walk`: red, but as an error. Without the guard, `_read("packages/spine/.env")` raises FileNotFoundError, not the PermissionError the test expects |
| S4 (F4) | Private symbols listed (the `_` filter removed) | `AssertionError: True is not false : map line 37 lists a private symbol` |
| S5 (F4) | Header carries `str(ROOT)` | before `eb58d6f3`: `… match='/Users/'> is not None : map line 2 carries an absolute path` (the matched text leaked into the message: the defect cured by `eb58d6f3`); after: `AssertionError: True is not false : map line 2 carries an absolute path` |
| S6 (F4) | Header carries today's date | `… : the header carries a date or a sha — the map must record neither, or it fights its own drift test` |
| S7 (F5) | `routes()` does `import packages.spine.worker` | `FAIL: test_only_the_explorer_is_imported` — `Lists differ: ['pac[37 chars]pine.criteria', …` |
| S8 (F4) | A fictional email and phone (`example.edu`, `555-0142`) appended to a module line | `AssertionError: True is not false : map line 17 carries an email address` |
| S9 (F4) | The fictional phone alone | `AssertionError: True is not false : map line 17 carries a phone number` |

Every tooth went red under its sabotage and green again once restored. This does not establish (S2) of doctrine §1, that no end-to-end test already refuses these sabotages. It very likely holds, because nothing else reads `tools/archmap.py`, but I did not run E\*.

## 5 · The map's section counts, copied from the generator's own output

Command: `python3 tools/archmap.py | grep -E "^\*\*[0-9]|^\*\*Mounts|^### The closed literals|^\| \*\*Total|…"`

```
**88 modules · 391 public symbols**
**130 files** (`*.py` directly under the directory; 124 match `test*.py`, the glob `evals/statespec_shards.py` sweeps into the `spine-statespec` shards)
**124 migrations**
| **Total** | **57** | **58** | **189** | **56** | **52** |
**7144 reachable states · 29492 transitions · 45 actions** · 0 never fired · 0 invariant violations · 0 commutation violations
### The closed literals — 89
**Proposed literals:** none
**50 routes** — `api/app.py::app` 9 · `api/app.py::target` (inside `mount_console`) 1 · `api/console_api.py::router` 35 · `api/session.py::router` 5
**Mounts — 1**
**10 organs**
**2 declarations**
**9 modules**
**The verifier's layers** (`proof/verify.py`'s docstring, in its own order): `(a) CANONICAL` · `(b) CHAIN` · `(b′) HEAD` · `(c) MERKLE` · `(d) TIMESTAMP` · `(e) COVERAGE`
```

- **Migration totals.** The columns are, in order: `CREATE POLICY`, `CREATE TRIGGER`, `CHECK (`, `FORCE ROW LEVEL SECURITY`, `GRANT`.
- **Discovery agrees with the runner.** The 124 `test*.py` modules equal the runner's `discover()` count of 124. The 130 files include `__init__.py` and the helper modules.
- **Explorer runtime, measured.** `explore()` at its defaults (1 audience, 1 notice, commutation checked) takes 0.52 s on Python 3.14.3 and 0.42 s on 3.12.14. A whole `generate()` takes 0.78 s and 0.67 s. The whole test module takes about 2.0–2.5 s (target was under 20 s). No database, no network.
- **Explorer: run, not read.** Because it takes under a second, the map runs it rather than reading `TRANSITIONS.generated.md`.

## 6 · What the brief asked that I did not do, and the reading choices a door should see

**Not done:**
1. **The full shard was not run.** The brief asked to run the shard that contains my module. It is shard 4/6, whose 21 modules include database modules (`test_console`, `test_send_worker` and others). The runner would build the container `spine-intake-test-pg-4`, and `start_db()` opens with `docker rm -f`. That name is shared by every worktree on this machine, and the brief gave me no container name and said "no DB". Instead I:
   - ran the runner's own `discover()` / `partition()` / `check_complete()` at CI's `SPINE_SHARDS=6`, which put `test_archmap` in shard 4/6 with a clean partition;
   - ran the runner's child command form for my module (`python3 -m unittest packages.spine.tests.<m>` with `SPINE_TEST_WORKER=4`), which was green, and alongside `test_door_files` from the same shard, also green.

   The full shard's verdict is not established. CI's shard-4 job establishes it.
2. **Linux / CI byte-equality is not established here.** I established it on this Mac under 3.14.3, 3.12.14 and 3.9.6, with three hash seeds and `LC_ALL=C`. I ran no Linux container because none was given to me.
3. **The register entry is drafted in §8, not written into the tree.** The brief allowed exactly three files.

**Beyond the brief (disclosed):** I ran `test_suite_integrity` (6 tests, OK) because a new test module was added, and `test_fictional_register` (13 tests, OK) because the map adds 1404 tracked lines. Both are read-only; neither touches a database or a container.

**Reading choices:**
- **Routes.** `app/` does not exist; the app is `packages/spine/api/`, which is inside the `packages/spine/` walk. Routes are read by `ast` over `@<receiver>.<verb>("<path>")` decorators. Importing the app would pull in psycopg and FastAPI, and it registers the SPA catch-all and `/assets` only when `web/dist` exists, so the route list would depend on the machine.
  - The generator refuses `api_route`, `add_api_route`, websocket shapes, and `include_router(prefix=…)`, rather than silently misprinting them.
  - **50 routes**, where the design says "49 today" and `test_console_route_guard`'s docstring says 51 at an earlier tip. These are different definitions. The map counts decorators, including the conditional SPA catch-all; `/assets` is listed as a mount.
  - `grep @router.` finds 42 lines where the AST finds 40, because two of the grep hits are inside docstrings (`session.py:91`, `:96`).
- **Migrations.** Counts are taken over code: every `--` comment and every single-quoted literal is removed first. On raw text the totals would be 57/58/193/58/77.
  - All of the removed hits were in `--` comments except one inside a literal: prose in `0079` ("epoch check (verify_hold_epoch)").
  - An audit found no literal that swallowed SQL code, and no file with an unbalanced quote left over.
  - The ceiling is marked with a `ponytail:` comment in the code: a `$$` body holding a lone apostrophe outside a comment would mis-strip.
- **State model.** Enums are sorted by name; each enum's members stay in the model's own lifecycle order. `CLOSED_LITERALS` is sorted and grouped by family.
- **Organs.** Listed in `beat()`'s call order, not sorted, because the order is the law. The "Runs" column names the called function, which is private (for example `_understand`). The private-symbol tooth is scoped to §1's public-symbol list.
- **Seams (§6 of the map).** The generator classifies nothing. The map has three parts:
  - worker.py's docstring section `## WHAT THIS PROCESS MAY NOT INVENT — THE FIVE INJECTED SEAMS`, quoted whole;
  - the `wire` declarations by `ast`, product code only: two `wire: str` Protocol declarations (`notify/sms.py::SmsAdapter`, `notify/email.py::EmailAdapter`) and no product class that assigns a wire value;
  - the modules whose docstring's first line names a seam, an adapter or a stub (9).

  Ceiling: a seam whose first line does not say "seam", "adapter" or "stub" is missed, for example `proof/tsa.py`. The worker's quoted section covers the TSA.
- **Proof chain (§7 of the map).** For each module it gives the `hashlib` constructors, the `openssl` verbs (first three list elements), and the `spine.*` tables named in non-docstring strings. It also lists the verifier's layers from `verify.py`'s docstring, and the file names that docstring gives. That includes `verifier/verify_libration_export.py`, which is named but not read, since it lies outside the walk.
- **Tests (§1 of the map).** Only `*.py` files directly under `tests/`, by name. `corpus/` and `golden/` are not listed.
- **Working tree, not `git ls-files`.** Also a `ponytail:` comment: an untracked `.py` under `packages/spine/` gets mapped and reds the drift test until it is removed.
- **§8 of the map: no quote of `START_HERE.md`.** The header refers to START_HERE by name only, because that file is outside the walk and a quote of it would not be drift-checked.

**A consequence for the hand (not mine to decide).** From now on, any landing that changes one of these must regenerate the map in the same commit:
- a public symbol, or a module or symbol docstring's first line under `packages/spine/`;
- a migration;
- a route, an organ call, or a closed literal;
- a test file's name.

Parallel landings will conflict on `ARCHITECTURE_MAP.md` by construction, as they do on the log line. The cure after a rebase is `python3 tools/archmap.py > ARCHITECTURE_MAP.md`, and the drift test's failure message says so.

## 7 · Revert

`git revert eb58d6f3 02e5664c ca81aaf6` (newest first) reverts the branch. After a landing, revert the landed shas; the maker-branch shas do not survive a rebase merge.

## 8 · Draft register entry for the hand (`exchange/CHECKER_CHANGES.md`, next number)

> ## N · 2026-09-25 — the architecture map generated from the tree, and its drift guard (THE_MEASURING_SYSTEM §2.5; rulings 64 and 89)
>
> - **What changed:**
>   - A new instrument, `tools/archmap.py` (stdlib only), prints `ARCHITECTURE_MAP.md` from `packages/spine/` and `db/migrations/` by `ast`. It never imports the source except the stdlib-only statespec explorer.
>   - The new test module `packages/spine/tests/test_archmap.py` rides the `spine-statespec` shards (shard 4/6 at the current partition). It regenerates in memory and refuses when the committed map differs, naming the first differing line. Its three teeth cover the walk (every read inside `packages/spine` or `db/migrations`, walled paths refused); the leak shapes (private symbol, email, phone, absolute path, a date or sha in the header); and the imports (only the explorer).
>   - A new generated file, `ARCHITECTURE_MAP.md`: the as-built companion of `ARCHITECTURE.md`, never its replacement. It records no commit and no date.
>   - No existing check is touched, weakened, skipped or bypassed. The change adds one red: a stale map.
> - **Why:** THE_MEASURING_SYSTEM §2.5 (need 4), adopted by the founder 2026-09-25. The map is the tree's own account, so it cannot drift from the code.
> - **Commits (maker's branch `claude/m3-archmap-4529`):**
>   - `ca81aaf6` — generator and test, red by design: map missing;
>   - `02e5664c` — the generated map, green;
>   - `eb58d6f3` — a leak's failure message names the line and the kind of leak, never the matched text.
>
>   Maker 4529, Opus 5.5.
> - **Disclosed reading choices:** see maker report §6. In brief: routes by AST, not import (50 decorator routes, where the design said 49); migration laws counted over code with comments and literals removed (regexes stated in the map's header); the organs kept in `beat()` order; the seams quoted and never classified; tests listed by name only; the working tree rather than the index.
> - **The doors:** ordinary door: *(to fill)*. Bypass door, charged only with "enumerate every check before and after; does any weaken, skip or acquire a bypass?": *(to fill)*.
> - **Revert:** `git revert` of the landed commits, newest first. That removes the generator, the test and the map; no other file is touched.
> - **Digest:** *(to fill)*.

## 9 · Cost

- **Agents:** one maker (me); no sub-agents.
- **Tokens:** about 0.25M, read from this session's context counter (15.00M at start → about 14.75M at the end). This is an approximation, not a metered bill.
- **Wall-clock of every test run:** under 30 s. The longest was `test_suite_integrity` at 28.7 s.
- **Containers:** none were started, touched or removed.
- **Worktree:** left in place at `~/Work/.libration-platform-worktrees/m3-4529`, clean (`git status --short` empty), for the hand.

Scratch files are only under `<scratchpad>/4529/` (`map1.md`, `map2.md`, `check_landing.txt`). This report is at the path the brief names.

## §10 · The cure (doors 4531 and 4532)

*Appended 2026-09-25 02:49 IST (2026-09-24 21:19 UTC, read from `date -u`). Maker 4529. I spawned no agents. I read both door reports whole. I worked only in my own worktree, `m3-4529`, by absolute path; the harness named `m1-4527` as its primary directory, but that is another worker's and I did not touch it. Both commits are new; nothing was amended and nothing was force-pushed.*

### 10.1 · Tip, branch, files

- **Built on `eb58d6f3`.** `origin/main` is still `2a52b6a9`: I re-fetched first and it had not moved.
- **New commits:**
  - `1cadb439` — the witnesses, red first against the unchanged generator;
  - `450eb1a8` — the cure and the regenerated map, green.
- **Pushed:** `eb58d6f3..450eb1a8  claude/m3-archmap-4529 -> claude/m3-archmap-4529`. `origin/claude/m3-archmap-4529` is **`450eb1a884d7967669e67422da765cc9e0e727ec`**.
- **Still exactly three files against `origin/main`** (`3 files changed, 2176 insertions(+)`). The worktree is clean.

| File | Lines | sha256 (16 hex) | Change in this round (`eb58d6f3..450eb1a8`) |
|---|---:|---|---|
| `tools/archmap.py` | 503 | `356ab631243e7d2e` | +163 −66 (`git diff --numstat eb58d6f3..HEAD`) |
| `packages/spine/tests/test_archmap.py` | 261 | `84bb38e7d5921e59` | +129 −5 (`git diff --numstat eb58d6f3..HEAD`) |
| `ARCHITECTURE_MAP.md` | 1412 | `f00c374d22c706d6` | +9 −1 (`git diff --numstat eb58d6f3..HEAD`) |

The round's total: `3 files changed, 301 insertions(+), 72 deletions(-)`.

### 10.2 · Failure modes, written first (in `test_archmap.py`'s docstring, commit `1cadb439`)

- **F3, strengthened (4532 A1, 4531 A2).** The generator reads a walled path through a `..` spelling, a symlink, or a read primitive that bypasses `_read`.
- **F7 (4531 A5, 4532 A4).** A `SystemExit` raised while `setUpClass` generates escapes unittest and kills the whole shard child.
- **F8 (4531 A3, A4; 4532 A5).** A shape the generator does not read is dropped silently, so the map is false by omission while every tooth is green.

### 10.3 · Witnesses, red first (`1cadb439`, generator still at `eb58d6f3`'s bytes)

```
$ python3 -m unittest packages.spine.tests.test_archmap
ERROR: test_a_refusal_is_this_modules_own_failure …
AttributeError: module '_archmap_under_test' has no attribute 'Refused'
ERROR: test_an_unread_shape_is_listed_never_dropped …
ERROR: test_read_resolves_before_it_opens …
AttributeError: module '_archmap_under_test' has no attribute 'Refused'
ERROR: test_the_generator_reads_only_its_walk …
AttributeError: module '_archmap_under_test' has no attribute 'Refused'
FAIL: test_every_read_goes_through_read …
AssertionError: Lists differ: [387] != []          # main()'s --check read the map outside `_read`
Ran 8 tests in 2.948s
FAILED (failures=1, errors=4)

$ python3 -m unittest …test_archmap.ArchitectureMapTest.test_an_unread_shape_is_listed_never_dropped
SystemExit: archmap: packages/spine/api/zz.py:8 route path is not a literal
FAILED (errors=1)
```

The old defects, driven directly rather than through the missing name:

```
# F3: the old `_read` followed `..` out of the walk
old _read of packages/spine/../../START_HERE.md returned 10010 chars (content not printed)

# F7, before: a scratch copy of eb58d6f3 (`git archive`, under <scratchpad>/4529/before/), with a planted
# packages/spine/zz_planted.py calling `add_api_route`, run the shard child's way:
$ SPINE_TEST_WORKER=4 python3 -m unittest packages.spine.tests.test_archmap packages.spine.tests.test_door_files
exit 1
0                                    # count of "Ran" lines: test_door_files never ran
archmap: packages/spine/zz_planted.py:3 registers a route by `add_api_route`, a shape this map cannot read; teach routes() first
```

**The witnesses, and what each one plants:**
- **F3, resolved** (`test_read_resolves_before_it_opens`). It plants a symlink out of the walk, plus the spellings `packages/spine/../../outside.py` and `db/migrations/../../outside.py`, in a tree under `tempfile`. Each must raise `Refused`, and a spy asserts `Path.read_text` was called **0** times: refused *before* opening.
- **F3, by `ast`** (`test_every_read_goes_through_read`). No `open(`, `.open(`, `.read_text(` or `.read_bytes(` may appear anywhere in `tools/archmap.py` outside `_read`.
- **F7** (`test_a_refusal_is_this_modules_own_failure`). It plants a module that is a symlink out of the walk and asserts:
  - `issubclass(Refused, Exception)`;
  - `generate()` raises `Refused` (the exception type, not an exit);
  - `main()` returns 2 with the message on stderr.
- **F8** (`test_an_unread_shape_is_listed_never_dropped`). A planted tree carries eight shapes:
  - a non-literal router prefix;
  - a route on that router;
  - a dotted receiver;
  - a non-literal path;
  - `api_route`;
  - `add_api_route`;
  - `include_router(prefix=)`;
  - an `organ()` nested in an `if`.

  It asserts that exactly those eight file:line entries appear under `## Could not read`, and that no planted value (`zz-planted…`) reaches the map.
- **The existing walled-name test** now expects `Refused` instead of `PermissionError`. That is the same refusal under a named type. No assertion was removed.

### 10.4 · The code (`450eb1a8`)

1. **Item 1: no `SystemExit` inside `generate()`.**
   - `class Refused(Exception)` is raised for a read outside the walk, a missing file, a missing `beat()`, a lost seam heading or a missing `proof/verify.py`.
   - `main()` catches it, prints `archmap: refused — …` to stderr and returns **2**.
   - Every former `SystemExit` for a route shape became a *Could not read* entry (item 3).
2. **Item 2: `_read` is the only door.**
   - It resolves `(ROOT / rel)` first.
   - The allowed set is `packages/spine/` and `db/migrations/`. The two docstring files §8 quotes lie inside `packages/spine/`, so they need no separate entry.
   - The one exception is `ARCHITECTURE_MAP.md` itself, exactly, for `--check`, which now reads through `_read`. That was line 387, the AST tooth's red.
   - It refuses a path walled by its spelling *or* by where it resolves — `session.py`'s `guard_path` rule — before anything is opened.
   - The explorer's `sys.path` insert uses the tool's own home, never `ROOT`, so a witness's planted tree is never put on `sys.path`.
3. **Item 3: nothing dropped silently.** The generated section `## Could not read` lists every one of these shapes by `file:line` and kind, never its value:
   - a `prefix=` that is not a literal;
   - a route on a router whose prefix could not be read;
   - a route decorator on a receiver that is not a bare name;
   - a route path that is not a literal;
   - a route registered by `api_route`, `route`, `websocket` or `websocket_route` (decorators) or by `add_api_route`, `add_route` or `add_websocket_route` (calls);
   - an `include_router` with a `prefix=`;
   - a mount whose path is not a literal;
   - an `organ()` call not at the top level of `beat()`;
   - an `organ()` whose name or seam words are not literals.

   Also:
   - The header states what the section means.
   - §4's prose now says these shapes are listed, not refused. That was 4531's point that the old wording overclaimed.
   - An annotated router assignment (`x: APIRouter = APIRouter(prefix=…)`) is now read (4532 A5).
   - `organ()` keywords are read by name.
   - `.route(` as a plain call is no longer treated as a route shape (4531 A5's vocabulary point); only as a decorator.
4. **The test docstring's message claim is narrowed to F4.** F1's message names whole lines, as the coordinator ruled for A6.

### 10.5 · Green, and the "only this module" witness

```
$ python3 tools/archmap.py > ARCHITECTURE_MAP.md; python3 tools/archmap.py --check
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
$ /opt/homebrew/bin/python3.12 tools/archmap.py --check          # 3.12.14
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
$ env -i PATH=/usr/bin:/bin /usr/bin/python3 tools/archmap.py --check   # 3.9.6
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
$ for s in 0 7; do PYTHONHASHSEED=$s LC_ALL=C python3 tools/archmap.py --check; done
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration   (×2)
$ python3 -m unittest packages.spine.tests.test_archmap -v
F7 … ok · F8 … ok · F3 (ast) … ok · F5 … ok · F3 (resolve) … ok · F1 … ok · F3 (walk) … ok · F4 … ok
Ran 8 tests in 2.971s
OK
$ /opt/homebrew/bin/python3.12 -m unittest packages.spine.tests.test_archmap
OK
$ SPINE_TEST_WORKER=4 python3 -m unittest packages.spine.tests.test_archmap packages.spine.tests.test_door_files
Ran 17 tests in 3.002s
OK
$ python3 -m unittest packages.spine.tests.test_suite_integrity      # new test methods are collected
Ran 6 tests in 28.400s
OK
$ python3 tools/archmap.py bogus > /dev/null; echo $?
2

# F7, after — scratch copies of 450eb1a8 (`git archive HEAD`, under <scratchpad>/4529/after-*), the shard child's way:
== symlink: exit 1                  # packages/spine/zz_planted.py -> ../../outside_planted.py
ERROR: setUpClass (packages.spine.tests.test_archmap.ArchitectureMapTest)
_archmap_under_test.Refused: reads only ('packages/spine', 'db/migrations') (and ARCHITECTURE_MAP.md for --check); refused packages/spine/zz_planted.py
Ran 9 tests in 0.123s               # test_door_files' 9 ran; only this module failed
FAILED (errors=1)
== addroute: exit 1                 # the same `add_api_route` plant that killed the shard before
FAIL: test_the_committed_map_is_the_tree …
AssertionError: ARCHITECTURE_MAP.md differs from the tree at line 15:
Ran 17 tests in 3.021s              # 8 + 9: every test ran; only F1 red
FAILED (failures=1)
$ (that copy) python3 tools/archmap.py | sed -n '/^## Could not read/,$p'
## Could not read
**1 shapes**
- `packages/spine/zz_planted.py:3` — a route registered by `add_api_route`
$ (the symlink copy) python3 tools/archmap.py > /dev/null
archmap: refused — reads only ('packages/spine', 'db/migrations') (and ARCHITECTURE_MAP.md for --check); refused packages/spine/zz_planted.py
symlink CLI exit 2

$ python3 evals/check_landing.py --base origin/main --head HEAD      (exit 0, read directly)
check_landing: base origin/main  head HEAD  5 commit(s)  3 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 5 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 2176 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
```

**The map at `450eb1a8`, copied from the generator's output.** The counts are unchanged:
- `**88 modules · 391 public symbols**`
- `**124 migrations**` with Total `57 · 58 · 189 · 56 · 52`
- `**7144 reachable states · 29492 transitions · 45 actions**`
- `**50 routes**`
- `**10 organs**`
- `**2 declarations**`
- `**9 modules**`

It gains `**0 shapes**` under `## Could not read`. The only other map changes are one header line and §4's prose (the map's +9 −1 above).

### 10.6 · Left as they are, as the coordinator ruled or because they were not asked

**Left as ruled:**
- **4531 A6 / 4532 A3.** F1's and `--check`'s messages name the whole differing lines. The map is committed, so nothing in it is secret. The test docstring now says so instead of overclaiming.
- **4532 A6.** The partition re-deal is the runner's own round-robin; not mine to change.
- **Linux byte-equality.** CI's shard-4 job establishes it. Here it holds on the Mac under 3.14.3, 3.12.14 and 3.9.6.

**Not asked, so left and named:**
- **4531 A1.** `proof/tsa.py`'s openssl verbs are under-reported, because its argument lists start with the name `OPENSSL`, not the literal. The cure is one line: accept that name, or narrow §7's stated definition.
- **4531 A7.** The stamp tooth scans only the header.
- **4531 A8.** Smaller points:
  - the whitespace-only drift message;
  - `/* */` is not stripped (no effect today);
  - `ast.unparse` could drift between interpreter versions;
  - the fictional-data-in-a-docstring surprise.
- **4532 A2.** The audit-hook alternative for F3. The AST tooth now covers read primitives in the generator; the import machinery's reads are not covered.
- **4532 A7.** The model door's diff-cap headroom.
- **4532 A8.** Nothing pins `test_archmap.py`'s existence (generic to unsealed tests).
- **The fidelity ceiling that remains.** The generator lists the unread shapes it knows how to recognise. A registration spelling it does not recognise at all, for example `app.router.routes.append(...)`, is still invisible. The *Could not read* section narrows the silent-drop class; it does not close it.

### 10.7 · Revert and cost

- **Revert this round:** `git revert 450eb1a8 1cadb439`.
- **Revert the whole unit:** `git revert 450eb1a8 1cadb439 eb58d6f3 02e5664c ca81aaf6` (newest first). After a landing, revert the landed shas.
- **Draft register entry, additions:** add commits `1cadb439` (the witnesses, red) and `450eb1a8` (the cure, green), the doors 4531 (SAFE) and 4532 (NO) by report path, and "the cure round answers 4531 A2 A3 A4 A5 and 4532 A1 A4 A5".
- **Tokens:** about 0.07M more, from this session's context counter (about 14.745M → about 14.672M). Approximate, not metered.
- **Agents and containers:** no agents; no containers.
- **Scratch:** only under `<scratchpad>/4529/`: `before/`, `after-symlink/`, `after-addroute/`, and the `.txt` captures. Those copies are `git archive` extracts and never touched the repository.

## §11 · The second cure (bypass door 4532's B1, A9, A10)

*Appended 2026-09-25 03:10 IST (2026-09-24 21:40 UTC, read from `date -u`). Maker 4529. I spawned no agents. I read door 4532's re-check and door 4531's re-check whole. I worked only in `m3-4529`, by absolute path; I did not touch `m1-4527`, which the harness names as its primary directory. Both commits are new; nothing was amended and nothing was force-pushed.*

### 11.1 · Tip, branch, files

- **Built on `450eb1a8`.** `origin/main` is still `2a52b6a9`.
- **New commits:**
  - `df2dab34` — the witnesses, red first;
  - `042718c9` — the cure and the regenerated map, green.
- **Pushed:** `450eb1a8..042718c9  claude/m3-archmap-4529 -> claude/m3-archmap-4529`. `origin/claude/m3-archmap-4529` is **`042718c9a2d902cc6ac16f09d3435be932b9a5c8`**.
- **Still exactly three files against `origin/main`** (`3 files changed, 2274 insertions(+)`). The worktree is clean.

| File | Lines | sha256 (16 hex) | This round (`git diff --numstat 450eb1a8..HEAD`) |
|---|---:|---|---|
| `tools/archmap.py` | 528 | `207bd74f9293e00f` | +43 −18 |
| `packages/spine/tests/test_archmap.py` | 334 | `caae83d4212302ed` | +89 −16 |
| `ARCHITECTURE_MAP.md` | 1412 | `0cf5eb78adb61a7c` | +2 −2 |

### 11.2 · Failure modes, written first (test module docstring and the new test's docstring, `df2dab34`)

- **F8, restated.** A shape the generator *recognises* and does not read is dropped silently. The restatement adds the call-form `api_route` (B1) and occurrence counting (A9). It also now says that a shape the generator does not recognise at all is not seen, and that no tooth can see it.
- **F3 at run time (A10).** A read through a primitive the AST cannot name — an alias, `linecache`, a helper module, `importlib`, `open.__call__` — or a subprocess or socket started by a generation.

### 11.3 · Baseline, then the witnesses red first

**Baseline at `450eb1a8`, before any witness existed.** This was the door's point, re-driven by `<scratchpad>/4529/tsab.py`. Each sabotage reads `START_HERE.md` inside `generate()` and prints only its length into the map, which is then regenerated:

```
T1 (module-level alias `_slurp = Path.read_text`)   map probe line: 1 | OK
T2 (`linecache.getlines`)                           map probe line: 1 | OK
T3 (a helper module in tools/ doing `open()`)        map probe line: 1 | OK
T4 (`importlib.import_module('tools.mirror_check')`) map probe line: 1 | OK
T5 (`open.__call__`)                                 map probe line: 1 | OK
```

**The witnesses at `df2dab34`, generator still at `450eb1a8`'s bytes:**

```
$ python3 -m unittest packages.spine.tests.test_archmap
FAIL: test_an_unread_shape_is_listed_never_dropped
AssertionError: Lists differ: ['- `[262 chars].py:17`', '- `packages/spine/worker.py:9`', '-[27 chars]11`'] != ['- `[262 chars].py:14`', '- `packages/spine/api/zz.py:15`', '[202 chars]11`']
Ran 9 tests in 4.069s
FAILED (failures=1)
```

That is F8 red, for three reasons:
- the call forms at lines 14–16 are not listed (B1);
- the set collapsed line 17's two calls into one;
- the verb call at line 20 is not listed.

The new run-time witness is green on the clean generator and red on every one of the door's five, plus a subprocess plant and a socket plant. Each row below is at `df2dab34`, map regenerated, with the other teeth unchanged:

```
T1: FAIL: test_no_read_or_process_escapes_at_run_time  AssertionError: Lists differ: ['START_HERE.md'] != []
T2: FAIL: …  Lists differ: ['START_HERE.md'] != []
T3: FAIL: …  Lists differ: ['START_HERE.md', 'tools/__pycache__/zz_io_4529.cpython-314.pyc'] != []
T4: FAIL: …  Lists differ: ['tools/__pycache__/mirror_check.cpython-314.pyc'] != []
T5: FAIL: …  Lists differ: ['START_HERE.md'] != []
P1 (`subprocess.run(['true'])`): FAIL: …  Lists differ: ['subprocess.Popen'] != []
P2 (`socket.socket()`):          FAIL: …  Lists differ: ['socket.__new__'] != []
```

**What `df2dab34` adds:**
- **F8's plant** gains:
  - line 14, `app.api_route(...)(a)`;
  - line 15, `app.websocket(...)(a)`;
  - line 16, `app.websocket_route(...)(a)` (B1);
  - line 17, two `add_api_route` calls on one line, expected as two entries;
  - line 18, a plain `engine.route(...)` call, expected NOT listed;
  - line 20, `api.get(...)(a)` on a module-level router, expected listed;
  - `r = organ(...)` at `beat()`'s top level, whose kind must be "an `organ()` call that is not a bare top-level statement of `beat()`".

  The test also asserts `**15 shapes**`, and that no `zz-planted…` value reaches the map.
- **The new `test_no_read_or_process_escapes_at_run_time`.** A fresh interpreter installs `sys.addaudithook` *before* it loads the generator, then runs `main(['archmap.py', '--check'])`. The hook refuses:
  - any `open` event on a path inside the repository other than `packages/spine/`, `db/migrations/`, `packages/__init__.py`, `tools/archmap.py`, their bytecode, or `ARCHITECTURE_MAP.md`;
  - any `subprocess.*`, `socket.*`, `os.system`, `os.exec*`, `os.posix_spawn` or `os.spawn*` event.
- **The overclaim at the AST tooth's docstring** ("read by `ast`, so a new primitive cannot slip in") is corrected. It now says the tooth names those four spellings and no others, and that other primitives are caught at run time by the hook.

### 11.4 · The code (`042718c9`)

- **B1.** `_UNREAD_CALLS` now carries `api_route`, `websocket` and `websocket_route` beside the three `add_*` names. Only `route` stays decorator-only, per door 4531's vocabulary point. Decorator `Call` nodes are recorded in a per-module `decos` set and judged once, as decorators, so a decorator is never listed twice.
- **A9:**
  - `sorted(unread)` replaces `sorted(set(unread))`: occurrences are counted, so two shapes on one line are two.
  - A verb called on a module-level router name outside a decorator is listed. That is one rule: the receiver must be a name bound at module level to `APIRouter(…)`/`FastAPI(…)`.
  - The organ kind is now "an `organ()` call that is not a bare top-level statement of `beat()`", which is true of both `r = organ(…)` and a nested call.
  - The map's header line 9 is rewritten. It names what sections 4 and 5 READ; what `## Could not read` LISTS, built from the constants `_VERBS`, `_UNREAD_DECORATORS` and `_UNREAD_CALLS` so it cannot drift from the code; and says plainly that a shape on neither list (an aliased verb, a `getattr`, a router built by a factory or given its routes another way) "is NOT SEEN". It adds: "`none` there means only that nothing on the second list was found."
  - §4's prose, the module docstring and F8's docstrings are narrowed the same way. The test changes in `042718c9` are docstrings only; no assertion moved after the red run.
- **A10's witness is test-only.** The generator did not change for it.

### 11.5 · Green

```
$ python3 tools/archmap.py > ARCHITECTURE_MAP.md; python3 tools/archmap.py --check
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
$ /opt/homebrew/bin/python3.12 tools/archmap.py --check         → byte-equal
$ env -i PATH=/usr/bin:/bin /usr/bin/python3 tools/archmap.py --check   (3.9.6) → byte-equal
$ PYTHONHASHSEED=0|7 LC_ALL=C python3 tools/archmap.py --check   → byte-equal (×2)
$ python3 -m unittest packages.spine.tests.test_archmap -v
F7 ok · F8 ok · F3 (ast) ok · F3 at run time ok · F5 ok · F3 (resolve) ok · F1 ok · F3 (walk) ok · F4 ok
Ran 9 tests in 3.755s
OK
$ /opt/homebrew/bin/python3.12 -m unittest packages.spine.tests.test_archmap
Ran 9 tests in 3.217s
OK
$ SPINE_TEST_WORKER=4 python3 -m unittest packages.spine.tests.test_archmap packages.spine.tests.test_door_files
Ran 18 tests in 3.793s
OK
$ python3 -m unittest packages.spine.tests.test_suite_integrity
Ran 6 tests in 28.282s
OK

# T1–T5, P1, P2 re-driven against 042718c9 — only the run-time witness is red, every other tooth green:
== T1: FAIL: test_no_read_or_process_escapes_at_run_time AssertionError: Lists differ: ['START_HERE.md'] != [] FAILED (failures=1)
== T2: … ['START_HERE.md'] != [] FAILED (failures=1)
== T3: … ['START_HERE.md', 'tools/__pycache__/zz_io_4529.cpython-314.pyc'] != [] FAILED (failures=1)
== T4: … ['tools/__pycache__/mirror_check.cpython-314.pyc'] != [] FAILED (failures=1)
== T5: … ['START_HERE.md'] != [] FAILED (failures=1)
== P1: … ['subprocess.Popen'] != [] FAILED (failures=1)
== P2: … ['socket.__new__'] != [] FAILED (failures=1)
(each restored with `git checkout`; `git status --short` empty; `--check` byte-equal after)

# B1 end to end: the door's own plant (call-form `router.api_route(...)(h)` and `router.websocket(...)(h)`
# appended to console_api.py) in a scratch copy of the cured tree (<scratchpad>/4529/b1/):
$ python3 tools/archmap.py --check
archmap: ARCHITECTURE_MAP.md differs from regeneration at line 1410
  committed: **0 shapes**
  generated: **2 shapes**
check exit 1
$ python3 tools/archmap.py | sed -n '/^## Could not read/,$p'
## Could not read
**2 shapes**
- `packages/spine/api/console_api.py:3384` — a route registered by `api_route`
- `packages/spine/api/console_api.py:3385` — a route registered by `websocket`
$ python3 tools/archmap.py | grep -c zz-probe
0

$ python3 evals/check_landing.py --base origin/main --head HEAD      (exit 0, read directly)
check_landing: base origin/main  head HEAD  7 commit(s)  3 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 7 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 2274 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
```

**The map at `042718c9`, copied from the generator's output.** The counts are unchanged:
- `**88 modules · 391 public symbols**`
- `**124 migrations**` with Total `57 · 58 · 189 · 56 · 52`
- `**7144 reachable states · 29492 transitions · 45 actions**`
- `**50 routes**`
- `**10 organs**`
- `**2 declarations**`
- `**9 modules**`
- `**0 shapes**`

The `**0 shapes**` is now under the verb-call rule too. This answers door 4532's "could not verify": no product code at this tree uses a listed call form, and no verb is called on a module-level router outside a decorator. Only the two prose lines changed (`+2 −2`).

### 11.6 · What remains, named

**Not seen, by design.** An aliased verb, a `getattr` decorator, a router built by a factory, or routes given through `APIRouter(routes=[…])` or `app.router.routes.append(…)`. The map's header now says so in its own text. A `router.prefix = …` set after construction still prints the route under a prefix-less path; that is on neither list, so it is not seen as a change of prefix.

**The run-time hook's ceilings:**
- An `open` outside the repository is not judged, because the interpreter's own stdlib reads look the same. So a read of a path outside the checkout, for example a vault path, would pass it. `_read` still refuses such a path; this is a residual only for a primitive that bypasses `_read` and targets outside the repository.
- The hook covers a generation and `--check` in a fresh interpreter. It does not cover what the in-process `setUpClass` generation does.

**Left as ruled earlier:**
- 4531 A6 / 4532 A3: F1's and `--check`'s whole-line messages.
- The partition re-deal.
- Linux byte-equality.
- 4531 A1: `tsa.py`'s openssl column.
- 4531 A7 and A8.
- 4532 A7 and A8.
- Door 4531's re-check point that `## Could not read`'s file:line entries will churn with edits above a listed shape: 0 shapes today, and one for the register entry's consequence note.

### 11.7 · Revert and cost

- **Revert this round:** `git revert 042718c9 df2dab34`.
- **Revert the whole unit:** `git revert 042718c9 df2dab34 450eb1a8 1cadb439 eb58d6f3 02e5664c ca81aaf6` (newest first). After a landing, revert the landed shas.
- **Register entry, additions:** commits `df2dab34` (witnesses, red) and `042718c9` (cure, green). It answers bypass door 4532's B1 (blocking at `450eb1a8`), A9 and A10.
- **Tokens:** about 0.05M more, from this session's context counter (about 14.664M → about 14.614M). Approximate, not metered.
- **Agents and containers:** no agents; no containers.
- **Scratch:** only under `<scratchpad>/4529/`: `tsab.py`, `b1/`, `check_landing3.txt`, plus earlier files. `tools/zz_io_4529.py` existed only during T3's runs and was removed after each. Its git-ignored bytecode `tools/__pycache__/zz_io_4529.cpython-314.pyc` was left behind; I found it after writing this section and removed it.

*Note appended 2026-09-25 08:27 IST by the hand (the CI records door of 2026-09-25 on #225, a person-data fact): this landed copy carries the build machine's home-directory path on 2 line(s); every copy landed by the seventh records landing and after it writes the path as `~`. The lines above are not rewritten (append-only).*
