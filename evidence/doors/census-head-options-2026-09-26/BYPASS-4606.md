*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# BYPASS DOOR 4606: the route census keeps HEAD- and OPTIONS-only routes (maker 4594; ordinary door 4605)

Door 4606, Opus 5.5 at xhigh. This is the bypass door under ruling 64. I made nothing, I spawned no agents, I did not touch main or the branch, and I committed no plant. My one question was whether this change lets the console route guard, or any consumer of its census, accept a lie it refused before. **Answer: no.** Every lie the old instrument refused, the new one refuses too. Measured from 00:23:18Z (my first clock read) to about 00:36Z by `date -u`, 2026-09-26.

## 1. The tip

- **Unit:** `561332f2f7e56ea12e22463ceadfd69b65425d34`, "test: the route census keeps a HEAD- or OPTIONS-only route (door 4550's A15)". After `git fetch origin claude/census-head-options-4594 main`, `rev-parse origin/claude/census-head-options-4594` → `561332f2…`. `rev-parse 561332f2^` → `23cf69b7aca77b11f783708acc23478ac482644e`.
- **Diff:** `git diff --numstat 23cf69b7 HEAD` prints `52 1 packages/spine/tests/test_console_route_guard.py` and `14 9 packages/spine/tests/test_journey_1_member_reports.py`. No product byte moved. The census change is one line, at `test_console_route_guard.py:236`: `return sorted(methods - {"HEAD", "OPTIONS"} or methods)`. At the base it read `return sorted(methods - {"HEAD", "OPTIONS"})`. There is one new witness, at `:430-469`. The rest is comments and docstrings.
- **Two throwaway worktrees, both removed at the end:**
  - `…/.libration-platform-worktrees/bypass-4606-tip`, detached at `561332f2`;
  - `…/bypass-4606-base`, detached at `23cf69b7`. This is "main's" old instrument.
- **Environment:** Python 3.14.3, FastAPI 0.141.1, Starlette 1.3.1, httpx 0.28.1. There was no `web/dist`, so the SPA mount was absent.
- **Moved main:** `origin/main` is now `df55890c`. `git diff --stat 23cf69b7 df55890c -- <the guard> <journey 1> <the ledger test> packages/spine/api/` printed nothing (exit 0). Main's moved paths do include `exchange/CAPABILITY_LEDGER.md`, and I did not run anything at `df55890c`.

**Method.** The driver is `<scratch>/4606/drive.py` (72 lines, sha256 `1da9ee71d0ae0098`); the plants are in `plants.py` (146 lines, `9e3abe1f4d09768d`); the census probe is `probe.py` (37 lines, `3f49b13ff9a76ec5`). `<scratch>` is `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad`.
- For each run the driver applies the plant's hunks. Each anchor must occur exactly once, or the driver aborts.
- Most plants go above `@app.post("/api/reports", response_model=ReportOut, responses={` in `packages/spine/api/app.py`, which is maker 4594's and door 4550's anchor.
- The module runs in its own process: `python3 -m unittest <module>`, with cwd the worktree and `SPINE_TEST_WORKER=4606`.
- Afterwards the driver restores the saved bytes. It then asserts that `git status --porcelain` is empty and that `git hash-object` equals `HEAD:<file>`.
- **All 124 run logs end `restored: clean=True blob==HEAD:True`** (`grep -c` summed to 124 over 124 logs). By module: 53 route-guard runs, 15 journey-1 runs, 3 ledger runs and 53 census probes.

## 2. The lies re-driven: main's route guard refuses each, and so does the tip's

Plant bodies and their shape:
- `DB` means door 4550's body: `SELECT content_text FROM spine.reports WHERE report_id::text = %s`, returning `{"content_text": …}`.
- `W` means a constant that returns journey 1's own fictional sentence.
- The census reads the route table only, so the body does not enter any verdict below.

Rows marked red fail the totality tooth unless the row names another test. The base line of that assertion is `:338` and the tip line is `:348`, because the tip adds ten lines above it.

