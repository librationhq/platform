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

## Re-check (3df0d69f)

*Appended 2026-09-25 08:38 IST (03:08 UTC, from `date`). Same door (4535), same worktree. I spawned no agents and changed nothing on the maker's branch. Everything above this heading stands as the answer for `d1deb55e`, and I have left it as written.*

*How I worked:*
- *I moved the worktree with `git -C <worktree> fetch -q origin && git -C <worktree> checkout -q 3df0d69f`.*
- *The maker's §10 (the cure) is a claim, and I drove each item again myself.*
- *Every sabotage was restored with `git checkout -- .`. Every plant ran in memory or in a `tempfile` tree.*
- *At the end I listed the ignored files: only bytecode caches, 0 non-`__pycache__` entries. I removed them with `git clean -fdX`. After that, `git status --porcelain --ignored` printed 0 lines and HEAD is `3df0d69f468f94932aa78eb960610958fe791f16`.*
- *New scratch, only under `<scratch>/4535/`: `r2_plant_ledger_4535.py`, `r2_sabotage_ledger_4535.py`, `r2_plant_map_extra_4535.py`, `r2_sabotage_map_4535.py`, and the `r2_*`/`rf2_*` captures. The temporary `d1tool/` copy of `d1deb55e`'s generator was removed.*
- *My clean-ups touched only my worktree and `<scratch>/4535/`.*

### Pinned, and the unit's shape
- `git rev-parse HEAD origin/claude/m2b-m3b-instrument-followups-4534` gives `3df0d69f…` for both, and `origin/main` is still `d68cc7ad`.
- `git log --oneline d1deb55e..3df0d69f` lists four commits: `310ec7ff`, `fa44f0c4`, `e82820fe` and `3df0d69f`.
- `git diff --stat origin/main..3df0d69f` still names **exactly the same five files**: `5 files changed, 660 insertions(+), 74 deletions(-)`.

### The basics, again
- **Both modules pass.** `python3 -m unittest packages.spine.tests.test_capability_ledger packages.spine.tests.test_archmap -v` → `Ran 16 tests in 5.172s` / `OK`, exit 0, with 16 `… ok`: 3 ledger tests and 13 map tests.
- **The map is byte-equal to regeneration.** `LC_ALL=C PYTHONHASHSEED=random <py> tools/archmap.py --check` → `byte-equal to regeneration`, `check_rc=0` on 3.14.3, 3.12.14 and 3.9.6.
- **The counts block equals the module's output.** My script compared them and printed `EQUAL`: `state GREEN: 54`, `state AMBER: 58`.
- **The row diff against `origin/main`** (`rowdiff.py`) gives `ids equal: True 200 200`. The only changes are the `evidence` column of eight rows, all GREEN on both sides: the seven DOOR-4472 rows, and **R-ALL.roles, whose capability is now byte-identical to `main`'s**.
- **Every GREEN pair has a green line.** My independent scan uses the rule's own separators `[;,·]` and is stricter than the rule on `-`. It reports `GREEN rows 54 pairs 58 unmatched 0`. R-ALL.roles matches at `evals/records/door-page-lane-2026-08-28.md:84`.
- **Red first, replayed:**
  - `310ec7ff`: `Ran 3 tests` / `FAILED (failures=13)`. The failing lies are L1, L1b, L1c, L2, L2b, L3, L3b and G1–G5.
  - `fa44f0c4`: `OK`.
  - `e82820fe`: three tests FAIL, `test_a_router_the_reader_cannot_resolve_is_listed`, `test_an_openssl_run_through_a_name_is_seen` and `test_the_teeth_run_the_generator_unpatched`, giving `Ran 13 tests` / `FAILED (failures=3)`.
  - `3df0d69f`: `Ran 13 tests in 4.563s` / `OK`.
