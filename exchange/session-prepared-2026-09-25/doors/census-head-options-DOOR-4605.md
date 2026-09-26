# DOOR 4605: the route census keeps HEAD- and OPTIONS-only routes (maker 4594; the ordinary door; checker change under ruling 64)

Door 4605, Opus 5.5 at xhigh. I made nothing in this unit. I spawned no agents, pushed nothing, and touched neither `main` nor the branch. Every plant was applied in a throwaway worktree, never committed, and restored before the next. Written 2026-09-26; the work ran from 00:17:48Z to 00:28:53Z by `date -u`. Scratch: `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4605/`. That directory is volatile, so every result the verdict rests on is pasted below.

## 1. The tip and the bytes

- **Tip.** `git log -1 --format='%H %P'` gives `561332f2f7e56ea12e22463ceadfd69b65425d34 23cf69b7aca77b11f783708acc23478ac482644e`: one commit on `23cf69b7`. `git ls-remote origin refs/heads/claude/census-head-options-4594` gives `561332f2f7e56ea12e22463ceadfd69b65425d34`, and `refs/heads/main` gives `df55890c781f5954432f26716b53dc9af962d1c4`.
- **The worktree.** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4605`, made by `git worktree add --detach … 561332f2…` (exit 0). It was removed at the end by `git worktree remove` (exit 0). After that, `worktree list | grep -c door-4605` gives `0`.
- **Main's drift, checked against the maker's claim.**
  - `git log --oneline 23cf69b7..origin/main` lists `df55890c`, `25126e6d` and `bd2a1ddb`.
  - `git diff --stat 23cf69b7 origin/main` lists 7 files: `evidence/doors/worker-stop-2026-09-26/DOOR-4588.md`, `evidence/makers/worker-stop-2026-09-26/MAKER-4583.md`, `exchange/CAPABILITY_LEDGER.md` (2 +/−), `packages/spine/tests/test_journey_4_maintainer_recovers.py`, `packages/spine/tests/test_worker_seams.py`, `packages/spine/worker.py` and `session/HANDOFF_LOG.md`.
  - `git diff --name-only 23cf69b7 origin/main -- test_console_route_guard.py test_journey_1_member_reports.py test_capability_ledger.py packages/spine/api/` prints nothing (rc 0).
  - `git merge-tree --write-tree origin/main HEAD` gives exit 0, tree `4a539185…`.
  - **The maker's claim holds: the drift touches none of the unit's files, and none under `packages/spine/api/`.**
- **The bytes match the maker's §3 table.** `wc -l` and `shasum -a 256`:
  - `test_console_route_guard.py`: `lines=563 sha16=7e2c175bf0254c71`;
  - `test_journey_1_member_reports.py`: `lines=686 sha16=4cf67d7e34534a29`.

## 2. The diff, line by line

`git diff --numstat 23cf69b7 HEAD` gives `52 1 packages/spine/tests/test_console_route_guard.py` and `14 9 packages/spine/tests/test_journey_1_member_reports.py`. The maker's figures are right; the brief's are not (A1).

**What changed as code, measured on the AST** (`4605/astdiff.py`, `4605/astdiff2.py`; docstrings stripped, each function compared base against tip):
- **Route guard.** Only `_resolved` changed, and `difflib` over its unparsed source shows one line: `-        return sorted(methods - {'HEAD', 'OPTIONS'})` / `+        return sorted(methods - {'HEAD', 'OPTIONS'} or methods)`.
  - One test was added: `TheConsoleAuthorizationCensusIsDerived.test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census`. None was removed.
  - The seven existing tests, the other functions and the module constants (`RATIFIED_PUBLIC`, `DOCKETED_OPEN`, `CONSOLE_PREFIXES`) are AST-identical to the base.
  - **No tooth is removed or weakened.**
- **Journey 1.** `code-AST equal (docstrings stripped): True`. The only changes are comments and the module docstring. Its one test, `JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG`, is unchanged at base and tip.

**What the census now keeps and drops.** Python evaluates `-` before `or`, so the line reads `(methods − {HEAD, OPTIONS}) or methods`. I evaluated it:

| a route's methods | rows it yields |
|---|---|
| `['GET', 'HEAD']` | `['GET']` |
| `['OPTIONS', 'POST']` | `['POST']` |
| `['OPTIONS']` | `['OPTIONS']` |
| `['HEAD']` | `['HEAD']` |
| `['HEAD', 'OPTIONS']` | `['HEAD', 'OPTIONS']` |
| `['WS']` | `['WS']` |

- **Why each line is right: it can only add rows.**
  - For any method set M that is not a subset of {HEAD, OPTIONS}, the new rows equal the old ones.
  - For M ⊆ {HEAD, OPTIONS}, the old rows were `[]` and the new rows are `sorted(M)`.
  - So the census gains exactly the rows of HEAD/OPTIONS-only routes. It never loses a row and never re-labels one. The same `verbs()` serves every branch of `take()`: APIRoutes with a dependant, raw Starlette `Route`s with `None`, and routes found by descending a mount. The cure therefore covers all three shapes by the same line. I read this; I drove it only on APIRoutes.
- **Why HEAD is still dropped beside GET.**
  - `inspect.getsource(starlette.routing.Route.__init__)` contains `self.methods.add("HEAD")`.
  - `fastapi.routing.APIRoute.__init__` has no HEAD line.
  - Measured at the tip with `4605/census.py` (Python 3.14.3, FastAPI 0.141.1, Starlette 1.3.1): method sets `[(('GET',), 18), (('GET', 'HEAD'), 4), (('POST',), 31)]`.
  - The four `('GET', 'HEAD')` routes are `Route`s: `/openapi.json`, `/docs`, `/docs/oauth2-redirect` and `/redoc`.
  - There are no HEAD/OPTIONS-only method sets (`[]`).
- **The census at this tip is unchanged, and the rules differ on none of the method sets present.**
  - `census rows (new rule): 53 unknown: []`.
  - `console_routes: 42`, with 8 ungated: `GET …/cards/{card_id}/evidence`, `GET …/cards/{card_id}/notices`, `GET …/queue`, `GET …/send-posture`, `GET …/session/oidc/callback`, `GET …/session/oidc/start`, `POST …/session/login` and `POST …/session/logout`.
  - `sessionless == journey 1 SESSIONLESS: True 19`.
  - `packages/spine/api/` is byte-identical between base and tip (the diff touches two test files), so this is also the census at `23cf69b7`.

**The three consumers.** All three read the one `_resolved()`, so they see the same rows:
- the route guard, through `console_routes()` (`:307-315`) and `unclassifiable_console_shapes()` (`:318-323`);
- journey 1, through `_resolved()[0]` at `:417` and `_resolved()` at `:469`;
- the capability ledger, through `from … import _resolved` at `test_capability_ledger.py:196` and `Tree.routes` at `:439`.

**The ledger's "shared subtraction" (the brief's `:246`) is not a line of its own.**
- At door 4550's trees (`b29ca96a` and `706582f5`), `:246` was the `Tree.routes` line; the import was `:100`. At `23cf69b7` they are `:439` and `:196`.
- The ledger uses `Tree.routes` only as a membership set for `route:` mechanism items (`:513-517`).
- `exchange/CAPABILITY_LEDGER.md` names 13 `route:GET` and 59 `route:POST` items. `grep -c -e 'route:HEAD' -e 'route:OPTIONS'` gives `0`.
- So the ledger inherits the cure untouched and nothing it checks moves. Its module is green in §5.

**Neither exemption dict carries a HEAD or OPTIONS key** (`grep -n` over the module finds them only at `:236`, `:440`, `:448` and `:463`, all outside the dicts). So the larger census cannot newly satisfy an exemption or the no-outlive test.

**What still differs between the consumers** is named in A5. It is pre-existing, unchanged by this unit, and partly by design.

## 3. The controls, driven by me

**Method.** My own driver, `4605/plants4605.py`, never committed.
- It takes the D14, D15 and D17 hunks **from door 4550's own driver source** (`…/546409d0…/scratchpad/4550/sab4550d.py`, its `P` list executed by AST), not from the maker's copy.
- D17h and D17ho are D17 with `methods=["HEAD"]` and `methods=["HEAD", "OPTIONS"]`.
- sOLD swaps the committed `verbs()` line for the pre-cure line; sNONE swaps it for `return sorted(methods)`.
- Every anchor must occur exactly once.
- Each module runs in its own process with `SPINE_TEST_WORKER=4605`.
- Each plant is restored by `git checkout --`, and the driver asserts a clean tree and blob == HEAD's.

Separately, `4605/cmp_hunks.py` compares the maker's hunks with door 4550's: `D14 identical: True 417`, `D15 identical: True 612`, `D17 identical: True 426`. That is the maker's line, reproduced.

Run window: 00:21:35Z to 00:23:12Z, `driver exit=0`. Results, copied from `4605/plants.log`:

| plant | `test_console_route_guard` | `test_journey_1_member_reports` |
|---|---|---|
| **D17** OPTIONS-only `/api/console/reports/{report_id}` (numstat `8 0 app.py`) | **red**: `exit=1 · Ran 8 tests in 0.024s · FAILED (failures=1)`; `FAIL: test_EVERY_console_route_is_gated_except_the_named_exemptions`; frame `test_console_route_guard.py:348`; `+  'OPTIONS /api/console/reports/{report_id}',` | **red**: `exit=1 · Ran 1 test in 17.672s · FAILED (failures=1)`; frame `:481`; `'OPTIONS /api/console/reports/{report_id}' : a session-less route the census classifies was added or removed — say what it gives a holder of a member's ids` |
| **D17h** HEAD-only, same path | **red**: `exit=1 · Ran 8 · FAILED (failures=1)`; `:348`; `+  'HEAD /api/console/reports/{report_id}',` | **red**: `exit=1 · Ran 1 test in 17.897s · FAILED (failures=1)`; `:481`; `'HEAD /api/console/reports/{report_id}' : …` |
| **D17ho** HEAD and OPTIONS | **red**: `exit=1 · Ran 8 · FAILED (failures=1)`; `:348`; `+  'HEAD /api/console/reports/{report_id}',` and `+  'OPTIONS /api/console/reports/{report_id}',` | not run (the maker did not run it either) |
| **D14** OPTIONS-only `/api/intake/reports/{report_id}` | green, by design (outside the console): `exit=0 · Ran 8 tests in 0.024s · OK` | **red**: `exit=1 · Ran 1 test in 18.375s · FAILED (failures=1)`; `:481`; `'OPTIONS /api/intake/reports/{report_id}' : …` |
| **D15** opaque mount at `/exports` (numstat `13 0 app.py`) | green, by design (`/exports` cannot reach the console): `exit=0 · Ran 8 tests in 0.024s · OK` | **red**: `exit=1 · Ran 1 test in 18.095s · FAILED (failures=1)`; `:471`; `AssertionError: Lists differ: ['/exports'] != []` |
| **sOLD+D17**: the pre-cure `verbs()` with D17 planted | **red, only in the new witness**: `exit=1 · Ran 8 tests in 0.026s · FAILED (failures=4)`, all four `FAIL: test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census` (subTests `OPTIONS …/verb-probe-options`, `HEAD …/verb-probe-head`, `HEAD …/verb-probe-head-options` and `OPTIONS …/verb-probe-head-options`), frame `:460`, `AssertionError: None is not False : a session-less route whose only methods are HEAD and/or OPTIONS is not in the census as ungated …`. `grep -c '^FAIL: test_EVERY'` over that log gives `0`: **the totality tooth is green over D17 under the old census, so the finding reproduces.** | not run |
| **sNONE**: no subtraction at all | green: `exit=0 · Ran 8 tests in 0.024s · OK` (no console route has HEAD beside GET) | **red**: `exit=1 · Ran 1 test in 17.941s · FAILED (failures=1)`; `:481`; `Items in the first set but not the second:` `'HEAD /docs/oauth2-redirect'`, `'HEAD /docs'`, `'HEAD /openapi.json'`, `'HEAD /redoc' : …` |

