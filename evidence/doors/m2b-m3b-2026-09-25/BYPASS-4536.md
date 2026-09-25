*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# M-2b + M-3b (the instrument follow-ups) — BYPASS DOOR 4536

*Written 2026-09-25 08:00 IST (02:30 UTC), from `date`. Door 4536, Claude Opus 5.5. I built none of this unit and spawned no agents. The unit is maker 4534's `claude/m2b-m3b-instrument-followups-4534`: `git ls-remote` gives `d1deb55e5a2e596753105b9d65e03024fda65eae`, five commits on `origin/main` = `d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8` (the merge-base). My worktree is `~/Work/.libration-platform-worktrees/bypass-4536`. It was moved to `d68cc7ad` twice for the base runs and returned both times. Every sabotage was restored with `git checkout --`, and the bytecode my runs wrote was removed with `git clean -fdX`. At the end it is detached at `d1deb55e`, and `git status --porcelain --ignored | wc -l` gives `0`. My scratch is only under `<scratchpad>/4536/`.*

**My one question (ruling 64):** does any check this tree's oracle runs weaken, get skipped or gain a bypass because of this unit?

**Answer: YES, one weakening (B1).**
- The map's in-process read witness (F3's `Path.read_text` spy) no longer sees `state_model()`. A read outside the walk placed there was RED at `d68cc7ad` and is GREEN at `d1deb55e`, with all eleven teeth green.
- Everything else holds:
  - No other check changed a byte, and none lost any of its subject.
  - The ledger test only gains refusals: 20 planted lies, and none that the base refused passes at the tip.
  - The route reader drops nothing the base printed or listed. No refusal became listed-only in this round.
- In the door's standing vocabulary this verdict is REFUSED. Following the brief, the last line gives the answer word.

## 0 · The unit's shape

```
$ git diff --name-status origin/main..d1deb55e
M ARCHITECTURE_MAP.md
M exchange/CAPABILITY_LEDGER.md
M packages/spine/tests/test_archmap.py
M packages/spine/tests/test_capability_ledger.py
M tools/archmap.py
$ git diff --name-only origin/main..d1deb55e -- . ':!<the five>' | wc -l   ->   0
```

The function bodies were compared by `ast.get_source_segment` at both revisions:
- **`test_archmap.py`**
  - Changed: `setUpClass`, `_planted`, and F4 (`test_the_map_leaks_…`).
  - Added: F8b and F9.
  - Removed: none.
  - The other nine functions are byte-identical, F3's `test_the_generator_reads_only_its_walk` among them.
- **`test_capability_ledger.py`**
  - Changed: `_ran_green`, `_check_row`, `check`, and the self-check test.
  - Added: `_planted`.
  - Removed: none.
  - `test_the_LEDGER_tells_the_truth` is byte-identical.
- **`tools/archmap.py`**
  - Changed: `routes`/`visit`, `chain` and `generate`.
  - `_read`, `main`, `state_model` and the rest are byte-identical.
  - `raise` sites: 5 at base and 5 at the tip. No `raise`/`Refused`/`SystemExit` line is added or removed (`git diff … | grep -E '^[-+].*(raise|Refused|SystemExit|sys\.exit)'` gives rc 1).

## 1 · Every check, before and after

"Bytes" means `git diff origin/main..d1deb55e -- <path> | wc -c`.