- **The sweep:** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_archmap` is in shard 4 at position 2; `test_capability_ledger` is in shard 2 at position 3.
- **Security:**
  - The diff adds one import, `+import types` in `test_archmap.py`, which is stdlib.
  - My audit hook over both modules: `ran 16 failures 0 errors 0`, `socket events: []`, `walled opens: []`. The subprocesses are the same three as before.
- **Leaks:** 665 added lines. Home prefixes: `0` (`home_rc=1`). Email or phone shapes: `0` (`pii_rc=1`).

### Each of my findings, driven again

| Finding | New state | Evidence (my runs at `3df0d69f`) |
|---|---|---|
| A1 (R-ALL.roles, false premise) | **CURED** | The row is GREEN. It cites `evals/records/door-page-lane-2026-08-28.md` beside DOOR-4522, and its capability is `main`'s exact words, so the false sentence is gone. The counts are GREEN 54 and AMBER 58, the same as `main`. The rule-13 match is at `:84`. |
| A2 (F3's spy narrowed by the cache) | **CURED, and DISCLOSED** | `setUpClass` no longer patches `self.am`; only the planted generators reuse §3's lines. The module docstring's F3c discloses "DISCLOSED NARROWING of `d1deb55e`". The new tooth `test_the_teeth_run_the_generator_unpatched` was red first. My **M12** (an out-of-repository `getattr(Path(…), "read_text")()` inside `state_model()`, map regenerated) is **RED**: `FAILED (errors=1)`, `test_the_generator_reads_only_its_walk`. |
| A3 (supersession by a mention) | **CURED** | My three one-row plants are each REFUSED with `does not name G-… as \`supersedes G-…\` — a mention is not a supersession`: G-A7-a→L-S3, G-LS-2→L-S4.close and G-LS-1→L-S5.verify. The two-row plant onto AC-9 is REFUSED (`that row is RED`). A capitalised `Supersedes` is REFUSED. Sabotages U1–U4 are RED. The new residual is A10. |
| A4 (class not bound to id) | **CURED** | AC-9 ac→scope, J-1.appeals journey→integration and R-S7b.store refusal→scope are each REFUSED with `the id names class \`…\` and the row says \`…\``. Sabotages C1 (the check removed) and C2 (`AC-` dropped from `ID_CLASS`) are RED. The new residual is A11. |
| A5 (header claims against the shapes) | **CURED for every shape I planted; three narrow residuals** | Every false-path shape from my first round is now listed: an import, `import as`, `def`, `class`, an alias `.prefix`, a subscript `.prefix`, a parameter's `.router.prefix`, a `FastAPI` parameter re-bound in its body or in a nested def, a walrus, a `for` and a tuple. The correct reads stay correct: AnnAssign, `a = b = APIRouter(…)` and `fastapi.APIRouter`. The product map is still 50 routes and 0 shapes. The residuals are A12 and A13. |
| A6a (the first-construction filter unwitnessed) | **CURED** | F8b plants `twice` at :30–:32. **M14 is RED** (`test_a_router_the_reader_cannot_resolve_is_listed`). |
| A6b (rule 13's left anchor unwitnessed) | **CURED** | The planted lie `xtest_console_holds \| Ran 27 tests \| OK` is REFUSED. **A13c is RED** (`failures=1`). |
| A7 (a stamp only for the real tree, outside the header) | **CURED** | F4b, `test_the_generator_calls_no_clock`. **M11 and M11b are RED**, and so is M11c (`__import__("date" + "time")`), because `"time"` is itself a named clock string. The ceiling F4b states, a clock through a computed name, stands. |
| A8 (the register entry's four corrections) | **DONE** | Maker §10.6: (1) R-ALL.roles "stays GREEN … An interim commit, `8308dc6d`, had moved it to AMBER on a false premise"; (2) "Disclosed narrowing, and its cure"; (3) the routes bullet names import, `def`/`class` and `except … as` re-bindings and the re-bound or shadowed `FastAPI` parameter; (4) "SUPERSEDED only onto a row whose capability says \`supersedes <id>\` and which is neither RED nor itself superseded". One residual word, "an import", is covered in A12. |
| A9 (openssl edges) | **CURED** | A path-literal name (`SSL = '/usr/bin/openssl'`) now prints `openssl ts -query`. The dict beside `'git'` now prints `—`. An imported name and a path literal inside the list print `—`, as §7's paragraph states. Sabotages K13, K-path and M7 are RED. The new narrowing is A14. |

### Sabotages at `3df0d69f`
Each sabotage was one hunk; the map was regenerated under each generator sabotage; everything was restored with `git checkout -- .`.

**The ledger** (`r2_sabotage_ledger_4535.py`). The control is `Ran 3 tests in 0.468s / OK`. All 23 are **RED**, and the tree ended `restored: clean`:
- counts and anchor: S4 · R13a · A13c · A13a;
- rule 20: G-SEG (the segments not split) · G-NOT (`NOT_GREEN` never matches) · each `NOT_GREEN` alternative dropped alone (FAIL, ERROR, `errors=`, `skipped=`, `Ran 0 tests`, `not OK`);
- class binding: C1 · C2;
- supersession: U1 (back to a mention) · U2 (a longer id allowed) · U3 (a RED target allowed) · U4 (a superseded target allowed);
- rule 17 and the rest: N1 · N5 · N6 · R14b · P-ctl.

**The generator** (`r2_sabotage_map_4535.py`). The control is `Ran 13 tests in 4.730s / OK`. All 17 are **RED**, and the tree ended `status after: clean`:
- stamps (`test_the_generator_calls_no_clock`): M11 · M11b · M11c;
- the unpatched spy (`test_the_generator_reads_only_its_walk`): M12;
- F8b, each: M14 · K-blindall · K-include · K-mount · K-star (`**`) · K-import · K-def · K-except · K-here (a re-bound parameter still read) · K-S24;
- F9: K13 · K-path · M7.

### Could not verify (re-check)
- As before, I did not establish Linux byte-equality under CI's 3.12, the full shards 2 and 4, any DB test, `check_landing` or `test_suite_integrity`. The maker reports `check_landing` clean over 9 commits and the three-module run green (§10.5); those remain the maker's claims.
- `test_archmap` now takes about 4.6 s (`Ran 13 tests in 4.563s`). I did not re-measure shard 4's total.

### BLOCKING (re-check)

**None.**
- **Every finding of mine is cured,** each driven by the plant or sabotage that showed it: A1, A2, A3, A4, A5 for every shape planted, A6a, A6b, A7, A8 and A9.
- **The cure's new teeth all bite:** 23 of 23 ledger sabotages and 17 of 17 generator sabotages are RED.
- **Both modules are green** and the map is byte-equal on three Pythons: 50 routes, 0 shapes.
- **The ledger's states match the module.** The counts equal the module's output, the ledger matches `main` except for eight evidence cells, and every GREEN (row, module) pair has a clean full-name green line: 58 of 58.
- **The unit is still swept and safe:** swept by shards 4 and 2, no walled read, no socket, no side-effecting import.
- **The residuals below are all planted shapes.** None is present in the tree today, and each needs an edit a door reads in the diff.

### Advisory (re-check)

- **A10. A supersession said in words can still move a Phase-1 gap to a later phase, or to the founder's queue, with two edits.**
  - Rule 19 refuses a RED or superseded target, but it accepts a target in `SCOPE-PHASE-n` or `WAITS-FOUNDER`.
  - Planted, with the target's capability given `(supersedes G-A9-a)` and G-A9-a set to `SUPERSEDED→<target>`, each gives **`PASSES []`**:
    - G-A9-a → `SUPERSEDED→SC-P2.sso` (SCOPE-PHASE-2);
    - G-A9-a → `SUPERSEDED→G-A6-c` (WAITS-FOUNDER);
    - G-A9-a → `SUPERSEDED→L-S3` (AMBER), by design.
  - The first two reach a state that rule 17 or `WAITS_FOUNDER` would refuse to G-A9-a directly.
  - Cure: refuse a target whose state the superseded row could not hold itself, which applies rule 17 and `WAITS_FOUNDER` through the supersession.
- **A11. A gap row can leave the queue by changing its id.** Rule 18 binds the class to the id, but nothing pins the set of ids.
  - Each of these plants gives **`PASSES []`**:
    - G-A9-a renamed `SC-P2.asof`, class `scope`, SCOPE-PHASE-2;
    - G-A9-a renamed `I-99`, class `integration`, `[absent]` prefixed, SCOPE-PHASE-2.
  - The header says "The map's 67 gaps are rows `G-<gap id>`" (`CAPABILITY_LEDGER.md:51`), and 67 `G-` rows exist today. Rule 10 pins only the ratified `AC-n` ids.
  - Cure: pin the 67 `G-` ids as a set that only shrinks by a landing, as `WAITS_FOUNDER` is pinned. Or refuse a `G-` id count below the pinned one.
- **A12. Three rebinding shapes still print the first prefix, unlisted, and the header does not name them.**
  - The three shapes, each printing `| GET | \`/a/x\` |` with nothing listed:
    - `from .other import *` after the construction;
    - `globals()['router'] = …`;
    - `setattr(sys.modules[__name__], 'router', …)`.
  - The header and the register entry say a name "re-bound … by … an import" is listed, and a star import is an import. Its NOT SEEN list names a `getattr`, a prefix given by `setattr` and a `match` capture, but not these.
  - Not in product code (the tree scan returned `[]` before this round, and this round changed no product module).
  - Cure: treat `ImportFrom` with `*` as re-binding every router name of the module, and name `globals()` or `setattr` re-binding NOT SEEN. A comprehension variable named like a router is now listed, which is a harmless over-listing.
- **A13. A same-module router included into the app with `prefix=` still prints its routes without that prefix; only the include line is listed.**
  - Planted as `router = APIRouter(prefix='/a')`, `@router.get('/x')`, `app.include_router(router, prefix='/v1')`: printed `| GET | \`/a/x\` |`, listed only `an \`include_router\` with a \`prefix=\``.
  - This is the case the cure closed for a `.prefix` set through an alias (`blind_all`): the line is listed and the path is stale. It predates this unit.
  - The cross-module form falls under neither list. The NOT SEEN list names only a router "another module includes into a router", not one included into an app with `prefix=`.
  - Cure: blind the included router when the include carries `prefix=`, and add "into an app with `prefix=`" to the header's cross-module NOT SEEN.
- **A14. The tightened openssl rule no longer sees a common idiom that `d1deb55e` saw.**
  - `SSL = os.environ.get('OPENSSL_BIN', 'openssl')` with `[SSL, 'ts', '-query']` printed `openssl ts -query` under `d1deb55e`'s generator and prints `—` under `3df0d69f`'s. I loaded both generators on one planted tree.
  - It follows from the stated rule ("every string literal is `\"openssl\"` or a path ending `/openssl`"). But §7's NOT SEEN sentence does not name it, and door 4531's A1 was exactly this silent under-report class.
  - `proof/tsa.py`'s binding holds only `"/opt/homebrew/bin/openssl"` and `"openssl"`, so today's row is unchanged.
  - Separately, a list literal headed by `"openssl"` anywhere counts as a run: `SSL = ['openssl']` prints a bare `openssl` beside `openssl ts -query`.
  - Cure: name "a binding that holds any other string" in §7's NOT SEEN sentence. Or accept a call whose last positional default is the literal.
- **A15. Rule 13 still takes a bare `Ran N tests` as green, so a line that reports a failure in other words passes. No GREEN row needs the bare marker.**
  - Planted evidence lines, each **`PASSES []`** for a `test_console_holds` witness:
    - `test_console_holds rc=1 Ran 27 tests`;
    - `test_console_holds Ran 27 tests: 3 failures`;
    - `test_console_holds Ran 27 tests (exit 1)`;
    - `test_console_holds Ran 27 tests, failed`.
  - `NOT_GREEN` is case-sensitive and has no `rc=[1-9]` or `exit [1-9]`.
  - Of the 58 GREEN (row, module) pairs, **0** rest on `Ran N tests` alone: every one has `OK`, `rc=0` or `all OK` in the module's segment on a clean line.
  - Cure, free: drop the bare `Ran \d+ tests?` from `GREEN_RUN`. Or add `(?i)fail`, `rc=[1-9]` and `exit [1-9]` to `NOT_GREEN`.

SAFE

## Re-check (574820f9, the re-cut on main fc6859d8) — 2026-09-25 10:01 IST (04:31 UTC)

*Door 4535, on the coordinator's word, with times from `date`. I spawned no agents and did not touch `main` or the r2 branch.*

*How I worked:*
- *I moved my door worktree with `git fetch -q origin && git checkout -q 574820f9`, detached.*
- *I added a throwaway worktree of `574820f9` under `<scratch>/4535/wt-574820f9` (`git worktree add --detach`) and applied the landing step there.*
- *Afterwards I removed it with `git worktree remove --force`. Its only change had been the fix script's edit to `exchange/CAPABILITY_LEDGER.md`, and `git worktree list` no longer names it.*
- *My door worktree ends clean at `574820f9120c1ff75c5a5b2212cd10d38209a4ec`: `git status --porcelain --ignored` printed 0 lines.*

**Pinned.**
- `origin/main` = `fc6859d8c74b04472e630a1965b47e11c77f19cc`. Main moved `d68cc7ad → fd1052fc → fc6859d8`.
- `origin/claude/m2b-m3b-instrument-followups-4534-r2` = `574820f9120c1ff75c5a5b2212cd10d38209a4ec`, with merge-base `fc6859d8`.
- `git log --oneline origin/main..574820f9` lists the nine commits, in order: `e1ed28ee fcd674a6 d5fc5e74 66e68929 1ea268d8 f52ef55d c5618352 facf7ebe 574820f9`.
- `git diff --stat origin/main..574820f9` → the same five files, `660 insertions(+), 74 deletions(-)`.

### (1) The three instrument files: byte-identical
- `git diff --stat 3df0d69f 574820f9 -- tools/archmap.py packages/spine/tests/test_archmap.py packages/spine/tests/test_capability_ledger.py` printed nothing. `git diff --quiet …` gave rc=0.
- The blob ids are equal at both tips: `tools/archmap.py` `4baebae24c98…`, `test_archmap.py` `feadc8585a13…`, `test_capability_ledger.py` `831268aeef1e…`.
- **`ARCHITECTURE_MAP.md` is also identical between the tips** (`git diff --quiet 3df0d69f 574820f9 -- ARCHITECTURE_MAP.md` → 0).
- **Main changed nothing the map reads.** `git diff --quiet d68cc7ad fc6859d8 -- ARCHITECTURE_MAP.md packages/spine db/migrations tools/archmap.py` → 0.
- At `574820f9`, `--check` → `byte-equal to regeneration`, rc=0 on 3.14.3, 3.12.14 and 3.9.6. `test_archmap` → `Ran 13 tests in 4.661s` / `OK`.
- **Commit by commit** (`git patch-id --stable` and subjects, re-cut against original): seven of the nine carry equal patch-ids. The two that differ are `fcd674a6` (for `8308dc6d`) and `c5618352` (for `fa44f0c4`).
  - Their changed lines in `test_capability_ledger.py` are identical to the originals'.
  - In `CAPABILITY_LEDGER.md` the only differing line is the counts block's `state AMBER:` line, because main's count is one higher.
  - All nine carry `Landing-Basis`, `Co-Authored-By` and `Claude-Session`, and all nine subjects are equal.

### (2) What differs in the ledger between the tips: main's own rows and main's counts, nothing else
Compared as lists of `-U0` changed lines:
- `3df0d69f..574820f9` has 22 changed lines, and **it equals `d68cc7ad..fc6859d8`, main's own change: `True`**.
- The unit's own change is `d68cc7ad..3df0d69f` on the old main and `fc6859d8..574820f9` on the new one, 28 lines each. **They are equal: `True`.**
- So the re-cut is the unit's patch applied unchanged to main's ledger.

Main's change consists of:
- records door 4537's A7 note line;
- the counts block, now `rows: 204`, `class loop: 16`, `class journey: 22`, `state AMBER: 59`, `state RED: 61`, `state WAITS-FOUNDER: 12`, `state SUPERSEDED: 1`;
- five hand rows:
  - `L-S4.machine-done` (loop, AMBER, `unsettled: …`);
  - `L-S7.zero-audience` (loop, RED);
  - `G-J1-b2` (journey, RED, mechanism `—`);
  - `J-1.outsider` (journey, RED);
  - `G-J1-b`, moved from WAITS-FOUNDER to `SUPERSEDED→G-J1-b2`, with evidence `exchange/RULINGS_2026-09-25.md; exchange/DOCKET-2026-09-25.md`.

At `574820f9` the typed counts equal the module's output: `_counts_in(text) == counts_block(rows)` → `True`.

### (3) The module fails on exactly the hand's two rows, and the prepared landing step does not cure the second
**At `574820f9` as pushed:** `python3 -m unittest packages.spine.tests.test_capability_ledger` → `Ran 3 tests in 0.463s` / `FAILED (failures=1)`, rc=1. `check()` returns exactly **2 refusals**:
- `L-S4.machine-done: \`unsettled:\` on a row that is not one the record left unsettled (\`UNSETTLED\`) — an unbuilt row is RED`
- `G-J1-b: \`SUPERSEDED→G-J1-b2\`: that row's capability does not name G-J1-b as \`supersedes G-J1-b\` — a mention is not a supersession`

The other three hand rows pass.

**The landing step.**
- I read it whole. The scratchpad copy and the copy kept at `exchange/session-prepared-2026-09-25/ledger-hand-rows-fix.py` on `claude/checkpoint-continuation-20260923` (tip `40b17e12…`) are identical: `cmp` rc=0, sha256 `e9819ba869f6b794…`.
- I applied it as `python3 <scratch>/ledger-hand-rows-fix.py <scratch>/4535/wt-574820f9`. **Exit status 1.** It printed `the hand's two rows re-stated; counts: rows: 204 · … · state GREEN: 54 · state AMBER: 58  | module: RED`. Its own print cuts the counts at 160 characters.
- The module then gives `Ran 3 tests in 0.452s` / `FAILED (failures=1)`, rc=1.
- The counts the module prints (`__main__`, rc=0), which the script pasted into the block: `rows: 204 · class loop: 16 · class ac: 69 · class journey: 22 · class integration: 19 · class refusal: 61 · class scope: 17 · state GREEN: 54 · state AMBER: 58 · state RED: 62 · state WAITS-FOUNDER: 12 · state SCOPE-PHASE-2: 12 · state SCOPE-PHASE-4: 2 · state SCOPE-PHASE-5: 3 · state SUPERSEDED: 1`.
- `check()` now returns **1 refusal**: `G-J1-b: \`SUPERSEDED→G-J1-b2\`: that row is RED — a superseded row's capability moves to a row that is neither RED nor superseded`.

**Row by row:**
- **`L-S4.machine-done`: re-stated lawfully.**
  - It is RED, with mechanism `—`, no witness, evidence `exchange/RULINGS_2026-09-25.md` (tracked; `## 115 · MACHINE-\`done\` STAYS` is at :54), and no `unsettled:`.
  - The capability now says "Not built as promised … a witness unit is owed". Its citation "docket 2026-09-24 line 22" matches that line ("the store still accepts a machine `done` (actor `system_job`) with no `actor_ref`").
  - `UNSETTLED` stays a set that does not grow. AMBER → RED is the conservative direction, and it is the only state these columns admit without a witness.
- **`G-J1-b`: NOT cured.** The script appends "— supersedes G-J1-b (ruling 116 …)" to G-J1-b2's capability, which meets the words half of rule 19. But G-J1-b2 is itself RED, and rule 19 refuses a RED target (door 4536's L3, refused by `fa44f0c4`'s code, byte-identical here).
- **G-J1-b is the only thing left.** In memory, on the fixed ledger with the counts regenerated, setting G-J1-b to `RED` → `[]`, and setting it back to `WAITS-FOUNDER` (still in the `WAITS_FOUNDER` pin) → `[]`.

### (4) What my first report's grounds now read differently
- **The code facts carry over; the green control does not yet.** Every sabotage and plant result I recorded at `3df0d69f` is a fact about code that is byte-identical here: 23 of 23 ledger sabotages and 17 of 17 generator sabotages RED, plus the refused plants. But each ledger sabotage's "control: OK" is **not** true at `574820f9`, because the real ledger fails. The ledger module has no green control on this tip until B1 is cured.
- **The counts I quoted are superseded by main's rows.** "GREEN 54, AMBER 58, rows 200" is no longer the tip's block. At `574820f9` it is 204 / 54 / 59 / 61 / 12 / 1, and after the step it is 204 / 54 / 58 / 62 / 12 / 1, as in (3).
- **GREEN evidence still holds.** With the rule's separators, my stricter hyphen-aware anchor and `OK`/`rc=0`/`all OK` only, the result is `GREEN rows 54 pairs 58 unmatched 0`. R-ALL.roles still matches at `evals/records/door-page-lane-2026-08-28.md:84`.
- **The sweep is unchanged:** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`; `test_archmap` in shard 4 at position 2, `test_capability_ledger` in shard 2 at position 3.
- **Leaks:** the lines `574820f9` adds against `origin/main` carry `0` home-path prefixes (`home_rc=1`).
- **My re-check's A11 now reads differently.** The ledger has **68** `G-` rows. `G-J1-b2` is a hand gap, not one of the map's 67, while the header still says "The map's 67 gaps are rows `G-<gap id>`" (`CAPABILITY_LEDGER.md:53`). A pin must name the map's 67 ids, not count `G-` rows.
- **`WAITS_FOUNDER` still pins `G-J1-b`,** which main moved out (12 WAITS-FOUNDER rows). The pin can shrink by one. It is harmless as it stands: it allows the state and does not require it.

### BLOCKING (re-check, 574820f9)

**B1. The landing as prepared, `574820f9` plus the step `ledger-hand-rows-fix.py`, leaves the ledger module RED, and the step's second re-statement is not lawful under the unit's own rule 19.**
- **The evidence.** The step exits **1**, and `test_capability_ledger` gives `FAILED (failures=1)`. The one remaining refusal is `G-J1-b: \`SUPERSEDED→G-J1-b2\`: that row is RED`.
- **What would land.** The branch as pushed fails on two rows. After the step it fails on one. The oracle and CI would refuse it: it fails closed, and no false state gets through. But the landing cannot go green as briefed.
- **Why the rows clash with the rule.** Main's `G-J1-b → SUPERSEDED→G-J1-b2` is the hand's honest record of ruling 116: the question G-J1-b waited on is answered, and G-J1-b2 carries the owed work. It meets the rule's RED-target clause, which exists to stop two unrelated gaps laundering each other out of RED (door 4536's L3). This rests on the hand's rows and the unit's rule, not on a founder ruling, so it is the orchestrator's engineering call.
- **First recommendation:** a pinned exception, door-read like `PHASE_ONE`, for example `SUPERSEDED_ONTO_RED = {"G-J1-b": "ruling 116 of 2026-09-25"}`, checked where rule 19 refuses a RED target. It keeps main's honest row and the rule's teeth. It is a checker change, so it needs ruling 64's door and a register line.
- **Second recommendation, data only, lands now:** re-state G-J1-b as RED, with its capability saying ruling 116 re-framed it and G-J1-b2 carries the work (in memory → `[]`). It over-counts RED by one promise, which is the conservative direction.
- **Not recommended:** `WAITS-FOUNDER` also passes (`[]`), but it would claim a wait his ruling ended.
- **After either:** re-run the module and the counts before the landing.

### Advisory (re-check, 574820f9)

- **A16. The landing step itself has three small edges; none changed today's result.**
  - It reads and writes the ledger with no `encoding=` (`p.read_text()`, `p.write_text(...)`), and the ledger carries `→`, `×` and `—`. It round-trips under this machine's UTF-8 locale, not under a non-UTF-8 one.
  - Its printout cuts the counts at 160 characters, so the `RED` and `SUPERSEDED` lines never show in its own line.
  - Its guard `"supersedes G-J1-b" not in c[2]` is a substring test, which a capability saying `supersedes G-J1-b2` would also satisfy.
  - Cure: pass `encoding="utf-8"`, print the whole block, and test with rule 19's own regex.
- **A17. My earlier findings on `3df0d69f` otherwise stand unchanged, because the code is identical.** That covers A10–A15, including the rule-19 residual A10: a supersession onto a SCOPE-PHASE or WAITS-FOUNDER target still passes. B1's first recommendation adds a second pinned route through rule 19. Both belong in one register line, so the door reading the next checker change sees the rule's whole shape.

### Could not verify (re-check, 574820f9)

- **I did not read the first landing attempt, #231,** or its refusal. The coordinator's account of it is not established by me.
- **Not run:**
  - CI and Linux byte-equality;
  - the full shards;
  - any DB test;
  - `evals/check_landing.py` over the nine re-cut commits;
  - `test_suite_integrity`.
- **The sabotage tables on the fixed ledger were not re-run.** The code is byte-identical to `3df0d69f`, where I ran them. A green control on this tip exists only after B1's cure.

REFUSED

## Re-check (the hand's step v2 on 574820f9) — 2026-09-25 11:57 IST (06:27 UTC)

*Door 4535, on the coordinator's word, with times from `date`. I spawned no agents and did not touch `main` or the r2 branch.*

*How I worked:*
- *I added a fresh throwaway worktree of `574820f9` at `<scratch>/4535/wt2-574820f9` (`git worktree add --detach`) and ran the step there.*
- *Afterwards I removed it with `git worktree remove --force`. Its only change had been the step's edit to `exchange/CAPABILITY_LEDGER.md`, and `git worktree list` no longer names it.*
- *My door worktree is unchanged and clean at `574820f9`: `git status --porcelain --ignored` printed 0 lines.*

**Pinned.**
- `origin/main` = `fc6859d8`.
- The r2 branch = `574820f9`.
- `claude/checkpoint-continuation-20260923` = `71f087b9d31efb67b921f4c4bb4b39d9c9c1b643`.

The step exists in two copies: `<scratch>/ledger-hand-rows-fix.py`, and `exchange/session-prepared-2026-09-25/ledger-hand-rows-fix.py` at `71f087b9`. They are identical: `cmp` rc=0, sha256 `7b107e17504aa1c8…`.

### What the step does (read whole)
- **(a) L-S4.machine-done** becomes RED, with the same text and evidence as v1.
- **(b) G-J1-b** gets a new capability, evidence `exchange/RULINGS_2026-09-25.md`, and state RED.
- **(c) G-J1-b2 is deleted:** `k=find("| G-J1-b2 |"); del rows[k]`.
- **(d)** it regenerates the counts block from the module's `__main__` output, runs the module, and exits with the module's status.

### Run, exit status, counts, diff
- `python3 <scratch>/ledger-hand-rows-fix.py <scratch>/4535/wt2-574820f9` → **exit 0**. It printed `… counts: rows: 203 · … · state WAITS-FOUNDER: 1 | module: OK`.
- `test_capability_ledger` → `Ran 3 tests in 0.477s` / `OK`, rc=0. `check()` returns `[]`, and the typed counts equal the module's output (`True`).
- **The counts, from the module's `__main__` (rc=0):** `rows: 203 · class loop: 16 · class ac: 69 · class journey: 21 · class integration: 19 · class refusal: 61 · class scope: 17 · state GREEN: 54 · state AMBER: 58 · state RED: 62 · state WAITS-FOUNDER: 12 · state SCOPE-PHASE-2: 12 · state SCOPE-PHASE-4: 2 · state SCOPE-PHASE-5: 3 · state SUPERSEDED: 0`.
  - **The relayed "state WAITS-FOUNDER: 1" is a truncation.** The step's own print cuts the block at 200 characters, and that cut falls inside "12". The true count is **12**. This is my A16's print cut, and it produced a wrong figure in the relay.
- `git diff --numstat` → `7 8 exchange/CAPABILITY_LEDGER.md`. The changed lines are:
  - the counts: `rows 204→203`, `journey 22→21`, `AMBER 59→58`, `RED 61→62`, `SUPERSEDED 1→0`;
  - the L-S4.machine-done row, re-stated;
  - the G-J1-b row, re-stated;
  - the G-J1-b2 row, **removed**.

  After the step there are 67 `G-` rows.
- **With the green control restored, the checker still bites.** I re-ran my 23 ledger sabotages (`r2_sabotage_ledger_4535.py`) against the fixed ledger in the throwaway worktree. Control: `(0, 'Ran 3 tests in 0.472s / OK')`. All **23 of 23 are RED**. The test module was restored after each run.

### Does removing the interim row offend a rule of the ledger or its header? Yes.
- The ledger's header, at `574820f9` and on `main`, `CAPABILITY_LEDGER.md:84`, reads: "**Append-only in spirit.** A row is never deleted. A superseded row keeps its id, its state becomes `SUPERSEDED→<id>`, and its `evidence` names the landing that superseded it."
- The design the brief names as the law says the same, in §2.1's Law: "append-only in spirit (a row is never deleted; a superseded row is marked with the landing that superseded it)". That design was adopted by rulings 100–113.
- G-J1-b2 is a row that landed on `main` in #230, at `fc6859d8`. The step deletes it.
- **The checker cannot see a deletion.** In memory, on the fixed ledger with the counts regenerated, deleting any row gives `[]  PASSES`. I tried G-A9-a, J-1.appeals and G-LS-1. So the module goes green while the ledger breaks the one law of its own that protects the queue.
- **The relay of my finding needs one correction.** My A11 said that "a pin must name the map's 67 ids, not count `G-` rows". The header's sentence "The map's 67 gaps are rows `G-<gap id>`" was **true** with 68 `G-` rows, because every one of the map's 67 gaps was a row. Nothing in my A11 asked for a row's removal. The docket line at `71f087b9` (10:09 IST) says "The header's 67 is true again", which reads my finding as saying the header was false. It never was.

### Is G-J1-b's new text true to ruling 116 and to door 4537's A6? Yes, with one citation that does not yet resolve on `main`.
- **"Email opt-out is per channel, as today".** Ruling 116 (`RULINGS_2026-09-25.md:57–58`) reads: **Selected: "Per-channel opt-out, as today"**.
- **"email opt-out arrives with the first email's own link".** This is verbatim from the ruling's *As offered* text.
- **"ruling 102's cross-channel STOP question closes with it".** Ruling 102 (`:11–12`) names "STOP across channels" among the four promise items that are his, and 116 rules that one: "STOP withholds only the channel it arrived on".
- **"no production route lets a member opt out of email before a first email".** These are the ruling's asked words.
- **"the email body has no opt-out logic (door 4537 A6)".** Door 4537's A6 reads "render_body has no opt-out logic (read at `templates.py:500-560`)". I checked by `ast`: `render_body` spans `templates.py:500–559`, and it contains no `unsubscribe`, `opt-out` or `stop` token.
- **"Owed: the opt-out link in every first email and the witness that using it withholds email and nothing else".** This matches the hand's reading recorded under 116 ("every first email carries a working opt-out, witnessed") and the per-channel promise.
- **The row as a whole:** RED, mechanism `—`, no witness, evidence tracked. That is the shape door 4537 A6's cure asked of the owed-work row. A6's other reading, a superseded row naming its landing, no longer applies, because G-J1-b is not superseded.
- **The citation that does not resolve yet.** The parenthesis cites "docket 2026-09-25" for the fold-back. On `main`, `DOCKET-2026-09-25.md:197` says the opposite ("G-J1-b … is superseded by G-J1-b2"). The fold-back line exists only on the checkpoint branch (`71f087b9`, the 10:09 IST line). So the row cites a docket line that is not on `main` until that records landing.

### What my earlier grounds now read differently
- **The instrument code and the map have not moved.** The three instrument files are byte-identical to `3df0d69f` (the previous section), and the step touches only the ledger. My sabotage results stand, and on the fixed ledger the control is green again (23 of 23 RED above).
- **L-S4.machine-done's re-statement is unchanged from v1 and lawful:** RED, `—`, no `unsettled:`, ruling 115 cited, and `UNSETTLED` does not grow.
- **The earlier B1 (G-J1-b onto a RED row) no longer arises,** because v2 removes the supersession. It is replaced by B2 below: the price of avoiding rule 19 is a deletion.
- **A16 stands.** The step still reads and writes without `encoding=` and still cuts its own print, which is what produced the wrong "WAITS-FOUNDER: 1".

### BLOCKING (re-check, the step v2)

**B2. The step deletes a landed ledger row, against the ledger's own law and the adopted design's.**
- G-J1-b2, landed on `main` by #230, is removed. `CAPABILITY_LEDGER.md:84` says "A row is never deleted", and the design's §2.1, adopted by rulings 100–113, says "a row is never deleted".
- The module goes green (exit 0, `[]`) only because nothing pins the row ids: deleting any row passes. This is the queue-gaming vector the append-only law exists to stop, used here with honest intent.
- **Why no honest representation passes without a checker change.** Consider the one gap, "email opt-out owed", that ruling 116 re-framed:
  - main's `G-J1-b → SUPERSEDED→G-J1-b2 (RED)` is refused by rule 19's RED-target clause;
  - so is the reverse, `G-J1-b2 → SUPERSEDED→G-J1-b (RED)`;
  - G-J1-b RED beside G-J1-b2 RED counts one promise twice;
  - WAITS-FOUNDER claims a wait his ruling ended;
  - deletion breaks :84.
- **First recommendation:** a checker change under ruling 64, with one door and a register line: a pinned, door-read exception to rule 19's RED-target clause, for example `SUPERSEDED_ONTO_RED = {"G-J1-b": "ruling 116 of 2026-09-25"}`, a set that only grows by an edit a door reads. Keep main's rows as landed, with G-J1-b2's capability saying `supersedes G-J1-b`, and re-state L-S4.machine-done RED as in v1 and v2. No row is deleted, and rule 19 keeps its teeth for every other pair. The same line could carry my A11 cure: pin the map's 67 `G-` ids and refuse a missing one, which would also make :84 mechanical.
- **Second recommendation:** if the hand prefers to fold G-J1-b2 back, that amends a law the founder adopted (:84 and §2.1). By START_HERE's third law it is a fork for him, with the options above, not a fix at the landing.

### Advisory (re-check, the step v2)

- **A18. Correct three relays before they reach a record.**
  - The counts relay: WAITS-FOUNDER is 12, not 1. That figure came from the step's 200-character print cut.
  - The docket line at `71f087b9`, 10:09 IST: my A11 did not find the header's "67" false, and did not ask for a removal.
  - G-J1-b's "docket 2026-09-25" citation needs the fold-back line (or its successor under B2's cure) on `main` in the same landing or before it. `DOCKET-2026-09-25.md:197` on `main` says the opposite.

