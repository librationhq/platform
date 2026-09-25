# M-2b + M-3b — the instrument follow-ups · ORDINARY DOOR 4535 (Opus 5.5)

*Written 2026-09-25 08:02 IST (2026-09-25 02:32 UTC, from `date`). Door 4535. I built none of this unit. I spawned no agents, started no container, and changed nothing on the maker's branch. Every sabotage and plant ran in my own detached worktree `~/Work/.libration-platform-worktrees/door-4535`, or in memory, or in a `tempfile` tree. After each one I restored the tree with `git checkout -- .`. At the end, `git status --porcelain --ignored` printed 0 lines (the bytecode caches my first runs wrote were listed first, then removed with `git clean -fdX`), and HEAD was `d1deb55e5a2e596753105b9d65e03024fda65eae`. My scratch is only under `<scratch>/4535/`: `plant_ledger_4535.py`, `sabotage_ledger_4535.py`, `plant_map_4535.py`, `sabotage_map_4535.py`, `sabotage_map2_4535.py`, `sup_4535.py`, `roles_green_4535.py`, `rowdiff.py`, `wit4472.py`, `tree_shapes_4535.py`, `audit_4535.py`, a fictional `outside_4535.txt`, and the `*_out.txt` captures.*

## The mandate, item by item

### 1. Pinned, and the unit's shape
- `git ls-remote origin` → `d1deb55e5a2e596753105b9d65e03024fda65eae refs/heads/claude/m2b-m3b-instrument-followups-4534` and `d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8 refs/heads/main`. The merge-base with main is `d68cc7ad`.
- `git log --oneline origin/main..d1deb55e` → 5 commits: `9f6dbe81`, `8308dc6d`, `5e7e0627`, `5705a111`, `d1deb55e`.
- `git diff --stat origin/main..d1deb55e` → **exactly five files**: `ARCHITECTURE_MAP.md | 8`, `exchange/CAPABILITY_LEDGER.md | 30`, `packages/spine/tests/test_archmap.py | 108`, `packages/spine/tests/test_capability_ledger.py | 163`, `tools/archmap.py | 117`, totalling `5 files changed, 356 insertions(+), 70 deletions(-)`. `git diff --name-status … -- evals/ .github/ packages/spine/tests/` names only the two test modules, so nothing under `evals/` or `.github/` changed.
- **Trailers.** Each of the five commits ends with `Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3`, then `Co-Authored-By`, then `Claude-Session`, with no blank line between them (`git log -1 --format=%B`).

### 2. Both modules under `unittest`, from the worktree root
- `python3 -m unittest packages.spine.tests.test_capability_ledger packages.spine.tests.test_archmap -v` (Python 3.14.3) → `Ran 14 tests in 3.254s` / `OK`, exit 0. That is 3 ledger tests and 11 map tests, every one of them `ok`.
- Each module in the shard child's form:
  - `SPINE_TEST_WORKER=2 … test_capability_ledger` → `Ran 3 tests in 0.341s` / `OK`, `real 1.38`;
  - `SPINE_TEST_WORKER=4 … test_archmap` → `Ran 11 tests in 2.940s` / `OK`, `real 3.03`;
  - on 3.12.14, `test_archmap` → `Ran 11 tests in 2.595s` / `OK`, `real 2.70`.
- Neither module is slow.

### 3. The map is byte-equal to regeneration
Run as `LC_ALL=C PYTHONHASHSEED=random <py> tools/archmap.py --check`, from `cwd=~`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, and `check_rc=0` on each of 3.14.3, 3.12.14 and 3.9.6.

The committed map:
- ends `## Could not read` / `**0 shapes**` / `none`;
- has 50 route rows, the same as `origin/main`'s map (`grep -c "^| [A-Z]* | \`/"` → 50 and 50).

The map's diff is +4 −4:
- the header's READ/LISTS/NOT SEEN paragraph;
- §4's prose;
- §7's prose;
- the `proof/tsa.py` row, now `openssl cms -verify`, `openssl ts -query`, `openssl ts -reply`, `openssl ts -verify`.