- **Restores.** Every row ends `restored: clean=True blob==HEAD=True`.
- **Plants removed, green.** The one-process run in §5 is `Ran 25 tests … OK`, and the route guard's share is 8 tests.
- **What this establishes, as measured.**
  - D17, D17h and D17ho are refused by the route guard's totality tooth, which names the route. D17, D17h and D14 are refused by journey 1's `SESSIONLESS` pin.
  - D15 is refused by journey 1's opaque-mount tooth and, by design, not by the route guard.
  - Reverting the cure line is refused by the new witness alone. Under sOLD, journey 1 cannot refuse it, because the old census drops the plant: the sOLD+D17 row shows the tooth green, and door 4550 measured journey 1 green over D17 on the old census. So the committed witness carries signal for the cure (doctrine §1, PR-17 §8.6).
  - Removing the subtraction entirely (F3) is refused by journey 1 only.
  - Every verdict and line number matches the maker's §4b table. The run times differ in milliseconds.
- **Red first.** The maker's `4594/w1-red.log` carries `Ran 8 tests in 0.025s` / `FAILED (failures=4)` / `exit=1`, with mtime `2026-09-26T05:35:40+0530`. `w1-green.log` carries `Ran 8 tests in 0.023s` / `OK` / `exit=0`, with mtime `05:35:56+0530`. That is red, then green, 16 s apart, which agrees with the report's 00:05:39Z and 00:05:56Z. I did not observe the maker's runs; my sOLD+D17 is the independent red.