### Could not verify (re-check, the step v2)

- I did not read pull request #231 or #232, or the CI door's refusal of #232 that the docket at `71f087b9` names.
- I did not run the map module or `--check` again for this step. The step touches only the ledger, and both were green and byte-equal at `574820f9` in the previous section.
- Not run: CI, the full shards, DB tests, `check_landing` and `test_suite_integrity`.

REFUSED

## Re-check (the tenth commit 9eebc2f6, rules 21 and 22, and the hand's step v3) — 2026-09-25 12:18 IST (06:48 UTC)

*Door 4535, under ruling 64, with times from `date`. I spawned no agents and did not touch `main` or the r2 branch.*

*How I worked:*
- *I used two throwaway worktrees: `<scratch>/4535/wt3-9eebc2f6`, and `<scratch>/4535/wt4-eb0ede4b` with the unit applied.*
- *Both were removed with `git worktree remove --force`, and `git worktree list` names neither.*
- *My door worktree is untouched and clean at `574820f9`: `git status --porcelain --ignored` printed 0 lines.*

**Pinned.**
- `origin/claude/m2b-m3b-instrument-followups-4534-r2` = `9eebc2f6ffb24ad78e664bf1f2c5f1944a14e530`, one commit on `574820f9`.
- `origin/main` has moved to `eb0ede4ba921da21e8e8c6077545282a679e5c65`, which is U11i's landing.
- The checkpoint branch = `51b669f3`.
- `git diff --stat 574820f9 9eebc2f6` names two files, `exchange/CAPABILITY_LEDGER_IDS.txt | 204 +` and `packages/spine/tests/test_capability_ledger.py | 128 ++--`, for `319 insertions(+), 13 deletions(-)`.
- The commit carries the three trailers.
- The added lines carry `0` home-path prefixes (`home_rc=1`).

**The step v3.**
- The scratchpad copy and `exchange/session-prepared-2026-09-25/ledger-hand-rows-fix.py` at `51b669f3` are identical: `cmp` rc=0, sha256 `f40058af1bb7ea44…`.
- I read it whole. It re-states L-S4.machine-done RED exactly as v1 did, and appends "— supersedes G-J1-b (ruling 116 answered the question that row waited on)" to G-J1-b2's capability.
- **It deletes no row.** It now passes `encoding="utf-8"` and prints the module's counts whole.

### The commit, read whole
- **Rule 21, `SUPERSEDED_ONTO_RED`,** is `{"G-J1-b": ("G-J1-b2", "ruling 116 …")}`. It is consulted only where rule 19 refuses a RED target, and the condition admits exactly the pinned row onto exactly its pinned heir. The words half and the superseded-target half run before and beside it, unchanged.
- **Rule 22, `_id_refusals`,** reads two files and refuses four things:
  - a first 204 lines that do not hash to `IDS_PINNED`;
  - a line with no row;
  - a row with no line;
  - a repeated line.

  It is wired into the real-ledger test through `_refusals`, and that test plants its own first row's deletion.
- **The fixture's new lies:** L3c, and four rule-22 lies with a control.
- **Ceiling (b)** is rewritten to name the remaining hole. The pinned-sets comment names the two new pins.

### The sidecar, measured
- **Same ids, same order, same spelling.** `CAPABILITY_LEDGER_IDS.txt` has 204 lines. The ledger at `574820f9` has 204 ids (`parse()` over `git show 574820f9:exchange/CAPABILITY_LEDGER.md`). The comparison `lines == ids` → **`True`**.
- **The bytes:** one final newline, no CR, no non-ASCII, no trailing spaces. The file's sha256 is `fb1c6aea932b3b3f…`, matching the maker's.
- **The pin:** sha256 of the 204 ledger ids joined by newlines = `091c08d287b4deeb39fafd65b0e68c01f67bc2e2d98885eadd7e8508d66d0f86`. That **equals `IDS_PINNED[1]`**, and `IDS_PINNED[0]` = 204.
- **One wording nit.** The module calls the file "the ledger's ids … in the order they were added". The pinned 204 are in the table's order, which is not addition order: #230's rows sit mid-table.

### Runs
- **9eebc2f6 as pushed** (throwaway wt3):
  - `test_capability_ledger` → `Ran 3 tests in 0.542s` / `FAILED (failures=1)`. Rules 1–21 return exactly the two hand rows, **L-S4.machine-done** (`unsettled:` not in `UNSETTLED`) and **G-J1-b** (G-J1-b2 does not say `supersedes G-J1-b`). Rule 22 returns `[]`.
  - `test_archmap` → `Ran 13 tests in 4.657s` / `OK`.
  - `--check` → `byte-equal to regeneration`, rc=0.