I checked those four verbs against the source. `grep -n "OPENSSL\b"` finds six `[OPENSSL, …]` lists in `proof/tsa.py`, at :107, :122, :170, :184, :191 and :219. Their verbs are `ts -reply`, `ts -query`, `ts -verify`, `ts -reply`, `cms -verify` and `ts -reply`. Every `subprocess.run` in `store/` and `proof/` is now seen: anchor.py's five and verify.py's three are literal lists, and tsa.py's six go through the name.

### 4. The ledger's counts block equals the module's output
- `python3 -m packages.spine.tests.test_capability_ledger` exits 0. My script compared its output with the ledger's fenced `## Counts` block and printed **`EQUAL`**: `rows: 200`; the classes loop 14 · ac 69 · journey 20 · integration 19 · refusal 61 · scope 17; the states GREEN 53 · AMBER 59 · RED 58 · WAITS-FOUNDER 13 · SCOPE-PHASE-2 12 · SCOPE-PHASE-4 2 · SCOPE-PHASE-5 3 · SUPERSEDED 0.
- An independent `awk` over the table's last column and class column gives the same figures: `rows 200`, `state AMBER 59`, `state GREEN 53`, and so on.

### 5. Which rows the cure moved (`rowdiff.py`: `parse()` at `origin/main` and at the tip)
- `ids equal: True 200 200`. No row was deleted or reordered.
- Seven rows changed only their `evidence`, which adds DOOR-4472; each stays GREEN: R-S1.body, R-S1.forged, R-S1.oversize, R-S1.deflection, R-S1.handoff, R-S7.webhook and R-ALL.shield.
- One row changed its `capability` and `state`: **R-ALL.roles, GREEN → AMBER**.
- Nothing else changed. GREEN −1 and AMBER +1 matches the counts.

### 6. Every GREEN row's evidence shows its witness green, by full name (`green_pairs.txt`)
- **`GREEN rows: 53 pairs: 57 unmatched: []`.** Each pair's first matching line is a door or record line that names the module by its whole name beside `OK`, `Ran N tests` or `rc=0`, with no `FAIL`.
- The two modules that now rest on DOOR-4472 are matched there. One line reads ``test_cascade_cancel `Ran 22 tests in 16.829s` OK, test_api `Ran 23 tests in 34.092s` OK`` (4472:236). The per-module table rows are at :245 (`test_api Ran 23 tests … OK`) and :249 (`test_cascade_cancel Ran 22 tests … OK`).
- `wit4472.py` checks, by `ast`, `git show 2964a05c:…` for every witness of every row that cites 4472. All 20 witness defs are present in the classes the rows name, so the result is `OK` twenty times.

### 7. The door findings' shapes, planted in the real ledger (`plant_ledger_4535.py`, in memory; the counts are regenerated after each plant so the counts compare is never what refuses)