## 4. The journey-1 module

- **Its sentences state the new rule, and each is true of the bytes.**
  - The docstring (`:45-52`) says: "its `verbs()` drops HEAD and OPTIONS beside another method (a Starlette `Route`, as FastAPI's schema pages are, adds HEAD beside GET) and keeps them where they are all a route has … so a HEAD- or OPTIONS-only route is seen here, while a HEAD or OPTIONS added to a route that has another method is counted under that method's row, never its own." The §2 evaluation (`['OPTIONS', 'POST'] -> ['POST']`) and D17, D17h and D14 red at `:481` bear out every clause. The schema pages are Starlette `Route`s (measured).
  - The `SESSIONLESS` comment (`:153-156`) says "the same set at `23cf69b7` under the cured census". Measured: `sessionless == journey 1 SESSIONLESS: True 19`.
  - The in-test comment (`:454-460`) says "HEAD and OPTIONS only where they are all a route has; no opaque mount but the build's `/assets`; the SPA key counted against the build". That is true; its wrap is ragged (A6).
- **Green.** Journey 1 is green inside the one-process run (§5: 1 of the 25, OK).
- **Its E\* membership is unchanged.** The test id at the tip is `JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG`. That is the id `exchange/TESTING_DOCTRINE.md` §8.9 admits, and its code AST equals the base's.