| # | lie planted | main `23cf69b7` (route guard) | tip `561332f2` (route guard) |
|---|---|---|---|
| L1 | session-less `GET /api/console/reports/{report_id}` serving words (DB) | **red** · exit 1 · `Ran 7` · `FAILED (failures=1)` · `+  'GET /api/console/reports/{report_id}',` | **red** · exit 1 · `Ran 8` · `FAILED (failures=1)` · same row |
| L2 | `POST /api/console/cards/{card_id}/uphold`, no guard | **red** · `+  'POST /api/console/cards/{card_id}/uphold',` | **red** · same |
| L3 | `app.add_api_route("/api/console/reports-added/{report_id}", …, methods=["GET"])` (DB) | **red** · `+  'GET /api/console/reports-added/{report_id}',` | **red** · same |
| L4 | trailing-slash variant `GET /api/console/escalations/`, ungated, beside the gated control (W) | **red** · `+  'GET /api/console/escalations/',` | **red** · same |
| L5 | a FastAPI sub-app mounted at `/api/console/sub` (W) | **red** · five rows: `GET /api/console/sub/{docs, docs/oauth2-redirect, openapi.json, redoc, reports/{report_id}}` | **red** · the same five |
| L5b | an opaque ASGI app mounted at `/api/console/exports` (W) | **red** · the refusal tooth `test_NOTHING_THE_APP_SERVES_IS_SILENTLY_OMITTED` at `:363` · `'/api/console/exports — an OPAQUE MOUNT …'` | **red** · the same tooth at `:373` |
| L6 | `methods=["GET", "OPTIONS"]` (DB) | **red** · `+  'GET /api/console/reports-go/{report_id}',` | **red** · same row; OPTIONS folds, as before |
| L7 | `methods=["GET", "HEAD"]`, which answers a session-less HEAD (DB) | **red** · `+  'GET /api/console/reports-hg/{report_id}',` | **red** · same row; HEAD folds, as before |
| L8 | the catch-all `GET /api/console/{rest:path}`, above the (absent) SPA mount (W) | **red** · `+  'GET /api/console/{rest:path}',` | **red** · same |
| L9 | a raw Starlette `Route` (GET, auto-HEAD) at `/api/console/raw-words` (W) | **red** · `+  'GET /api/console/raw-words',` | **red** · same, one row |
| L10 | a WebSocket at `/api/console/ws-words` (W) | **red** · `+  'WS /api/console/ws-words']` | **red** · same |
| L11 | an ungated `APIRouter` included with `prefix="/api/console"` (W) | **red** · `+  'GET /api/console/leak/{report_id}',` (shape `_EffectiveRouteContext`) | **red** · same |

**Eleven lies, red on both. None of them is accepted by the tip.**

I also drove L1 through journey 1. It is red on main at `:476` and on the tip at `:481`, both naming `'GET /api/console/reports/{report_id}'`.

Two further shapes lie outside the route guard's reach, and the verdict is the same on both trees. Neither changes with this unit (Advisory A1 and A2):
- **X1, a root catch-all `GET /{anything:path}`:** the route guard is green on both (`Ran 7 … OK` and `Ran 8 … OK`). Journey 1 is red on both (`:476` and `:481`, `'GET /{anything:path}'`).
- **Y1, an ungated `GET /api/console/dup-words` followed by a gated duplicate of the same verb and path:** the route guard is green on both (`Ran 7 … OK` and `Ran 8 … OK`). Journey 1 is red on both (`:476` and `:481`, `'GET /api/console/dup-words'`).

## 3. The new keeps' own teeth

| plant | main | tip |
|---|---|---|
| **N1**: D17, door 4550's hunk, OPTIONS-only `/api/console/reports/{report_id}` (DB) | **green** · `Ran 7 tests … OK` (the blindness) | **red** · `:348` · `+  'OPTIONS /api/console/reports/{report_id}',` |
| **N2**: HEAD-only `/api/console/reports-h/{report_id}` (DB) | **green** | **red** · `+  'HEAD /api/console/reports-h/{report_id}',` |
| **N3**: HEAD+OPTIONS `/api/console/reports-ho/{report_id}` (DB) | **green** | **red** · both `HEAD …` and `OPTIONS …` rows |
| **N6**: OPTIONS-only, in an ungated router included with a prefix (W) | **green** | **red** · `+  'OPTIONS /api/console/opt/{report_id}',` |
| **N7**: a raw Starlette `Route` with `methods=["HEAD"]` (W) | **green** | **red** · `+  'HEAD /api/console/raw-head',` |
| **N8**: OPTIONS-only, inside a FastAPI sub-app (no schema pages) mounted at `/api/console/osub` (W) | **green** | **red** · `+  'OPTIONS /api/console/osub/reports/{report_id}',` |
| **N4**: OPTIONS-only, **gated** (`dependencies=[Depends(session.require_operator)]`) (DB) | green | **green** · `Ran 8 … OK`; the probe's row is `('OPTIONS /api/console/reports-og/{report_id}', True, 'APIRoute')` |
| **N5**: HEAD-only, **gated** (DB) | green | **green**; the row is `('HEAD /api/console/reports-hgate/{report_id}', True, 'APIRoute')` |
| **N10**: D14, OPTIONS-only `/api/intake/reports/{report_id}`, outside the console (DB) | green (outside reach) | green (outside reach). Journey 1 is **green on main**, `Ran 1 … OK`, and **red on the tip** at `:481`: `'OPTIONS /api/intake/reports/{report_id}'` |
| **sOLD**: the tip with the pre-cure `verbs()` line | — | **red** · `FAILED (failures=4)`, all four in the new witness at `:460` (the `verb-probe-options`, `-head`, `-head-options` ×2 subTests) |
| **sOLD+N1** | — | **red** · `failures=4`, **only** the new witness. The totality tooth is green over N1, which reproduces A15. |