| Plant | Result (first refusal, verbatim) |
|---|---|
| control: the real ledger | `PASSES []` |
| door 4533 A13, the short name: a GREEN row (L-S7b), witness `test_intake`, evidence DOOR-4494 | REFUSED — ``GREEN evidence shows no green run of `test_intake` `` |
| door 4533 A13, the longer module: witness `test_console`, planted evidence line `test_console_holds \| Ran 27 tests \| OK` | REFUSED — `… no green run of \`test_console\`` |
| the same planted line, for a `test_console_holds` witness (a control) | `PASSES []` |
| counts: `rows:` right, one `state` line wrong (AMBER 59→60) | REFUSED — `counts: the \`## Counts\` block differs from the table` |
| counts: `rows:` right, two `state` lines wrong | REFUSED — the same |
| 4533 A14: door line `test_console_holds rc=1 Ran 27 tests FAILED` | REFUSED — `… no green run of \`test_console_holds\`` |
| 4533 A14: `test_console_holds was read, never run` | REFUSED — the same |
| 4533 A14: GREEN on a `test_third_party_verifier` witness only | REFUSED — `GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 …` |
| NEW-1: G-A9-a → SCOPE-PHASE-2 | REFUSED — ``a `ac` row or a map gap is Phase 1 and never names a later phase`` |
| NEW-2: AC-9 → SCOPE-PHASE-3 | REFUSED — the same |
| NEW-3: G-LS-1 → SCOPE-PHASE-2 | REFUSED — the same (`loop`) |
| NEW-3b: G-I-2g → SCOPE-PHASE-2 | REFUSED — the same (`integration` gap) |
| NEW-3c: SC-P1.dependency-register → SCOPE-PHASE-2 | REFUSED — `its id names Phase 1` |
| NEW-4: G-A9-a → SUPERSEDED→AC-9 | REFUSED — `that row's capability does not name G-A9-a` |
| NEW-5: G-A9-a → AMBER, `unsettled: x` | REFUSED — `` `unsettled:` on a row that is not one the record left unsettled `` |
| NEW-6: G-A9-a → AMBER, mechanism `packages.spine.worker::beat`, no witness | REFUSED — `AMBER names a mechanism and no witness` |
| G-A9-a → AMBER bare; → WAITS-FOUNDER; → GREEN bare | REFUSED, each |
| mine: R-S7b.store (refusal) → SCOPE-PHASE-2; J-1.appeals (journey) → SCOPE-PHASE-2; SC-standing → SCOPE-PHASE-2; SC-P1.judge-charter → SCOPE-PHASE-2; SC-P1.dependency-register → SCOPE-PHASE-1; SC-P2.sso → SCOPE-PHASE-4 | REFUSED, each |
| **mine: AC-9 with class `ac`→`scope` AND SCOPE-PHASE-3**; J-1.appeals journey→integration with `[absent]` and SCOPE-PHASE-2; R-S7b.store refusal→scope and SCOPE-PHASE-2 | **`PASSES []`**, each (advisory A4) |
| **mine: G-A7-a, G-LS-2, G-LS-1 (RED) → SUPERSEDED onto a row whose capability already mentions them, no other edit** | **`PASSES []`**, each (advisory A3) |
| ceiling (g), disclosed: G-A9-a → AMBER with an unrelated mechanism and a real unrelated witness; I-1 (AMBER integration) → SCOPE-PHASE-2 | `PASSES []`, as the maker disclosed |

### 8. Sabotages of the ledger checker, one hunk each, then restored (`sabotage_ledger_4535.py`)
Control: `(0, 'Ran 3 tests in 0.339s / OK')`. Every sabotage below reads `RED rc=1 … FAILED (failures=n)`:
- door 4533's five survivors, all now RED: **S4** (compare only the rows line), **S4b** (ignore the state lines), **R13b** (drop the FAIL exclusion), **R13c** (`GREEN_RUN` matches anything) and **R14b** (module-wide HEDGED keys stop matching);
- R13a (rule 13 removed), R10 (floors no longer fail closed);
- A13a (the short name matches again, failures=4) and A13b (a substring matches);
- N1 (`LATER_PHASE_CLASSES = CLASSES`), N2 (the `G-` clause dropped), N3 (the SC-P id rule off), N4 (supersession need not be named), N4b (named in its own capability), N5 (unsettled on any row), N6 (AMBER with a mechanism and no witness);
- U1 (an unsettled row in any state), dropping the PHASE_ONE pin, and P-ctl (the planted line never tracked).

**Two survivors (GREEN):**
- **A13c** drops only the left anchor `(?<!\w)` (advisory A6).
- **P-lies** skips the three planted lies. That is a sabotage of the witness, not of the checker, so it is expected to survive.

At the end, `restored: clean`.

### 9. The map door findings' shapes, planted in a `tempfile` tree (`plant_map_4535.py`)
- **Factory-built router** (`made = make_router()`; `@made.get('/p')`): printed `none`. Listed: `a route on a receiver not bound at module level to \`APIRouter(…)\` or \`FastAPI(…)\``.
- **Prefix set after construction:** printed `none`. Listed: `a \`prefix\` set after construction` and `a route on a router whose prefix could not be read`.
- **Call-list decorators** `@app.add_api_route`, `@app.add_route`, `@app.add_websocket_route`, `@app.mount` and `@app.include_router`: printed `none`. All five are listed, as `a route registered by \`…\`` or `\`mount\`/\`include_router\` used as a decorator`.
- **An openssl run through a bound name** (`SSL = shutil.which('openssl') or 'openssl'`; `[SSL, 'ts', '-query']`): `| \`proof/zz_ssl.py\` | — | \`openssl ts -query\` | — |`. It is seen.
- **Also refused or read correctly:**
  - a walrus rebinding (listed);
  - a `for` rebinding (listed);
  - an AnnAssign router, `a = b = APIRouter(prefix='/a')` and `fastapi.APIRouter(prefix='/a')`, each read with the right prefix;
  - `from fastapi import APIRouter as R` (listed).