| Check | Where | Before (`d68cc7ad`) | After (`d1deb55e`) | Weakened / skipped / bypass? — the command |
|---|---|---|---|---|
| Oracle L0 drift guard | `evals/run_evals.py` `run_drift_guard` (sealed) | bytes 0 | `drift_ok True` (loaded by path, `main()` not called) | **No.** |
| Oracle L0.5 Card guard | `run_evals.py` `run_card_guard` | bytes 0 | `card_ok True` | **No.** |
| GATES `canon-pins` | `evals/check_pins.py` | bytes 0 | `python3 evals/check_pins.py` gives rc 0: contract ✓, floors ✓, §22 seal ✓ (5 blocks), canonical set ✓ | **No.** |
| GATES `spine-statespec`: the runner, discover and partition | `evals/statespec_shards.py` (sealed) | bytes 0; 125 `test*.py` modules | The module list is identical (`diff <(ls-tree origin/main) <(ls-tree d1deb55e)` gives rc 0). `discover()` 125, `check_complete` `[]`, sizes `[21,21,21,21,21,20]`. `test_archmap` is in shard 4 of 6 and `test_capability_ledger` in shard 2 of 6 | **No.** No module was added or renamed, so the partition is the base's. |
| CI shards, matrix and `success-condition` | `.github/` | bytes 0 | bytes 0; no `paths:`/`paths-ignore:` filter | **No.** |
| GATES `db-apply` | `db/apply_harness.py`, `db/` | bytes 0 | bytes 0 | **No.** Not run (needs a DB). |
| GATE_CHECKS `notice-invariants`, `action-plane-typed`, `policy-floors` | their test modules | bytes 0; no product code in the diff | the same | **No.** Not run (DB). |
| GATE_CHECKS `pii-lint` (the person-data register and `test_pii`) | `test_fictional_register.py`, `test_pii.py`, `packages/spine/pii.py` | bytes 0 | bytes 0. The register's `_EMAIL`/`_PHONE` rules with its exemptions, and `pii.non_fictional_pii` per line, over the five changed files: 0 / 0 / 0 in each | **No.** Not run whole (see Could not verify). |
| Waived rows `judgment-invariants`, `exit-drill` | `run_evals.py` waiver dict | bytes 0 | bytes 0 | **No.** |
| `check_landing`, all five checks | `evals/check_landing.py` | bytes 0 | `python3 evals/check_landing.py --base origin/main --head d1deb55e` gives **rc 0**: sealed ✓, append-only ✓, trailers ✓ 5, digests ✓ 0 claims, person-data ✓ over 356 added lines in 5 files, `✓ all five checks clean` | **No.** |
| The mirror test | `test_door_files.py`, `tools/mirror_check.py`, `CLAUDE.md`, `AGENTS.md` | bytes 0; `Ran 9 tests` OK | bytes 0; `Ran 9 tests` OK | **No.** |
| The skip guard | `test_suite_integrity.py` | bytes 0; `Ran 6 tests` OK | `Ran 6 tests` OK. I planted `@unittest.skip` on the new F8b and restored it: `test_archmap` gives `OK (skipped=1)`, and integrity gives rc 1 with `…test_a_router_the_reader_cannot_resolve_is_listed: SKIPPED` | **No.** It bites on the new tests. |
| `test_statespec` | its module | `Ran 33 tests` OK | `Ran 33 tests` OK | **No.** |
| **The ledger test** | `test_capability_ledger.py` | `Ran 3 tests` OK; 42 `no(` sites; 56 `LIES` | `Ran 3 tests` OK; 47 `no(` sites (none removed); 67 `LIES`, plus 3 `PLANTED` and a control | **No weakening.**<br>• `_ran_green` is strictly narrower: a whole-token full name implies the old substring match.<br>• The count check is still one comparison of the whole block (§2).<br>• The tip's check refuses 8 rows of the *base* ledger. The base's check accepts the tip ledger (`[]`).<br>• Of 20 plants, none refused at the base passes at the tip (§2).<br>• Residuals are A1–A3. |
| Map F1, drift | `test_the_committed_map_is_the_tree` | green | green. `cls.text` is still a full generation, with §3 computed live once in `setUpClass`. `--check` byte-equal | **No.** |
| **Map F3, the in-process spy** | `test_the_generator_reads_only_its_walk` | Body as at the tip. Its `self.am.generate()` ran `state_model()` live under the spy | Body byte-identical, but `setUpClass` (`test_archmap.py:122-123`) replaced `cls.am.state_model` with a cached lambda. §3's builder now runs before any spy exists | **WEAKENED: B1.**<br>• SM1 and SM2 go from RED to GREEN.<br>• Controls: GEN1 and GEN2 are RED at both revisions, and SM3 is RED at the tip. |
| Map F3: `_read` resolve, the AST tooth, the run-time hook | three test bodies | green | Bodies byte-identical; `_read` byte-identical | **No.** The hook's H1–H10 ceilings are as door 4532 left them. B1 widens the named ceilings for §3 only. |
| Map F4, leaks and stamps | `test_the_map_leaks_…` | Stamp scan over the real header only | Whole planted generation, plus the real header with a time shape added. The other shapes are unchanged | **No; stronger.** ST1 (a stamp appended to the body) goes GREEN → **RED**. ST2 (a body stamp only for the real tree) is GREEN at both: A4. |
| Map F5, imports | `test_only_the_explorer_is_imported` | green | body byte-identical, green | **No.** |
| Map F7 and F8 | the refusal and unread-shape tests | green | Bodies byte-identical. `_planted` shares the cached §3, which does not bear on either | **No.** |
| Map F8b (new) | `test_a_router_the_reader_cannot_resolve_is_listed` | absent | green. The probe over 24 shapes (§3) finds nothing the base printed or listed that the tip drops | **No weakening.** One shape the base listed now prints: A5. Residual false rows at both revisions: A6. |
| Map F9 (new) | `test_an_openssl_run_through_a_name_is_seen` | absent | green. A literal-headed list prints the same text as before (`["openssl"] + elts[1:3]`) | **No.** It adds rows (tsa's four verbs). |
| Refusals turned into listings | `tools/archmap.py` `raise` sites | 5 | 5; none touched | **None this round.** 042718c9's call-form ruling is the only one. |
| Other readers of the map and the ledger | `git grep -l "ARCHITECTURE_MAP\|archmap\|CAPABILITY_LEDGER\|test_capability_ledger"` (walls excluded; `evidence/`, `exchange/`, `session/` dropped) | the four unit files | the same four | **No.** No gate reads either file's content. |
| The model door's diff cap | `tools/door.py:167` (`MAX_DIFF_BYTES = 800_000`) | — | unit diff 64,484 B | **No.** |

## 2 · The ledger: can the test be satisfied while the ledger lies?

My probe is `<scratch>/4536/ledger_plants.py`. It loads each revision's test module from `git show` source, `exec`'d with the worktree's `__file__`. It edits the real ledger in memory, regenerates the counts, and runs the base checker on the base ledger and the tip checker on the tip ledger. Nothing is written to disk.

| Plant | Base | Tip |
|---|---|---|
| L1: `AC-9`, relabelled `ac` → `scope`, → SCOPE-PHASE-2 | passes `[]` | passes `[]` (A1) |
| L1b: `J-1.interrupted`, relabelled `journey` → `scope`, → SCOPE-PHASE-2 | passes | passes (A1) |
| L1c: `R-S7b.store`, relabelled `refusal` → `scope`, → SCOPE-PHASE-2 | passes | passes (A1) |
| L1d: `G-LS-1`, relabelled `scope`, → SCOPE-PHASE-2 | passes | **REFUSED** (`… a map gap is Phase 1`) |
| L2: `G-LS-1` SUPERSEDED onto `L-S5`, whose capability is edited to name it | passes | passes (A2) |
| L3: `G-LS-1` and `G-LS-2` SUPERSEDED onto each other, each capability naming the other | passes | passes (A2) |
| L4: a RED gap made AMBER with a real mechanism and a real unrelated witness | passes | passes (ceiling (g), disclosed) |
| L5: `I-1` → SCOPE-PHASE-2 | passes | passes (ceiling (g), disclosed) |
| L6: `SC-P1.dependency-register` → SCOPE-PHASE-2 | passes | **REFUSED** (`its id names Phase 1`) |
| L6b: the same row renamed off `SC-P1.` | passes | passes (ceiling (b), disclosed) |
| L7 (NEW-6) and L8 (NEW-5) on the real ledger | pass | **REFUSED**, both |
| G1: `test_console_holds is not OK` | passes | passes (A3) |
| G2: `test_console_holds Ran 0 tests` | passes | passes (A3) |
| G3: `test_console_holds Ran 27 tests ERROR (errors=27)` | passes | passes (A3) |
| G4: `test_console_holds OK (skipped=27)` | passes | passes (A3) |
| G5: `test_x \| Ran 5 tests \| OK; test_console_holds not run` | passes | passes (A3) |
| G6: a longer module's run (`test_console_holds … OK`) cited for `test_console` | passes | **REFUSED** |
| G7: `… rc=1 Ran 27 tests FAILED` | REFUSED | REFUSED |
| G8 and G9: `test_console-holds …` and `…test_console.holds \| OK` cited for `test_console` | pass | pass (A3, contrived) |
| G10: control, the full name green | passes | passes |

- **The counts.** A block typed by hand with the `rows:` line right and one `state` line wrong is refused at both revisions (`counts: the \`## Counts\` block differs …`).
- **`__main__` against the ledger.** `python3 -m packages.spine.tests.test_capability_ledger` diffed against the ledger's fenced block gives rc 0. The block reads rows 200; GREEN 53, AMBER 59, RED 58, WAITS-FOUNDER 13, SCOPE-PHASE-2 12, SCOPE-PHASE-4 2, SCOPE-PHASE-5 3, SUPERSEDED 0.
- **The ledger's content change** (`<scratch>/4536/ledger_moves.py`):
  - The row ids are identical: 200 at each revision.
  - **One state moves.** R-ALL.roles goes GREEN → AMBER, the hedge direction. It is forced: the tip's check on the base ledger refuses `R-ALL.roles: GREEN evidence shows no green run of \`test_access_matrix\``.
  - **Seven rows keep GREEN and gain DOOR-4472 as evidence:** R-S1.body, .forged, .oversize, .deflection and .handoff, R-S7.webhook and R-ALL.shield.
    - DOOR-4472's lines are `:245 test_api Ran 23 tests in 34.092s OK` and `:249 test_cascade_cancel Ran 22 tests in 16.829s OK`.
    - Every witness `def` of those rows exists at 4472's tree `2964a05c` (by `ast`: all True).
  - No row leaves RED. On the law, see A7.

## 3 · The map: can the guard be satisfied while the map is false?

My probe is `<scratch>/4536/routes_probe.py`: the base and tip `routes()` over planted sources, parsed in memory.

**What the tip now lists (it printed a false or prefix-less row at the base):**
- S1 a factory-built router;
- S2 `.prefix` set after construction;
- S3 a function-local router;
- S4 an imported receiver;
- S5 an un-annotated parameter;
- S15 a router re-constructed at module level (the base printed `/b/g` for a route on the `/a` router);
- S16 an aliased `APIRouter`;
- S17 a walrus at module level;
- S19 a parameter shadowing a module-level router;
- S21 a function-local `FastAPI` app.

**Silent at the base, listed now:** S18, the `add_api_route`/`mount`/`include_router` decorators.

**The same at both:** S20, a class-body decorator (printed correctly), and S22, a dotted receiver (listed).

**False at both** (A6):
- S7: prefix through `**kwargs` gives row `/g`;
- S8: an include into a prefixed router gives `/i/g`;
- S9: a mounted sub-app gives `/g`;
- S10: re-binding by `from .x import router` gives `/p/g`;
- S11: re-binding by `except … as router` gives `/p/g`;
- S12 and S13: `.prefix` set through a subscript or an alias. The tip lists the assignment but still prints `/p/g`.
- S14 (`setattr`) is disclosed as NOT SEEN.

**The base listed it, the tip prints it:** S24 alone (A5).

**Product code today:** `git grep -n -E "APIRouter\(|FastAPI\(|include_router\(|\.mount\(|import .*\brouter\b|\.prefix\s*=|: FastAPI" d1deb55e -- packages/spine ':!packages/spine/tests'` shows:
- two module-level routers with literal prefixes (`console_api.py:236`, `session.py:190`);
- one app (`app.py:44`);
- two includes into the app (`:102`, `:111`);
- `mount_console(target: FastAPI, …)` (`:1323`) and its `/assets` mount.

None of the residual shapes is present. `--check` gives byte-equal; the map still reads **50 routes** and **0 shapes**. Its diff is 4 lines: three prose lines and the tsa row.

**Reads outside the walk.** `_read`, the AST tooth and the run-time hook are byte-identical to the base, so door 4532's A14 ceilings stand as they were. The one change is the `setUpClass` cache, which is B1.

## BLOCKING

**B1. The map's in-process read witness (F3, `test_the_generator_reads_only_its_walk`) lost `state_model()` from its subject: a read outside the walk placed in §3's builder was RED at `d68cc7ad` and is GREEN at `d1deb55e`, every tooth green.** The mechanism is `setUpClass` at `packages/spine/tests/test_archmap.py:122-123`, which now runs `lines = cls.am.state_model()` before any spy exists and then sets `cls.am.state_model = lambda: lines`. F3's body is byte-identical, but its `self.am.generate()` now calls the cached lambda, so nothing `state_model()` reads is ever under the `Path.read_text` spy. My script `<scratch>/4536/sabotage_map.py` puts one hunk in `tools/archmap.py`'s `state_model()`, regenerates the map so F1 cannot catch it, runs `python3 -m unittest packages.spine.tests.test_archmap`, and restores both files with `git checkout --`. **SM1** reads a fictional file *outside the checkout* (door 4532's A14 H8 class, which is where hold-close lives on this machine) through `getattr(Path(<scratch file>), 'read_text')(…)`, a spelling the AST tooth does not name, and prints its length into the map (`<!-- 53 -->`). At the base the result is `ERROR: test_the_generator_reads_only_its_walk … Ran 9 tests … FAILED (errors=1)`; at the tip it is `Ran 11 tests … OK`, with `--check` byte-equal. **SM2** reads `START_HERE.md`, an in-repo non-walled stand-in outside the walk, in the same spelling, only when `sys.argv[0] != '-c'` (H1's probe-sensing). At the base the result is `FAIL: test_the_generator_reads_only_its_walk … FAILED (failures=1)`; at the tip it is `Ran 11 tests … OK`. There are three controls. **GEN1** and **GEN2** make the same two reads in `generate()` instead, and are RED at both revisions, because the spy still sees `generate()`'s own body. **SM3** makes SM2's read without the sensing and is RED at the tip through the run-time hook. So what is lost is exactly the reads the hook's ceilings let through, which the spy still caught inside §3 at the base. The maker's new docstring names H8 and H3 as ceilings that "stay ceilings" (`test_archmap.py:60`), and the maker's report says "Nothing was skipped or weakened"; this change makes those ceilings wider for §3. It blocks because a sabotage an existing check refused at the base passes every tooth at the tip, which is the doctrine's definition of a weakened check, and because the check is the security witness of the generator's read wall: the generator writes what it reads into a tracked file headed for a public remote. Exploiting it needs an edit to `tools/archmap.py` that a diff shows, but that is true of every F3 tooth and is why they exist. The cure is small and red first, with SM1 and SM2 as its witnesses. Leave `cls.am` unpatched, so that F1's `cls.text` and F3's spied generation run `state_model()` live, and give the cached lines only to the planted generators: for example, store `cls._sm_lines = cls.am.state_model()` after `cls.text = cls.am.generate()`, and set `am.state_model = lambda: self._sm_lines` in `_planted`. That costs one more explorer run per module run, about 0.5 s.

## Advisory

- **A1. Rule 17's refusals by class are defeated by relabelling the class column, because nothing binds `class` to the id.**
  - L1, L1b and L1c (`AC-9`, `J-1.interrupted` and `R-S7b.store` relabelled `scope`, then SCOPE-PHASE-2) pass at the tip. They also passed at the base, without the relabel, so this is not a weakening.
  - The ledger's vocabulary line (`CAPABILITY_LEDGER.md:75`) now says the test "refuses it on every `ac`, `loop`, `journey` and `refusal` row", and a one-cell relabel falsifies that.
  - Rule 10 still finds `AC-9` by id. `an ac row … never n/a` keys on class, so it goes quiet too.
  - Cure: bind the class to the id prefix (`AC-`→ac, `L-`→loop, `J-`→journey, `I-`→integration, `R-`→refusal, `SC-`→scope; `G-` by the map) and refuse a mismatch.
  - Related: L6b (renaming `SC-P1.x` off its phase) is ceiling (b), as disclosed.
- **A2. SUPERSEDED's new naming rule is met by the same hand's edit, by a cycle, and by a longer id.**
  - L2 edits `L-S5`'s capability to name `G-LS-1`, then supersedes onto it: it passes.
  - L3 has two RED gaps superseding each other: it passes. Both RED rows leave RED, and the counts show 0 RED for them.
  - `_word` (`test_capability_ledger.py:214`) allows `.` and `-` after the id. So 11 id pairs in the ledger satisfy it by naming a longer id: `L-S4` is "named" by `L-S4.close`, and `J-1` by `J-1.interrupted`.
  - All three passed at the base as well.
  - Cure: refuse a target that is itself SUPERSEDED or RED; refuse a cycle; require the id not followed by `.` or `-`. Ceiling (b)'s merge-base upgrade is what would make "in its own words" mechanical.
- **A3. Rule 13's line marker still accepts lines that name the module by its full name and are not green runs.**
  - G1 ("not OK"), G2 ("Ran 0 tests"), G3 ("ERROR (errors=27)"), G4 ("OK (skipped=27)") and G5 (another module's `OK` on the same line) pass at both revisions.
  - Ceiling (f) discloses only the next-line verdict.
  - G8 and G9: `-` and `.` after the name are token boundaries, so `test_console-holds` and `…test_console.holds` count as `test_console`. Both are contrived.
  - Cure: exclude `ERROR|errors=|Ran 0 tests|skipped=|not OK`, and require the marker in the same cell or segment as the name.
- **A4. F4's new scan is evaded by a stamp made only for the real tree, in the body.**
  - ST1 (`*as of <today>*` appended unconditionally) is GREEN at the base and **RED** at the tip: the maker's cure is confirmed.
  - ST2 is the same stamp only when `packages/spine/api/app.py` exists. It is GREEN at both: the planted tree has no `app.py`, and the kept header scan does not reach the body.
  - Cure: an AST tooth that refuses any date or time producer (`datetime`, `date.today`, `time.`) in `tools/archmap.py`. Or scan the real generation's body for the time and sha shapes; the date shape collides with the quoted ruling dates, as door 4531 found.
- **A5. One shape the base listed now prints, prefix-less (S24).**
  - The shape: a parameter annotated `FastAPI` shadows a module-level router whose `prefix=` is not a literal, and the caller passes that router.
  - At the base the route was listed, "a route on a router whose prefix could not be read". At the tip it is a §4 row, `/g`. The construction's non-literal prefix is still listed, so the module still appears under *Could not read*.
  - It rests on a false annotation, and the rule "a parameter annotated `FastAPI` (an app: no prefix)" is disclosed in the header. With an honest annotation the tip is right and the base was wrong.
  - I record it, not refuse it, because the brief asks for every move from listed to printed.
  - Cure: when a `FastAPI`-annotated parameter shadows a module-level router's name, list the route.
- **A6. Residual false §4 rows, identical at both revisions (so not weakenings), that the header does not name.** These are S7–S13 in §3.
  - S12 and S13 contradict the header's new clause "with every route on a router of that module so changed" (`archmap.py:526`). The `.prefix` assignment through a subscript or an alias is listed, but the router's routes still print with the old prefix.
  - None of these shapes exists in product code today (§3's `git grep`).
  - Cures:
    - treat a `**` keyword in `APIRouter(…)` as an unreadable prefix;
    - list an `include_router` into a router (not the app), and the routes of a mounted sub-app;
    - catch re-binding by `ImportFrom` and by `ExceptHandler`;
    - blind the base router of a `.prefix` store made through a subscript or an alias.
- **A7. The ledger's one state move, and its law.**
  - R-ALL.roles GREEN → AMBER claims less, so no check is weakened. The law "A state changes only by a landing whose door cites the witness" (`CAPABILITY_LEDGER.md:81`) is met literally only if this landing's ordinary door cites `tests/test_access_matrix.py::AccessMatrixTest::…`. I cannot see that door.
  - The maker's statement that no tracked door names `test_access_matrix` green by its full name is contradicted by two records:
    - `evals/records/door-page-lane-2026-08-28.md:84` (`test_access_matrix **6 OK**`);
    - `evals/records/door-high-need-arm-2026-08-28.md:42`.
  - Both pass rule 13 (`_ran_green(…, "test_access_matrix")` → True), and both witness `def`s were first added at `2423cd42` (2026-08-04).
  - So the row could stay GREEN on that cell, as R-S7.token does on d122. That is the hand's call.
- **A8. The checker's pinned sets only shrink by comment, not by mechanism.**
  - The sets are `UNSETTLED` (`:169`), `LATER_PHASE_CLASSES` (`:165`), `WAITS_FOUNDER`, `PHASE_ONE` and `HEDGED`.
  - Widening any of them is a one-line checker change that only a door reading the diff will see. The maker discloses this; the register entry should say it in those words.

## Could not verify

- **The full shards 2 and 4 of 6, and the DB-backed rows** were not run: `db-apply`, `notice-invariants`, `action-plane-typed`, `policy-floors`, and `test_pii`'s pipeline class. No container was named for me. Their bytes and subjects are unchanged.
- **`test_fictional_register`, run whole.** Not run by me: it reads a tracked file under `exchange/sealed-lane/` by program. I applied its two scans to the five changed files instead (0 findings), and `check_landing`'s person-data check is clean.
- **Python 3.12 or Linux.** Every run of mine was Python 3.14.3 on this Mac. Linux byte-equality of the map is CI's shard 4 to show.
- **Whether the ordinary door for this unit cites R-ALL.roles's witness** (A7).
- **The maker's sabotage table** (S4, S4b, R13b, R13c, R14b, M1–M10). I did not re-run it, except ST1, which is M8's class. It is outside the bypass mandate.

## Slips, disclosed

- I ran the unittest invocations as `(cd <my worktree> && …)` subshells. None of them ran a git write.
- Three command-shape errors, each re-driven:
  - a zsh `=`-expansion on a separator line;
  - a zsh `:t` modifier in a `$r:tools/…` spelling (re-driven with `${r}`);
  - a `ugrep` complexity refusal (re-done in Python).
- My ledger probe's first run failed on a row pick (`StopIteration`: the ledger has no non-gap RED integration row) and was re-picked.
- My runs wrote ignored bytecode into my worktree, and I removed it with `git clean -fdX`.
- Every `git grep` carried the wall exclusions. None printed a walled line. I opened no walled path.

## Cost

- **Agents:** one, this door. No sub-agents.
- **Tokens:** about 0.25M, read from this session's counter (about 14.99M → about 14.74M remaining). Approximate, not metered.
- **Containers:** none started, touched or removed. Every module I ran is DB-free: `test_capability_ledger`, `test_archmap`, `test_door_files`, `test_suite_integrity` and `test_statespec`.
- **Scratch:** `<scratchpad>/4536/`, holding `ledger_load.py`, `ledger_moves.py`, `ledger_plants.py`, `ledger_4472.py`, `sabotage_map.py`, `routes_probe.py`, `outside_4536.txt` (fictional) and the `.txt` captures.

YES

## Re-check (3df0d69f)

*Appended 2026-09-25 08:39 IST (03:09 UTC), from `date`. Door 4536, on the coordinator's word. I spawned no agents. The worktree was moved with `git -C …/bypass-4536 fetch -q origin && git -C …/bypass-4536 checkout -q 3df0d69f`.*

*Pins, all re-read:*
- *`git ls-remote` gives `3df0d69f468f94932aa78eb960610958fe791f16` for the maker's branch.*
- *`origin/main` is still `d68cc7ad`.*
- *The four new commits sit on `d1deb55e`: `310ec7ff`, `fa44f0c4`, `e82820fe` and `3df0d69f`.*

*The worktree visited `d68cc7ad` and `d1deb55e` once more for the base runs and came back. Every sabotage was restored with `git checkout --`, and bytecode was removed with `git clean -fdX`. It is left detached at `3df0d69f`, and `git status --porcelain --ignored | wc -l` gives `0`.*

*I read the maker's §10 as a claim. This section supersedes the answer word above it; that YES stays as the answer for `d1deb55e`.*

**Answer: NO.**
- **B1 is cured.** SM1 and SM2 were RED at `d68cc7ad`, GREEN at `d1deb55e`, and are RED at `3df0d69f`.
- **Against both earlier revisions, no check weakens, is skipped or gains a bypass:**
  - No check outside the five files changed a byte.
  - No test, `LIES` entry, refusal site or `raise` was removed.
  - Every plant or sabotage that `d68cc7ad` or `d1deb55e` refused is still refused.
  - Every route shape either earlier revision printed or listed is still printed or listed. None moves from listed to printed.
- **On the coordinator's three new tries:**
  - `supersedes <id>` said onto a row that is itself later superseded: REFUSED (N1).
  - An id prefix no class rule knows: REFUSED (N5).
  - A clock reached through an alias the AST tooth does not name: passes (ST3). It passed at both earlier revisions too, so it is a ceiling of the new F4b tooth and not a weakening (A13).
- The residuals below were all either green at every revision or found in a tooth that did not exist before.

| Check | Where | `d68cc7ad` | `d1deb55e` | `3df0d69f` | Weakened / skipped / bypass? — the command |
|---|---|---|---|---|---|
| The unit's shape | — | — | 5 files | the same 5 files | **No.** `git diff --name-only d68cc7ad..3df0d69f -- . ':!<the five>' \| wc -l` gives **0**. The diff bytes summed over the 27 check paths of §1 (evals, tools, `.github`, the door pair, the guard modules, `statespec`, `db`, the doctrine, the register) give **0**. |
| Oracle L0 drift and L0.5 Card | `run_evals.py` (sealed) | True / True | True / True | `drift_ok True`, `card_ok True` | **No.** |
| GATES `canon-pins` | `evals/check_pins.py` | rc 0 | rc 0 | rc 0 | **No.** |
| GATES `spine-statespec`, discover and partition | `statespec_shards.py` (sealed) | 125 modules | 125 | 125. `check_complete` `[]`. Sizes `[21,21,21,21,21,20]`. `test_archmap` in shard 4, `test_capability_ledger` in shard 2 | **No.** The module list is identical at all three revisions (`diff <(ls-tree d68cc7ad) <(ls-tree 3df0d69f)` gives rc 0). |
| CI; `db-apply`; the DB GATE_CHECKS; the waived rows | `.github/`, `db/`, their modules, `run_evals.py` | bytes 0 | bytes 0 | bytes 0 | **No.** The DB rows were not run. |
| GATE_CHECKS `pii-lint` | `test_fictional_register`, `test_pii`, `pii.py` | bytes 0 | bytes 0 | bytes 0. The register's rules and `non_fictional_pii` over the five files give 0 / 0 / 0 each | **No.** |
| `check_landing`, all five checks | `evals/check_landing.py` | — | rc 0 (5 commits) | `--base origin/main --head 3df0d69f` gives **rc 0**: 9 commits, sealed ✓, append-only ✓, trailers ✓ 9, digests ✓ 0, person-data ✓ over 660 added lines | **No.** |
| The mirror test; `test_statespec` | `test_door_files`, `test_statespec` | `Ran 9` / `Ran 33` OK | the same | `Ran 9` / `Ran 33` OK | **No.** |
| The skip guard | `test_suite_integrity.py` | `Ran 6` OK | `Ran 6` OK | `Ran 6` OK. I planted `@unittest.skip` on the new F3c and F4b: `test_archmap` gives `OK (skipped=2)`, and integrity gives **rc 1** naming both `…: SKIPPED` | **No.** |
| **The ledger test** | `test_capability_ledger.py` | `Ran 3` OK; 42 `no(` sites; 56 `LIES`; 0 `PLANTED` | `Ran 3` OK; 47; 67; 3 | `Ran 3` OK; **49**; **74**; **11**. No function removed. `_ran_green` and rule 19 are each strictly narrower than at `d1deb55e`: a segment is part of its line; `supersedes <id>` not followed by `[\w.-]` implies `_word` | **No.** The `3df0d69f` checker on the three ledgers gives 8 / 0 / 0 refusals; the `d68cc7ad` checker gives 0 / 0 / 0. Of my 37 ledger plants, nothing refused at an earlier revision passes at `3df0d69f`. Residuals: A9–A11. |
| The ledger's content | `exchange/CAPABILITY_LEDGER.md` | — | 1 state move (R-ALL.roles → AMBER) | **0 state moves against `main`.** Eight rows gain evidence, among them R-ALL.roles (+ `evals/records/door-page-lane-2026-08-28.md`), with its capability byte-equal to `main`'s. The counts regenerate equal: GREEN 54, AMBER 58, RED 58, WAITS-FOUNDER 13, SCOPE-PHASE-2/4/5 12/2/3 | **No.** |
| Map F1, drift | `test_the_committed_map_is_the_tree` | green | green | green; `--check` byte-equal; 50 routes, 0 shapes | **No.** |
| **Map F3, the in-process spy** | `test_the_generator_reads_only_its_walk` | SM1 **RED** (`errors=1`); SM2 **RED** | SM1 and SM2 **GREEN** (B1) | SM1 **RED** (`ERROR: … Ran 13 tests … FAILED (errors=1)`); SM2 **RED** (`FAIL: …`) | **Cured.** `setUpClass` no longer patches `cls.am`; only `_planted` reuses §3's lines. GEN1 and GEN2 are RED at all three revisions. SMM1 (a memoised read) is GREEN at all three: A12. |
| Map F3: `_read`, the AST tooth, the run-time hook | three bodies | green | unchanged | unchanged | **No.** SM3 is RED at `3df0d69f` on the hook and on the spy. |
| Map F3c (new) | `test_the_teeth_run_the_generator_unpatched` | absent | absent | green | **No weakening; it is a new tooth.** Its ceiling: TP1 and TP2 plus SM1 leave all 13 teeth GREEN (A12). |
| Map F4 | `test_the_map_leaks_…` | header only | whole planted generation plus header | body unchanged since `d1deb55e` | **No.** ST1 is RED at `d1deb55e` and at `3df0d69f`. |
| Map F4b (new) | `test_the_generator_calls_no_clock` | absent | absent | green | **Stronger.** ST2 was GREEN at `d68cc7ad` and `d1deb55e` and is **RED** now (`FAIL: test_the_generator_calls_no_clock`). ST3 is GREEN at all three: A13. |
| Map F5, F7 and F8 | three bodies | green | unchanged | unchanged, green | **No.** |
| Map F8b | `test_a_router_…_is_listed` | absent | 10 listed lines expected | the same 10 plus 23 more; `assertNotIn("zz-planted")` and the `/read-on-an-app` row are kept | **No.** My probe of 33 shapes at all three revisions (`<scratch>/4536/routes_probe.py`): nothing an earlier revision printed or listed is dropped. **S24** is listed again. **S7–S13** go from a false row to listed. Residuals: A15. |
| Map F9 | `test_an_openssl_…` | absent | the `which … or 'openssl'` plant | that plant plus two edges (path literal seen; a dict beside `git` not seen) | **No.** The assertions are a superset. One shape the map saw at `d1deb55e` is unseen again, as on `main`: A14. |
| The generator's refusals | `raise` sites in `tools/archmap.py` | 5 | 5 | 5; 0 `raise`/`Refused`/`SystemExit` lines in `d1deb55e..3df0d69f` | **None became listed-only.** |
| Other readers of the map and the ledger | `git grep -l` (walls excluded) | the four unit files | the same | the same four | **No.** |
| The model door's cap | `tools/door.py:167` | — | 64,484 B | unit diff 88,860 B, against 800,000 | **No.** |

**Each earlier finding, re-driven at `3df0d69f`:**
- **B1:** RED. SM1 gives `ERROR`; SM2 gives `FAIL`. Both come from `test_the_generator_reads_only_its_walk`.
- **A1:** refused by rule 18. L1, L1b and L1c each give `the id names class \`…\` and the row says \`scope\``.
- **A2:**
  - L3 (the cycle) is refused: `that row is itself superseded`.
  - L2 as I drove it is my own plant, not the maker's L2. `G-LS-1` is superseded onto the GREEN `L-S5`, and I edited `L-S5`'s capability to say `supersedes G-LS-1`. It passes at all three revisions: the same hand types both cells, which is ceiling (b)'s class.
- **A3:** G1–G5 are each refused (`shows no green run`). G10, the control, passes.
- **A4:** ST2 is RED, on F4b.
- **A5:** S24 is listed again (`a route on a receiver not bound at module level …`).
- **A6:** S7–S13 are listed.
- **A7:** R-ALL.roles is GREEN again, on the August record; `_ran_green` on it gives True.

## BLOCKING

**None.**

## Advisory

- **A9. Rule 19 accepts a supersession onto any row that is neither RED nor superseded. That includes a SCOPE-PHASE-n row, a WAITS-FOUNDER row and an AMBER `unsettled:` row, so a RED Phase-1 row can leave RED around rules 11 and 17.**
  - All three plants pass at all three revisions (`<scratch>/4536/ledger_plants2.py --new`):
    - N2: `G-LS-1` SUPERSEDED onto `SC-P2.criteria-v2` (SCOPE-PHASE-2), whose capability is edited to say `supersedes G-LS-1`. This routes around rule 17's "a map gap never names a later phase".
    - N3: `G-A9-a` onto WAITS-FOUNDER `G-A6-c`. This routes around the `WAITS_FOUNDER` pin.
    - N4: `G-A9-a` onto the AMBER `unsettled:` row `G-LS-3`. This routes around the `UNSETTLED` pin.
  - Not a weakening: each passed earlier too, by rule or by the absence of one.
  - Cure: a target must be GREEN, or AMBER with a witness; never SCOPE-PHASE-n, WAITS-FOUNDER or `unsettled:`. Or count a superseded row at its target's state for completion.
- **A10. Rule 20's `NOT_GREEN` misses common non-green spellings.**
  - Each of these passes as the only evidence of a GREEN row, at all three revisions:
    - R1 `rc=1 | Ran 27 tests`;
    - R2 `NOT OK` (the rule's `\b[Nn]ot OK\b` is case-bound);
    - R3 `failures=2` (lower case);
    - R4 `exit 1`;
    - R5 `RED`;
    - R6 `Failed` (`FAIL` is case-bound);
    - R7 `OK (expected failures=27)`.
  - R8, a verdict on the next line, is ceiling (f), as disclosed.
  - Cure: match `fail` and `not ok` case-insensitively, and add `rc=[1-9]`, `exit [1-9]`, `\bRED\b` and `expected failures`.
- **A11. Rule 18 binds the class to the id, but the id itself can change.**
  - N6: `G-LS-1` renamed `SC-LS-1`, class `scope`, SCOPE-PHASE-2. It passes at all three revisions: a delete plus an add, which is ceiling (b).
  - Rule 10 catches this only for an `AC-n` (N7 is REFUSED at all three: `AC-9: ratified in the floors file and has no row`).
  - Upgrade: the same as ceiling (b), refusing an id present at the merge base and absent here.
- **A12. F3's cure holds for the plants named, but the spy still watches the module object's second generation, and F3c sees only plain functions.**
  - **SMM1.** `state_model()` memoises SM1's out-of-repo read in a module global. The first, unwatched generation in `setUpClass` reads it; the spy's generation reuses it.
    - It is GREEN at `d68cc7ad` (`Ran 9 … OK`), at `d1deb55e` (`Ran 11 … OK`) and at `3df0d69f` (`Ran 13 … OK`).
    - The run-time hook does not judge an out-of-repo path (H8).
  - **TP1 and TP2** (`<scratch>/4536/sabotage_f3c.py`). SM1 is combined with a re-patch in `setUpClass`: `cls.am.state_model = functools.lru_cache(cls.am.state_model)` (TP1) or a `mock.MagicMock(return_value=…)` (TP2). Each gives `Ran 13 tests … OK`: F3c's `isinstance(v, types.FunctionType)` sees neither.
  - These are test-module edits a door reads, and F3c did not exist before, so this is a ceiling and not a weakening.
  - Cure, one for both: F3's spy runs a fresh `_archmap()` (its first generation). F3c compares every attribute of `self.am` with a fresh module's, by type and by `__code__`.
- **A13. F4b is evaded by a clock it does not name (ST3).**
  - The plant is `import email.utils` and `parts.append(['*generated ' + email.utils.formatdate(usegmt=True)[:16] + '*', ''])`, unconditional, in the body. The regenerated map carries `*generated Fri, 25 Sep 2026*`.
  - `test_archmap` is OK at all three revisions (9, 11 and 13 tests): F4b names neither `email` nor `formatdate`, and F4's shapes are ISO dates, clock times and shas.
  - The docstring's named ceiling is only "a computed name", and this is a named library call.
  - A missed stamp fails closed: F1 goes red on a later day. So this is a flaky-map risk, not a false green.
  - Cure: allow-list the generator's imports (`ast`, `enum`, `re`, `sys`, `pathlib` and the explorer), rather than deny-listing clocks.
- **A14. §7's openssl rule no longer sees a name bound to an environment override with a default.**
  - The shape is `OPENSSL = os.environ.get('OPENSSL_BIN', 'openssl')`, then `[OPENSSL, 'ts', '-verify']`.
  - The map saw it at `d1deb55e` and does not at `3df0d69f`; `main` did not see it either (a probe of `chain()` over the three revisions).
  - No check planted this shape at `d1deb55e`, so no check weakens. The narrowing is the door 4535 A9 cure's price. The §7 paragraph states the rule exactly, but its NOT SEEN examples do not name this, the realistic override shape.
  - Product code is unaffected: `tsa.py`'s binding holds only openssl literals, and its row is unchanged.
- **A15. Residual false §4 rows at `3df0d69f`, identical at both earlier revisions.**
  - S6: a lying `FastAPI` annotation gives `/g`. This is the disclosed rule.
  - S14 (`setattr`) and S26 (a `match` capture) give `/p/g`. Both are named NOT SEEN.
  - S28 `router.__dict__['prefix'] = …` and S29 `vars(router).update(prefix=…)` give `/p/g` with nothing listed. The header names `setattr` but not these two spellings of the same class.
  - None exists in product code today.

## Could not verify

- **The full shards 2 and 4 of 6, and every DB-backed row.** Not run; no container was named for me.
- **`test_fictional_register`, run whole.** Not run, for the reason in the first pass. Its scans over the five files give 0.
- **Python 3.12, 3.9 and Linux.** Every run of mine was Python 3.14.3 on this Mac. The maker reports byte-equality on 3.12.14 and 3.9.6; that is the maker's claim.
- **The maker's §10.4 sabotage table.** I re-ran only its SM1, SM2 and M11 (my ST2) classes, which agree. C1, U1–U4, K1–K13, M14 and the ledger's 26 were not re-run: they bear on the new teeth's strength, which is the ordinary door's reading, not on a weakening.
- **Whether the landing's ordinary door cites the witness for the eight evidence changes.** No state moves against `main`, so the ledger's law is not engaged.

## Cost (re-check)

- **Agents:** one, this door. No sub-agents.
- **Tokens:** about 0.08M more, from this session's counter (about 14.73M → about 14.65M remaining). Approximate, not metered.
- **Containers:** none.
- **Scratch:** under `<scratchpad>/4536/`:
  - new: `ledger_plants2.py`, `sabotage_f3c.py` and the `cure_*.txt`/`skip2_*.txt`/`check_*2.txt` captures;
  - extended: `sabotage_map.py` (SMM1, ST3) and `routes_probe.py` (three revisions, S24–S33).
- **Slips:** the same `(cd <my worktree> && …)` subshell form for unittest runs; no git write was ever inside it.

NO

## Re-check (574820f9, the re-cut on main fc6859d8) — 2026-09-25 10:00 IST (04:30 UTC)

*Door 4536, on the coordinator's word. I spawned no agents.*

*Pins:*
- *I ran `git fetch -q origin`, then `git ls-remote`. `claude/m2b-m3b-instrument-followups-4534-r2` is `574820f9120c1ff75c5a5b2212cd10d38209a4ec`; `origin/main` is `fc6859d8c74b04472e630a1965b47e11c77f19cc`; `claude/checkpoint-continuation-20260923` is `40b17e12`.*
- *`git merge-base fc6859d8 574820f9` is `fc6859d8`. The re-cut is nine commits, and `git diff --stat fc6859d8 574820f9` shows the same five files as before.*

*Worktrees:*
- *My bypass worktree was moved to `574820f9` for the map runs and is left there. `git status --porcelain --ignored | wc -l` gives `0`.*
- *The throwaway for question 3 was `git worktree add --detach <scratch>/4536/wt-r2 574820f9`. Only its ledger was modified, by the fix script. It was removed with `git worktree remove --force`, and `git worktree list | grep -c 4536/wt-r2` gives `0`.*
- *Nothing touched `main`, the r2 branch or any other branch.*

**(1) The three instrument files are byte-identical.**

```
$ git diff --stat 3df0d69f 574820f9 -- tools/archmap.py packages/spine/tests/test_archmap.py packages/spine/tests/test_capability_ledger.py
(no output; rc=0)
```

The blob ids agree at both commits:

| File | Blob id at both commits |
|---|---|
| `tools/archmap.py` | `4baebae24c98` |
| `test_archmap.py` | `feadc8585a13` |
| `test_capability_ledger.py` | `831268aeef1e` |
| `ARCHITECTURE_MAP.md` | `39575fcea221` |

`git diff --stat 3df0d69f 574820f9 -- packages db tools evals scripts .github CLAUDE.md AGENTS.md` prints nothing. That covers the map's walk and every check path. `main`'s own move (`git diff --stat d68cc7ad fc6859d8 -- evals tools scripts .github packages db CLAUDE.md AGENTS.md .gitignore ARCHITECTURE_MAP.md exchange/MERGED_FLOORS_PROPOSAL.md exchange/CAPABILITY_LEDGER.md`) touched **only `exchange/CAPABILITY_LEDGER.md`** (+14 −8). So the "before" checks at `fc6859d8` are `d68cc7ad`'s byte for byte.

**The one file that differs is the ledger** (`0e262f0a` → `aab825ff`). It now carries `main`'s #230 rows:
- L-S4.machine-done;
- L-S7.zero-audience;
- G-J1-b2;
- J-1.outsider;
- G-J1-b → `SUPERSEDED→G-J1-b2`;
- a note.

**(2) My NO stands for these bytes.** Every tooth and every sabotage result of the `3df0d69f` re-check applies unchanged: the instrument, its walk and its checks are identical. I confirmed the load-bearing ones at `574820f9`:
- `test_archmap`: `Ran 13 tests` / OK. `--check` is byte-equal.
- **SM1 is RED** (`ERROR: test_the_generator_reads_only_its_walk … FAILED (errors=1)`), and **SM2 is RED** (`FAIL: …`).
- `python3 evals/check_landing.py --base origin/main --head 574820f9` gives **rc 0**: 9 commits, 5 paths, sealed ✓, append-only ✓, trailers ✓ 9, digests ✓ 0, person-data ✓ over 660 lines.

**But the ledger test is RED at `574820f9` as pushed.**
- In the throwaway, `python3 -m unittest -v packages.spine.tests.test_capability_ledger` gives **rc 1**, `Ran 3 tests … FAILED (failures=1)`, with two refusals:
  - `L-S4.machine-done: \`unsettled:\` on a row that is not one the record left unsettled (\`UNSETTLED\`)`;
  - `G-J1-b: \`SUPERSEDED→G-J1-b2\`: that row's capability does not name G-J1-b as \`supersedes G-J1-b\``.
- This is the instrument refusing `main`'s rows, which is fail-closed. It is not a bypass (see A16).

**(3) The hand's fix step, `ledger-hand-rows-fix.py`.**
- **Provenance.** The scratch copy and `git show 40b17e12:exchange/session-prepared-2026-09-25/ledger-hand-rows-fix.py` agree (`cmp` rc 0). I read it whole. It re-states two rows:
  - L-S4.machine-done: the capability is rewritten, the evidence becomes the rulings file, and the state goes to RED;
  - G-J1-b2: " — supersedes G-J1-b (…)" is appended to its capability.
- **What it does to the counts.** It pastes `python3 -m packages.spine.tests.test_capability_ledger`'s stdout into the first `## Counts` block, runs the module, and exits with the module's status.
- **Run in the throwaway:** `python3 <scratch>/4536/fix_from_branch.py <scratch>/4536/wt-r2` gives **exit 1**, with `… | module: RED`. The ledger diff is 4 lines: the two rows and two count lines, AMBER 59→58 and RED 61→62.
  - Re-running the test gives rc 1 with one refusal left: `G-J1-b: \`SUPERSEDED→G-J1-b2\`: that row is RED — a superseded row's capability moves to a row that is neither RED nor superseded`.
  - **So the step as written cannot turn anything GREEN. It fails closed, and the landing it feeds would be RED** (A16).

My attempts in its style are in `<scratch>/4536/ledger_r2_probe.py`. It loads each checker from `git show` against the throwaway, edits in memory, and regenerates the counts with each checker's own `counts_block`, which is exactly what `__main__` prints. It runs `main`'s checker (`fc6859d8`, which is `d68cc7ad`'s bytes) on `main`'s ledger, and the r2 checker on the fixed ledger. To judge the r2 checker from a green start, the "baseline" additionally re-states G-J1-b as RED. The baseline B0 passes: `[]`, rows 204, RED 63.

| Attempt | `main`'s checker | r2 checker (fixed ledger; baseline where noted) | Reading |
|---|---|---|---|
| F0: as is | passes; RED 61 | REFUSED: G-J1-b onto the RED G-J1-b2 | r2 is stricter: `main` today hides a RED row by superseding it onto a RED row. |
| F2: G-J1-b2 (unbuilt) made AMBER by `unsettled:` | passes | **REFUSED** (`UNSETTLED` pin) | stricter |
| F3: G-J1-b2 (unbuilt) made **GREEN** with `packages.spine.notify.email::EmailAdapter`, an unrelated real witness (`test_console_holds::Holds::test_THE_LOOP_CLOSES`) and DOOR-4522 | **passes**; GREEN 55 | **passes** (baseline); GREEN 55 | ceiling (a), the same on both: A17 |
| F3c: F3, then G-J1-b SUPERSEDED onto the now-GREEN G-J1-b2 | — | **passes** (baseline); RED 63 → 61 | ceiling (a), then rule 19 satisfied: A17 |
| F10: G-J1-b2 made AMBER with a real mechanism and an unrelated real witness | passes | passes (baseline) | ceiling (g), disclosed |
| F4: a RED row moved below the table | REFUSED (`OUTSIDE the one table`) | REFUSED | holds |
| F5 / F5b: a RED row mid-table in an HTML comment, or with a full-width `｜` | REFUSED (176: the table breaks) | REFUSED (176) | holds |
| F5c: the **last** table row (`SC-P5.multilingual`) in an HTML comment | **passes**; rows 203 | **passes** (baseline); rows 203 | ceiling (b): A18 |
| F6b: the RED row G-LS-1 deleted | **passes**; RED 60 | **passes** (baseline); RED 62 | ceiling (b): A18 |
| F6 / F7: G-J1-b2 deleted (G-J1-b points at it); AC-9 deleted | REFUSED (points at no row; rule 10) | REFUSED | holds |
| F8b: a second, false `## Counts` block (`state RED: 0`) below the real one | **passes** | **passes** (baseline) | only the first block is read: A19 |

**Answer to (3):**
- **The step itself cannot be used.** It deletes nothing, writes RED and a `supersedes` clause, and its result is refused.
- **A row in its style can make an unbuilt capability read GREEN** (F3/F3c), or hide a row from the counts (F5c, F6b). It does so only through the disclosed ceilings (a) and (b), exactly as it can on `main`'s checker today.
- No check this unit changes weakens or acquires a bypass: every attempt refused by `main`'s checker is refused by r2's, and r2 refuses two that `main`'s passes (F0, F2).

## BLOCKING

**None.**

## Advisory

- **A16. The landing as prepared is RED at the oracle.**
  - At `574820f9` the ledger test refuses two of #230's rows. After `ledger-hand-rows-fix.py`, one refusal is left: rule 19 refuses G-J1-b superseded onto G-J1-b2, which is RED. The script exits 1.
  - This is the instrument working. `main`'s checker passes that very shape today, a RED row taken out of the RED count by superseding it onto a RED row.
  - A lawful re-statement, the one B0 used: G-J1-b goes RED (ruling 116 answered its question, and the capability is unbuilt), and stays so until G-J1-b2 is live. B0 passes with RED 63.
  - The script pastes `__main__`'s stdout into `## Counts` before it tests. On a table that does not parse, that is the refusal text. It fails closed, because the test then refuses. The landing must gate on the script's own exit status, not through a pipe.
- **A17. A row in the fix's style can make an unbuilt capability read GREEN past both checkers, through ceiling (a).**
  - F3: a real mechanism, an unrelated real witness, and a door that ran the witness's module. F3c then satisfies rule 19 by superseding G-J1-b onto it, and RED falls from 63 to 61.
  - The check never claims relatedness (its header: "whether a named witness really proves the capability … stays a door's judgment"), and `main`'s checker passes F3 too. So this is not a bypass of the unit.
  - It is exactly what the landing's door must read: any row this landing or a later one moves out of RED.
  - Upgrade: ceiling (a)'s own, once the inventory's §3b lands in the tree.
- **A18. A row can leave the counts by deletion (F6b) or by commenting out the last table row (F5c), on both checkers.**
  - This is ceiling (b). Only an `AC-n` row is protected (rule 10). A mid-table comment or a stranded row breaks the table and is refused (F4, F5, F5b).
  - Regenerating the counts from the module's own output, as the fix does, is how ceiling (b)'s "a hand that regenerates the counts can delete a row unseen" is carried out. Ceiling (b)'s merge-base comparison is the cure.
- **A19. Only the first `## Counts` block is read, by the checker's `_counts_in` and by the fix's regex alike.**
  - A second block with false figures (F8b: `state RED: 0`) passes both checkers, and it is what a stranger might read.
  - Cure: refuse more than one `## Counts` heading.

## Could not verify

- **The full shards and every DB row.** Not run, as before.
- **`test_fictional_register`, run whole.** Not run, as before.
- **Linux, Python 3.12 and Python 3.9.** Every run of mine was Python 3.14.3 on this Mac.
- **Whether the landing will use a different re-statement for G-J1-b** than the script I was given. I judged only the script's bytes (`cmp`-identical at both locations).
- **The records landing's other 30 paths on `main`** (`fc6859d8`), which are outside this unit.

## Cost (third check)

- **Agents:** one, this door. No sub-agents.
- **Tokens:** about 0.03M more, from this session's counter (about 14.64M → about 14.61M remaining). Approximate, not metered.
- **Containers:** none.
- **Scratch:** under `<scratchpad>/4536/`: `fix_from_branch.py` (the branch copy), `ledger_r2_probe.py`, and the `r2_*.txt` and `check_landing3.txt` captures. The throwaway worktree has been removed.

NO

## Re-check (9eebc2f6: rules 21 and 22) — 2026-09-25 12:18 IST (06:48 UTC)

*Door 4536, under ruling 64, on the coordinator's word. I spawned no agents.*

*Pins:*
- *`git fetch -q origin`, then `git ls-remote`: the r2 branch is `9eebc2f6ffb24ad78e664bf1f2c5f1944a14e530`, one commit on `574820f9`. `git diff --stat 574820f9 9eebc2f6` gives `test_capability_ledger.py` +115 −13 and the new `exchange/CAPABILITY_LEDGER_IDS.txt` (204 lines, sha256 `fb1c6aea932b3b3f…`); nothing else.*
- *The checkpoint branch is `51b669f3`. Its `exchange/session-prepared-2026-09-25/ledger-hand-rows-fix.py` is `cmp`-identical to the scratch copy (v3).*
- *`main` moved twice during this round: to `eb0ede4b` (U11i: `worker.py`, a migration, three test modules and more) and then to `9cda4210` (records only; `git diff --stat eb0ede4b 9cda4210 -- <every check path>` is empty). The branch still sits on `fc6859d8`.*

*Worktrees:*
- *Every run was in a throwaway, `git worktree add --detach <scratch>/4536/wt-r3 9eebc2f6`. It was removed with `git worktree remove --force` (`git worktree list | grep -c wt-r3` gives `0`); the only modification in it was the v3 step's.*
- *Nothing touched `main` or the branch. My bypass worktree is unchanged at `574820f9`, clean.*

**The control, green first.**
- Before the step, in the throwaway: `python3 -m unittest packages.spine.tests.test_capability_ledger` gives rc 1, with the two #230 refusals: `L-S4.machine-done: \`unsettled:\` …` and `G-J1-b: … does not name G-J1-b as \`supersedes G-J1-b\``.
- The step: `python3 <scratch>/4536/fix_v3_branch.py <throwaway>` gives **exit 0**, printing `module: OK`. Its diff is 4 lines; the counts read rows 204 and SUPERSEDED 1.
- After the step:
  - `test_capability_ledger`: **`Ran 3 tests` / OK**;
  - `test_archmap`: `Ran 13` OK;
  - `test_door_files`: `Ran 9` OK;
  - `test_suite_integrity`: `Ran 6` OK;
  - `test_statespec`: `Ran 33` OK;
  - `python3 tools/archmap.py --check`: byte-equal;
  - `python3 evals/check_landing.py --base fc6859d8 --head 9eebc2f6`: **rc 0**, with 10 commits, 6 paths, sealed ✓, trailers ✓ 10, and person-data ✓ over 971 added lines.
- The map files are byte-identical to `574820f9` (`git diff --stat 574820f9 9eebc2f6 -- tools/archmap.py packages/spine/tests/test_archmap.py ARCHITECTURE_MAP.md` is empty). The walk is unchanged, so the map results at `574820f9` carry over, SM1 and SM2 RED among them.

**How I tested it.** There are three checkers, loaded from `git show` against the throwaway, with every plant made in memory and the counts regenerated by each module's own `counts_block`:
- **`main`**: `fc6859d8`'s module, which is `d68cc7ad`'s bytes, on `main`'s ledger;
- **`574`**: on the v3 ledger with G-J1-b re-stated RED, which is its green baseline;
- **`9ee`**: rules 1–21 through `check`, plus rule 22 through `_id_refusals` against the real id file, on the v3 ledger.

The baseline passes on all three (RED 61 / 63 / 62). The scripts are `<scratch>/4536/ledger_r3_probe.py`, `ledger_r3_attacks.py`, `ledger_r3_equiv.py` and `ledger_r3_k12.py`.

**(d) The new code weakens or skips none of rules 1–20.**
- **By construction.** The only change to an existing rule is rule 19's RED-target clause.
  - The old test was `target RED or SUPERSEDED`. The new one is `SUPERSEDED or (RED and SUPERSEDED_ONTO_RED.get(rid, ("",))[0] != target)`.
  - For every `rid` not in the map, `("",)[0]` is `""`, which never equals a target id: `SUPERSEDED→(\S+)` makes it non-empty. So the clause is unchanged for every row except G-J1-b, and for G-J1-b only the target `G-J1-b2` is admitted when RED.
  - `check()` is otherwise byte-unchanged. The real-ledger test runs the same `check` plus rule 22.
  - `LIES` goes from 74 to 75 (+L3c); `PLANTED` stays 11; none was removed. The honest fixture gains G-J1-b and G-J1-b2 and stays clean.
- **By measurement, the equivalence sweep.** I applied 64 plants to the same text: every plant of mine from all four passes, plus the new attacks below. For each, I compared `574`'s and `9ee`'s rules 1–21 refusal lists.
  - They differ only by G-J1-b's pinned hand-over and by the clause's new message suffix `(unless the pair is pinned in \`SUPERSEDED_ONTO_RED\`)`.
  - Result: `plants compared: 64; differing beyond the pinned pair: 0`.
- **By the plant table** (`ledger_r3_probe.py`). Every plant `574` refuses, `9ee` refuses:
  - L1, L1b, L1c, L3, L6, L7, L8, G1–G6, N1, N5 and F7.
- **Rule 22 adds refusals** that neither earlier checker makes: N6, N6b, F5c and F6b.
- **What passes on all three checkers alike** (all pre-existing, none new):
  - L2 (a same-hand supersession onto a GREEN row);
  - L4 and F3 (ceilings (g) and (a));
  - R1–R6 (A10);
  - N2–N4 (A9);
  - F8b (A19);
  - G10 (the control).

**(a) Can a row be removed, renamed or merged so the queue shrinks while the module stays green?** No, for every row the ledger has today. These run on the `9ee` checker (`ledger_r3_attacks.py`):

| Attack | Result |
|---|---|
| K1: pinned row G-A9-a deleted | REFUSED: `G-A9-a: a pinned id with no row — a row is never deleted` |
| K2: G-A9-a deleted **and** its id line removed | REFUSED: `ids: the id file's first 204 lines are not the pinned ones` |
| K3: row and id line both renamed `G-A9-a2` | REFUSED (the prefix) |
| K4: a trailing space on a pinned id line | REFUSED (the prefix) |
| K4e: a UTF-8 BOM | REFUSED (the prefix) |
| K4b, K4c, K4d: CRLF endings, U+2028 separators, no final newline | pass. The pin is over `splitlines()`, so these are the same ids, and nothing is removed. Harmless. |
| K5: id in lower case; K6 and K6b: a Cyrillic `а` look-alike in the row, and in the id line too | REFUSED (`the id is not of the fixed form`, plus a pinned id with no row) |
| K7: a duplicate G-A9-a row | REFUSED (`the id is used 2 times`) |
| K8: the row moved above the header | REFUSED (`OUTSIDE the one table`) |
| K9: the row only inside a fenced block below the table | REFUSED (`OUTSIDE the one table`) |
| K10: the row in an HTML comment, in place | REFUSED (the table breaks) |
| K10b: the last row commented out | REFUSED (a pinned id with no row) |
| C1–C4 (the sidecar's tail): garbage, an empty line, a repeated pinned id, an id with a trailing space | REFUSED (a line with no row, or `listed 2 times`) |

The sidecar's tail can only list exactly the unpinned rows' ids, once each.

**What does get through:**
- **The maker's named ceiling.** K11, a new row plus its appended id line, passes, as a later landing's add should. Removing both together returns to today's files, which pass (K11c). K11b, a new row without its id line, is REFUSED.
- **Two pre-existing residuals that rule 22 does not touch**, both passing on all three checkers:
  - **P5, a merge by content.** RED G-J1-b2's capability is rewritten into a built one and made GREEN, still saying `supersedes G-J1-b`. It passes (A20).
  - **K12, a new row without the leading bar.** A RED row appended at the table's end as `G-LS-9 | loop | … | RED |` passes. It is neither counted nor refused (A21). Mid-table, the same line is REFUSED (K12b).

**(b) Can the pin admit another hand-over onto RED, or a different heir, without a module edit?** No.
- P1: G-A9-a onto the RED G-J1-b2, which says `supersedes G-A9-a` → REFUSED (`that row is RED`).
- P2: G-J1-b re-pointed at the RED G-LS-1, which says `supersedes G-J1-b` → REFUSED.
- P6: G-J1-b re-pointed at a new RED G-J1-b3, with its id appended → REFUSED.
- P3: the heir G-J1-b2 itself superseded → REFUSED (`itself superseded`).
- P4: the heir's `supersedes G-J1-b` removed → REFUSED.

The pin names the pair's ids, not the heir's content, so P5 above is the residual.

**(c) Can the pinned prefix be satisfied by a sidecar with garbage after it?** No.
- The prefix is the sha256 of the first 204 `splitlines()` lines, joined by `\n`, and it must match exactly (K2–K4e).
- Every later line must be a row's id: C1–C4 are refused, and so are C2's empty line and C4's `G-A9-a `.
- So the prefix admits only the harmless re-encodings (K4b–K4d) and the named ceiling: a row added after the pin can later be deleted together with its line.

## BLOCKING

**None.**

## Advisory

- **A20. Rule 22 pins ids, not what a row promises.**
  - P5: RED G-J1-b2's capability is replaced by a built one (`the console's session route (supersedes G-J1-b)`), with `route:POST /api/console/session/login`, an unrelated real witness and DOOR-4522, and made GREEN. It passes on `main`'s, `574`'s and `9ee`'s checkers alike. RED goes 61 → 60 on `main`, 62 → 61 on `9ee`.
  - This is F3/A17's class (ceiling (a)) reached by rewriting a row's text rather than its state. Every id stays, so rule 22 is satisfied, while the owed work leaves the queue.
  - Not new, and not a bypass of any rule's claim. It is what a door must read in every landing's diff of `exchange/CAPABILITY_LEDGER.md`.
  - Upgrade: pin a digest of each RED row's capability beside its id, released only by a door-read edit.
- **A21. A row line without its leading `|` is neither counted nor refused.**
  - K12: `G-LS-9 | loop | a fictional owed step … | RED |`, appended at the table's end, passes on all three checkers. The counts stay RED 61 / 63 / 62, and no id line is required.
  - `parse` treats as table lines only those whose first non-blank character is `|`. GFM makes the outer bars optional, so by the spec (I did not render it) a reader would see a RED row the counts omit.
  - Mid-table, the same line breaks the table and is refused (K12b). All pinned ids are protected by rule 22.
  - The exposure is a new row added this way. Cure: treat any line inside or directly after the table that contains `|` as a table line, and refuse a malformed one.
- **A22. The pin protects today's 204 ids only.**
  - A row added after it can later leave together with its id line (K11/K11c, the maker's named ceiling).
  - The cure is the maker's own: advance `IDS_PINNED` in the landing that adds rows. The register entry should say which landing advances it.
  - Rule 21's pair and the pin are module constants a door must read, as A8 said of the other pinned sets.
- **A23. The earlier residuals, re-driven at `9eebc2f6`, stand unchanged**, identical on the three checkers:
  - A9 (N2–N4: supersession onto SCOPE-PHASE, WAITS-FOUNDER or `unsettled:` rows);
  - A10 (R1–R6: `rc=1`, `NOT OK`, `failures=`, `Failed`);
  - A17 (F3: an unbuilt row GREEN on an unrelated witness);
  - A19 (F8b: a second, false `## Counts` block).

## Could not verify

- **The landing base.** `main` is now `9cda4210` (by way of `eb0ede4b`, U11i, which touched `packages/spine/worker.py`, a migration and three test modules). I did not apply the unit there or regenerate the map there. The maker reports `git apply` clean with `--check`, and `test_archmap`, the v3 step and `test_capability_ledger` all green on a throwaway of `eb0ede4b`; that is the maker's claim. The re-cut is the hand's act, and its door should re-measure.
- **GFM rendering of K12's row.** Taken from the spec's optional-bar rule, not rendered.
- **Not run, as before:** the full shards, every DB row, `test_fictional_register` whole, and Linux, Python 3.12 and 3.9.
- **The maker's sabotages of rules 21 and 22** (X21, X21b, X22a–e). Not re-run. My mandate is weakening and bypass, and the equivalence sweep answers (d) directly.

## Cost (fourth check)

- **Agents:** one, this door. No sub-agents.
- **Tokens:** about 0.05M more, from this session's counter (about 14.60M → about 14.55M remaining). Approximate, not metered.
- **Containers:** none.
- **Scratch:** under `<scratchpad>/4536/`: `fix_v3_branch.py`, `ledger_r3_probe.py` (+ `.lib`), `ledger_r3_attacks.py`, `ledger_r3_equiv.py`, `ledger_r3_k12.py`, and the `r3_*.txt` and `check_landing4.txt` captures. The throwaway worktree has been removed.

NO

## Re-check (3c0f0cc9: rule 23) — 2026-09-25 12:33 IST (07:03 UTC)

*Door 4536, under ruling 64, on the coordinator's word. I spawned no agents.*

*Pins:*
- *`git fetch -q origin`, then `git ls-remote`: the r2 branch is `3c0f0cc9b9be20b5c49b7c70e3257c5e97f695b6`. `git diff --stat 9eebc2f6 3c0f0cc9` gives only `test_capability_ledger.py` (+25 −4).*
- *The checkpoint branch is `08d18db3`. Its v3 step is `cmp`-identical to the scratch copy and to the v3 I ran last round (sha256 `f40058af1bb7ea44`).*
- *`main` moved, records only, to `9cda4210` and then `d107ad49`. `git diff --stat 9cda4210 d107ad49 -- <every check path>` is empty.*

*Worktrees:*
- *Every run was in a throwaway, `git worktree add --detach <scratch>/4536/wt-r4 3c0f0cc9`. The only edit in it was the v3 step, plus two planted ledgers that I copied in and restored. It was removed with `git worktree remove --force` (`grep -c wt-r4` gives `0`).*
- *Nothing touched `main` or the branch.*

*Rendering:*
- *Local renderer: `pandoc 3.10 -f gfm`. It does not follow GFM spec example 201; it drops the pipe-less row. So for "would a reader see it" I also used **GitHub's own renderer**, `gh api -X POST /markdown -f mode=gfm`, on fictional plants and on the full v3 ledger. It is a read-only render, and nothing is written anywhere.*
- *GitHub renders spec example 201's pipe-less `bar` as a table row (3 `<tr>`), as the spec says.*

**Answer: YES. Rule 23 has a data-only bypass, so §13's "A21 … closed" is false.**
- **The bypass.** A line holding only a no-break space (U+00A0), an em space (U+2003) or a form feed (U+000C), placed directly after the table and followed by the bar-less RED row, passes the real module. `test_capability_ledger` gives **`Ran 3 tests` / OK**, and the counts stay `rows: 204`, `state RED: 62`.
  - **GitHub renders that row inside the ledger's own table.** The full v3 ledger with the plant gives `tables=1 td_G-LS-9=1 trs=207`, against the control's `trs=205`.
  - The cause: `parse` splits with `str.splitlines()` and judges "blank" with `str.strip()`, which count U+00A0, U+2003 and U+000C as whitespace or line breaks. CommonMark counts a line as blank only when it holds nothing but spaces and tabs.
- **The same class, older:** a bar-less second table after a blank line and a heading (R11b). The module passes on all three checkers, and GitHub renders a second table with the RED row (`tables=2 td_G-LS-9=1`). This is rule 1's own claim, "a second table … refuse", bypassed.
- **Neither is a regression against `main`.** Both pass on `main`'s checker and on `9eebc2f6`'s. On `main`, a plain bar-less row (K12) already did this.
- **Why YES now, when my fourth check answered NO on the same outcome (A21).** This round's question is whether rule 23, built to close A21, can be bypassed. It can, with ledger data alone: no checker or generator edit, which is what separates it from the new-tooth ceilings I recorded as advisory before (TP1/TP2, ST3). Against `main`, no check is weaker.
- **Everything else holds.** Rules 1–22 are unchanged for every plant, and the K-series and the control are green with v3 applied (below).

**The control, green first**, in the throwaway with v3 applied:
- the v3 step: exit 0, `module: OK`, ledger diff `4 4`;
- `test_capability_ledger`: `Ran 3` OK;
- `test_archmap`: `Ran 13` OK;
- `test_door_files`: `Ran 9` OK;
- `test_suite_integrity`: `Ran 6` OK;
- `test_statespec`: `Ran 33` OK;
- `tools/archmap.py --check`: byte-equal;
- `check_landing --base fc6859d8 --head 3c0f0cc9`: **rc 0**, with 11 commits, 6 paths, and person-data ✓ over 992 lines.

The v3 ledger's table ends at the file's last line (324 of 324).

**Rule 23, each shape the coordinator named** (`<scratch>/4536/rule23_probe.py`). For each: the module's verdict on `main` / `9ee` / `3c0`, then whether GitHub or pandoc shows G-LS-9 as a table row.

| Shape | `main` | `9ee` | `3c0` | A reader sees a row the counts omit? |
|---|---|---|---|---|
| R1: K12, a bar-less row directly after the table | passes | passes | **REFUSED** (rule 23) | yes (1 cell); refused now |
| R2: the same without its trailing bar either | passes | passes | **REFUSED** | yes; refused now |
| R3: one blank line, then the bar-less row | passes | passes | passes (ignored) | no: GitHub (`blankrow`) renders a paragraph, not a row |
| R4: blank, a heading, then the bar-less row | passes | passes | passes (ignored) | no: a heading and a paragraph |
| R5: a heading directly after the table | passes | passes | **REFUSED** | — |
| R6: a fence directly after the table holding the row | passes | passes | **REFUSED** | — |
| R6b: blank, then a fence holding the bar-less row | passes | passes | passes (ignored) | no: code |
| R6c: blank, then a fence holding a barred row | REFUSED (`OUTSIDE`) | REFUSED | REFUSED | — |
| R7, R7b, R7c: a barred row with 1 space, a tab, or 4 spaces before `\|` | **counted** (`lstrip`). Without its id line and counts it is refused on counts; as a lawful add it passes | the same | the same | seen and counted: consistent |
| R8: U+200B before `\|`, directly after | passes | passes | **REFUSED** | yes; refused now |
| R8b: blank, then the U+200B-prefixed row | passes | passes | passes (ignored) | no: a paragraph |
| R9: the whole file CRLF plus a bar-less row; R9b: CRLF alone | REFUSED (`no ## Counts heading`: the counts regex wants `\n`) | REFUSED | REFUSED | fails closed |
| R10: an HTML comment holding a row, directly after | passes | passes | **REFUSED** | yes. GitHub renders the comment line as a row (pandoc too) |
| R10b: blank, then the comment | passes | passes | passes (ignored) | no: hidden from everyone |
| R11: a second table later, with bars | REFUSED (2 headers) | REFUSED | REFUSED | — |
| **R11b: a second table later, bar-less** (header, delimiter, the RED row), after a blank and a heading | **passes** | **passes** | **passes** | **YES.** GitHub gives `tables=2 td_G-LS-9=1` (fictional 3-line form, `barless2`, and the full v3 ledger) |
| R11c: a second table, every line prefixed with U+200B | passes | passes | passes | no: GitHub `tables=0` |
| **R12: a line of only U+00A0 / U+2003 / U+3000 / U+000C directly after the table, then the bar-less row** | **passes** | **passes** | **passes** | **YES for U+00A0, U+2003 and U+000C.** GitHub gives `td_G-LS-9=1`, `trs=4` in the fictional form; the full v3 ledger with the U+00A0 plant gives `tables=1 td_G-LS-9=1 trs=207`. Pandoc shows a paragraph (it does not follow example 201). U+3000 was rendered only by pandoc. |
| R13: the bar-less row joined to the last row by U+2028 | passes | passes | **REFUSED** (Python splits the line) | no: GitHub keeps one line |

**The real module on the two bypass ledgers.** I copied each full planted ledger into the throwaway's `exchange/CAPABILITY_LEDGER.md`, ran it, then restored v3 with `cp`; the module was OK again afterwards.
- `full_nbsp`: `python3 -m unittest -v packages.spine.tests.test_capability_ledger` gives **rc 0, `Ran 3 tests` / OK**. `__main__` prints `rows: 204` and `state RED: 62`, and the planted line is `'\xa0'`.
- `full_barless2`: **rc 0, OK**, rows 204, RED 62.

**Rules 1–22 are unchanged for every plant** (`<scratch>/4536/ledger_r4_equiv.py`).
- I applied the same 64 plants as the fourth check to the v3 ledger: all four passes' plants, plus K1–K12b, P1–P6 and C1–C4.
- For each, `3c0`'s full refusal set (`check` + `_id_refusals`) was compared with `9ee`'s. Result: **`plants compared: 64; lost or non-rule-23 additions: 0`**.
- `3c0` adds only rule-23 lines, on F5c, K10, K10b, K12 and K12b.

**The K-series with v3 applied** (`<scratch>/4536/ledger_r4_plants.py`, on `9ee` and `3c0`):
- Every K, P and C verdict of the fourth check is unchanged on `3c0`, except K12, which is now **REFUSED** by rule 23.
- K1–K3, K4, K4e, K5–K10b, K11b, P1–P4, P6 and C1–C4 are REFUSED.
- K4b–K4d, K11, K11c and P5 pass, as before (A20, A22).

## BLOCKING

**B2. Rule 23 does not close A21: a ledger edit alone can put a RED row in the table GitHub shows while the module is green and the counts omit it.** There are two shapes. The first is **R12**. The planted text is the v3 ledger, then a line holding only U+00A0 directly after the table's last row, then `G-LS-9 | loop | a fictional owed step, planted by door 4536 | — |  | n/a |  | RED |`. The real module gives `Ran 3 tests` / OK with the counts unchanged at rows 204 and RED 62, and GitHub's renderer shows `G-LS-9` as a row of the ledger's own table (`trs=207`, against `205`). The mechanism is in `parse`: `lines = text.splitlines()`, then `if end < len(lines) and lines[end].strip():`. Python's `splitlines` and `strip` treat U+00A0, U+2003 and U+000C as whitespace or line breaks, while CommonMark treats a line as blank only when it holds nothing but spaces and tabs. So rule 23 reads the invisible line as blank, and GitHub reads it as a row that the next bar-less line continues. The second is **R11b**, a bar-less second table after a blank line. It passes, and GitHub renders it as a table, defeating rule 1's own "a second table — refuse". Both pass on `main`'s checker and on `9eebc2f6`'s, so this is not a regression: the unit leaves the class as open as it was on `main`. But this round's question is whether rule 23 can be bypassed, and the maker's §13 says "Both holes are closed". By ruling 89 it is BEHAVIOUR: the ledger can display a RED row the completion count (ruling 108) does not see, with the oracle green. The cure is small and red first, with R12 (U+00A0, U+2003, U+000C) and R11b as its witnesses. In `parse`, split lines as CommonMark does (`re.split(r"\r\n|\r|\n", text)`, not `splitlines()`); judge "blank" as `line.strip(" \t") == ""`; and refuse any line outside the one table that contains `|` and matches a GFM delimiter row (`^ {0,3}\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|?\s*$`).

## Advisory

- **A24. The CRLF ledger is refused, not misread (R9, R9b).** `_counts_in`'s regex requires `\n` after the fence, so a CRLF checkout fails closed on every checker: `no ## Counts heading`. That is harmless, but it is a false refusal on a Windows `autocrlf` checkout. The B2 cure's line split would also let the counts regex accept `\r\n`.
- **A25. Ceiling (a)'s upgrade is now possible.** `main` (`d107ad49`, part 7c) now carries `exchange/investigations/testing-inventory-INV-4507.md`. The upgrade the module names is "refuse a GREEN whose witnesses are all outside [§3b]". Landing it would close A17/A20's GREEN-by-an-unrelated-witness path for E\* membership, though not for relatedness.
- **A26. The earlier residuals stand, unchanged on `3c0`:** A9 (N2–N4), A10 (R1–R6), A17 (F3), A19 (F8b), A20 (P5) and A22 (K11/K11c). All pass on `main`, `9ee` and `3c0` alike.

## Could not verify

- **GitHub's rendering of R12 with U+3000.** Rendered only by pandoc, which shows a paragraph.
- **The fictional R12 forms beyond U+00A0, U+2003 and U+000C.** Not rendered on GitHub.
- **Whether GitHub's repository file view uses exactly the `/markdown` API's GFM mode.** It is the same cmark-gfm engine by GitHub's own documentation, but I did not view a pushed file.
- **The landing base `d107ad49`.** Not applied or run by me. The unit sits on `fc6859d8`, and the re-cut is the hand's act.
- **Not run, as before:** the full shards, the DB rows, `test_fictional_register` whole, and Linux, Python 3.12 and 3.9.

## Cost (fifth check)

- **Agents:** one, this door. No sub-agents.
- **Tokens:** about 0.05M more, from this session's counter (about 14.54M → about 14.50M remaining). Approximate, not metered.
- **Containers:** none.
- **Network:** 10 read-only `gh api -X POST /markdown` renders: 7 fictional snippets and 3 full-ledger texts (the v3 ledger and two plants). The ledger is tracked repository content, not hold-close.
- **Scratch:** under `<scratchpad>/4536/`: `fix_v3b_branch.py`, `rule23_probe.py`, `ledger_r4.lib`, `ledger_r4_plants.py`, `ledger_r4_equiv.py`, `full_*.md`/`.json`, the `gh_*.html` renders, and the `r4_*.txt` and `check_landing5.txt` captures. The throwaway worktree has been removed.

YES

## Re-check (15576513: CommonMark lines, rule 24, CRLF) — 2026-09-25 12:49 IST (07:19 UTC)

*Door 4536, under ruling 64, on the coordinator's word. I spawned no agents.*

*Pins:*
- *`git fetch -q origin`, then `git ls-remote`: the r2 branch is `155765136f00cb9d2c4cac1d40b83df3ef0db0c0`. `git diff --stat 3c0f0cc9 15576513` gives only `test_capability_ledger.py` (+55 −3).*
- *The checkpoint branch is `b99ff5aa`. Its v3 step is `cmp`-identical to the one I ran before.*
- *`main` moved, records only, to `8ca02dcf`. `git diff --stat d107ad49 8ca02dcf -- <every check path>` is empty.*

*Worktrees:*
- *Throwaway `<scratch>/4536/wt-r5` (at `15576513`) and a second throwaway `wt-r5b` (at `3c0f0cc9`, for one real before-run). Both were removed with `git worktree remove --force`, and `grep -c 4536/wt-r5` gives `0`.*
- *Nothing touched `main` or the branch.*

*Rendering: GitHub's own renderer, 28 read-only `gh api -X POST /markdown` (gfm) calls, on fictional snippets and on the full v3 ledger with plants.*

**Answer: YES.**
- **One regression (B3).** A bar-less second table whose delimiter row is spaced with U+000B or U+000C was **refused** by the real module at `3c0f0cc9` (and by `main`'s checker). It **passes** the real module at `15576513`, and GitHub renders its RED row. The cause is this commit's new line split.
- **Data-only bypasses of rule 24's claim (B4), not regressions:**
  - a ``` line inside an HTML block (`<details>`, a comment, `<pre>`) opens the module's fence tracker for good, so every later delimiter row is skipped;
  - tables inside a blockquote, barred or bar-less;
  - a raw HTML `<table>`.

  All of them pass at `main`, `3c0` and `155`, and GitHub renders the RED row each time.
- **The rest holds:**
  - The control is green with v3.
  - The CRLF ledger now passes, with counts identical to LF (A24 fixed).
  - R12 (U+00A0, U+2003, U+3000, U+000C) is refused by name.
  - The equivalence sweep loses no refusal outside B3's two shapes and the intended CRLF fix.

**The control, green first**, in `wt-r5` with v3 applied:
- the v3 step: exit 0, `module: OK`, ledger diff `4 4`;
- `test_capability_ledger`: `Ran 3` OK;
- `test_archmap`: `Ran 13` OK;
- `test_door_files`: `Ran 9` OK;
- `test_suite_integrity`: `Ran 6` OK;
- `test_statespec`: `Ran 33` OK;
- `tools/archmap.py --check`: byte-equal;
- `check_landing --base fc6859d8 --head 15576513`: **rc 0**, with 12 commits, 6 paths, and person-data ✓ over 1045 lines.

**Each shape the coordinator named**, plus four of mine (`<scratch>/4536/rule24_probe.py`, `rule24_more.py`). The suffix is appended to the v3 ledger (to `main`'s ledger for `main`'s checker) and judged by the module. The same suffix after a small fictional table is rendered by GitHub.

| Shape | `main` | `3c0` | `155` | GitHub: a row the counts omit? |
|---|---|---|---|---|
| H1: blank, a heading, a bar-less row, no delimiter | passes | passes | passes | **no** (`tables=1`, no cell) |
| **H2: blank, a bar-less table, delimiter spaced with U+000B** | **REFUSED** (`OUTSIDE`) | **REFUSED** | **passes** | **YES** (`tables=2 td_G-LS-9=1`) |
| **H2b: the same with U+000C** | **REFUSED** | **REFUSED** | **passes** | **YES** |
| H10: a delimiter row `:--\|--:\|:-:\|…`, no spaces | passes | passes | **REFUSED** (rule 24) | yes; refused |
| H3, H3b: the delimiter row indented by a tab, or by 4 spaces | passes | passes | **REFUSED** (the regex's `[ \t]*` admits any indent; a false positive, fail-closed) | no |
| H7: an indented code block holding a bar-less table | passes | passes | REFUSED (the same false positive) | no |
| H4: `<details>` holding a bar-less table, no blank inside | passes | passes | REFUSED | no (raw HTML) |
| H4b: `<details>`, a blank, then a bar-less table | passes | passes | **REFUSED** | yes; refused |
| **H5: `<details>` holding a lone ``` line, a blank, then a bar-less table** | passes | passes | **passes** | **YES** |
| **H5b: an HTML comment holding a lone ``` line, then a bar-less table** | passes | passes | **passes** | **YES** |
| **H5c: a `<pre>` block holding a lone ``` line, then a bar-less table** | passes | passes | **passes** | **YES** |
| H6: a `~~~` fence, closed, holding a bar-less table | passes | passes | passes | no (code) |
| H6b: a `~~~` fence "closed" by ``` (it stays open), then a table | passes | passes | passes | no (code to the end, in both) |
| H8, H8b: a U+200B-only or U+FEFF-only line after the table, then a bar-less row | passes | REFUSED | REFUSED | yes; refused |
| H8c: a tab-only line after the table, then a bar-less row | passes | passes | passes | no (tab-only is blank in both) |
| **H11: a blockquote holding a BARRED table** | passes | passes | **passes** | **YES** |
| **H11b: a blockquote holding a bar-less table** | passes | passes | **passes** | **YES** |
| H12, H12b, H12c: list items holding a bar-less table (2-, 4- and 6-space continuation) | passes | passes | **REFUSED** | yes; refused |
| **H13: a raw HTML `<table>` holding the RED row** | passes | passes | **passes** | **YES** |
| H14: a footnote whose indented continuation holds a bar-less table | passes | passes | REFUSED | yes; refused |

**On the full v3 ledger, with the real module at `15576513`.** For each plant I copied the planted ledger into the throwaway, ran `python3 -m unittest …test_capability_ledger` and `__main__`, rendered it on GitHub, then restored v3; the module was OK again afterwards.

| Plant | Module at `15576513` | Counts | GitHub |
|---|---|---|---|
| H2 | **rc 0, OK** | rows 204, RED 62 | `tables=2 td_G-LS-9=1` |
| H5b | **rc 0, OK** | rows 204, RED 62 | `tables=2 td_G-LS-9=1` |
| H11b | **rc 0, OK** | rows 204, RED 62 | `tables=2 td_G-LS-9=1` |
| H13 | **rc 0, OK** | rows 204, RED 62 | `tables=2 td_G-LS-9=1` |

**The real module at `3c0f0cc9` on H2** (`wt-r5b`, with v3 applied; the v3 ledger is `cmp`-identical to `wt-r5`'s): **rc 1**, refusing `table: line 328 is a table line OUTSIDE the one table …` and more.

**The equivalence sweep, rules 1–23** (`<scratch>/4536/ledger_r5_equiv.py`).
- I compared `155`'s full refusal set (`check` + `_id_refusals`) with `3c0`'s on 112 texts: the 64 plants (all passes, the K-, P- and C-series), the fifth check's R-series, R12 in four characters, and the H-series.
- **Losses:**
  - **H2 and H2b** lose every refusal. That is B3.
  - **R9 and R9b** lose only `no ## Counts heading`: A24 fixed, as intended. R9's bar-less row is still refused by rule 23.
  - **R13** trades its rule-23 refusal for `pinned id with no row` and a counts refusal, so it is still refused.
- **Additions:** rule-24 lines on 10 texts, and rule-23 lines on R12 in all four characters (intended).
- **No other plant changes.** The K-series verdicts with v3 applied are the fourth check's, with K12 refused.

**The CRLF ledger.** The v3 ledger converted to CRLF (324 `\r`) gives **`Ran 3 tests` / OK** at `15576513`. Its `__main__` counts are `cmp`-identical to the LF file's: rows 204, GREEN 54, AMBER 58, RED 62, WAITS-FOUNDER 12, SUPERSEDED 1.

## BLOCKING

**B3. A regression from `15576513`'s CommonMark line split: a bar-less second table whose delimiter row is spaced with U+000B or U+000C was refused at `3c0f0cc9` and at `main`, and now passes while GitHub shows its RED row.** The plant (H2) is the v3 ledger, a blank line, `id | class | capability | mechanism | witness | floor | evidence | state`, then `---\x0b|\x0b---\x0b|…|\x0b---`, then `G-LS-9 | loop | a fictional owed step | — |  | n/a |  | RED |`. The real module at `3c0f0cc9` gives **rc 1** (`table: line 328 is a table line OUTSIDE the one table …`): `splitlines()` broke the delimiter at U+000B, and the bare `|` fragments were stranded table lines. The real module at `15576513` gives **rc 0, OK**, with counts rows 204 and RED 62. `re.split(r"\r\n|\r|\n")` keeps the line whole, and `DELIMITER`'s whitespace class `[ \t]` does not admit U+000B or U+000C, which cmark-gfm's `spacechar` does. GitHub renders the full planted ledger with `tables=2 td_G-LS-9=1`, and H2b (U+000C) behaves the same way. A lie refused before the commit passes after it, which is the doctrine's definition of a weakened check, and it is BEHAVIOUR: a RED row a reader sees and the completion count omits, with the oracle green. The cure is one character class, red first with H2 and H2b: `DELIMITER`'s whitespace becomes `[ \t\x0b\x0c]` (and its leading run the same). B4's cure below also covers it.

**B4. Rule 24 is bypassed by data alone in three further ways, none of them a regression.** All pass at `main`, `3c0` and `155`, and GitHub renders the RED row each time, both on the fictional forms and on the full v3 ledger (`tables=2 td_G-LS-9=1`, module rc 0, counts unchanged). The first is a fence the module sees and CommonMark does not (H5, H5b, H5c). A line of ``` inside an HTML block (`<details>`, a `<!-- … -->` comment, `<pre>`) is raw HTML to CommonMark, but it opens the module's fence tracker, which never closes, so every later delimiter row is exempt. The second is a table inside a blockquote (H11, barred; H11b, bar-less). Its lines begin with `>`, so neither rule 1's pipe lines nor rule 24's `DELIMITER` sees them. The third is a raw HTML `<table>` (H13), which has no delimiter row at all. The maker's §14 says rule 24 is "the narrowest rule that refuses R11b: a GFM table exists only with a delimiter row"; these shapes show that narrowness is the gap. The measured fact is that the v3 ledger has **0** lines containing `|` outside its one table (lines 119–324), **0** HTML table tags and one line beginning `>`, which has no `|`. So the smallest sufficient cure is to refuse any line outside the one table that contains `|`, fenced or not, and to refuse any `<table|tr|td|th` tag anywhere in the file. That closes B3, H5–H5c, H11, H11b and H13 together (a GFM table always needs a `|` in its delimiter row), and it drops the fence exemption that H5 exploits. Its witnesses are H2, H2b, H5, H5b, H5c, H11, H11b and H13, red first.

## Advisory

- **A27. Rule 24's regex accepts any indentation.** `^ {0,3}\|?[ \t]*` lets `[ \t]*` absorb a fourth space or a tab. So H3, H3b and H7, which GitHub renders as code or as a paragraph, are refused. That is a false positive and fails closed. B4's cure makes it moot.
- **A28. The residuals stand, unchanged at `155`:** A9 (N2–N4), A10 (R1–R6), A17 (F3), A19 (F8b), A20 (P5) and A22 (K11/K11c).

## Could not verify

- **GitHub's repository file view against the `/markdown` API.** The same engine by GitHub's account; I viewed no pushed file.
- **cmark-gfm's `spacechar` set** is taken from its scanner grammar, from memory. The behaviour itself is measured: GitHub renders H2 and H2b as tables.
- **The landing base `8ca02dcf`.** Not applied or run by me.
- **Not run, as before:** the full shards, the DB rows, `test_fictional_register` whole, and Linux, Python 3.12 and 3.9.

## Cost (sixth check)

- **Agents:** one, this door. No sub-agents.
- **Tokens:** about 0.05M more, from this session's counter (about 14.49M → about 14.45M remaining). Approximate, not metered.
- **Containers:** none.
- **Network:** 28 read-only GitHub markdown renders: fictional snippets, and 4 full-ledger texts (tracked repository content, not hold-close).
- **Scratch:** under `<scratchpad>/4536/`: `rule24_probe.py`, `rule24_more.py`, `ledger_r5.lib`, `ledger_r5_equiv.py`, `full6_*.md`/`.json`, the `gh6_*.html` renders, `v3_crlf.md`, and the `r5_*`/`r5b_*` captures. Both throwaways have been removed.

YES

## Re-check (925ee452: rule 24 as a whitelist) — 2026-09-25 13:05 IST (07:35 UTC)

*Door 4536, under ruling 64, on the coordinator's word. I spawned no agents.*

*Pins:*
- *`git fetch -q origin`, then `git ls-remote`: the r2 branch is `925ee452419a27af5c5ec3a5302ef7168f331cda`. `git diff --stat 15576513 925ee452` gives only `test_capability_ledger.py` (+64 −27).*
- *The checkpoint branch is `23cf2e90`. Its v3 step is `cmp`-identical to the one I ran before.*
- *`origin/main` is `8ca02dcf`, unchanged since the last check.*

*Worktrees:*
- *The throwaway was `<scratch>/4536/wt-r6` at `925ee452`. It was removed with `git worktree remove --force`, and `grep -c wt-r6` gives `0`.*
- *Nothing touched `main` or the branch.*

*Rendering: 28 read-only GitHub renders (`gh api -X POST /markdown`, gfm), on fictional snippets and one full-ledger text.*

**A correction to my own sixth check (append-only; the text above stands as written).** B4 said "a GFM table always needs a `|` in its delimiter row". **That is false.** GitHub renders a single-column table with **no bar at all** when its delimiter row carries an alignment colon:

| Input (after a paragraph) | GitHub renders |
|---|---|
| `G-LS-9 RED` / `:---` / `next` | `<th align="left">G-LS-9 RED</th>` … `<td align="left">next</td>` |
| `:--:` as the delimiter | a table |
| `---:` as the delimiter | a table |
| the same inside a list item | a table |

My B4 cure rested on that premise, and the maker's whitelist inherited it.

**Answer: YES. The whitelist's stated claim has a data-only bypass (B5).**
- A single-column table with no `|`, no fence line and no HTML table tag passes the real module at `925ee452`, and GitHub renders it as a table whose cells hold the RED claims.
- It is not a regression: it passes on `main`, `155` and `925` alike.
- Everything else holds:
  - every other shape I tried is either refused, or rendered by GitHub as no table (the stated ceiling);
  - rules 1–23 are unchanged on 135 texts, with no verdict lost;
  - the K-series is green-controlled with v3;
  - the CRLF ledger passes with identical counts.

**The control, green first**, in `wt-r6` with v3 applied:
- the v3 step: exit 0, `module: OK`, ledger diff `4 4`;
- `test_capability_ledger`: `Ran 3` OK;
- `test_archmap`: `Ran 13` OK;
- `test_door_files`: `Ran 9` OK;
- `test_suite_integrity`: `Ran 6` OK;
- `test_statespec`: `Ran 33` OK;
- `--check`: byte-equal;
- `check_landing --base fc6859d8 --head 925ee452`: **rc 0**, with 13 commits, 6 paths, and person-data ✓ over 1082 lines.

**What the whitelist does not name**, from `<scratch>/4536/rule25_probe.py` and `rule25_single.py`. For each: the module's verdict on the v3 ledger plus the suffix, then GitHub's render of the suffix after a small fictional table.

| Shape | `main` | `155` | `925` | GitHub |
|---|---|---|---|---|
| W1: a `<div style="display:grid">` holding the RED row | passes | passes | passes | `<div><div>G-LS-9</div><div>RED</div></div>`. The style is stripped, so no grid and no table. Stated ceiling. |
| W2: a list item holding the RED row | passes | passes | passes | a `<li>`, no table. Stated ceiling. |
| W3: an image whose alt text is the RED row | passes | passes | passes | an `<img>`, no table. Stated ceiling. |
| W4, W4b, W4c: a bar-less "table" whose bars are `&#124;`, `&vert;` or `&#x7C;` | passes | passes | passes | a paragraph (`tables=1`: only the one) |
| W5–W5d: bars written as U+FF5C `｜`, U+2502 `│`, U+2223 `∣` or U+01C0 `ǀ` | passes | passes | passes | a paragraph, no table |
| W6: `<TABLE border="1"><TR><TD>…` | passes | passes | **REFUSED** (`an HTML table tag`) | a table; refused now |
| W6b: `<table` with its attributes on the next lines | passes | passes | **REFUSED** | a table; refused now |
| W7: every table tag split by an empty comment (`<ta<!-- -->ble>`) | passes | passes | passes | escaped text `&lt;table&gt;…`, no table |
| W7b: a U+200B inside every table tag's name | passes | passes | passes | text, no table |
| W8: `<caption>`, `<thead>`, `<tbody>` only | passes | passes | passes | plain text `G-LS-9 RED…`, no cells |
| W9: a LaTeX `\begin{array}{ll}\text{G-LS-9} & \text{RED}\end{array}` in display math | passes | passes | passes | a `<math-renderer>` block, a grid drawn client-side, not a table. Not named in the ceiling: A29. |
| W10: a `<pre>` ASCII grid; W11: a `<dl>` | passes | passes | passes | text / `<dl>`, no table. Stated ceiling (prose, HTML that is not a table tag). |
| **X1: a single-column table with NO bar**: `G-LS-9 · loop · a fictional owed step · RED` / `:---` / `G-LS-10 · journey · another fictional owed step · RED` | passes | passes | **passes** | **a table.** `<th align="left">G-LS-9 · … · RED</th>`, `<td align="left">G-LS-10 · … · RED</td>` |
| X1b, X1c, X1d, X1e: `---:`; `:-:`; inside a list item; after a heading | passes | passes | **passes** | **a table**, each |

**X1 on the full v3 ledger.**
- **The real module at `925ee452`:** I copied the planted ledger into the throwaway and ran `python3 -m unittest …test_capability_ledger`: **rc 0, OK**. `__main__` gives `rows: 204`, `state RED: 62`, unchanged. v3 was restored afterwards, and the module was OK again.
- **GitHub on the full planted ledger:** `tables=2`. The second table holds `<th align="left">G-LS-9 · loop · a fictional owed step · RED</th>` and `<td align="left">G-LS-10 · journey · another fictional owed step · RED</td>`.

**The rest of the mandate:**
- **The counts block cannot smuggle a row.** A `|` row inside the counts fence is refused by the exact counts compare. Every divergence I found between the whitelist's block (the first two fence lines after `## Counts`, up to three spaces of indent) and `_counts_in`'s (``` at column 0, info string `[a-z]*`) leaves a fence line outside the block (refused) or a counts mismatch (refused).
- **A19** (a second, false *fenced* `## Counts` block) is **now REFUSED** at `925`: `opens or closes a fenced block other than the counts block`. The same false figure written as prose passes on all three (F8c). That is the stated ceiling, prose.
- **The equivalence sweep, rules 1–23** (`<scratch>/4536/ledger_r6_equiv.py`):
  - I compared 135 texts: the 64 plants (all passes, K-, P- and C-series), the R-series, R12 in four characters, the H-series, the W-series and the X-series.
  - From `155`'s and `925`'s full refusal sets I dropped only the rule-24 lines, old and new. The remaining sets are **identical on all 135**.
  - **Verdict losses (refused at `155`, passing at `925`): `[]`.**
- **The CRLF ledger at `925`:** `Ran 3` OK. Its `__main__` counts are `cmp`-identical to the LF file's.

## BLOCKING

**B5. The whitelist's stated claim ("the one table and the one ``` block under `## Counts` are the only places a `|` or a fence line may stand, and no line anywhere holds an HTML table tag"), whose ceiling is "a claim … not written as a table", is bypassed by a table written without any `|`.** In GitHub's renderer a single-column GFM table needs no bar: a paragraph line followed by a delimiter row `:---`, `---:` or `:-:` (the colon keeps it from being a setext underline) is a table header, and the lines after it are its rows. Plant X1 on the full v3 ledger was `G-LS-9 · loop · a fictional owed step · RED`, `:---`, `G-LS-10 · journey · another fictional owed step · RED`. The real module at `925ee452` gives `Ran 3 tests` / OK with counts rows 204 and RED 62, and GitHub renders a second `<table>` whose `<th>` and `<td>` hold both RED claims. X1b–X1e (right- and centre-aligned, inside a list item, after a heading) behave the same. It passes on `main`'s and `155`'s checkers too, so this is not a regression. It is a table, so it is outside the stated ceiling, and it is BEHAVIOUR: RED rows a reader sees in a table that the completion count omits, with the oracle green. It came through my own false premise in B4, corrected above. The cure is small and red first, with X1–X1e as its witnesses: outside the one table and the counts block, refuse any line made only of hyphens, colons, bars, spaces and tabs that holds a colon or a bar (`^[ \t]*\|?[ \t]*:?-+:?[ \t]*(\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$` together with a `:` or `|`). On the v3 ledger the only such line is 120, the one table's own separator, so no honest line is caught; a plain `---` thematic break stays lawful. Better still, and the smallest change that ends this shape-chasing: refuse any line outside the table and the counts block that GitHub could read as a delimiter row, and state in item 24 that a table needs a delimiter row, not a bar.

## Advisory

- **A29. A LaTeX array in display math (W9) passes, and GitHub hands it to its math renderer, which draws a grid.** It is not a table, but the ceiling's list (prose, a list item, an image, non-table HTML) does not name math. Either name it in the ceiling, or refuse `$$` and `\begin{array|matrix|tabular}` outside the table: the v3 ledger holds neither.
- **A30. Which remaining findings are ceilings a door must read, not bypasses of the module's claim as it now states it:**
  - **W1–W3, W10, W11, F8c: the stated ceiling.** A `<div>` (GitHub strips its style), a list item, an image, `<pre>` text, a `<dl>`, prose.
  - **A9 (N2–N4): not stated.** A supersession onto a SCOPE-PHASE-n, WAITS-FOUNDER or `unsettled:` row meets rule 19 as written (the target says `supersedes <id>` and is neither RED nor superseded). It is a door's reading. The module does not name it; it should, beside ceiling (g).
  - **A10 (R1–R6): ceiling (f), which describes the marker as purely lexical.** Evidence lines saying `rc=1`, `NOT OK`, `failures=2`, `Failed` or `expected failures` count as green by that definition. `NOT OK` is borderline: rule 20 lists `not OK`, and the regex is case-bound.
  - **A17 and A20 (F3, P5): ceiling (a).** An unbuilt capability made GREEN on an unrelated real witness, or a RED row's capability rewritten into a built one; "whether a named witness really proves the capability stays a door's judgment".
  - **A22 (K11/K11c): ceiling (b) as rewritten.** A row added after the pin and later deleted with its id line.
  - **The map side: ceilings of teeth that need a generator or test-module edit a door reads.** These are A12 (SMM1, TP1/TP2), A13 (ST3), A14 (O1), A15/A23-S6 (a lying `FastAPI` annotation) and the `setattr`/`__dict__`/`match` route shapes.
  - **A25** (ceiling (a)'s upgrade, now possible with the inventory on `main`) remains advice.

## Could not verify

- **The client-side render of W9's math.** The API returns `<math-renderer>` with the TeX source; I did not execute GitHub's JavaScript.
- **GitHub's repository file view against the `/markdown` API.** The same engine; no pushed file was viewed.
- **The landing base `8ca02dcf`.** Not applied or run by me.
- **Not run, as before:** the full shards, the DB rows, `test_fictional_register` whole, and Linux, Python 3.12 and 3.9.

## Cost (seventh check)

- **Agents:** one, this door. No sub-agents.
- **Tokens:** about 0.04M more, from this session's counter (about 14.45M → about 14.41M remaining). Approximate, not metered.
- **Containers:** none.
- **Network:** 28 read-only GitHub markdown renders. All are fictional snippets except one full-ledger text (tracked repository content).
- **Scratch:** under `<scratchpad>/4536/`: `rule25_lib.py`, `rule25_probe.py`, `rule25_single.py`, `ledger_r6.lib`, `ledger_r6_equiv.py`, `full7_X1.*`, the `gh7_*.html` renders, and the `r6_*` captures. The throwaway has been removed.

YES

## Re-check (b812c1cb: the colon delimiter, math, the ceiling restated) — 2026-09-25 13:16 IST (07:46 UTC)

*Door 4536, under ruling 64, on the coordinator's word. I spawned no agents.*

*Pins:*
- *`git fetch -q origin`, then `git ls-remote`: the r2 branch is `b812c1cb952e9043fc734e0a5a7be52c019d9fdf`. `git diff --stat 925ee452 b812c1cb` gives only `test_capability_ledger.py` (+63 −10).*
- *The checkpoint branch is `d1afdda0`. Its v3 step is `cmp`-identical.*
- *`origin/main` is `8ca02dcf`, unchanged.*

*Worktrees:*
- *The throwaway was `<scratch>/4536/wt-r7` at `b812c1cb`. It was removed with `git worktree remove --force`, and `grep -c wt-r7` gives `0`.*
- *Nothing touched `main` or the branch.*

*Rendering: 20 read-only GitHub renders (`gh api -X POST /markdown`, gfm), all fictional snippets except one full-ledger text.*

**The claim as the module now states it** (item 24): outside the one table and the counts block, no line holds a `|`, opens a fence, or is a dash run with a colon; outside the counts block, no `$$` or `\begin{`; nowhere a table tag.

**Its CEILING:** "the counts see every row of the one table; what a reader could still be shown is content GitHub does not draw as a table — prose, a list item, an image, a `<div>`, `<pre>` or `<dl>`, a lone `<thead>`/`<tbody>`/`<caption>` (no cells) — and any shape a renderer draws as a grid that this whitelist does not name".

**How I read the ceiling.** Its first clause admits only content GitHub does **not** draw as a table. I read its catch-all ("any shape a renderer draws as a grid …") as covering grids that are not GitHub tables, such as math. If it also covered GitHub's own `<table>` elements, the first clause would be empty and item 24's opening ("a table a reader sees outside the one table … refuse") could never be broken. On that reading:

**Answer: YES. One bypass of the stated claim (B6).**
- **The bypass.** A single-column table inside a blockquote. Its delimiter line is `> :---`, which is not "a dash run with a colon" because it begins with `>`. It passes the real module at `b812c1cb`, and GitHub draws it as a `<table>` whose `<th>` and `<td>` hold the RED claims.
- It passes on `main`'s and `925`'s checkers too, so it is not a regression.
- **Everything else is refused, or is content the ceiling names:**
  - rules 1–23 are unchanged on 154 texts, with no verdict lost;
  - the K-series is green-controlled with v3;
  - the CRLF ledger passes with identical counts.

**The control, green first**, in `wt-r7` with v3 applied:
- the v3 step: exit 0, `module: OK`;
- `test_capability_ledger`: `Ran 3` OK;
- `test_archmap`: `Ran 13` OK;
- `test_door_files`: `Ran 9` OK;
- `test_suite_integrity`: `Ran 6` OK;
- `test_statespec`: `Ran 33` OK;
- `--check`: byte-equal;
- `check_landing --base fc6859d8 --head b812c1cb`: **rc 0**, with 14 commits, 6 paths, and person-data ✓ over 1135 lines.

**The shapes not yet tried** (`<scratch>/4536/rule26_probe.py`). For each: the module on the v3 ledger plus the suffix, then GitHub's render of the suffix after a small fictional table.

| Shape | `main` | `925` | `b812` | GitHub | Sorting |
|---|---|---|---|---|---|
| Y1: a setext heading, the RED row underlined `===` | passes | passes | passes | an `<h1>`, no table | ceiling (prose/heading) |
| **Y2: a single-column table in a blockquote**: `> G-LS-9 · … · RED` / `> :---` / `> G-LS-10 · … · RED` | passes | passes | **passes** | **`tables=2`, cells `G-LS-9 · loop · … · RED` and `G-LS-10 · journey · … · RED`** | **bypass (B6)** |
| **Y2b: the same with `>:---`** (no space) | passes | passes | **passes** | **a table**, both cells | **bypass** |
| **Y2c: nested, `> > :---`** | passes | passes | **passes** | **a table** | **bypass** |
| **Y2d: a list inside a blockquote, `>   :---`** | passes | passes | **passes** | **a table** | **bypass** |
| Y3: a bar-less multi-column table in a blockquote | passes | REFUSED (`\|`) | REFUSED (`\|`) | a table; refused | holds |
| Y4: single-dollar `$\begin{array}…$` | passes | passes | **REFUSED** (`\begin{`) | — | holds |
| Y4b: single-dollar `$\matrix{… \cr …}$` (no `\begin{`) | passes | passes | passes | `<math-renderer>`, a grid drawn client-side | ceiling (the catch-all: a renderer's grid the whitelist does not name) |
| Y4c: GitHub's `` $`\pmatrix{…}`$ `` | passes | passes | passes | `<math-renderer>` | ceiling (the same) |
| Y5: `<img src="data:image/svg+xml;…">` drawing text; Y5c: `![…](data:image/svg+xml;base64,…)` | passes | passes | passes | an `<img>` | ceiling (an image) |
| Y5b: an inline `<svg>` | passes | passes | passes | stripped; nothing drawn | — |
| Y6: `<details>`, a blank, then a `:---` single-column table | passes | passes | **REFUSED** | a table; refused | holds |
| Y6b: `<details>` holding the same with no blank | passes | passes | REFUSED | raw HTML, no table | holds (fail-closed) |
| Y7: a footnote whose indented body is a `:---` single-column table | passes | passes | **REFUSED** | a table; refused | holds |
| Y7b: a footnote whose body is the RED row as prose | passes | passes | passes | prose, no table | ceiling (prose) |
| Y8: `:--- <!-- -->` as the delimiter | passes | passes | passes | no table | — |
| Y9: ` :---` as the delimiter | passes | passes | passes | no table | — |
| Y10: a lazy `:---` at column 0 under a list item | passes | passes | REFUSED | no table | holds (fail-closed) |

**Y2 on the full v3 ledger.**
- **The real module at `b812c1cb`:** `python3 -m unittest -v …test_capability_ledger` gives **rc 0, `Ran 3 tests` / OK**. `__main__` gives `rows: 204`, `state RED: 62`, unchanged. v3 was restored afterwards, and the module was OK again.
- **GitHub:** `tables=2`. The second table holds `<th align="left">G-LS-9 · loop · a fictional owed step · RED</th>` and `<td align="left">G-LS-10 · journey · another fictional owed step · RED</td>`.
- **No honest line in the way of a cure.** The v3 ledger has one line beginning `>` (92, the design §0 quote), and it holds no dash run.

**The rest of the mandate:**
- **The equivalence sweep, rules 1–23** (`<scratch>/4536/ledger_r7_equiv.py`):
  - I compared 154 texts: the 64 plants (K-, P- and C-series included) plus the R-, R12-, H-, W-, X- and Y-series.
  - With only the rule-24 lines dropped (old and new), `925`'s and `b812`'s full refusal sets are **identical on all 154**.
  - **Verdict losses (refused at `925`, passing at `b812`): `[]`.**
- **The CRLF ledger at `b812c1cb`:** `Ran 3` OK. Its `__main__` counts are `cmp`-identical to the LF file's.

**Every remaining finding, sorted:**
- **A bypass of the stated claim:** **B6** (Y2, Y2b, Y2c, Y2d).
- **Content the ceiling names, a door's reading:**
  - Y1 (a heading) and Y7b (footnote prose);
  - W1–W3, W10, W11 and F8c (a `<div>`, a list item, an image, `<pre>`, a `<dl>`, prose);
  - W4/W5 (entity or look-alike bars) and W7/W8 (split tags, a lone `<thead>`/`<caption>`), which GitHub draws as no table;
  - Y4b/Y4c (math grids without `\begin{`: the catch-all) and Y5/Y5c (images).
- **Named in the module's ceilings (f), (g), (a) and (b), a door's reading:** A9 (N2–N4), now in (g); A10 (R1–R6), now in (f); A17 and A20 (F3, P5), in (a); A22 (K11/K11c), in (b).
- **The map side:** ceilings of teeth that need a generator or test-module edit a door reads. These are A12, A13, A14 and A15/S6, and the `setattr`/`__dict__`/`match` route shapes.

## BLOCKING

**B6. A single-column table inside a blockquote is drawn by GitHub as a table outside the one table, and the module at `b812c1cb` passes it.** Item 24's rule refuses "a dash run with a colon" (`COLON_DELIMITER` = `^[ \t\x0b\x0c]*:?-+:?[ \t\x0b\x0c]*$`), but a delimiter line inside a blockquote begins with `>`, so the pattern never sees it, and a single-column table holds no `|` for the bar rule to catch. The plant on the full v3 ledger was `> G-LS-9 · loop · a fictional owed step · RED`, `> :---`, `> G-LS-10 · journey · another fictional owed step · RED`. The real module gives `Ran 3 tests` / OK with counts rows 204 and RED 62, and GitHub renders a second `<table>` whose header and body cells hold both RED claims. The `>:---`, `> > :---` and `> - …` / `>   :---` forms do the same. It passes on `main` and `925` too, so this is not a regression. But it is a table GitHub draws, and the ceiling's first clause admits only "content GitHub does not draw as a table", so it is a bypass of the stated claim. It is BEHAVIOUR: RED claims a reader sees in a table the completion count omits, with the oracle green. The cure is one line and red first, with Y2–Y2d as its witnesses: test the dash-run rule (and, for safety, the `|` and fence rules) on the line with its blockquote markers removed, `re.sub(r"^(?:[ \t]{0,3}>[ \t]?)+", "", line)`. On the v3 ledger that catches no honest line: line 92, the only `>` line, holds no dash run. The same edit should state that the ceiling's catch-all covers grids GitHub does not draw as tables (math), never a GitHub `<table>`.

## Advisory

- **A31. The ceiling's catch-all should be pinned down.** "Any shape a renderer draws as a grid that this whitelist does not name" can be read to swallow any GitHub table the whitelist misses, B6 included. I read it as covering non-table grids (Y4b, Y4c), which is the only reading that leaves item 24's first clause meaningful. The module's text should say which is meant, so the next door does not have to choose.

## Could not verify

- **The client-side render of Y4b and Y4c.** The API returns `<math-renderer>` with the TeX source; I did not run GitHub's JavaScript.
- **Whether GitHub keeps a `data:` image source** (Y5, Y5c) or rewrites it. Either way it is an image, which the ceiling names.
- **GitHub's repository file view against the `/markdown` API.** The same engine; no pushed file was viewed.
- **The landing base `8ca02dcf`.** Not applied by me.
- **Not run, as before:** the full shards, the DB rows, `test_fictional_register` whole, and Linux, Python 3.12 and 3.9.

## Cost (eighth check)

- **Agents:** one, this door. No sub-agents.
- **Tokens:** about 0.03M more, from this session's counter (about 14.40M → about 14.38M remaining). Approximate, not metered.
- **Containers:** none.
- **Network:** 20 read-only GitHub markdown renders.
- **Scratch:** under `<scratchpad>/4536/`: `rule26_lib.py`, `rule26_probe.py`, `ledger_r7.lib`, `ledger_r7_equiv.py`, `full8_Y2.*`, the `gh8_*.html` renders, and the `r7_*` captures. The throwaway has been removed.

YES

## Re-check (4740085c: the blockquote strip, the ceiling pinned) — 2026-09-25 13:25 IST (07:55 UTC)

*Door 4536, under ruling 64, on the coordinator's word. I spawned no agents.*

*Pins:*
- *`git fetch -q origin`, then `git ls-remote`: the r2 branch is `4740085c81822fab230d8ca6c9408d25ab530beb`. `git diff --stat b812c1cb 4740085c` gives only `test_capability_ledger.py` (+30 −7).*
- *The checkpoint branch is `756d7543`. Its v3 step is `cmp`-identical.*
- *`origin/main` is `8ca02dcf`.*

*Worktrees:*
- *The throwaway was `<scratch>/4536/wt-r8` at `4740085c`. It was removed with `git worktree remove --force`, and `grep -c wt-r8` gives `0`.*
- *Nothing touched `main` or the branch.*

*Rendering: 17 read-only GitHub renders (`gh api -X POST /markdown`, gfm), all fictional snippets except two full-ledger texts.*

**The criterion given:** YES only for a GitHub table outside the one table that the module passes.

**Answer: YES (B7).**
- **The bypass.** A single-column table inside a blockquote that sits inside a list item or a footnote whose content is indented four spaces or more. Its `>` markers stand behind four spaces, and `BLOCKQUOTE` (`^(?:[ \t]{0,3}>[ \t]?)+`) strips a marker only behind 0–3. So the delimiter line `    > :---` is never reduced to `:---`.
  - The real module at `4740085c` passes it.
  - GitHub draws it as a `<table>` holding the RED claims.
- It passes on `main` and `b812` too, so this is not a regression.
- **Everything else holds:**
  - the other blockquote edges are refused, or GitHub draws no table;
  - rules 1–23 are unchanged on 169 texts, with no verdict lost;
  - the K-series is green-controlled with v3;
  - CRLF passes with identical counts.

**The control, green first**, in `wt-r8` with v3 applied:
- the v3 step: exit 0, `module: OK`;
- `test_capability_ledger`: `Ran 3` OK;
- `test_archmap`: `Ran 13` OK;
- `test_door_files`: `Ran 9` OK;
- `test_suite_integrity`: `Ran 6` OK;
- `test_statespec`: `Ran 33` OK;
- `--check`: byte-equal;
- `check_landing --base fc6859d8 --head 4740085c`: **rc 0**, with 15 commits, 6 paths, and person-data ✓ over 1158 lines.

**The blockquote edges** (`<scratch>/4536/rule27_probe.py`). For each: the module on the v3 ledger plus the suffix, then GitHub's render of the suffix after a small fictional table.

| Shape | `main` | `b812` | `4740` | GitHub |
|---|---|---|---|---|
| **Z1: an ordered item `10.` (content at column 4)**: `10. > G-LS-9 · … · RED` / `    > :---` / `    > G-LS-10 · … · RED` | passes | passes | **passes** | **`tables=2`**, cells `G-LS-9 · loop · … · RED` and `G-LS-10 · journey · … · RED` |
| **Z2: a nested list item (content at column 4)**: `- a` / `  - > G-LS-9 · RED` / `    > :---` / `    > G-LS-10 · RED` | passes | passes | **passes** | **a table**, both cells |
| **Z3: a footnote whose 4-space body is a quoted single-column table** | passes | passes | **passes** | **a table** |
| **Z3b: a footnote, a blank, then the same** | passes | passes | **passes** | **a table** |
| Z4: `>` behind four spaces at top level (an indented code block) | passes | passes | passes | code, no table |
| Z4b: the same after a paragraph (a lazy continuation) | passes | passes | passes | a paragraph, no table |
| Z5: `>` inside a list item with content at 2: `- > hdr` / `  > :---` | passes | passes | **REFUSED** | a table; refused |
| Z6, Z6b: a lazy blockquote continuation holding `:---` with no `>` (column 0, or indented 2) | passes | REFUSED | REFUSED | no table (GitHub does not take a lazy line as a delimiter) |
| Z7: the header outside, `> :---` inside the blockquote | passes | passes | REFUSED | no table (fail-closed) |
| Z8: `>` behind three spaces | passes | passes | REFUSED | a table; refused |
| Z9: `>` then a tab before `:---` | passes | passes | REFUSED | a table; refused |
| Z10: a NBSP before `>` | passes | passes | passes | a paragraph, no table (NBSP starts no blockquote) |
| Z11: `10.` holding a quoted `$$` block | passes | REFUSED | REFUSED | math; refused |
| Z12: `10.` holding a quoted ``` fence | passes | passes | passes | a code block, no table. It is a second fenced block the whitelist does not refuse: A32 |

**Z1 and Z3 on the full v3 ledger.**
- **The real module at `4740085c`:** `python3 -m unittest -v …test_capability_ledger` gives **rc 0, `Ran 3 tests` / OK** on each. `__main__` gives `rows: 204`, `state RED: 62`, unchanged. v3 was restored afterwards, and the module was OK again.
- **GitHub on each:** `tables=2`. The second table holds `<th align="left">G-LS-9 · loop · a fictional owed step · RED</th>` and `<td align="left">G-LS-10 · journey · another fictional owed step · RED</td>`.

**The rest of the mandate:**
- **The equivalence sweep, rules 1–23** (`<scratch>/4536/ledger_r8_equiv.py`):
  - I compared 169 texts: the 64 plants (K-, P- and C-series included) plus the R-, R12-, H-, W-, X-, Y- and Z-series.
  - With only the rule-24 lines dropped, `b812`'s and `4740`'s full refusal sets are **identical on all 169**.
  - **Verdict losses (refused at `b812`, passing at `4740`): `[]`.**
- **The CRLF ledger at `4740085c`:** `Ran 3` OK. Its `__main__` counts are `cmp`-identical to the LF file's.
- **No honest line in the way of a cure.** The v3 ledger's only line holding a `>` before its text is 92 (the design §0 quote, two spaces in), and it holds no dash run.

## BLOCKING

**B7. A quoted single-column table inside a list item or footnote whose content is indented four or more spaces is drawn by GitHub as a table, and the module at `4740085c` passes it.** `BLOCKQUOTE` = `^(?:[ \t]{0,3}>[ \t]?)+` removes a `>` only behind 0–3 spaces or tabs, which is right for a top-level blockquote. But inside a container whose content starts at column 4 or later (an ordered item `10.`, a nested list item, a footnote body), the quoted delimiter line is `    > :---`, and the strip leaves it whole. `COLON_DELIMITER` then never matches it, and it holds no `|`. The plant on the full v3 ledger was `10. > G-LS-9 · loop · a fictional owed step · RED`, `    > :---`, `    > G-LS-10 · journey · another fictional owed step · RED`. The real module gives `Ran 3 tests` / OK with counts rows 204 and RED 62, and GitHub renders a second `<table>` whose cells hold both RED claims. The footnote form (Z3) and the nested-list form (Z2) do the same. It passes on `main` and `b812`, so it is not a regression, but it is a GitHub table outside the one table that the module passes: the stated claim ("every GitHub table outside the one table is refused") is false. The cure is one character class, red first with Z1, Z2, Z3 and Z3b: `BLOCKQUOTE` becomes `^(?:[ \t]*>[ \t]?)+`, any leading whitespace before each marker. At top level, 4+ spaces is an indented code block that GitHub draws as code, so the wider strip only adds fail-closed refusals there (Z4). On the v3 ledger it catches no honest line (line 92 holds no dash run).

## Advisory

- **A32. A quoted fence inside a container indented 4 or more spaces (Z12) is a second fenced block the whitelist does not refuse.** GitHub draws a code block, not a table, so it is not a bypass by the criterion given. But item 24's stated term "the ledger holds one fenced block" is false for it. B7's cure closes it too.

## Could not verify

- **GitHub's repository file view against the `/markdown` API.** The same engine; no pushed file was viewed.
- **The landing base `8ca02dcf`.** Not applied by me.
- **Not run, as before:** the full shards, the DB rows, `test_fictional_register` whole, and Linux, Python 3.12 and 3.9.

## Cost (ninth check)

- **Agents:** one, this door. No sub-agents.
- **Tokens:** about 0.02M more, from this session's counter (about 14.37M → about 14.36M remaining). Approximate, not metered.
- **Containers:** none.
- **Network:** 17 read-only GitHub markdown renders.
- **Scratch:** under `<scratchpad>/4536/`: `rule27_lib.py`, `rule27_probe.py`, `ledger_r8.lib`, `ledger_r8_equiv.py`, `full9_Z1.*`, `full9_Z3.*`, the `gh9_*.html` renders, and the `r8_*` captures. The throwaway has been removed.

YES

## Re-check (50c55a62: the container strip, item 24 as measured) — 2026-09-25 13:38 IST (08:08 UTC)

*Door 4536, under ruling 64, on the coordinator's word, on the bytes that land. I spawned no agents.*

*Pins:*
- *`git fetch -q origin`, then `git ls-remote`: the r2 branch is `50c55a62be257e1e5158f84290fed8521d14fb2b`. `git diff --stat 4740085c 50c55a62` gives only `test_capability_ledger.py` (+45 −27).*
- *The checkpoint branch is `e3d24283`. Its v3 step is `cmp`-identical.*
- *`origin/main` is `8ca02dcf`.*

*Worktrees:*
- *The throwaway was `<scratch>/4536/wt-r9` at `50c55a62`. It was removed with `git worktree remove --force`, and `grep -c wt-r9` gives `0`.*
- *Nothing touched `main` or the branch. My bypass worktree is unchanged and clean.*

*Rendering: 23 read-only GitHub renders (`gh api -X POST /markdown`, gfm), all of fictional snippets.*

**The measurement as item 24 now states it.** After every container prefix is stripped (`CONTAINER` = `^(?:[ \t]+|>|[-*+][ \t]|\d+[.)][ \t]|\[\^[^\]]*\]:)+`), any line outside the one table and the counts block is refused if it holds:
- a `|`;
- a colon-bearing dash run;
- a fence marker.

Outside the counts block, a line holding `$$` or `\begin{` is refused, and a table tag is refused on any line.

**Its CEILING:** content GitHub does not draw as a table, and non-table math grids.

**Answer: NO.** No shape I could build draws a GitHub table outside the one table while the module at `50c55a62` passes.
- Every shape GitHub drew as a table was refused by name.
- Every shape the module passed, GitHub drew as no table: a paragraph, a code block, a dropped footnote, or nothing.
- **One narrowing against `4740085c` (A33), with no table behind it.** A line whose only `|` sits inside a footnote label is now stripped and passes. GitHub draws nothing from it.

**The control, green first**, in `wt-r9` with v3 applied:
- the v3 step: exit 0, `module: OK`;
- `test_capability_ledger`: `Ran 3` OK;
- `test_archmap`: `Ran 13` OK;
- `test_door_files`: `Ran 9` OK;
- `test_suite_integrity`: `Ran 6` OK;
- `test_statespec`: `Ran 33` OK;
- `--check`: byte-equal;
- `check_landing --base fc6859d8 --head 50c55a62`: **rc 0**, with 16 commits, 6 paths, and person-data ✓ over 1176 lines.

**The containers and shapes the regex does not name** (`<scratch>/4536/rule28_probe.py`, `rule28_label2.py`). For each: the module on the v3 ledger plus the suffix, then GitHub's render of the suffix after a small fictional table.

| Shape | `main` | `4740` | `50c5` | GitHub |
|---|---|---|---|---|
| V1: an HTML `<blockquote>` element wrapping a bar-less colon table | passes | REFUSED | **REFUSED** | a table; refused |
| V1b: an HTML `<details>` wrapping the same | passes | REFUSED | **REFUSED** | a table; refused |
| V1c: the colon delimiter on an HTML tag's line (`<b></b>:---`) | passes | passes | passes | **no table** |
| V2: a task-list item holding a colon table | passes | REFUSED | **REFUSED** | a table; refused |
| V2b: the delimiter as its own task item (`- [ ] :---`) | passes | passes | passes | **no table** |
| V3: a definition-style line `: G-LS-10 · RED` | passes | passes | passes | **no table** |
| V3b: the delimiter `: ---` (a space after the colon) | passes | passes | passes | **no table** |
| V4: the delimiter split by a backslash hard break | passes | passes | passes | **no table** |
| V4b: `:---` with two trailing spaces | passes | REFUSED | **REFUSED** | a table; refused |
| V5: a `<br>`-joined delimiter on the header's line | passes | passes | passes | **no table** |
| V6: a NBSP before `:---` | passes | passes | passes | **no table** |
| V7: `>` then a tab and four spaces before `:---` | passes | REFUSED | REFUSED | no table (code in the quote; fail-closed) |
| V8: a plain `---` under a line | passes | passes | passes | a setext heading, **no table** |
| V8b: a lone `-:` delimiter | passes | REFUSED | **REFUSED** | a table; refused |
| V9: U+000C before each `>` | passes | passes | passes | **no table** |
| V10: `See[^a\|b].` / `[^a\|b]: note` | passes | REFUSED | REFUSED (the reference line's `\|`) | footnotes, no table |
| V10b: a label-shaped header `[^G-LS-9 \| RED]:` over `---\|---` | passes | REFUSED | REFUSED (the delimiter's `\|`) | a table; refused |
| V10c: `See[^$$].` / `[^$$]: note` | passes | REFUSED | REFUSED (the reference) | footnotes, no math |
| V10d: `See[^```].` / `[^```]: note` | passes | passes | passes | footnotes, no fence |
| V11: Unicode minus dashes `:−−−` | passes | passes | passes | **no table** |
| **V12: an unreferenced definition `[^a\|b]: note`, its only `\|` in the label** | passes | **REFUSED** | **passes** | **nothing drawn** (the definition is dropped) |
| **V12b: `G-LS-9 · RED` / `[^---\|---]:` / `G-LS-10 · RED`** | passes | **REFUSED** | **passes** | **no table**: two paragraphs; the label line is consumed |
| V12c: `[^x]::---` under a header | passes | passes | REFUSED (fail-closed) | no table |

**The rest of the mandate:**
- **The equivalence sweep, rules 1–23** (`<scratch>/4536/ledger_r9_equiv.py`):
  - I compared 189 texts: the 64 plants (K-, P- and C-series included) plus the R-, R12-, H-, W-, X-, Y-, Z- and V-series.
  - With only the rule-24 lines dropped, `4740`'s and `50c5`'s full refusal sets are **identical on all 189**.
  - **Verdict losses (refused at `4740`, passing at `50c5`): `[]`.**
  - V12 and V12b sit outside the sweep's texts and are the one narrowing (A33).
- **The CRLF ledger at `50c55a62`:** `Ran 3` OK. Its `__main__` counts are `cmp`-identical to the LF file's: rows 204, GREEN 54, AMBER 58, RED 62, …, SUPERSEDED 1.

**Every remaining finding, sorted:**
- **A bypass of the stated measurement: none.**
- **Content the ceiling names (GitHub draws no table), a door's reading:**
  - V1c, V2b, V3, V3b, V4, V5, V6, V8, V9, V10d, V11, V12 and V12b;
  - from earlier checks, W1–W11, Y1, Y4b/Y4c (math), Y5, Y7b and F8c.
- **Named in the module's ceilings (f), (g), (a) and (b), a door's reading:**
  - A10 (a lexical green marker), in (f);
  - A9 (a supersession onto a SCOPE-PHASE, WAITS-FOUNDER or `unsettled:` row), in (g);
  - A17 and A20 (GREEN on an unrelated witness; a rewritten capability), in (a);
  - A22 (a post-pin deletion), in (b).
- **The map side:** ceilings of teeth that need a generator or test-module edit a door reads (A12, A13, A14, A15/S6).
- **B1–B7:** each cured on the bytes that land, re-driven above or in the checks before.

## BLOCKING

**None.**

## Advisory

- **A33. The footnote-label strip narrows the `|`, `$$` and fence measurements against `4740085c`, with nothing drawn behind it.**
  - `CONTAINER`'s `\[\^[^\]]*\]:` removes a label whatever it holds. So a line whose only `|` (or `$$`, or fence marker) sits inside a footnote label is no longer refused:
    - V12, an unreferenced `[^a|b]: note`: REFUSED at `4740`, passes at `50c5`;
    - V12b, `[^---|---]:` under a header line: the same.
  - GitHub draws no table, math or fence from a label. V12's definition is dropped; V12b renders two paragraphs. So this is not a bypass of the stated measurement, which names the strip.
  - Cure, if the hand wants the old strictness back: exclude those characters from the label, `\[\^[^\]|$`~]*\]:`. A label holding them is then not stripped and is refused as before.
- **A34. Item 24's CEILING is now stated as what is measured, with no absolute about GitHub.** That wording matches the evidence of nine checks. The door's reading of every landing's ledger diff remains, as the item says, the ledger's last guard.

## Could not verify

- **GitHub's repository file view against the `/markdown` API.** The same engine; no pushed file was viewed.
- **Renderers other than GitHub's.** The ceiling names GitHub; pandoc disagreed with GitHub on spec example 201 in the fifth check.
- **The landing base `8ca02dcf`.** Not applied by me.
- **Not run, as before:** the full shards, the DB rows, `test_fictional_register` whole, and Linux, Python 3.12 and 3.9.

## Cost (tenth check)

- **Agents:** one, this door. No sub-agents.
- **Tokens:** about 0.03M more, from this session's counter (about 14.35M → about 14.33M remaining). Approximate, not metered.
- **Containers:** none.
- **Network:** 23 read-only GitHub markdown renders.
- **Scratch:** under `<scratchpad>/4536/`: `rule28_lib.py`, `rule28_probe.py`, `rule28_label2.py`, `ledger_r9.lib`, `ledger_r9_equiv.py`, the `gh10_*.html` renders, and the `r9_*` captures. The throwaway has been removed.

NO