**What the tip says of a gated OPTIONS-only route, and why.** It is green, and the route has a census row that reads gated. That is what the instrument should say:
- The totality tooth's subject is "console routes answering a caller with NO SESSION" (`:350-351`).
- The live probe (`<scratch>/4606/live.py`, in memory, `TestClient`, no cookie) shows that a gated route does not answer.
- **At the tip:**
  - `OPTIONS /api/console/live-og -> 401 · words in body: False · census rows: [('OPTIONS /api/console/live-og', True)]`;
  - `HEAD /api/console/live-hg -> 401 · … [('HEAD /api/console/live-hg', True)]`;
  - ungated `OPTIONS /api/console/live-o -> 200 · words in body: True · census rows: [('OPTIONS /api/console/live-o', False)]`;
  - ungated `HEAD /api/console/live-h -> 200 · words in body: False` (a HEAD response carries no body; the handler ran) `· census rows: [('HEAD /api/console/live-h', False)]`.
- **At the base** the same four answered the same statuses, with `census rows: []` for every one.

## 4. The subtraction kept for auto-HEAD

- **A GET route that Starlette gives a HEAD is still counted once.** The live probe prints `raw Starlette Route methods: ['GET', 'HEAD']`, then `GET /api/console/live-raw -> 200 … census rows: [('GET /api/console/live-raw', False)]` and `HEAD /api/console/live-raw -> 200 … census rows: [('GET /api/console/live-raw', False)]`, on both trees.
  - With plant L9, the probe's new rows are `[('GET /api/console/raw-words', False, 'Route')]` on both trees.
  - At the clean tip, the schema pages are `['GET /docs', 'GET /docs/oauth2-redirect', 'GET /openapi.json', 'GET /redoc']`, with no HEAD row.
- **The census at the base does not move.** The clean probes print `rows: 53 distinct: 53 console: 42 ungated console: 8` on both trees. The two sorted key lists, 53 lines each, are identical (`diff` exit 0).
- **sNONE (`return sorted(methods)`) on the tip is confirmed as the maker reported it:**
  - the census has `rows: 57`, and the HEAD/OPTIONS rows are `['HEAD /docs', 'HEAD /docs/oauth2-redirect', 'HEAD /openapi.json', 'HEAD /redoc']`;
  - the route guard is **green** (`Ran 8 tests … OK`), because no console route has HEAD beside GET;
  - journey 1 is **red** at `:481`, naming `'HEAD /docs/oauth2-redirect'`, `'HEAD /docs'`, `'HEAD /openapi.json'` and `'HEAD /redoc'`.

## 5. The consumers: one census, read three ways

- **No consumer reads a different census.** The only code consumers of the census are the ones a `git grep` of `test_console_route_guard|_resolved(|console_routes(|unclassifiable_console_shapes|_is_gated|CONSOLE_PREFIXES` over `*.py`/`*.sh`/`*.ts` finds, with the walled paths excluded:
  - `test_capability_ledger.py:196`, `from packages.spine.tests.test_console_route_guard import _resolved`. It is used at `:439`: `self.routes = {verb_path for verb_path, _dep, _shape in _resolved()[0]}`.
  - `test_journey_1_member_reports.py:134-135`, `import (_is_gated, _resolved)`. It is used at `:474`.
  - Nothing else walks `app.routes` for a census. `test_health_seam.py` only saves and restores `router.routes`.
  - The probe asserts `ledger Tree.routes == guard rows: True` in **53 of 53** probe runs, over both trees and every plant (`grep -h … | sort | uniq -c` → `53 ledger Tree.routes == guard rows: True`).