- **Printed with a FALSE path and NOT listed** (advisory A5):
  - `from .other import router` after the construction prints `/a/x`, and so do `import other as router` and `class router: …`;
  - a parameter annotated `FastAPI` that is re-bound in its own body to `APIRouter(prefix='/z')` prints `/x`;
  - an outer `app: FastAPI` shadowed in a nested def by a local `APIRouter(prefix='/z')` prints `/x`.
- **Printed with a stale prefix, while the `.prefix` assignment line IS listed:** an alias (`r2 = router; r2.prefix = '/b'`), a subscript (`rs[0].prefix = '/b'`), and `app.router.prefix = '/b'` on a `FastAPI`-annotated parameter.
- **Product code today.** `tree_shapes_4535.py` (by `ast`, over `packages/spine` outside `tests/`) looked for an import, `def` or `class` that rebinds a router name, a re-bound or shadowed `FastAPI` parameter, and any `.prefix` store. It returned `[]`.

### 10. Sabotages of the generator, with the map REGENERATED under each so F1 cannot be what catches it (`sabotage_map_4535.py`, `sabotage_map2_4535.py`)
Control: `(0, 'Ran 11 tests in 3.081s / OK', [])`.

| Sabotage | Result, and the test that fails |
|---|---|
| M1 `.prefix` store not seen · M2 rebinding not seen · M3 any receiver read (two hunks) · M4 `FastAPI` param not read · M5 call-list decorator dropped · M6 mount/include_router decorators dropped | RED, `failures=1`, `test_a_router_the_reader_cannot_resolve_is_listed` |
| M7 openssl through a name not seen | RED, `test_an_openssl_run_through_a_name_is_seen` |
| M8 door 4531's σ2b (`*as of <today>*` in §8) · M9 a clock time in §2's prose · M10 a header date only when `api/app.py` exists | RED, `test_the_map_leaks_no_private_symbol_person_shape_path_or_stamp` |
| **M11** a §8 date only when `api/app.py` exists · **M11b** a §8 time only when `ROOT == _HOME` | **GREEN (survives)**, `Ran 11 tests … OK` (advisory A7) |
| **M12** `getattr(Path(<scratch>/outside_4535.txt), "read_text")()` inside `state_model()` | **GREEN at the tip.** The same sabotaged generator under `origin/main`'s test module is **RED**: `FAILED (errors=1)`, `test_the_generator_reads_only_its_walk`, `ValueError: '<scratch>/outside_4535.txt' is not in the subpath of …`. The control, `origin/main`'s F3 with a clean generator, is `0 OK` (advisory A2) |
| M12c the same `getattr` read of `START_HERE.md` (in repo) in `state_model()` | RED, `test_no_read_or_process_escapes_at_run_time` |
| M12d the out-of-repo `getattr` read placed in `routes()` instead | RED (`errors=1`), `test_the_generator_reads_only_its_walk` |
| M12e `io.FileIO(<out-of-repo>).read()` in `state_model()` | GREEN under **both** `origin/main`'s module and the tip's: the disclosed H8 ceiling, open before this unit |
| **M14** the first-construction filter removed (`if getattr(t, "id", "") not in prefix]` → `]`) | **GREEN (survives)**. On a double construction (`prefix='/a'`, then `prefix='/b'`) the tip lists all three lines; M14 prints `\| GET \| \`/b/x\` \|` for a route that is really `/a/x` (advisory A6) |

`status after: clean`, both times.

### 11. Red first, replayed
- At `9f6dbe81`: `Ran 3 tests in 0.348s` / `FAILED (failures=10)`. The lies that fail are NEW-1, NEW-2, NEW-3, NEW-3b, NEW-3c, NEW-4, NEW-5, NEW-6, "A13 a longer module's green run" and "A13 the short name inside a container's name (DOOR-4494:114)". At `8308dc6d`: `Ran 3 tests in 0.333s` / `OK`.
- At `5e7e0627`: two tests FAIL, `test_a_router_the_reader_cannot_resolve_is_listed` and `test_an_openssl_run_through_a_name_is_seen`, giving `Ran 11 tests in 2.767s` / `FAILED (failures=2)`. At `5705a111`: `Ran 11 tests in 2.847s` / `OK`.
- I returned to `d1deb55e` afterwards, and `git status --short | wc -l` → 0.