- **The generator, the map, the map test, the ledger and `evals/` are unchanged** from `574820f9` to `9eebc2f6` (`git diff --quiet` → 0).
- **The sweep at `9eebc2f6`:** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_archmap` is in shard 4 at position 2; `test_capability_ledger` is in shard 2 at position 3. The sidecar is not a module.
- **The step v3 on wt3 → exit 0.** It printed its counts whole: `rows: 204 · class loop: 16 · class ac: 69 · class journey: 22 · class integration: 19 · class refusal: 61 · class scope: 17 · state GREEN: 54 · state AMBER: 58 · state RED: 62 · state WAITS-FOUNDER: 12 · state SCOPE-PHASE-2: 12 · state SCOPE-PHASE-4: 2 · state SCOPE-PHASE-5: 3 · state SUPERSEDED: 1`, then `module: OK`.
  - `git diff --numstat` → `4 4 exchange/CAPABILITY_LEDGER.md`: the AMBER and RED counts, the L-S4.machine-done row and the G-J1-b2 row. **No row was removed.**
  - The module → `Ran 3 tests in 0.516s` / `OK`. Rules 1–21 give `[]`, rule 22 gives `[]`, and the typed counts equal the module's output.
- **The moved `main`** (throwaway wt4 of `eb0ede4b`):
  - `git diff fc6859d8 9eebc2f6` was written to a file and applied with `git apply --index`: rc=0.
  - The step v3 → exit 0, `module: OK`.
  - Both modules → `Ran 16 tests in 5.316s` / `OK`.
  - `--check` → `byte-equal to regeneration`, rc=0.
  - `main`'s move since `fc6859d8` touched none of the unit's five files or the sidecar (`git diff --quiet` → 0). It did regenerate `ARCHITECTURE_MAP.md` for U11i's code, and the unit's four map lines sit on that unchanged.

### My sabotage sets, controls green on the re-stated copy
- **The generator, 17 of 17 RED.** I ran `r2_sabotage_map_4535.py` on wt3 before applying the step, since the map is independent of the ledger. Control: `Ran 13 tests in 4.757s / OK`. The set is M11, M11b, M11c, M12, M14, K-blindall, K-include, K-mount, K-star, K-import, K-def, K-except, K-here, K-S24, K13, K-path and M7. The tree ended `status after: clean`.
- **The ledger, 30 of 31 RED.** I ran `r5_sabotage_ledger_4535.py` on wt3 after the step. Control: `Ran 3 tests in 0.565s / OK`. Each hunk was restored with `git checkout -- <the module>`, and the ledger's re-statement stayed in place.
  - **My 21 earlier hunks, all RED:** S4, R13a, A13c, A13a, G-SEG, G-NOT, the six `NOT_GREEN` alternatives, C1, C2, U1, U2, N1, N5, N6, R14b and P-ctl.
  - **Rule 19, re-spelled for the rewritten clause:** U3′ (a RED target allowed for any row) and U4′ (a superseded target allowed), both RED.
  - **Rule 21:** X21b (the pin keyed by the row alone, any heir) and X21c (the pin ignored), both RED.
  - **Rule 22:** X22a (the prefix not checked), X22b (a line with no row), X22c (a row with no line), X22d (a repeat) and X22e (rule 22 dropped from the real check), all RED.
  - **The survivor, X22f:** the prefix's **hash comparison** removed, keeping only the length check → `GREEN (survives)`, `Ran 3 tests in 0.532s / OK`. See A19.

### Attempts to make the pin admit what it should not, without a module edit (in memory, on the re-stated ledger and the committed sidecar)
Every attempt is REFUSED:
- **An unpinned row onto the pinned heir.** G-A9-a → `SUPERSEDED→G-J1-b2`, with G-J1-b2 saying `supersedes G-A9-a`, gives ``that row is RED … (unless the pair is pinned in `SUPERSEDED_ONTO_RED`)``.
- **The pinned row onto a wrong RED heir.** G-J1-b → `SUPERSEDED→G-LS-1`, with G-LS-1 saying `supersedes G-J1-b`, gives `that row is RED`.
- **The pinned row with the words removed** gives `does not name G-J1-b as \`supersedes G-J1-b\``.
- **A cycle** (G-J1-b2 → `SUPERSEDED→G-J1-b`) gives `that row is itself superseded`, on both rows.
- **A chain** (the heir superseded onto an AMBER row) gives `itself superseded`.
- **A second row wearing the id `G-J1-b`** gives `the id is used 2 times`.

**A second pinned pair exists only as a module edit.** The pin is a dict literal in the module, read by nothing else. Widening it is the one-line checker change the pinned-sets comment names, visible only to a door reading the diff, as with the other six pins.

### Attempts to slip a row out past rule 22 (in memory)
**Refused, each by name:**
- delete G-A9-a with the sidecar unchanged → `G-A9-a: a pinned id with no row`;
- delete G-A9-a and its sidecar line → `the id file's first 204 lines are not the pinned ones`;
- substitute: G-A9-a's row re-issued as G-A9-z, with its line rewritten in place (same length) → the same prefix refusal;
- rename G-A9-a to `SC-P2.asof` (class scope, SCOPE-PHASE-2), with or without appending the new id → `G-A9-a: a pinned id with no row`;
- the row hidden in an HTML comment → the table's contiguity refusal;
- the id spelled with U+2010 hyphens → the fixed id form, and rule 18;
- a blank line appended to the sidecar → `: a pinned id with no row`;
- a new row added without its sidecar line → `not a line of the id file`.

**Passing (`[]`):**
- the sidecar rewritten with CRLF line ends: the same ids, and harmless;
- **THE CEILING, measured.** `SC-P2.zz-door` added with its sidecar line appended as the 205th passes. Deleting both afterwards also passes. **Any row added after the pinned 204, deleted together with its id line, leaves unseen by the module.** It shows only as `-` lines in a diff a door reads, until `IDS_PINNED` is advanced. This is the maker's stated ceiling (b), confirmed.
- **A promise emptied under its id.** G-A9-a's capability rewritten to "… — none owed", still RED, passes. Rule 22 keeps ids, not what they promise. That is a door's reading, consistent with ceiling (g).

