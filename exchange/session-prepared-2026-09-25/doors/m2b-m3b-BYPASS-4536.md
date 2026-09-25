# M-2b + M-3b (the instrument follow-ups) — BYPASS DOOR 4536

*Written 2026-09-25 08:00 IST (02:30 UTC), from `date`. Door 4536, Claude Opus 5.5. I built none of this unit and spawned no agents. The unit is maker 4534's `claude/m2b-m3b-instrument-followups-4534`: `git ls-remote` gives `d1deb55e5a2e596753105b9d65e03024fda65eae`, five commits on `origin/main` = `d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8` (the merge-base). My worktree is `/Users/deepankerseth/Work/.libration-platform-worktrees/bypass-4536`. It was moved to `d68cc7ad` twice for the base runs and returned both times. Every sabotage was restored with `git checkout --`, and the bytecode my runs wrote was removed with `git clean -fdX`. At the end it is detached at `d1deb55e`, and `git status --porcelain --ignored | wc -l` gives `0`. My scratch is only under `<scratchpad>/4536/`.*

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