### 12. The sweep (read-only: `discover()` / `partition()` / `check_complete()` at `SPINE_SHARDS=6`)
- `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`.
- `test_archmap -> shard 4 of 6 position 2`; `test_capability_ledger -> shard 2 of 6 position 3`; `test_suite_integrity -> shard 2 of 6 position 19`.
- Neither module is in `HEAVY`. Both match `GLOB = "test*.py"`.

### 13. Security
- **The diff adds no import line.** `grep -nE '^\+\s*(import|from) '` over the diff's added lines exits 1 with no output.
- **An audit hook over both modules, in one process** (`audit_4535.py`): `ran 14 failures 0 errors 0`; `socket events: []`; `walled opens: []`.
  - Subprocesses: the two `<python> -c` probes of `test_archmap`, and `git -C <wt> ls-files`.
  - The only in-repo open outside the expected set is `verifier/__pycache__/verify_libration_export.cpython-314.pyc`. That comes from I-11's mechanism import, which predates this unit.
  - The opens outside the repository are the interpreter's own, plus relative names such as `api/`, `packages/` and `tests/`. My classifier joined those to my working directory: they are `shutil.rmtree`'s `dir_fd` opens of the planted `tempfile` trees. None is under the vault.

### 14. Leaks and person data
- `git diff origin/main..d1deb55e` → 361 lines beginning `+`.
- Home-directory paths:
  - `grep -cE` over the added lines, with a pattern of the macOS and Linux home prefixes, the temp prefix, `~/` and this machine's user name → `0` (`grep_added_rc=1`, meaning no match);
  - over each of the five whole files at the tip → `0` in each.
- Email or phone shapes (`[…]@[…]\.[A-Za-z]`, `NNN-NNN-NNNN`, `555-01`) over the added lines → `0`, `grep_rc=1`, run with no pipe.

### 15. The maker's §6, each reading
1. **The rule-13 anchor (the full module name as a whole token): SOUND.**
   - I re-measured its premise at the tip. A strict path-or-`::` marker would refuse **55 of 57** GREEN (row, module) pairs; the maker measured 56 of 58 before the move.
   - The whole-token rule refuses both of door 4533's A13 examples (§7).
   - Over 226 tracked door and record files, **0** lines pass without the left anchor that fail with it. The anchor's left half has no witness (A6).
   - Whether to adopt the anchor is the orchestrator's call, as the maker says.
2. **The ledger moved: SOUND for the seven DOOR-4472 rows (§5, §6); UNSOUND for R-ALL.roles.**
   - The premise "no tracked door names `test_access_matrix` beside a green run" is false. See A1.
3. **`UNSETTLED` is a pinned set that only shrinks: SOUND.** It mirrors `WAITS_FOUNDER`. As with that set, "only shrinks" is a comment and not a check, so a door reads the frozenset's diff.
4. **SCOPE-PHASE-n only on `scope` and `integration` rows, never on `G-` ids, and the `SC-P<n>.` rule: SOUND as far as it goes.**
   - Every plant I aimed at it was refused (§7).
   - It is keyed on the `class` column, which nothing ties to the id (A4).
5. **LISTED rather than NOT SEEN for factory-built and re-prefixed routers: SOUND.** Listing is the stronger choice. The header's claim to say *exactly* what is read, listed and not seen overreaches, though (A5).
6. **A parameter annotated `FastAPI` is read: SOUND for today's tree.** The route rows are the same 50 as `main`'s, with 0 shapes. The rule trusts the annotation and does not see the parameter re-bound (A5).
7. **F4 scans a planted generation plus the committed header: SOUND.**
   - M8, M9 and M10 are RED.
   - A stamp made only for the real tree outside the header survives (A7).
   - The same commit's `setUpClass` cache narrows F3 (A2), and §6 does not mention that.
8. **The trailers: SOUND.** All five commits carry the three trailers, contiguous (item 1).
9. **Not done, because not asked:** consistent with the brief.
10. **Not established:** agreed, and extended under "Could not verify" below.