### What my earlier grounds now read
- **B2 (the step deleted a landed row): CURED.** v3 deletes nothing: numstat `4 4`, rows 204, and G-J1-b2 kept with G-J1-b `SUPERSEDED→G-J1-b2` as landed. Rule 22 now refuses a v2-style deletion by name. Rule 21 is my first recommendation, as I wrote it: a pinned pair, door-read, with rule 19's teeth kept for every other row.
- **A11 (nothing pins the ids): CURED for the 204 ids of `574820f9`.** It remains open for rows added later, until the pin advances (the ceiling above). My A11's own wording stands corrected in the docket at `51b669f3` (12:00 IST, "Two corrections").
- **A16 (the step's edges): CURED.** `encoding="utf-8"` is on both reads and the write, and the counts are printed whole. One point remains: the guard `"supersedes G-J1-b" not in c[2]` is still a substring test. That is inert today, because G-J1-b2's capability is the one it edits.
- **A18 (three relays): CURED.**
  - The WAITS-FOUNDER truncation and my A11's relay are corrected in the docket at `51b669f3` (12:00 IST): the 10:09 line is withdrawn and "WAITS-FOUNDER: 12" is recorded.
  - G-J1-b's docket citation no longer arises. v3 keeps main's supersession, which `DOCKET-2026-09-25.md:197` on `main` records, and rule 21's reason cites the same docket.

### BLOCKING (re-check, 9eebc2f6 + the step v3)

**None.**
- With the step applied, the module is green: `[]` from rules 1–21 and `[]` from rule 22. The typed counts equal the module's output.
- The map is byte-equal on the branch and on the moved `main`, the sweep is unchanged, and no row is deleted.
- My generator set is 17 of 17 RED and my ledger set is 30 of 31 RED. The one survivor is a tooth without its witness (A19): the committed code refuses the shape, and no row can leave by it today.
- Every attempt to widen the pin without a module edit is refused. Every route I found out of rule 22 is refused, except the ceiling the maker names and I measured.

### Advisory (re-check, 9eebc2f6)

- **A19. The pinned prefix's hash comparison is load-bearing and unwitnessed.**
  - Sabotage X22f (drop `_pin(…) != tuple(pinned)`, keep the length check) survives: `Ran 3 tests … OK`. The only fixture lie for the prefix removes a line, so the length check alone refuses it.
  - Under X22f, in memory, the in-place substitution passes with `[]`: G-A9-a's row re-issued as G-A9-z with its sidecar line rewritten. The committed code refuses that shape by the hash.
  - Cure, one fixture lie: rewrite a fixture line in place (`_IDS.replace("SC-1\n", "SC-9\n")`, with the SC-1 row renamed SC-9) and expect `not the pinned ones`.
- **A20. The landing still has two acts that are not in this commit.**
  - **Re-cut onto `eb0ede4b`.** The unit applies cleanly there and is green with the step (above). `check_landing --base origin/main` refuses until then, as the maker reports; I did not run it.
  - **The ledger's header needs a line naming `exchange/CAPABILITY_LEDGER_IDS.txt`,** and "a landing that adds a row appends its id there; no line is ever removed". Without it, the law :84 and rule 22's refusal message are the only places the sidecar is explained.
  - **The register line should name** `SUPERSEDED_ONTO_RED`, `IDS_PINNED` and the sidecar beside the other pinned sets (A17), and state the ceiling: a row added after the pin is protected only once `IDS_PINNED` advances.

### Could not verify (re-check, 9eebc2f6)

- **Not run:** `check_landing` (on either base), CI, Linux, the full shards, DB tests and `test_suite_integrity`.
- **The maker's seven X21/X22 runs and its 24+2 re-runs** stay the maker's claims. I ran my own set above, which overlaps it and adds X21c and X22f.
- **The throwaway of `eb0ede4b`** proves the patch applies and is green. It does not prove the eventual re-cut commit will be byte-identical to it.

SAFE

## Re-check (the eleventh commit 3c0f0cc9, rule 22's hash lie and rule 23) — 2026-09-25 12:31 IST (07:01 UTC)

*Door 4535, under ruling 64, with times from `date`. I spawned no agents and did not touch `main` or the r2 branch.*

*How I worked:*
- *I used two throwaway worktrees: `<scratch>/4535/wt5-3c0f0cc9`, and `<scratch>/4535/wt6-9cda4210` with the unit applied.*
- *Both were removed with `git worktree remove --force`, and `git worktree list` names neither.*
- *My door worktree is untouched and clean at `574820f9`: `git status --porcelain --ignored` printed 0 lines.*

**Pinned.**
- The r2 branch = `3c0f0cc9b9be20b5c49b7c70e3257c5e97f695b6`, one commit on `9eebc2f6`.
- `origin/main` has moved again, to `9cda4210a37651d7d04307e6afe46e7abb8083de` (records part 7b). Since `eb0ede4b` that move touched none of the ledger, the sidecar, `packages/spine`, `db/migrations`, the generator, the map or `evals/` (`git diff --quiet` → 0).
- `git diff --stat 9eebc2f6 3c0f0cc9` → `packages/spine/tests/test_capability_ledger.py | 29`, for `25 insertions(+), 4 deletions(-)`.
- Everything else is unchanged: the generator, the map, the map test, `exchange/` (the ledger and the sidecar) and `evals/` (`git diff --quiet` → 0).
- The added lines carry `0` home-path prefixes. The commit carries the trailers.
- The step v3 is unchanged: sha256 `f40058af1bb7ea44…` for both the scratchpad copy and the checkpoint branch's copy at `08d18db3`.

### The diff, read whole
- **Item 22's comment** gains "(a file of the right length whose lines are not the pinned ones — two swapped — is its hash's own lie; door 4535's A19)".
- **Item 23 is new.**
- **The sidecar comment** now says "in the table's order (the pinned 204 as the table stood at 574820f9) … appends its id at the end". My wording nit is fixed.
- **`parse` gains rule 23:** `if end < len(lines) and lines[end].strip():`, which refuses by name the line directly after the table's contiguous `|` block when it is not blank.
- **Two new lies:** K12 (a bar-less row at the table's end) and K12b (one mid-table).
- **The rule-22 loop** gains "the right length, two lines swapped (A19)", expecting `not the pinned ones`.
- **Every removed line is a comment or a closing bracket.** No lie, test or assertion was removed.

### Runs
- **3c0f0cc9 as pushed** (throwaway wt5): `test_capability_ledger` → `Ran 3 tests in 0.521s` / `FAILED (failures=1)`. The refusals are the two hand rows, `L-S4.machine-done` and `G-J1-b`. Rule 22 returns `[]`.
- **The counts are unchanged on today's ledger.**
  - On the branch's own ledger, `parse()` of `9eebc2f6`'s module and of `3c0f0cc9`'s gives no problems under either, and their counts blocks are equal (`True`, 204 rows). The typed block equals `3c0f0cc9`'s module output: `True`.
  - On the v3-re-stated copy: the old and new modules' blocks are equal (`True`), the typed block equals the new module's output (`True`), and rules 1–23 give `[]`.
- **The step v3 on wt5 → exit 0.** It printed its counts whole: `rows: 204 · class loop: 16 · class ac: 69 · class journey: 22 · class integration: 19 · class refusal: 61 · class scope: 17 · state GREEN: 54 · state AMBER: 58 · state RED: 62 · state WAITS-FOUNDER: 12 · state SCOPE-PHASE-2: 12 · state SCOPE-PHASE-4: 2 · state SCOPE-PHASE-5: 3 · state SUPERSEDED: 1`, then `module: OK`. `git diff --numstat` → `4 4`, and no row was removed.
- **Both modules pass:** `Ran 16 tests in 5.209s` / `OK`. `--check` → `byte-equal to regeneration`, rc=0.
- **The newest `main`** (throwaway wt6 of `9cda4210`): `git diff fc6859d8 3c0f0cc9` was written to a file and applied with `git apply --index`: rc=0. The step v3 → exit 0, `module: OK`. Both modules → `Ran 16 tests in 5.580s` / `OK`. `--check` → `byte-equal`, rc=0.
- **The sweep at `3c0f0cc9`:** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_archmap` is in shard 4 at position 2; `test_capability_ledger` is in shard 2 at position 3.

### My sabotage sets, controls green on the re-stated copy
- **The ledger, 33 of 33 RED** (`r6_sabotage_ledger_4535.py`). Control: `Ran 3 tests in 0.554s / OK`. It is my 31 from the previous section plus two new hunks:
  - **X22f** (the hash comparison removed, the length kept) is now **RED**: `failures=1`;
  - **R23a** (rule 23 removed) is RED: `failures=2`;
  - **R23b** (rule 23 only at the file's last line) is RED: `failures=1`;
  - every other hunk is RED as before: S4, R13a, A13c, A13a, G-SEG, G-NOT, the six `NOT_GREEN` alternatives, C1, C2, U1, U2, U3′, U4′, X21b, X21c, X22a–e, N1, N5, N6, R14b and P-ctl.
- **The generator, 17 of 17 RED** (`r2_sabotage_map_4535.py` on wt5). Control: `Ran 13 tests in 4.681s / OK`. The tree ended `status after: clean`.

### Rule 23's edges (in memory, on the v3 ledger, whose table ends at the end of the file)

| Shape after the table | Result | Which rule |
|---|---|---|
| E0 control, as committed | PASSES `[]`, 204 rows | — |
| E1 a bar-less row directly after | REFUSED: `table: line 325 follows the table with no blank line and does not begin with \`|\`` | 23 |
| E2 a blank line, then a bar-less row | PASSES | none. Right: a blank line ends a Markdown table, so the reader shows no row either |
| E3 prose directly after | REFUSED | 23. Right: GFM carries a following line into the table as a row |
| E4 a blank line, then prose | PASSES | none |
| E5 a blank line, then a fence holding a `\| x \| y \|` line | REFUSED: `line 327 is a table line OUTSIDE the one table` | the old contiguity rule. A false positive that predates rule 23 |
| E6 a fence opened directly after the table | REFUSED | 23. A false positive: a fence begins a new block in GFM. Fail-closed, and a blank line cures it |
| E7 a spaces-only line, then a bar-less row | PASSES | none. Right: a spaces-only line is blank |
| E8 the whole ledger in CRLF | REFUSED: `counts: no \`## Counts\` heading with a fenced block` | the counts regex (`^\`\`\`[a-z]*\n` does not meet `\r\n`), which predates rule 23 and fails closed. Rule 23 itself is CRLF-safe (E8b) |
| E8b CRLF, a bar-less row directly after | REFUSED | 23 (and the counts rule) |
| E9 trailing spaces on the last row | PASSES | none |
| E10 a bar-less row mid-table (K12b's shape) | REFUSED | 23, by name, plus the rows after it as OUTSIDE |
| E11 a bar-less row indented two spaces, directly after | REFUSED | 23 |
| **E12 a no-break-space-only line, then a bar-less row** | **PASSES `[]`** | none. See A21 |
| E13 the ledger without its final newline | PASSES | none |

**Would any of today's honest ledgers be refused? No.** `parse()` with rule 23 returns no problems for the ledger at `d68cc7ad` (200 rows), `fc6859d8` (204), `9cda4210` (204) and `3c0f0cc9` (204). In every one the table is the file's last block, so no line follows it. The fixture's self-check is green.

### What my A19 now reads
**A19: CURED.** The lie "the right length, two lines swapped (A19)" makes the hash comparison's sabotage, X22f, RED (`failures=1`). The committed code refuses both that lie and my in-place substitution by the hash.

### BLOCKING (re-check, 3c0f0cc9 + the step v3)

**None.**
- The eleventh commit touches only the ledger test. Its comments and the one `parse` clause are what the maker says they are.
- The counts are unchanged on today's ledger under both modules, and no honest ledger is refused.
- The module is green with the step, on the branch and on the newest `main`, and the map is byte-equal on both.
- My ledger set is 33 of 33 RED, including X22f and both rule-23 hunks, and my generator set is 17 of 17 RED.
- The sweep is unchanged.

### Advisory (re-check, 3c0f0cc9)

- **A21. Rule 23 counts a no-break-space-only line as blank; GFM does not.**
  - `lines[end].strip()` strips every Unicode space, so a line holding only U+00A0 (or `\f`, `\v`) passes as the blank that ends the table. A bar-less row after it then passes too (E12, `[]`).
  - By the GFM spec's definition, "A line containing no characters, or a line containing only spaces (U+0020) or tabs (U+0009), is called a blank line." Under it, such a line does not end the table, so a reader would show both lines as rows while the parser counts neither.
  - I read this from the spec. I did not render it.
  - It needs a deliberate invisible character, and today's ledgers have none.
  - Cure, one word: `lines[end].strip(" \t")`.
  - Recorded beside it, both fail-closed and both predating this commit: a fence directly after the table is refused (E6, where a blank line cures it), and a CRLF ledger is refused by the counts regex (E8).

### Could not verify (re-check, 3c0f0cc9)

- **Not run:** `check_landing` on the landing's eventual base, CI, Linux, the full shards, DB tests and `test_suite_integrity`.
- **GFM's rendering of E12** was not rendered. It is judged by the spec's definition of a blank line.
- **The throwaways of `eb0ede4b` and `9cda4210`** show the patch applies and is green. They do not show that the eventual re-cut commit will be byte-identical to them.

SAFE

## Re-check (the twelfth commit 15576513: CommonMark lines and blanks, rule 24, A24) — 2026-09-25 12:49 IST (07:19 UTC)

*Door 4535, under ruling 64, with times from `date`. I spawned no agents and did not touch `main` or the r2 branch.*

*How I worked:*
- *I used two throwaway worktrees: `<scratch>/4535/wt7-15576513`, and `<scratch>/4535/wt8-d107ad49` with the unit applied.*
- *Both were removed with `git worktree remove --force`, and `git worktree list` names neither.*
- *My door worktree is untouched and clean at `574820f9`: `git status --porcelain --ignored` printed 0 lines.*

**Pinned.**
- The r2 branch = `155765136f00cb9d2c4cac1d40b83df3ef0db0c0`, one commit on `3c0f0cc9`.
- `origin/main` = `d107ad49b0d75c53235c7bc3a53ec64143a8cb64` (records part 7c). Since `9cda4210` that move touched none of the ledger, the sidecar, `packages/spine`, `db/migrations`, the generator, the map or `evals/` (`git diff --quiet` → 0).
- `git diff --stat 3c0f0cc9 15576513` → `packages/spine/tests/test_capability_ledger.py | 58`, for `55 insertions(+), 3 deletions(-)`.
- `tools`, `exchange`, `evals`, the map and the map test are unchanged (`git diff --quiet` → 0).
- The added lines carry `0` home-path prefixes. The commit carries the trailers.
- The step is still v3: sha256 `f40058af1bb7ea44…` for the scratchpad copy and the checkpoint branch's copy at `b99ff5aa`.

### The diff, read whole
- **Items 23 and 24** gain their text.
- **`DELIMITER` and `FENCE` regexes** are added.
- **`parse` splits lines** with `re.split(r"\r\n|\r|\n", text)`, CommonMark's line ends, instead of `splitlines()`.
- **Rule 23's blank** becomes `.strip(" \t\r")`, spaces and tabs only. This is my A21's cure.
- **Rule 24 is new.** A fenced-block tracker runs over every line: ``` or ~~~, up to 3 spaces of indent, a backtick info string holding a backtick is no fence, and a fence closes only with the same character, at least the same length and no info. Outside a fence and outside the one table, a line holding `|` that matches `DELIMITER` is refused by name.
- **`_counts_in` normalises `\r\n?`,** which is door 4536's A24.
- **Five new lies:** R12, R12b and R12c (U+00A0, U+2003 and U+000C lines, then a bar-less row), R11b (a bar-less second table) and R11d (a false fence).
- **Two controls:** a delimiter row inside a ``` fence, and a CRLF ledger.
- **The three removed lines** are item 23's last line, rule 23's old `strip()` condition and the `splitlines()` line. No lie or assertion was removed.

### Runs
- **15576513 as pushed** (throwaway wt7): `test_capability_ledger` → `Ran 3 tests in 0.517s` / `FAILED (failures=1)`. The refusals are the two hand rows, `L-S4.machine-done` and `G-J1-b`. Rule 22 returns `[]`.
- **The counts are unchanged on today's ledgers and on the newest `main`.** I ran `parse()` under `3c0f0cc9`'s module and `15576513`'s on the ledger at five tips. The new module finds no parse problems at any of them, the old and new counts are equal (`True`), and the typed block equals the new module's output (`True`):
  - `d68cc7ad`, 200 rows;
  - `fc6859d8`, 204;
  - `9cda4210`, 204;
  - `d107ad49`, 204;
  - `15576513`, 204.
- **The step v3 on wt7 → exit 0.** It printed its counts whole: `rows: 204 · class loop: 16 · class ac: 69 · class journey: 22 · class integration: 19 · class refusal: 61 · class scope: 17 · state GREEN: 54 · state AMBER: 58 · state RED: 62 · state WAITS-FOUNDER: 12 · state SCOPE-PHASE-2: 12 · state SCOPE-PHASE-4: 2 · state SCOPE-PHASE-5: 3 · state SUPERSEDED: 1`, then `module: OK`. `git diff --numstat` → `4 4`.
  - Both modules → `Ran 16 tests in 5.376s` / `OK`.
  - Refusals `[]` and `[]`; the typed counts equal the module's output.
  - `--check` → `byte-equal`, rc=0.
- **The newest `main`** (throwaway wt8 of `d107ad49`): `git diff fc6859d8 15576513` was written to a file and applied with `git apply --index`: rc=0. The step v3 → exit 0, `module: OK`. Both modules → `Ran 16 tests in 5.214s` / `OK`. `--check` → `byte-equal`, rc=0.
- **The sweep at `15576513`:** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_archmap` is in shard 4 at position 2; `test_capability_ledger` is in shard 2 at position 3.

### My sabotage sets, controls green on the re-stated copy
- **The ledger, 40 of 41 RED** (`r7_sabotage_ledger_4535.py`). Control: `Ran 3 tests in 0.557s / OK`.
  - My 31 standing hunks are RED, including **X22f**.
  - The rule-23 hunks were re-spelled for the rewritten clause, and all are RED:
    - R23a′ (rule 23 removed), `failures=5`;
    - R23b′ (blanks read by Python's `strip()`), `failures=3`;
    - R23c′ (`splitlines()` back), `failures=1`.
  - Rule 24's hunks are RED:
    - R24a (removed), `failures=2`;
    - R24b (fences never open);
    - R24c (a backtick info string opens a fence);
    - R24e (a fence never closes), `failures=2`;
    - R24f (the delimiter row must lead with a bar), `failures=2`.
  - **A24x** (`_counts_in` without CRLF normalisation) is RED.
  - **The survivor is R24d:** `~~~` fences no longer recognised → `GREEN (survives)`. This is the false-positive direction. Without the `~~~` half, a delimiter row inside a `~~~` fence would be refused, not admitted, so no row can hide by it. It needs no fixture lie.
- **The generator, 17 of 17 RED** (`r2_sabotage_map_4535.py` on wt7). Control: `Ran 13 tests in 4.656s / OK`. The tree ended `status after: clean`.

### Rule 24's edges (in memory, on the re-stated ledger; each shape follows a blank line after the table)

| Shape | Result |
|---|---|
| R11b as planted: a heading, a bar-less header, `---\|…`, a bar-less RED row | REFUSED, rule 24: `line 329 is a table's delimiter row outside the one table` |
| a) alignment colons (`:---\|:---:\|---:\|…`) | REFUSED, rule 24 |
| b1) delimiter indented 3 spaces | REFUSED, rule 24 |
| b2) delimiter indented 4 spaces after a blank line (an indented code block: no table renders) | **REFUSED**, rule 24. A false positive, see A22 |
| c1) one column, `x \|` / `--- \|` | REFUSED, rule 24 |
| c2) one column with both bars, `\| - \|` | REFUSED, by rule 24 and the old OUTSIDE rule |
| c3) two columns, `x \| y` / `---\|---` | REFUSED, rule 24 |
| c4) a `---` line with no bar (a thematic break) | PASSES. Right: it holds no `\|` |
| d) inside a `~~~` fence | PASSES. Right |
| d2) inside a ``` fence (the module's control) | PASSES. Right |
| e) inside an HTML block (`<div>` with no blank line: raw HTML, no table renders) | **REFUSED**, rule 24. A false positive, see A22 |
| e2) `<details>` with a blank line after the tag (Markdown inside: a table renders) | REFUSED, rule 24. Right |
| f) a 4-space indented code block after prose and a blank line | **REFUSED**, rule 24. A false positive, see A22 |
| g1) a bar-less table in a blockquote (`> …`) | **PASSES `[]`**. A reader sees a table; see A22 |
| g2) a barred table in a blockquote | **PASSES `[]`**. The same, and it predates this commit |
| h) a bar-less table in an ordered-list item indented 4 (a table does render) | REFUSED, rule 24. Right, though only by A22's width |
| h2) the same in a bullet item indented 2 | REFUSED, rule 24 |
| i) a raw HTML `<table>` holding the row | **PASSES `[]`**. Predates this commit; see A22 |
| j) a tab before the delimiter (an indented code block) | **REFUSED**, rule 24. A false positive, see A22 |

**The blank-line edges (rule 23 with CommonMark's blank):**
- A line holding only U+00A0, U+2003, U+000C, U+200B or U+2028, followed by a bar-less row, is **REFUSED** by name each time.
- A tab-and-space line, followed by a bar-less row, **PASSES**. That is right: it is a true blank, so no table row renders.
- An `\r` meeting the `\n` (a CRLF line end), then a bar-less row, **PASSES**. That is right: it is a true blank line.

**Would any of today's honest ledgers be refused? No.** The new `parse()` finds no problem at the five tips above. Each ledger has one table, at the end of the file, and its only fence is the closed ``` block under `## Counts`. The fixture's self-check, with both controls, is green.

### What my earlier grounds now read
- **A21 (rule 23's blank): CURED.** Rule 23 uses `strip(" \t\r")`. R12, R12b and R12c are fixture lies. Every Unicode-space line I tried is refused. R23b′ and R23c′ are RED.
- **E8 / A24 (a CRLF ledger failed closed on the counts regex): CURED.** The CRLF control is green, and A24x is RED.
- **E5 (a fenced `|` line after a blank line) is still refused,** by the old contiguity rule, which rule 24's fence tracker does not relax. That is fail-closed, as recorded before. Rule 24's own control uses a bar-less delimiter inside a fence, which passes.
- **A19 stays cured:** X22f is RED.
- **B2 and A11 stay cured:** no row is deleted and rule 22 is intact, with X22a–f RED.

### BLOCKING (re-check, 15576513 + the step v3)

**None.**
- The twelfth commit changes only the ledger test. Its rules do what the maker says: R12's family is refused by name, R11b is refused by rule 24, and a CRLF checkout reads the same.
- The counts are unchanged on every honest ledger I parsed, including the newest `main`, and none is refused.
- The module is green with the step, on the branch and on `d107ad49`, and the map is byte-equal on both.
- My ledger set is 40 of 41 RED, whose one survivor only makes the checker stricter, and my generator set is 17 of 17 RED.
- The sweep is unchanged.

### Advisory (re-check, 15576513)

- **A22. Rule 24 is wider than CommonMark on one side and narrower on the other. Neither side touches today's ledger.**
  - **Wider (fail-closed false positives).** `DELIMITER` begins ` {0,3}\|?[ \t]*`. The `[ \t]*` after the optional bar takes any further indent, so the 3-space limit is not a limit.
    - A delimiter-shaped line in a 4-space or tab-indented code block (b2, f, j) is refused, and so is one inside a raw `<div>` HTML block (e). CommonMark renders no table in any of these.
    - The cure: move the indent limit behind the bar, e.g. `^ {0,3}(?:\|[ \t]*)?:?-+…`. Or say in item 24 that any indent is refused.
  - **Narrower (visible rows the machine does not count).** A table inside a blockquote, barred or bar-less (g1, g2), and a raw HTML `<table>` (i) pass with `[]`. A reader sees them, and neither rule 23 nor rule 24 looks behind `>` or into HTML.
    - The blockquote and HTML shapes predate this unit. Door 4536's R11 family is the same class.
    - The cure: strip leading `>` markers before the `|` and delimiter tests, and refuse a `<table`/`<tr`/`<td` tag outside a fence. Or name both as ceilings in "WHAT IT CANNOT DO", next to ceiling (b).
  - Every one of these needs a deliberate edit that a door reads in the diff.

### Could not verify (re-check, 15576513)

- **Not run:** `check_landing` on the landing's eventual base, CI, Linux, the full shards, DB tests and `test_suite_integrity`.
- **Not rendered.** I did not render any edge in a GFM renderer. The false positives and the passes are judged from the CommonMark and GFM specs' rules for indented code, HTML blocks, blockquotes and blank lines.
- **The throwaways of `eb0ede4b`, `9cda4210` and `d107ad49`** show the patch applies and is green. They do not show that the eventual re-cut commit will be byte-identical to them.

SAFE

## Re-check (the thirteenth commit 925ee452: rule 24 as a whitelist) — 2026-09-25 13:05 IST (07:35 UTC)

*Door 4535, under ruling 64, with times from `date`. I spawned no agents and did not touch `main` or the r2 branch.*

*How I worked:*
- *I used two throwaway worktrees: `<scratch>/4535/wt9-925ee452`, and `<scratch>/4535/wt10-8ca02dcf` with the unit applied.*
- *Both were removed with `git worktree remove --force`, and `git worktree list` names neither.*
- *My door worktree is untouched and clean at `574820f9`: `git status --porcelain --ignored` printed 0 lines.*

**Pinned.**
- The r2 branch = `925ee452419a27af5c5ec3a5302ef7168f331cda`, one commit on `15576513`.
- `origin/main` = `8ca02dcf68a0a7fdb2d042ea5f2190495794faa2` (records part 7d). Since `d107ad49` that move touched none of the ledger, the sidecar, `packages/spine`, `db/migrations`, the generator, the map or `evals/` (`git diff --quiet` → 0).
- `git diff --stat 15576513 925ee452` → `packages/spine/tests/test_capability_ledger.py | 91`, for `64 insertions(+), 27 deletions(-)`.
- `tools`, `exchange`, `evals`, the map and the map test are unchanged (`git diff --quiet` → 0).
- The added lines carry `0` home-path prefixes. The commit carries the trailers.
- The step is still v3: sha256 `f40058af1bb7ea44…` for the scratchpad copy and the checkpoint branch's copy at `23cf2e90`.

### The diff, read whole
- **`DELIMITER` and `FENCE` are removed,** and so is the fence tracker.
- **`FENCE_LINE` = `^ {0,3}(```|~~~)`** and **`TABLE_TAG` = `<(table|tr|td|th)\b`, `re.I`**.
- **In `parse`,** after rule 23, three steps run:
  - the whitelisted counts range is found: the first two `FENCE_LINE`s after the first line whose strip is `## Counts`, admitted only if both begin with ``` ;
  - every line anywhere holding a table tag is refused;
  - every line outside the one table and that range is refused if it is a fence line, or else if it holds `|`.