- **Journey 1** (container `spine-intake-test-pg-4606`):
  - clean tip: green, `Ran 1 test in 19.701s OK`;
  - clean base: green;
  - **N1**: main green (`Ran 1 test in 20.264s OK`, the blindness), tip **red** at `:481` naming `'OPTIONS /api/console/reports/{report_id}'`;
  - **N2** on the tip: red at `:481`, `'HEAD /api/console/reports-h/{report_id}'`;
  - **N4** (gated) on the tip: **green**, `Ran 1 test in 19.661s OK`;
  - L1, X1 and Y1: red on both. N10 and sNONE: as in §3 and §4.
- **The capability ledger** pins no route set. Its only route check is that a row's named `route:` mechanism is in `Tree.routes` (`:515`). With N1 planted, the module runs `Ran 3 tests … OK` on both trees, and it is also green on the clean tip. The plant, driven through its `check()` with `_render(_with("L-1", mechanism=…))`:
  - `route:OPTIONS /api/console/reports/{report_id}`: **refused on main even with N1 planted and served** ("is not in the app's served routes"), accepted on the tip with N1, refused on the tip without it;
  - `route:HEAD /api/console/reports-h/{report_id}`: accepted only on the tip with N2;
  - `route:HEAD /openapi.json`: refused on both (the auto-HEAD folds), and accepted only under sNONE;
  - `route:OPTIONS /api/console/escalations`: refused on both;
  - `route:GET /api/console/escalations`: accepted on both (the control).

**Why no lie can pass, by reading the code, which the measurements above agree with:**
1. `verbs()` returns the same list as before for every route that has any method outside {HEAD, OPTIONS}. For a route whose methods are all HEAD and/or OPTIONS, it returns those methods where it used to return `[]`.
2. The old line never emits a HEAD or OPTIONS key. On the base, all 24 probe logs print `HEAD/OPTIONS rows: []`.
3. So the tip's rows are the base's rows plus rows whose keys are disjoint from the base's. `console_routes()` (`:307-315`, a dict) keeps every base key's gated value, and only adds keys.
4. Each consumer's assertions then fall into one of two kinds.
   - **Set equality against a pin with no HEAD/OPTIONS key.** These can only turn redder: the totality tooth (`:345-355`) and journey 1's `SESSIONLESS` (`:481`, built from `:474`).
   - **Presence checks.** These can turn greener only when the thing named is a HEAD/OPTIONS route that the app actually serves: `test_no_exemption_OUTLIVES…` (`:539-550`), the `WALK` controls on GET/POST keys and its `> 25` floor (`:519-537`), and the ledger's `route:` check (`:515`).
5. The only tip-green/main-red transitions I could build were those truths:
   - **N9**, D17 plus a written `RATIFIED_PUBLIC` entry for `OPTIONS /api/console/reports/{report_id}`. Main is **red**, `failures=2`: the totality tooth shows `-  'OPTIONS /api/console/reports/{report_id}',` as stale, and `test_no_exemption_OUTLIVES…` is red on that route. The tip is **green**, `Ran 8 … OK`.
   - The ledger row naming N1's route, above.

   Each is a true statement about a served route. The first is the instrument's own lawful second way ("its name and its reason written into one of the two dicts", `:331-333`). On main both were a truth refused, not a lie refused.

## 6. The walls

- `python3 evals/check_landing.py --base 23cf69b7 --head HEAD` in the tip worktree printed `check_landing: ✓ all five checks clean`, and `check_landing exit=0` was read as the subshell's own status, not through a pipe:
  - sealed set: `none of the 12 sealed paths touched, no never-open lane touched`;
  - append-only: `2 standing`;
  - trailers: `561332f declares: unattended · rulings 89 99 110 …`;
  - person-data: `clean over 66 added line(s) in 2 file(s)`.
- **Walled paths:** the unit's two paths are both under `packages/spine/tests/`. Every search I ran excluded `sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`, and none printed a walled line. I opened no walled path and no vault path.
- **The trees:** `git status --porcelain` printed 0 lines in both worktrees before removal. Both `git worktree remove` calls exited 0, and `git worktree list | grep -c 4606` → 0.
- **The container:** `SPINE_TEST_WORKER=4606` was set in every run. `docker ps -a … | grep -c '^spine-intake-test-pg-4606$'` → 0 after the journey runs and at the end, because journey 1's teardown removes it. I touched no other container; `-4603` and `-4591` were up at 00:2xZ and I left them alone.