### 16. Slips, and cost
- **I used `cd <worktree> && python3 -m unittest …` once**, for the brief's "from your worktree root". It was read-only and wrote nothing but ignored bytecode. Every later run used `PYTHONPATH=` or a subprocess `cwd=`.
- **My first runs wrote `__pycache__` directories** (ignored) into my own worktree. I listed them with `git status --porcelain --ignored` (only `__pycache__/` entries), removed them with `git clean -fdX`, and the recount was 0.
- **The door copies.** The scratchpad copies of doors 4531 and 4532 end before their `## Second re-check (042718c9)` sections. I read those sections from the tracked copies at the tip, `evidence/doors/m3-archmap-2026-09-25/DOOR-4531.md:286` and `BYPASS-4532.md:313`. Door 4533's `## Re-check (245b27a6)` is present in both copies.
- **Searches.** Every `git grep` carried the wall exclusions, and none printed a line from a walled path. One `grep -o` hit ugrep's complexity limit and printed an error, not content; I re-ran it in Python.
- **Cost:** this worker only, with no sub-agents and no containers. The session's remaining-token counter went from about 14.99M to about 14.75M, so about 0.24M tokens. That is approximate, not metered.

## BLOCKING

**None.**
- **Every tooth the maker claims turns RED under its sabotage.** That covers door 4533's five survivors, N1–N6 and M1–M10.
- **Every plant the brief named is refused, listed or seen.** That covers:
  - the short-name false positive;
  - the counts lie with `rows:` equal;
  - door 4533's three A14 lies;
  - a row leaving RED with no mechanism, witness or reason;
  - a factory-built router and a prefix set after construction;
  - a call-list decorator;
  - an openssl run through a bound name.
- **The ledger's state change is supported by its columns.** R-ALL.roles is AMBER with a mechanism and a witness named, and the checker would refuse it GREEN on the evidence it cites. Its stated reason is wrong; see A1.
- **The counts block equals the module's output.** Every GREEN (row, module) pair has a full-name green line: 57 of 57.
- **The committed map is byte-equal to regeneration** on three Pythons and prints no false path for the tree it describes: 50 routes, 0 shapes, and every openssl run in `store/` and `proof/` seen.
- **Both modules are swept by the six shards** (shard 4 and shard 2), in 3.0 s and 0.34 s.
- **No walled path is read,** and no socket, database or new import is reached.

## Advisory

- **A1. R-ALL.roles went GREEN → AMBER on a false premise, and the sentence the cure wrote into its capability is false. A tracked record the ledger already cites names `test_access_matrix` green by its full name.**
  - The capability, at `exchange/CAPABILITY_LEDGER.md:297`, says: "the one door that ran `test_access_matrix` green (DOOR-4522) records it only as `access_matrix`". The maker's §6.2 says there is "no tracked door naming `test_access_matrix` beside a green run", and that "the only other full-name line is `exchange/blind-investigation-2026-09-01/phase3-verdicts.md:125`".
  - Two tracked records contradict both claims:
    - `evals/records/door-page-lane-2026-08-28.md:84` reads "…test_access_matrix **6 OK** (75 surfaces live)…". This record is in the ledger header's own list of August records (`CAPABILITY_LEDGER.md:28`), and AC-2 and I-10 already cite it.
    - `evals/records/door-high-need-arm-2026-08-28.md:42` reads "…`test_tenant_coherence` + `test_access_matrix` run green (12 tests OK)."
  - Door 4533's rule for August records is that the witness `def` predates the run. At that record's commit, `5cd2279d` (2026-08-28), `AccessMatrixTest` holds 6 tests, including both of R-ALL.roles's witnesses. Both witness defs were added in `2423cd42`, on 2026-08-04. The mechanism `0116_the_role_that_rls_binds.sql` exists there too (`git cat-file -e` → 0).
  - Under the tip's own checker, with the original capability and the evidence `DOOR-4522.md; evals/records/door-page-lane-2026-08-28.md`, R-ALL.roles GREEN gives **`PASSES []`** (`roles_green_4535.py`).
  - The move is in the hedge direction, so the ledger under-claims by one GREEN; it does not over-claim. That is why this is advisory.
  - Cure: cite `evals/records/door-page-lane-2026-08-28.md` on R-ALL.roles and restore GREEN (the counts become GREEN 54, AMBER 58). Or keep AMBER and correct the sentence, so that it no longer says "the one door". Either way, correct §6.2 and the draft register entry, which both carry the false premise.