- **The new lies:** H2 and H2b (B3: a bar-less table whose delimiter is spaced with U+000B or U+000C), H5b (a fence line inside an HTML comment), H11 and H11b (a blockquote table, barred and bar-less) and H13 (`<TABLE>` upper case).
- **R11b and R11d** now expect the new refusals.
- **The old control** ("a delimiter row in a fence" passes) becomes a lie: a second fenced block is refused.
- **Item 24 states the ceiling:** "a claim a reader could still see and the counts omit is one not written as a table — prose, a list item, an image, or HTML that is not a table tag (a `<div>` grid)".
- **The removed lines** are the old item-24 text, the two old regexes, the tracker, and the two old fragments and control. No lie was removed without its replacement.

### Runs
- **925ee452 as pushed** (throwaway wt9): `Ran 3 tests in 0.594s` / `FAILED (failures=1)`. The refusals are the two hand rows, `L-S4.machine-done` and `G-J1-b`. Rule 22 returns `[]`.
- **No honest ledger is refused, and the counts are unchanged.** I ran `parse()` under `15576513`'s module and `925ee452`'s on the ledger at seven tips. At every tip:
  - the new module finds no problems;
  - the old and new counts are equal (`True`) and the typed block equals the new output (`True`);
  - no `|` line stands outside the table, no table tag stands anywhere, and the only fence lines are the counts block's two.

  | Tip | Rows | The counts block's fence lines |
  |---|---|---|
  | `d68cc7ad` | 200 | 95, 111 |
  | `fc6859d8` | 204 | 97, 113 |
  | `9cda4210` | 204 | 97, 113 |
  | `d107ad49` | 204 | 97, 113 |
  | `15576513` | 204 | 99, 115 |
  | `8ca02dcf` | 204 | 97, 113 |
  | `925ee452` | 204 | 99, 115 |
- **The step v3 on wt9 → exit 0.** It printed its counts whole: `rows: 204 · class loop: 16 · class ac: 69 · class journey: 22 · class integration: 19 · class refusal: 61 · class scope: 17 · state GREEN: 54 · state AMBER: 58 · state RED: 62 · state WAITS-FOUNDER: 12 · state SCOPE-PHASE-2: 12 · state SCOPE-PHASE-4: 2 · state SCOPE-PHASE-5: 3 · state SUPERSEDED: 1`, then `module: OK`. `git diff --numstat` → `4 4`.
  - Both modules → `Ran 16 tests in 5.271s` / `OK`.
  - Refusals `[]` and `[]`; the typed counts equal the module's output.
  - `--check` → `byte-equal`, rc=0.