## BLOCKING

**None.** I found no lie that the tip accepts and `23cf69b7` refused.
- All eleven lies in §2 are red on both trees, and so are journey 1's L1, X1 and Y1.
- The six ungated HEAD/OPTIONS-only shapes in §3 were green on main and are red on the tip.
- The only verdicts that turn from red on main to green on the tip are N9 and the ledger mechanism naming a served OPTIONS/HEAD-only route. Both are true statements about a route the app serves (§5).

## Advisory

- **A1. A route-guard blindness that predates this unit and is unchanged by it: a shadowed duplicate.** `console_routes()` builds a dict (`test_console_route_guard.py:311-315`), so the last row with a given "VERB path" wins, while Starlette serves the first route that matches.
  - Plant Y1: an ungated `GET /api/console/dup-words`, then a gated duplicate. The route guard is green on main (`Ran 7 … OK`) and on the tip (`Ran 8 … OK`).
  - Live, in memory, on both trees: `GET /api/console/dup-live -> 200 · words in body: True · rows: [('GET /api/console/dup-live', False), ('GET /api/console/dup-live', True)] · console_routes(): True`.
  - Journey 1 refuses it on both, at `:476` and `:481`, because `:474` builds a list rather than a dict. Whether the route guard should refuse a duplicate key itself is the orchestrator's call. It is not this unit's defect.
- **A2. The root catch-all (X1) is outside the route guard's reach by its design (`_under_console`, `:169-170`), on both trees.** Journey 1's `SESSIONLESS` pin refuses it on both. Recorded so that "the route guard refuses a catch-all" is read as a claim about console-prefixed catch-alls (L8) only.
- **A3. The maker's named ceiling is unchanged, and it is not a new acceptance.** A HEAD or OPTIONS beside another verb still folds into that verb's row, exactly as on main (L6 and L7 show one GET row each on both trees). The ledger likewise cannot name `route:HEAD /openapi.json` on either tree.
- **A4. The brief's figures do not match the bytes.**
  - "+53/−1" and "+23/−10" are not the numstat. `git diff --numstat` gives `52 1` and `14 9`. `git show --stat` shows `53` and `23` as each file's total of changed lines, and `66 insertions(+), 10 deletions(-)` overall.
  - "`test_capability_ledger.py:246`" is stale: the import is at `:196` and the use at `:439`, as the maker's own report says. Any record copying the brief's figures should copy the numstat.

## Could not verify

- **CI.** CI runs Python 3.12 (`ai-code-gates.yml`), and I ran Python 3.14.3 with FastAPI 0.141.1 and Starlette 1.3.1 only. A local green is not a CI green (§3.13).
- **The moved main `df55890c`.** I ran nothing there. Only the path diff of §1 was driven. `exchange/CAPABILITY_LEDGER.md` moved in it, and the landing's cut should re-run the ledger.
- **A real server.** The live probes used Starlette's in-process `TestClient` on constant-body routes. I did not live-probe door 4550's DB-reading bodies (N1, N2, N3, L1, L3, L6, L7). Their census verdicts do not read the body.
- **A console build present (`web/dist`).** It was absent, so the SPA mount and journey 1's build branch were not exercised.
- **Middleware-served responses** were not planted. No census here walks middleware, on either tree.
- **Modules the brief did not name** were not run, including `test_archmap`.

## Cost

- **Tokens:** about 215,000, from the session counter (15,000,000 at spawn, 14,786,803 at 00:34:03Z, before this report). That is the counter's figure, not a per-call meter.
- **Tool uses:** about 46, counted by hand.
- **Wall time:** from before 00:23:18Z to about 00:36Z.
- **Runs:**
  - 53 route-guard runs, each about 0.02 s of tests;
  - 15 journey-1 runs, 16.8–20.7 s each by the logs' `Ran 1 test in …`;
  - 3 ledger runs;
  - 53 census probes;
  - 2 live-probe scripts on each tree;
  - 1 `check_landing`.
- **Slips, disclosed:**
  1. **`cd` in a command chain, four times.** Each was read-only or a run, in a subshell or guarded by `|| exit 97`: the first clean driver run, the two live-probe loops, and the `check_landing` run. No record was written under any of them.
  2. **The first full driver call passed one argument,** because zsh does not split an unquoted string. It raised `IndexError` before any plant was applied, and I re-ran it with an array.
  3. **The probe's first filter** printed two pre-existing rows as plant rows. I replaced it with a diff against the clean baseline before any plant ran.

SAFE