- **A2. The unit narrows an existing tooth, F3's in-process read spy, and does not disclose it.**
  - `5e7e0627` caches `state_model()` in `setUpClass` (`test_archmap.py:122–123`). So `test_the_generator_reads_only_its_walk` (`:152`) no longer observes any read made inside `state_model()` or the explorer it imports.
  - Driven as M12: a `getattr(Path(<out-of-repo>), "read_text")()` in `state_model()` is RED under `origin/main`'s test module (`ValueError … not in the subpath`) and GREEN under the tip's. The same read in `routes()` is still RED (M12d), and an in-repository read is still RED through the run-time hook (M12c).
  - I judged it not blocking because the class was already open at `origin/main`. `io.FileIO(<out-of-repo>).read()` in `state_model()` is GREEN under both modules (M12e). That is door 4532's H8 ceiling, which the module docstring now names. So no read becomes possible that was not possible before: the unit removes a redundant detection of one spelling.
  - It is still a checker narrowing, and it contradicts the maker's "Nothing was skipped or weakened" (§5). Cure, one line: run F3's spy over an uncached generation. For example, keep the original function in `setUpClass` and restore it on `self.am` inside that one test; it costs about 0.5 s. At minimum, the draft register entry names the narrowing.
- **A3. The NEW-4 cure accepts a supersession onto any row whose capability merely MENTIONS the id, so twelve RED rows can leave RED with a one-row edit.**
  - `_word(rid, by_id[target]["capability"])` (`test_capability_ledger.py:452`) asks only whether the id appears. The gap rows are typically named in their parent rows' prose.
  - `sup_4535.py` finds 12 RED rows that another row's capability names. G-A7-a → `SUPERSEDED→L-S3`, G-LS-2 → `SUPERSEDED→L-S4.close` and G-LS-1 → `SUPERSEDED→L-S5.verify`, each with evidence `GROUNDWORK.md` and no other edit, give **`PASSES []`**.
  - `_word` also matches a dotted child: `J-1` is "named" by a mention of `J-1.<suffix>` in L-S3.
  - The rule's comment, "the row that supersedes says so in its own words", claims more than the rule checks. No row is SUPERSEDED today (the count is 0).
  - Cure: require the words `supersedes <id>` in the target's capability; the fixture already writes "(supersedes R-1)". Or pin the SUPERSEDED pairs.
- **A4. Rule 17 is keyed on the `class` column, and nothing ties a class to its id, so relabelling the class takes a Phase-1 row to a later phase.**
  - With the counts regenerated, each of these gives `PASSES []`:
    - AC-9 with class `ac`→`scope` and SCOPE-PHASE-3;
    - J-1.appeals with class `journey`→`integration`, `[absent]` prefixed, and SCOPE-PHASE-2;
    - R-S7b.store with class `refusal`→`scope` and SCOPE-PHASE-2.
  - The diff shows the relabel, and so do the class counts, which a door reads. Ceiling (g) names scope and integration rows moved to a later phase, but not a row relabelled into those classes.
  - Cure: derive the class from the id's prefix. `AC-n` and `G-A*` are `ac`; `L-` and `G-LS` are `loop`; `J-` and `G-J` are `journey`; `R-` is `refusal`; `I-` and `G-I` are `integration`; `SC-` is `scope`. Or refuse SCOPE-PHASE-n on those id shapes directly.
- **A5. The header's new sentence claims more than the reader does: some rebinding shapes print a false path and are not listed.** The maker's §6.5 and the draft entry say the header "names exactly what is read, listed and not seen". The header says a router's name bound again, or bound inside a function, is LISTED "with every route". Planted (§9):
  - an import, `def` or `class` that rebinds a module-level router name prints the first prefix: `from .other import router` gives `/a/x`, and nothing is listed. The rebinding walk (`archmap.py:245`) sees only `ast.Name` stores.
  - a parameter annotated `FastAPI` that is re-bound in its body, or shadowed in a nested def, to `APIRouter(prefix='/z')` prints `/x`, and nothing is listed. The params rule (`:313`, `:325`) trusts the parameter for the whole function.
  - an alias or subscript `.prefix` store, or `app.router.prefix` on such a parameter, prints the stale prefix. The assignment line itself is listed, so this case is not silent.
  - None of these shapes is in product code today (`tree_shapes_4535.py` → `[]`). Door 4532's A13 recorded the same class as advisory.
  - Cure:
    - treat `Import`/`ImportFrom` aliases, and `FunctionDef`/`ClassDef` names, as rebindings;
    - drop a parameter from `params` when any `Store` of its name occurs in the function;
    - blind every router of a module in which any `.prefix` store occurs;
    - or name these shapes NOT SEEN in the header.