- **The newest `main`** (throwaway wt10 of `8ca02dcf`): `git diff fc6859d8 925ee452` was written to a file and applied with `git apply --index`: rc=0. The step v3 → exit 0, `module: OK`. Both modules → `Ran 16 tests in 5.338s` / `OK`. `--check` → `byte-equal`, rc=0.
- **The sweep at `925ee452`:** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_archmap` is in shard 4 at position 2; `test_capability_ledger` is in shard 2 at position 3.

### My sabotage sets, controls green on the re-stated copy
- **The ledger, 41 of 44 RED** (`r8_sabotage_ledger_4535.py`). Control: `Ran 3 tests in 0.589s / OK`.
  - My 35 standing hunks are RED, including X22f, R23a′, R23b′, R23c′ and A24x. The six hunks for the removed tracker (R24a–f) were dropped.
  - **Rule 24's whitelist, nine new hunks.** These are RED:
    - W1 (the `|` rule removed), `failures=5`;
    - W2 (the fence-line rule removed), `failures=3`;
    - W3 (the table-tag rule removed);
    - W4 (tags read case-sensitively);
    - W5 (the whitelist runs from the counts block to the end), `failures=8`;
    - W7 (the `## Counts` heading never found), `failures=4`.
  - **Three survive:**
    - **W6** (`~~~` no longer a fence line). Survives, and harmless alone: a `~~~` fence can only turn a table into code, so a reader sees less, and every `|` line stays refused whatever the fences.
    - **W8** (the whitelisted pair need not be ``` ). Survives, and harmless alone: the counts regex needs ``` fences directly under `## Counts`, and those two lines must then be the whitelisted pair, or they are refused as other fence lines.
    - **W9** (the table-tag check moved after the whitelist skip, so it no longer looks inside the one table or the counts block). Survives, and **load-bearing**: see A23.
- **The generator, 17 of 17 RED** (`r2_sabotage_map_4535.py` on wt9). Control: `Ran 13 tests in 4.697s / OK`. The tree ended `status after: clean`.

### The whitelist's own edges (in memory, on the re-stated ledger)

| Shape | Result |
|---|---|
| control, as committed | PASSES `[]` |
| 1) a `x \| y` line inside the counts block | Rule 24 lets it stand there. It is REFUSED by the counts compare (`the \`## Counts\` block differs from the table`), so the counts block can hold nothing but the counts |
| 2) a `\|` in the header prose (`` `id \| class` `` in inline code) | REFUSED, rule 24 (`line 55 holds \`|\` outside the one table`). A future header may carry no `\|`, even in code |
| 3) a `~~~` line in the prose | REFUSED (`opens or closes a fenced block other than the counts block`) |
| 4a) an indented ``` at four spaces, alone | PASSES. Right: it is indented code, not a fence |
| 4b) the same, then a `\|` line | REFUSED, by the `\|` rule |
| 5) `<TR>` upper case | REFUSED (`holds an HTML table tag`) |
| 6a) `<tbody>…</tbody>` alone | PASSES. No cell tag; see A24 |
| 6b) `<thead>` and `<caption>` alone | PASSES. The same |
| 7) a nested `<table><tr><td>G-LS-9</td><td>RED</td></tr></table>` inside a row's capability cell | REFUSED (`line 173 holds an HTML table tag`). **Under W9 it PASSES `[]`**: A23 |
| 8) a LaTeX matrix, `$$ \begin{matrix} \text{G-LS-9} & \text{RED} \end{matrix} $$` | PASSES `[]`. A rendered grid the counts omit; see A24 |
| 9) a `\|` inside an HTML comment | REFUSED. A false positive, and fail-closed |
| 10) an escaped `\\|` in prose | REFUSED. The same |
| 11) a "table" whose pipes are the entity `&#124;` | PASSES. Right: GFM builds no table from entities |
| 12) a CRLF ledger | PASSES. Right |
| 13) B3: a U+000B-spaced delimiter, bar-less table | REFUSED, three `\|` lines by name |
| 14) a fence line hidden in an HTML comment | REFUSED |
| 15) a second `## Counts` heading with a ``` pair before the real one | REFUSED: the real block's fence lines become other fence lines, and the counts compare fails too |

### Is the module's stated ceiling honest? Yes, with one shape to add.
Every GFM table needs an ASCII `|` in its delimiter row, and every HTML table needs a `<table>`/`<tr>`/`<td>`/`<th>` tag. The whitelist refuses both everywhere outside its two homes, and the tag everywhere, so what remains is what the ceiling says: "a claim … not written as a table". The ceiling names prose, a list item, an image, and HTML that is not a table tag. It leaves out one rendered grid: a math block (edge 8), which GitHub renders from `$$` without any of those. See A24.

### What my earlier grounds now read
- **A22 (rule 24 wider and narrower than CommonMark): SUPERSEDED by the whitelist.**
  - The narrow side is closed: blockquote tables (H11, H11b) and raw HTML tables (H13) are fixture lies, refused.
  - The wide side is now the design: any `|` or second fence outside the two homes is refused, including in indented code (4b) and comments (9). That is fail-closed, and no honest ledger has one.
- **A21, A19, B2 and A11 stay cured:** R23a′–c′ are RED, X22f is RED, no row is deleted and rule 22 is intact.
- **A24 / E8 (CRLF) stays cured:** edge 12 passes, and A24x is RED.

### BLOCKING (re-check, 925ee452 + the step v3)

**None.**
- The thirteenth commit changes only the ledger test and does what §15 says.
- No honest ledger is refused at any of the seven tips, including the newest `main`, and the counts are unchanged.
- The module is green with the step, on the branch and on `8ca02dcf`, and the map is byte-equal on both.
- My generator set is 17 of 17 RED. My ledger set is 41 of 44 RED. Of the three survivors, two cannot hide a row alone, and the third, W9, is a tooth the committed code has but no lie witnesses (A23).
- The sweep is unchanged.

### Advisory (re-check, 925ee452)

- **A23. The table-tag check's reach into the one table has no witness.**
  - Moving the check after the whitelist skip (W9) leaves the module green.
  - Under W9, a nested `<table><tr><td>G-LS-9</td><td>RED</td></tr></table>` in a row's capability cell passes with `[]`. The committed code refuses it by line (edge 7).
  - That check is the only guard against a table rendered inside a cell, because the `|` rule exempts the table's own lines.
  - Cure, one fixture lie: a `<table>` tag in a fixture row's capability, expecting `an HTML table tag`.
- **A24. Name the math grid in the ceiling, and tell future hands what the whitelist costs.**
  - Item 24's ceiling should add "a math block (`$$ … \begin{matrix} … $$`)". GitHub renders it as a grid with no `|` and no table tag (edge 8, `[]`).
  - `<tbody>`, `<thead>` and `<caption>` alone pass (6a, 6b). They render no cells, which is right; the ceiling could say so.
  - The ledger's header should say what the whitelist now forbids: no `|` anywhere outside the table, not in inline code, an HTML comment or an escaped `\|`, and no second fenced block. Otherwise the next honest prose edit meets the refusal cold (edges 2, 9, 10).
  - This can go in the header line A20 already asks for.

### Could not verify (re-check, 925ee452)

- **Not run:** `check_landing` on the landing's eventual base, CI, Linux, the full shards, DB tests and `test_suite_integrity`.
- **Not rendered.** I did not render edges 6, 8 and 11 in GitHub. They are judged from the GFM and HTML parsing rules.
- **The throwaways of `eb0ede4b`, `9cda4210`, `d107ad49` and `8ca02dcf`** show the patch applies and is green. They do not show that the eventual re-cut commit will be byte-identical to them.

SAFE

## Re-check (the fourteenth commit b812c1cb: the colon delimiter, math, and the tag check on every line) — 2026-09-25 13:19 IST (07:49 UTC)

*Door 4535, under ruling 64, with times from `date`. I spawned no agents and did not touch `main` or the r2 branch.*

*How I worked:*
- *I used two throwaway worktrees: `<scratch>/4535/wt11-b812c1cb`, and `<scratch>/4535/wt12-8ca02dcf` with the unit applied.*
- *Both were removed with `git worktree remove --force`, and `git worktree list` names neither.*
- *My door worktree is untouched and clean at `574820f9`: `git status --porcelain --ignored` printed 0 lines.*

**Pinned.**
- The r2 branch = `b812c1cb952e9043fc734e0a5a7be52c019d9fdf`, one commit on `925ee452`.
- `origin/main` is still `8ca02dcf68a0a7fdb2d042ea5f2190495794faa2`.
- `git diff --stat 925ee452 b812c1cb` → `packages/spine/tests/test_capability_ledger.py | 73`, for `63 insertions(+), 10 deletions(-)`.
- `tools`, `exchange`, `evals`, the map and the map test are unchanged (`git diff --quiet` → 0).
- The added lines carry `0` home-path prefixes. The commit carries the trailers.
- The step is still v3: sha256 `f40058af1bb7ea44…` for the scratchpad copy and the checkpoint branch's copy at `d1afdda0`.

### The diff, read whole
- **Item 24 is restated,** with a new CEILING paragraph.
- **Ceiling (f) adds "The marker is LEXICAL (door 4536's A10)",** naming `rc=1`, `NOT OK`, `failures=2`, `Failed` and `expected failures`. That is my A15's class, now disclosed.
- **Ceiling (g) adds that a supersession onto a SCOPE-PHASE-n, WAITS-FOUNDER or `unsettled:` row meets rule 19.** That is my A10, now disclosed.
- **`COLON_DELIMITER` = `^[ \t\x0b\x0c]*:?-+:?[ \t\x0b\x0c]*$`.**
- **In `parse`:**
  - the table-tag check runs first on every line (its position is unchanged, and it is now commented "every line, the table and counts too (A23)");
  - then the counts block is skipped;
  - then `$$` or `\begin{` is refused on every remaining line, **the table's cells included**;
  - then the table is skipped;
  - then the fence-line and `|` rules run as before, and a line holding `:` that matches `COLON_DELIMITER` is refused by name.
- **Eight new lies:** X1, X1b and X1c (`:---`, `---:` and `:-:` single-column tables), A29a, A29b and A29c (display math after the table, an `array` in inline math, and `$$` in a row's cell), A23 (a `<table>` in a row's cell) and A23b (a `<td>` inside the counts block).
- **The removed lines** are item 24's old wording, and the old `if i in counts or start <= i < end:` skip, now split in two. No lie was removed.

### Runs
- **b812c1cb as pushed** (throwaway wt11): `Ran 3 tests in 0.597s` / `FAILED (failures=1)`. The refusals are the two hand rows, `L-S4.machine-done` and `G-J1-b`. Rule 22 returns `[]`.
- **No honest ledger is refused, and the counts are unchanged.** I ran `parse()` under `925ee452`'s module and `b812c1cb`'s on the ledger at eight tips: `d68cc7ad` (200 rows), `fc6859d8`, `9cda4210`, `d107ad49`, `15576513`, `8ca02dcf`, `925ee452` and `b812c1cb` (204 each). At every tip:
  - the new module finds no problems;
  - the old and new counts are equal (`True`), and the typed block equals the new output (`True`);
  - no line holds `$$` or `\begin{`, and no colon-dash line exists.
- **The step v3 on wt11 → exit 0.** It printed its counts whole: `rows: 204 · class loop: 16 · class ac: 69 · class journey: 22 · class integration: 19 · class refusal: 61 · class scope: 17 · state GREEN: 54 · state AMBER: 58 · state RED: 62 · state WAITS-FOUNDER: 12 · state SCOPE-PHASE-2: 12 · state SCOPE-PHASE-4: 2 · state SCOPE-PHASE-5: 3 · state SUPERSEDED: 1`, then `module: OK`. `git diff --numstat` → `4 4`.
  - Both modules → `Ran 16 tests in 5.441s` / `OK`.
  - Refusals `[]` and `[]`; the typed counts equal the module's output.
  - `--check` → `byte-equal`, rc=0.
- **`main` `8ca02dcf`** (throwaway wt12): `git diff fc6859d8 b812c1cb` was written to a file and applied with `git apply --index`: rc=0. The step v3 → exit 0, `module: OK`. Both modules → `Ran 16 tests in 5.678s` / `OK`. `--check` → `byte-equal`, rc=0.
- **The sweep at `b812c1cb`:** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_archmap` is in shard 4 at position 2; `test_capability_ledger` is in shard 2 at position 3.

### My sabotage sets, controls green on the re-stated copy
- **The ledger, 48 of 51 RED** (`r9_sabotage_ledger_4535.py`). Control: `Ran 3 tests in 0.622s / OK`.
  - My standing hunks are RED, including X22f, R23a′–c′, A24x, W1–W5 and W7.
  - **W9, re-spelled for this tree as two condition edits, is now RED both ways:** W9′ (the tag check skipped inside the counts block) and W9″ (skipped inside the one table), `failures=1` each. **A23 is witnessed.**
  - **The new rules' hunks.** In the output these are labelled `C1`–`C3`; I call them K-C1 to K-C3 here, because my earlier class-binding hunks are also C1 and C2. These are RED:
    - M1 (the math rule removed), `failures=3`;
    - M2 (the math rule skipped inside the table);
    - M3 (only `$$` checked);
    - K-C1 (the colon rule removed), `failures=3`;
    - K-C2 (the colon must lead).
  - **Survivors:**
    - **W6** (`~~~` not a fence line) and **W8** (the whitelisted pair need not be ``` ), as before. Neither can hide a row alone; the reasons are in the previous section.
    - **K-C3** (`COLON_DELIMITER` without U+000B/U+000C). **Load-bearing**, see A25. In memory, a single-column table whose delimiter is `\x0b:---\x0b` is refused as committed (`line 327 is a single-column table's delimiter row`) and passes under K-C3 (`[]`).
- **The generator, 17 of 17 RED** (`r2_sabotage_map_4535.py` on wt11). Control: `Ran 13 tests in 4.807s / OK`. The tree ended `status after: clean`.

### The new rules' edges (in memory, on the re-stated ledger; "under a line" means after a bar-less text line `G-LS-9 · loop · a step · RED`)

| Shape | Result |
|---|---|
| 1) `:` alone under a line | PASSES. Right: no dash, so no delimiter |
| 2) `:-` under a line | REFUSED (`a single-column table's delimiter row`) |
| 3) `  -:  ` (spaces) under a line | REFUSED |
| 3b) `- :` (a space inside the run) | PASSES. Right: not a delimiter cell |
| 3c) a plain `---` after the table | PASSES. Right, as the maker says: a thematic break or setext line |
| 4) a `:---` line inside the counts block | Rule 24 lets it stand there. It is REFUSED by the counts compare |
| 5) `$$` in a row's capability cell as honest text ("priced in $$ units") | REFUSED (`line 173 holds display math`). A false positive, and fail-closed |
| 5b) `$$` in a row's evidence cell | REFUSED. The same |
| 6) `\begin{` in prose ("The LaTeX \begin{document} …") | REFUSED. A false positive, and fail-closed |
| 7) `$\begin {array}{ll} … \end {array}$` (a space after `\begin`) | **PASSES `[]`**. See A26 |
| 8) a plain-TeX `$\matrix{ … & … \cr }$` | **PASSES `[]`**. See A26 |
| 9) backtick math `` $`\begin{array}…`$ `` | REFUSED |
| 10) a `<td>` inside the counts block (lie A23b's shape) | REFUSED (`line 115 holds an HTML table tag`) |

### Is the module's stated ceiling now honest? Yes.
The ceiling says "the counts see every row of the one table". It names what a reader can still be shown: prose, a list item, an image, a `<div>`, a `<pre>`, a `<dl>`, and a lone `<thead>`, `<tbody>` or `<caption>`. It then adds "any shape a renderer draws as a grid that this whitelist does not name", and it says the door's reading of every diff is "the ledger's last guard".

That sentence is the honest one, because the whitelist's math rule is lexical. Edges 7 and 8 are math grids it does not name, and both fall under that clause, as does whatever MathJax or a later renderer adds. The two disclosures added to (f) and (g) match my A15 and A10 as I measured them. My A24's two requests are met: math is named, and the lone-tag and `\|` costs are stated in item 24.

### What my earlier grounds now read
- **A23 (the tag check's reach inside the table, unwitnessed): CURED.** The lies A23 and A23b make W9′ and W9″ RED.
- **A24 (name the math grid; tell future hands the whitelist's cost): CURED in the module.**
  - Item 24 now names `$$`/`\begin{`, the `|` costs ("not in inline code, an HTML comment or an escaped `\|` either"), and the lone tags.
  - The ledger's own header line (A20) is still the hand's to add at the landing.
- **A10 and A15 are now disclosed ceilings,** in (g) and (f).
- **A19, A21, A22, B2 and A11 stay cured,** and A24 / E8 (CRLF) stays cured.

### BLOCKING (re-check, b812c1cb + the step v3)

**None.**
- The fourteenth commit changes only the ledger test and does what §16 says.
- No honest ledger is refused at the eight tips, `main` among them, and the counts are unchanged.
- The module is green with the step, on the branch and on `8ca02dcf`, and the map is byte-equal on both.
- My generator set is 17 of 17 RED. My ledger set is 48 of 51 RED, including W9′ and W9″. Two survivors cannot hide a row alone. The third, K-C3, is a tooth the committed code has and no lie witnesses (A25).
- The stated ceiling is honest, and the sweep is unchanged.

### Advisory (re-check, b812c1cb)

- **A25. The colon rule's U+000B/U+000C half has no witness.**
  - Sabotage K-C3 (`COLON_DELIMITER`'s space class cut to `[ \t]`) leaves the module green.
  - Under it, a single-column table whose delimiter is `\x0b:---\x0b` passes with `[]`. The committed code refuses it by line.
  - This is B3's shape, a delimiter spaced with U+000B, which door 4536 showed a renderer draws, carried to the single-column case.
  - Cure, one fixture lie: X1 with the delimiter `\x0b:---\x0b`, expecting `a single-column table's delimiter row`.
- **A26. The math rule is lexical, and two spellings pass it.**
  - `$\begin {array}{ll} … \end {array}$` has a space after `\begin`, which TeX skips after a control word.
  - `$\matrix{ … & … \cr }$` is plain TeX's matrix, with no `\begin`.
  - Both give `[]` (edges 7 and 8). Whether GitHub's MathJax draws them as grids I did not render.
  - The stated ceiling already covers them ("any shape a renderer draws as a grid that this whitelist does not name"), so this is recorded, not owed.
  - If the hand wants them closed: refuse `\begin\s*{`, and refuse `\matrix`, `\array` and `\cases` in any math, or refuse inline math `$…$` altogether in a ledger that has no use for it.

### Could not verify (re-check, b812c1cb)

- **Not run:** `check_landing` on the landing's eventual base, CI, Linux, the full shards, DB tests and `test_suite_integrity`.
- **Not rendered:** edges 3c, 7, 8 and K-C3's `\x0b:---` in GitHub. I judged them from the GFM spec and cmark-gfm's table scanner as I understand it, and from TeX's rule for spaces after a control word. Door 4536's B5 is the rendered witness for the single-column shape.
- **The throwaways of four `main` tips** show the patch applies and is green. They do not show that the eventual re-cut commit will be byte-identical to them.

SAFE

## Re-check (the fifteenth commit 4740085c: the blockquote strip, and the ceiling restated) — 2026-09-25 13:28 IST (07:58 UTC)

*Door 4535, under ruling 64, with times from `date`. I spawned no agents and did not touch `main` or the r2 branch.*

*How I worked:*
- *I used two throwaway worktrees: `<scratch>/4535/wt13-4740085c`, and `<scratch>/4535/wt14-8ca02dcf` with the unit applied.*
- *Both were removed with `git worktree remove --force`, and `git worktree list` names neither.*
- *My door worktree is untouched and clean at `574820f9`: `git status --porcelain --ignored` printed 0 lines.*
- *I used the local `pandoc 3.10` (`-f gfm -t html`), on fictional text printed to stdout, to see how a CommonMark reader nests the shapes below.*

**Pinned.**
- The r2 branch = `4740085c81822fab230d8ca6c9408d25ab530beb`, one commit on `b812c1cb`.
- `origin/main` is still `8ca02dcf68a0a7fdb2d042ea5f2190495794faa2`.
- `git diff --stat b812c1cb 4740085c` → `packages/spine/tests/test_capability_ledger.py | 37`, for `30 insertions(+), 7 deletions(-)`.
- `tools`, `exchange`, `evals`, the map and the map test are unchanged (`git diff --quiet` → 0).
- The added lines carry `0` home-path prefixes. The commit carries the trailers.
- The step is still v3: sha256 `f40058af1bb7ea44…` for the scratchpad copy and the checkpoint branch's copy at `756d7543`.

### The diff, read whole
- **`BLOCKQUOTE` = `^(?:[ \t]{0,3}>[ \t]?)+`.** In `parse`, after the counts skip, `line = BLOCKQUOTE.sub("", line)` runs before the math, fence, `|` and colon checks. The table-tag check still reads the raw line, before any skip.
- **Item 24 is restated.** The ceiling now reads "… a grid that is not a table, drawn by the math renderer; **every GitHub table outside the one table is refused**; a door reads every landing's diff …", which replaces the old catch-all ("any shape a renderer draws as a grid that this whitelist does not name").
- **Five new lies:**
  - Y2 (`> :---`);
  - Y2b (`>:---`);
  - Y2c (`> > :---`);
  - Y2d (a list inside a blockquote);
  - Y11 (a fence line in a blockquote).
- **The removed lines** are the old ceiling's wording only.

### Runs
- **4740085c as pushed** (throwaway wt13): `Ran 3 tests in 0.605s` / `FAILED (failures=1)`. The refusals are the two hand rows, `L-S4.machine-done` and `G-J1-b`. Rule 22 returns `[]`.
- **No honest ledger is refused, and the counts are unchanged.** I ran `parse()` under `b812c1cb`'s module and `4740085c`'s on the ledger at nine tips: `d68cc7ad` (200 rows), `fc6859d8`, `9cda4210`, `d107ad49`, `15576513`, `8ca02dcf`, `925ee452`, `b812c1cb` and `4740085c` (204 each). At every tip:
  - the new module finds no problems;
  - the old and new counts are equal (`True`), and the typed block equals the new output (`True`);
  - each ledger has exactly one blockquote line, the design §0 quote, at line 88, 90 or 92, and it is not caught.
- **The step v3 on wt13 → exit 0.** It printed its counts whole: `rows: 204 · class loop: 16 · class ac: 69 · class journey: 22 · class integration: 19 · class refusal: 61 · class scope: 17 · state GREEN: 54 · state AMBER: 58 · state RED: 62 · state WAITS-FOUNDER: 12 · state SCOPE-PHASE-2: 12 · state SCOPE-PHASE-4: 2 · state SCOPE-PHASE-5: 3 · state SUPERSEDED: 1`, then `module: OK`. `git diff --numstat` → `4 4`.
  - Both modules → `Ran 16 tests in 5.438s` / `OK`.
  - Refusals `[]` and `[]`; the typed counts equal the module's output.
  - `--check` → `byte-equal`, rc=0.
- **`main` `8ca02dcf`** (throwaway wt14): `git diff fc6859d8 4740085c` was written to a file and applied with `git apply --index`: rc=0. The step v3 → exit 0, `module: OK`. Both modules → `Ran 16 tests in 5.432s` / `OK`. `--check` → `byte-equal`, rc=0.
- **The sweep at `4740085c`:** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_archmap` is in shard 4 at position 2; `test_capability_ledger` is in shard 2 at position 3.

### My sabotage sets, controls green on the re-stated copy
- **The ledger, 51 of 55 RED** (`r10_sabotage_ledger_4535.py`). Control: `Ran 3 tests in 0.535s / OK`.
  - All the standing hunks are RED, including X22f, W9′, W9″, M1–M3 and K-C1/K-C2.
  - **The strip, four new hunks.** These are RED:
    - **Q1** (the strip removed), `failures=5`;
    - **Q2** (one level stripped);
    - **Q3** (a space required after `>`).
  - **Survivors:**
    - **W6** and **W8**, as before: neither can hide a row alone.
    - **K-C3** (the colon rule without U+000B/U+000C). **Still unwitnessed**: my A25 was not taken in this commit.
    - **Q5** (no indent allowed before `>`). **Load-bearing:** in memory under Q5, a three-space-indented blockquoted single-column table (`   > :---`) passes with `[]`, while the committed code refuses it (edge 1b). See A28.
- **The generator, 17 of 17 RED** (`r2_sabotage_map_4535.py` on wt13). Control: `Ran 13 tests in 4.788s / OK`. The tree ended `status after: clean`.

### The strip's edges (in memory, on the re-stated ledger; each shape is a text line `G-LS-9 · loop · a step · RED`, then the delimiter)

| Shape | Result |
|---|---|
| 1) `    > …` / `    > :---` (four leading spaces, top level) | PASSES. Right: it is an indented code block (pandoc: `<pre><code>&gt; …`) |
| 1b) the same with three leading spaces | REFUSED (`a single-column table's delimiter row`) |
| 2) `>:---` (no space after `>`) | REFUSED |
| 3) `>>:---` | REFUSED |
| 3b) `> > > :---` (three levels) | REFUSED |
| 4) `- > …` / `  > :---` (a blockquote in a bullet item, content column 2) | REFUSED |
| **4b) `-   x`, a blank line, then `    > …` / `    > :---` (a blockquote inside a list item whose content column is 4)** | **PASSES `[]`**. See A27 |
| **4c) the same under `10. x`** | **PASSES `[]`**. See A27 |
| 4d) a single-column table in a list item at column 4, no blockquote | REFUSED. The colon rule allows any leading whitespace |
| 5) an honest quote holding a `$` and a colon ("The design says: a unit costs $5, per ruling 110.") | PASSES. Right |
| 5b) an honest quote holding `--` and `:-)` | PASSES. Right |
| 5c) `> ---` (a thematic break in a quote) | PASSES. Right |
| 6) a blockquoted `\|` table | REFUSED |
| 7) a nested blockquoted fence (`> > ```…`) | REFUSED |
| 8) a quoted `$$` | REFUSED |

**What pandoc shows about 4b, and what it cannot show.**
- For 4b's text, pandoc's GFM reader gives `<ul><li><p>x</p><blockquote><p>G-LS-9 …`. The four-space `>` lines are a **blockquote inside the list item**, not code. The strip, limited to three spaces, never reaches them.
- Pandoc draws **no** pipe-less single-column table at all: not B6's `> :---`, and not the bare `:---` under a line (both come out `<p>…</p>`). So pandoc can neither confirm nor refute door 4536's B5/B6 (a GitHub rendering, which I have not reproduced).
- The claim I can support is conditional: **if GitHub draws B6's quoted `:---` as a table, it draws 4b's the same way**, because 4b is the same blockquote nested one list level deeper.

### Is the ceiling as now written honest? Not in one sentence.
- **The ceiling's list is honest:** content GitHub does not draw as a table (prose or a heading, a list item, a footnote, an image, a `<div>`, `<pre>` or `<dl>`, a lone `<caption>`), and a non-table grid from the math renderer.
- **The new absolute clause, "every GitHub table outside the one table is refused", is contradicted by 4b and 4c on B6's own premise.** A single-column table in a blockquote nested inside a list item at column 4 is not refused. It replaced the old catch-all, which did cover such a shape. Door 4536's A31 asked for the pin, and the pin now overclaims.
- **The math half inherits my A26:** `\begin {array}` and `\matrix` pass. The math clause is phrased as what a reader can still be shown, so those two are inside it and it is honest.

### What my earlier grounds now read
- **A25 (K-C3): still open.** No lie for a U+000B- or U+000C-spaced single-column delimiter.
- **A26 (lexical math): unchanged, and covered** by the ceiling's math clause.
- **A23 stays cured** (W9′ and W9″ RED). So do A19, A21, A22, A24, B2 and A11.

### BLOCKING (re-check, 4740085c + the step v3)

**None.**
- The fifteenth commit changes only the ledger test. Its strip does what §17 says for every shape door 4536 named, and for the shapes I added at the top level and in a bullet item.
- No honest ledger is refused at the nine tips (main among them), whose one honest quote passes. The counts are unchanged.
- The module is green with the step, on the branch and on `8ca02dcf`, and the map is byte-equal on both.
- My generator set is 17 of 17 RED. My ledger set is 51 of 55 RED. Two survivors cannot hide a row alone, and two are unwitnessed teeth of the committed code (A25, A28).
- The one shape that passes (4b/4c) needs a deliberate list-and-blockquote edit that a door reads in the diff. It is recorded as A27, consistent with this report's earlier handling of planted shapes absent from every honest ledger (A5, A12, A22).

### Advisory (re-check, 4740085c)

- **A27. The strip stops at three leading spaces, so a blockquote inside a list item at column 4 escapes the colon rule. The ceiling's new absolute clause is false for it.**
  - Edges 4b and 4c pass with `[]`. Pandoc confirms that the `    >` lines are a blockquote inside the list item.
  - The `|`, math and tag rules are unaffected. The `|` and math checks are substring tests, and the tag check reads the raw line. Only the pipe-less, single-column shape (B5/B6) escapes.
  - Cure, one character: `BLOCKQUOTE = ^(?:[ \t]*>[ \t]?)+`. It is fail-closed on indented code that holds `>`, and no honest ledger has any. Alternatively, restore the catch-all beside the pinned sentence: "… every GitHub table outside the one table is refused **except as named here** …".
- **A28. The strip's allowance for one to three leading spaces has no witness.** Sabotage Q5 (no indent before `>`) leaves the module green. Under it, `   > :---` passes (`[]`). Cure: one lie with three leading spaces before `>`. A27's regex would also need that witness.
- **Still open from the previous round (A25):** one lie with the delimiter `\x0b:---\x0b`.

### Could not verify (re-check, 4740085c)

- **GitHub's rendering of B5, B6 and 4b/4c.** Pandoc's GFM reader is not cmark-gfm, and it draws none of the pipe-less single-column shapes. B6 rests on door 4536's measurement; A27 rests on the same premise plus pandoc's nesting.
- **Not run:** `check_landing` on the landing's eventual base, CI, Linux, the full shards, DB tests and `test_suite_integrity`.
- **The throwaways of four `main` tips** show the patch applies and is green. They do not show that the eventual re-cut commit will be byte-identical to them.

SAFE

## Re-check (the sixteenth commit 50c55a62: the container strip, and item 24 restated) — 2026-09-25 13:39 IST (08:09 UTC)

*Door 4535, under ruling 64, with times from `date`. I spawned no agents and did not touch `main` or the r2 branch.*

*How I worked:*
- *I used two throwaway worktrees: `<scratch>/4535/wt15-50c55a62`, and `<scratch>/4535/wt16-8ca02dcf` with the unit applied.*
- *Both were removed with `git worktree remove --force`, and `git worktree list` names neither.*
- *My door worktree is untouched and clean at `574820f9`: `git status --porcelain --ignored` printed 0 lines.*

**Pinned.**
- The r2 branch = `50c55a62be257e1e5158f84290fed8521d14fb2b`, one commit on `4740085c`.
- `origin/main` is still `8ca02dcf68a0a7fdb2d042ea5f2190495794faa2`.
- `git diff --stat 4740085c 50c55a62` → `packages/spine/tests/test_capability_ledger.py | 72`, for `45 insertions(+), 27 deletions(-)`.
- `tools`, `exchange`, `evals`, the map and the map test are unchanged (`git diff --quiet` → 0).
- The added lines carry `0` home-path prefixes. The commit carries the trailers.
- The step is still v3: sha256 `f40058af1bb7ea44…` for the scratchpad copy and the checkpoint branch's copy at `e3d24283`.

### The diff, read whole
- **`BLOCKQUOTE` is replaced by `CONTAINER`** = `^(?:[ \t]+|>|[-*+][ \t]|\d+[.)][ \t]|\[\^[^\]]*\]:)+`. `parse` now strips it where it stripped blockquote markers: after the counts skip, before the math, fence, `|` and colon checks. The tag check still reads the raw line first.
- **Item 24 is rewritten** into WHAT IS MEASURED and a CEILING. The absolute clause "every GitHub table outside the one table is refused" is gone. The ceiling names my A26 shapes (`\begin {array}` with a space, `\matrix`).
- **Six new lies:**
  - Z1 (a quoted single-column table in a four-space list item);
  - Z3 (the same in a footnote);
  - Z12 (a quoted fence in a four-space container);
  - Z13, Z14 and Z15 (a fence on an ordered marker's, a bullet's and a footnote label's own line).
- **The removed lines** are item 24's old text and the `BLOCKQUOTE` definition and use. No lie was removed.

### Runs
- **50c55a62 as pushed** (throwaway wt15): `Ran 3 tests in 0.627s` / `FAILED (failures=1)`. The refusals are the two hand rows, `L-S4.machine-done` and `G-J1-b`. Rule 22 returns `[]`.
- **No honest ledger is refused, and the counts are unchanged.** I ran `parse()` under `4740085c`'s module and `50c55a62`'s on the ledger at ten tips: `d68cc7ad` (200 rows), `fc6859d8`, `9cda4210`, `d107ad49`, `15576513`, `8ca02dcf`, `925ee452`, `b812c1cb`, `4740085c` and `50c55a62` (204 each). At every tip:
  - the new module finds no problems;
  - the old and new counts are equal (`True`), and the typed block equals the new output (`True`);
  - **60 lines carry a container prefix, and none is caught.**
- **The step v3 on wt15 → exit 0.** It printed its counts whole: `rows: 204 · class loop: 16 · class ac: 69 · class journey: 22 · class integration: 19 · class refusal: 61 · class scope: 17 · state GREEN: 54 · state AMBER: 58 · state RED: 62 · state WAITS-FOUNDER: 12 · state SCOPE-PHASE-2: 12 · state SCOPE-PHASE-4: 2 · state SCOPE-PHASE-5: 3 · state SUPERSEDED: 1`, then `module: OK`. `git diff --numstat` → `4 4`.
  - Both modules → `Ran 16 tests in 5.307s` / `OK`.
  - Refusals `[]` and `[]`; the typed counts equal the module's output.
  - `--check` → `byte-equal`, rc=0.
- **`main` `8ca02dcf`** (throwaway wt16): `git diff fc6859d8 50c55a62` was written to a file and applied with `git apply --index`: rc=0. The step v3 → exit 0, `module: OK`. Both modules → `Ran 16 tests in 5.358s` / `OK`. `--check` → `byte-equal`, rc=0.
- **The sweep at `50c55a62`:** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_archmap` is in shard 4 at position 2; `test_capability_ledger` is in shard 2 at position 3.