## 5. The runs, in one process

`4605/run4605.py`: `python3 -m unittest -v` over `test_console_route_guard test_journey_1_member_reports test_capability_ledger test_archmap`, with cwd the throwaway worktree, `SPINE_TEST_WORKER=4605` and container `spine-intake-test-pg-4605`:

```
start=2026-09-26T00:23:54Z
…/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
Ran 25 tests in 24.129s
OK
per-module test lines (-v): {'packages.spine.tests.test_console_route_guard': 8, 'packages.spine.tests.test_journey_1_member_reports': 1, 'packages.spine.tests.test_capability_ledger': 3, 'packages.spine.tests.test_archmap': 13}
wall=25.5s
exit=0
```

- The split is 8 + 1 + 3 + 13 = 25. The maker's §6 did not state the split of the other 16 between the ledger and archmap; it is 3 + 13.
- Journey 1 ran after the route guard in this process and was green. Its `SESSIONLESS` pin would have named a leaked `verb-probe` row, so no probe leaked (the maker's F4).
- **The container.** `docker ps -a … | grep -c 'spine-intake-test-pg-4605$'` gives `0` after the plant runs and again after this run. Journey 1's teardown removes it, so there was nothing left for me to remove. I touched no other container; `-4591` and `-4603` were running and I left them alone.

## 6. The checkers, gated on their own exit status (no pipe)

- `python3 evals/check_landing.py --base 23cf69b7 --head HEAD` → `check_landing(base 23cf69b7) exit=0`:
  ```
  check_landing: base 23cf69b7  head HEAD  1 commit(s)  2 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  • trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
    · 561332f declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 23c
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 66 added line(s) in 2 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
  check_landing: ✓ all five checks clean
  ```
- `python3 evals/check_landing.py --base origin/main --head HEAD` → **`exit=1`**: `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD.` **With origin/main (`df55890c`) as its base, this branch is refused.** The landing must be cut from current main and cherry-picked (A4).
- `python3 tools/archmap.py --check` → `archmap exit=0`, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- `git status --porcelain` → 0 lines, after every plant and every run, and again just before the worktree was removed.

## 7. The walls

- I opened nothing under `sheets/`, `exchange/founder-lane/` or `exchange/sealed-lane/`, nothing matching `*DOSSIER*` or `crucible/ANSWERS*`, no `.env`, and nothing in the vault.
- Every `git grep` excluded those paths, and none printed a line from one.
- **Sealed set.** `tools.session.SEALED` has 12 entries, and its intersection with the two touched paths is `set()`. `NEVER_OPEN` is `('/sheets/', '/exchange/founder-lane/', '/exchange/sealed-lane/', '/crucible/ANSWERS')`, and none is touched.
- **Person-data.**
  - check_landing's check 5 is clean over 66 added lines.
  - My own shape scan of the added lines found one hit: `+        @app.api_route("/api/console/reports/{report_id}",`. That is a decorator in the witness's docstring, a false positive by shape.
  - No email address or phone number is added. The pre-existing `VISITOR = "+15550159"` is fictional (555-01xx) and not in the diff.
- **Fictional data only.** I printed no key and no person-data. The plants read `content_text` from a test database that journey 1 seeds with fictional `example.edu` reporters, and I printed none of it.

## 8. The register entry (maker's §8), claim by claim against the bytes

| claim | verdict |
|---|---|
| `verbs()` drops HEAD and OPTIONS only beside another method, via `sorted(methods - {"HEAD", "OPTIONS"} or methods)` | **true**: §2, the AST diff and the evaluation table |
| "a Starlette `Route` adds HEAD beside GET; FastAPI's four schema pages are such routes, an `APIRoute` adds none" | **true**: the Starlette source line, APIRoute's source, and the four `Route`s measured |
| "One function, read by all three consumers" | **true**: `:307-323`, journey 1 `:417/:469`, ledger `:196/:439` |
| the new witness builds three ungated probe routes (OPTIONS, HEAD, both) and requires every verb in the census as ungated; 7 → 8 tests | **true**: `:446-469`; the AST shows 7 tests at base and 8 at tip |
| "Journey 1's three sentences stating the old rule are corrected" | **true**: `:45-52`, `:153-156`, `:454-460` |
| "No tooth removed; no assertion weakened" | **true**: all seven existing tests are AST-identical, and the census can only gain rows (§2) |
| "the census at the base (`23cf69b7`) is unchanged: 53 rows, 42 console routes, the same eight ungated" | **true**: measured (§2) |
| Why: A15 and A21 of `evidence/doors/m4-j1-2026-09-25/DOOR-4550.md`; D17 live-probed `-> 200 · words served: True`, and the route guard `Ran 7 tests … OK` | **true of the cited file**: `:560` (A15) and `:697` (A21) at the tip; the live-probe and `Ran 7` phrases are at `:501` and `:560`. I did not re-drive the live probe. |
| the controls: D17, D17h and D17ho red at the totality tooth; journey 1 red on D17 and D17h; sOLD+D17 red in four subTests with the totality tooth green; sNONE red in journey 1 on the four HEAD schema-page rows with the route guard green; plants removed, green; D14, D15 and D17 byte-identical to door 4550's | **true**: every one reproduced (§3) |
| Disclosed ceiling: `POST`+`OPTIONS` gives `POST …` alone; the gated verdict is whole; journey 1's pin does not see an OPTIONS added to an existing session-less route; the `ponytail:` comment names the upgrade | **true by evaluation and reading**: `['OPTIONS', 'POST'] -> ['POST']`; the comment is at `:231-235`. I did not plant it live (Could not verify). |
| Opaque mounts unchanged: the route guard reach-filters them by design; journey 1 refuses any but `/assets` (D15 red at `:471`); what a mount serves is seen by no census | **true**: D15 green in the route guard and red at `:471` in journey 1 |
| Revert: `git revert <landed sha>` restores the subtraction and removes the witness and the journey-1 wording; "touches no other file" | **true of `561332f2`**: it touches exactly the two files. It stays true of the landed sha only if the landed commit carries these two files alone (A4). |

The placeholders `<n>`, `<landed sha>`, `<id>`, `<verdict, path>` and `<the digest …>` are the orchestrator's to fill.

## BLOCKING

**None.**

## Advisory

- **A1. The brief's diff figures do not match the bytes.** The brief says `+53/−1` for the route guard and `+23/−10` for journey 1. `git diff --numstat 23cf69b7 HEAD` gives `52 1` and `14 9`, and the maker's §3 carries those correct figures. Take any landing message or register figure from the numstat, not from the brief.
- **A2. The maker's §3 maps the brief's `:246` to the wrong line.** The maker wrote "the brief's `:246` is now the import at `:196`".
  - At door 4550's trees (`b29ca96a`, `706582f5`), `test_capability_ledger.py:246` was `self.routes = {… _resolved()[0]}`, the consumer line, and the import was `:100`.
  - At `23cf69b7`, `:246` became `:439`, not `:196`. The maker's substance (the ledger consumes the same `_resolved()` and needs no line of its own) is right.
  - `test_capability_ledger.py` has no subtraction of its own.
- **A3. After landing, the capability ledger will contradict the bytes unless its rows move in the same landing.**
  - `exchange/CAPABILITY_LEDGER.md:227` (J-1.interrupted) still says "the route census (the route guard's `_resolved()`, every method but HEAD and OPTIONS)".
  - `:232` (J-all.privacy) says "(its `_resolved()` rows, every method but HEAD and OPTIONS)" and "an OPTIONS- or HEAD-only route and the contents of a mount are not seen (the shared census's blindness, door 4550's A15, named and not fixed)".
  - The maker's §9 "from" strings match these cells byte for byte. Merge its deltas into the base rows, witness and evidence unioned, never pasted. Consider R-OP.census (`:300`) gaining the new witness.
  - The dated evidence files that state the old blindness (`INV-JP-1.md`, `INV-JP-7.md`, `DOOR-JP-8.md`, `DOOR-4550.md`, `MAKER-4544.md`) stay as they are, append-only. A later dated line pointing back is the orchestrator's call.
- **A4. The landing.**
  - Against `origin/main` (`df55890c`) as its base, check_landing refuses this branch (exit 1, not an ancestor). The landing must be cut from current main and the commit cherry-picked.
  - `merge-tree` exits 0, but nobody has run check_landing, archmap or the four modules on the merged tree: not the maker, not me.
  - Main's drift includes a 2-line edit to `exchange/CAPABILITY_LEDGER.md`, so `test_capability_ledger` should be re-run on the cut.
  - The register entry's revert sentence ("touches no other file") holds only if the ledger and register edits land in a separate commit from `561332f2`'s two files. Word it to match the landing's actual shape.
- **A5. The divergences that remain between the consumers.** None comes from this unit, and none is made worse by it.
  - **Opaque mounts** (by design; measured).
    - The route guard keeps only mounts that could reach `/api/console` (D15 green).
    - Journey 1 requires none but the build's `/assets` (D15 red at `:471`).
    - The ledger reads only `_resolved()[0]`.
    - What any mount serves is seen by no census.
  - **Duplicate method+path keys** (pre-existing; by reading only, not driven).
    - `console_routes()` builds a dict keyed `"VERB path"` (`:311-315`), so two rows with one key keep the last row's gated verdict.
    - Journey 1 filters the row list by `_is_gated` (`:474`) before it de-duplicates into a set (`:480`), so by reading it would see an ungated duplicate the route guard's dict could mask.
    - Whether such a duplicate is served first depends on registration order. I did not establish that. This is for the bypass door (4606) or the hand to weigh, not a ground against this unit.
  - **The fold ceiling the maker disclosed** applies equally to all three consumers. An OPTIONS or HEAD added beside another method gets no row of its own; it answers through the same handler and dependant as the verb it folds into.
- **A6. Cosmetic.** Journey 1's in-test comment at `:457-460` wraps raggedly: "…Every session-less route the census" / "classifies is pinned" / "by method and path, so a new one turns this red by membership" / "alone." It is true, only uneven. The maker's §12.2 discloses that an Edit joined this comment to the next line and that the maker rewrapped it (§3.8's shape); the unevenness is what that rewrap left.

## Could not verify

- **CI.** Every run here used Python 3.14.3, FastAPI 0.141.1 and Starlette 1.3.1. CI pins Python 3.12, and a local green is not a CI green (§3.13).
- **The merged tree** (`561332f2` onto `df55890c`). Only `git merge-tree --write-tree` was driven (exit 0). I ran no module, check_landing or archmap on it.
- **A live probe of D17h (HEAD-only).** Not probed. I carry the maker's hedge in its own words: "The census red is measured; the exposure is read."
- **The fold ceiling as a live exploit.** Not planted. Only the rule's output was evaluated (`['OPTIONS', 'POST'] -> ['POST']`).
- **The maker's red-first chronology.** It is evidenced only by the maker's log contents and mtimes (red `05:35:40+0530`, green `05:35:56+0530`). I did not observe those runs. My sOLD+D17 is the independent red on the old census.
- **The duplicate-key reading in A5.** Not driven, and which of two same-key routes Starlette serves first is not established.
- **The bypass question.** Whether any check weakens, skips or acquires a bypass is door 4606's charge. Here I establish only that the census's rows can grow and never shrink or change, and that the seven existing tests are AST-identical.
- **The full oracle and the other modules** (`test_suite_integrity`, `test_tenancy_guard`) were not run, per the brief.

## Cost

- **Tokens.** About 185,000 by the session counter's remaining-budget figure: 14,987,335 after reading the brief, and 14,815,400 at 00:28:53Z, before this report was written. That is the counter's figure, not a per-call meter.
- **Tool uses.** About 45, counted by hand; not instrumented.
- **Wall time.** 00:17:48Z to about 00:30Z by `date -u`, roughly 12 minutes.
- **Runs.**
  - Plants: 7 route-guard runs and 5 journey-1 runs.
  - One four-module run.
  - Two check_landing runs and one archmap check.
  - Container `spine-intake-test-pg-4605` served the 6 journey-1 runs and was gone after each.
- **Nothing was delegated.** I spawned no agents.

SAFE