- **A6. Two of the cure's teeth have no witness.**
  - **(a) The first-construction filter** (`archmap.py:236`). Sabotage M14 removes it and survives. On a double construction it then prints `/b/x` for a route that is really `/a/x`, unlisted, where the tip lists all three lines. Cure: add a second `APIRouter(prefix=…)` of the same name to F8b's plant.
  - **(b) The left half of rule 13's whole-token anchor** (`test_capability_ledger.py:200`). Sabotage A13c survives. There is no real case today: no module name ends inside another after a word character, and 0 of 226 door and record files have a line where it matters. Cure: one planted lie such as `xtest_console_holds | Ran 27 tests | OK`.
- **A7. The stamp tooth still misses a stamp the generator makes only for the real tree, outside the header.**
  - M11 (a §8 date when `api/app.py` exists) and M11b (a §8 `HH:MM` when `ROOT == _HOME`) both survive with the map regenerated. The planted tree has no `api/app.py`, and the kept header scan does not reach §8.
  - F1 reddens later: a time on the next CI run, a date on the next calendar day. This is door 4531's A7 class, and it now needs a conditional.
  - Door 4531's suggested AST check, which refuses `datetime`/`date.today`/`time.` calls in `tools/archmap.py`, would close it.
- **A8. The draft register entry (maker §7) needs four corrections before the hand files it.**
  - It carries A1's false premise ("no tracked door names `test_access_matrix` green by its full name").
  - It omits A2's narrowing.
  - Its map bullet says a "function-local, imported … receiver … and a re-bound router name are listed with their routes", which A5's plants contradict for import, `def` and `class` rebinding and for a re-bound `FastAPI` parameter.
  - Its ledger bullet says "SUPERSEDED only onto a row that names it", which is accurate but weaker than it reads (A3).
- **A9. The openssl rule has edges, each within its stated definition and none present today.**
  - Not seen:
    - a top-level name bound to a path literal (`'/usr/bin/openssl'`);
    - a name imported from another module (`from .tsa import OPENSSL`);
    - a function-local name.
  - Misread: a top-level name bound to an unrelated expression that holds the literal. `X = {'tool': 'openssl', 'other': 'git'}` with `[X, 'status']` prints `openssl status`.
  - All 14 runs in `store/` and `proof/` today are seen correctly (item 3).

## Could not verify

- **Linux byte-equality under CI's Python 3.12.** I established it only on this Mac, under 3.14.3, 3.12.14 and 3.9.6. CI's shard-4 job is the witness.
- **The ledger module under 3.12.** Homebrew's 3.12 has no `psycopg`, which the ledger test imports through `test_console_route_guard` → `api/app.py`. That run errored at import (`ModuleNotFoundError: No module named 'psycopg'`), which is environmental; I ran the ledger module under 3.14.3 only.
- **Not run:**
  - the full shards 2 and 4, and any DB test;
  - `evals/check_landing.py`;
  - `test_suite_integrity`.

  The brief did not name them. The maker reports `check_landing` clean and the three-module run green; those stay the maker's claims.
- **The maker's "GREEN (survives) at `d68cc7ad`" column for S4, S4b, R13b, R13c, R14b and M8.** I ran every sabotage at the tip only. The base survival of those five ledger sabotages rests on door 4533's re-check and the maker's table, not on my runs. For A2 alone, I ran `origin/main`'s test module against the sabotaged tip generator.
- **Whether U2g's content (door 4472's tree `2964a05c`) is on `main` as a patch-equivalent.** `git merge-base --is-ancestor 2964a05c origin/main` → 1. The same holds for `9c4fcac5`, `3d713137`, `68351ac5` and `92bed13b` in the header's list, and the header marks only 4522's tree. The static witness check and the oracle's re-run are what bind the rows to `main`. I did not trace the landing.

SAFE