### My sabotage sets, controls green on the re-stated copy
- **The ledger, 55 of 60 RED** (`r11_sabotage_ledger_4535.py`). Control: `Ran 3 tests in 0.530s / OK`.
  - All standing hunks are RED, including X22f, W9′, W9″, M1–M3 and K-C1/K-C2. The Q hunks written for the removed `BLOCKQUOTE` were dropped.
  - **The container strip, nine new hunks.** These are RED:
    - Z-a (the strip removed), `failures=11`;
    - Z-b (no indentation alternative), `failures=3`;
    - Z-c (no `>`), `failures=8`;
    - Z-d (no bullet alternative);
    - Z-e (no ordered-marker alternative);
    - Z-f (no footnote label);
    - Z-g (one prefix only), `failures=4`.
  - **Survivors:**
    - **W6** and **W8**, as before: neither can hide a row alone.
    - **K-C3** (the colon rule without U+000B/U+000C). **Still unwitnessed**; A25 was not taken.
    - **Z-h** (only `-` bullets) and **Z-i** (only `.` ordered markers). In memory these lose exactly one shape each: a fence on a `* ` or `10) ` item's own line (`* ````, `10) ````) passes, where the committed code refuses both. The colon and `|` rules are untouched by them: `3)` then an indented `:---` is still refused under Z-i, because the continuation's indent is stripped. A fence can only turn a table into code, so these two are the low-stakes side. See A29.
- **The generator, 17 of 17 RED** (`r2_sabotage_map_4535.py` on wt15). Control: `Ran 13 tests in 4.719s / OK`. The tree ended `status after: clean`.

### The strip's edges (in memory, on the re-stated ledger)

| Shape | Result |
|---|---|
| 1) a `-` that starts prose, `- the gap: see G-LS-1, owed` | PASSES. Right |
| 1b) `-x marks the spot: here` | PASSES. `[-*+][ \t]` needs a space |
| 1c) `- :-)` | PASSES. `:-)` is not a dash run |
| 1d) `- G-LS-9 …` then `- :---` (two items, the second a colon-dash run) | REFUSED. A false positive, since no table starts in a new item, and fail-closed |
| 1e) `- G-LS-9 …` then `  :---` (the item's continuation) | REFUSED. Right |
| 2) `1.5 units: the cost of a beat` | PASSES. `\d+[.)][ \t]` needs a space |
| 2b) `1. 5 units: the cost` | PASSES |
| 2c) `3) G-LS-9 …` then `   :---` | REFUSED. Right |
| 3) `+5 more: see below` | PASSES |
| 3b) `+ G-LS-9 …` then `  :---` | REFUSED. Right |
| 4) a footnote label with a colon inside a row's cell (`… [^a:b]: note`) | PASSES. The strip reads only a line's start, and the table's lines are skipped |
| 4b) `[^a:b]: a note: text` at a line's start | PASSES. The label is stripped and the rest is prose |
| 5) an indented code block holding a fence line | REFUSED. Fail-closed, as item 24 discloses |
| 6) honest nested prose, `> - 1. text: more` | PASSES |
| 7) `* ```` and 7b) `10) ```` | REFUSED |
| my 4740085c A27 shapes 4b/4c (`-   x` or `10. x`, then `    > :---`) | **now REFUSED** |
| A28's shape `   > :---` | REFUSED |
| A25's shape `\x0b:---\x0b` | REFUSED, as committed |

### Is item 24 now honest? Yes: it now says exactly what the code refuses, and its ceiling claims nothing beyond that.
- **WHAT IS MEASURED matches the code as I drove it.** A container-stripped line outside the one table and the counts block is refused for:
  - a `|`, anywhere in the line: substring;
  - a colon-bearing dash run: `COLON_DELIMITER`, which also admits U+000B/U+000C as space, beyond what the text says;
  - a fence marker.

  Any line outside the counts block holding `$$` or `\begin{` is refused, and any line anywhere holding a table tag is refused (case-insensitively, which the text does not say). Neither extra is an overclaim.
- **The CEILING lists what a reader can still be shown,** names the math grids I found, and names the door's reading as the last guard. It makes no absolute claim about GitHub.

### What my earlier grounds now read
- Ground **A27 (a blockquote at column 4 escaped; the absolute clause was false): CURED.** 4b and 4c are refused, Z1/Z3 witness them, and the clause is gone.
- Ground **A28 (the one-to-three-space allowance unwitnessed): CURED as a class.** Indentation of any width is one alternative (`[ \t]+`), and Z-b (dropping it) is RED.
- Ground **A25 (K-C3): still open.**
- Ground **A26: now named in the ceiling.** The remaining grounds (A19, A21–A24, B2, A11) stay cured.

### BLOCKING (re-check, 50c55a62 + the step v3)

**None.**
- The sixteenth commit changes only the ledger test. Its strip refuses every container shape door 4536 and I planted, and passes every honest prefix I tried, 60 of them in today's ledgers included.
- No honest ledger is refused at the ten tips, and the counts are unchanged. The module is green with the step, on the branch and on `8ca02dcf`, and the map is byte-equal on both.
- My generator set is 17 of 17 RED. My ledger set is 55 of 60 RED: two survivors cannot hide a row alone, K-C3 is the standing A25, and Z-h/Z-i lose only fences on item lines.
- Item 24 is honest.

### Advisory (re-check, 50c55a62)

- **A29. Three teeth of the committed code still lack a lie. None can let a table the counts omit through today.**
  - **K-C3:** a U+000B/U+000C-spaced single-column delimiter. This is A25, still owed. It is the only one of the three on the "a reader sees a table" side.
  - **Z-h:** the `*` and `+` bullets.
  - **Z-i:** the `)` ordered marker.
  - Under Z-h and Z-i only a fence on those item lines passes, which can hide a table from a reader but not show one.
  - Cure: three one-line lies: X1 with `\x0b:---\x0b`, and Z14 and Z13 re-spelled with `* ```` and `10) ````.

### Could not verify (re-check, 50c55a62)

- **Not run:** `check_landing` on the landing's eventual base, CI, Linux, the full shards, DB tests and `test_suite_integrity`.
- **Not rendered:** no shape was rendered in GitHub. The strip's edges are judged by CommonMark's container rules. As before, pandoc's GFM reader does not draw pipe-less single-column tables at all.
- **The throwaways of four `main` tips** show the patch applies and is green. They do not show that the eventual re-cut commit will be byte-identical to them.

SAFE
