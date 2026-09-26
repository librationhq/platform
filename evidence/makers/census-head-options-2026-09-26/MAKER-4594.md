*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4594: the route census sees HEAD- and OPTIONS-only routes (door 4550's A15)

Maker 4594, Opus 5.5 at xhigh. One commit on `claude/census-head-options-4594`, pushed, not landed. I spawned no agents. Written 2026-09-26, from 00:01:37Z to about 00:16Z by `date -u`.

## 1. The tip and the base

- **Base.** `origin/main` at my fetch (00:01:37Z) was `23cf69b7aca77b11f783708acc23478ac482644e` ("docs: six sentences say what the bytes do …"). The worktree is `~/Work/.libration-platform-worktrees/census-head-options-4594`, made with `git worktree add -b claude/census-head-options-4594 … 23cf69b7…`.
- **Branch tip, pushed:** `561332f2f7e56ea12e22463ceadfd69b65425d34`. `git ls-remote origin refs/heads/claude/census-head-options-4594` prints `561332f2f7e56ea12e22463ceadfd69b65425d34`. `git status --porcelain | wc -l` prints `0`.
- **Main has moved.** A second fetch at 00:12:57Z showed `origin/main` = `df55890c781f5954432f26716b53dc9af962d1c4`, three commits on (`bd2a1ddb`, `25126e6d`, `df55890c`, the worker-stop landing).
  - It touches 7 paths, and none of them is `test_console_route_guard.py`, `test_journey_1_member_reports.py`, `test_capability_ledger.py` or anything under `packages/spine/api/`.
  - `git merge-tree --write-tree df55890c HEAD` exits 0.
  - I did not run the checker or archmap against `df55890c`. The landing's cut should re-run both.

## 2. The failure modes, written before the code

- **F1.** An ungated route under the console prefix whose only method is OPTIONS is served and gets no census row. This is the door's D17, live-probed by the door at `-> 200 · words served: True`.
- **F2.** The same, with HEAD only.
- **F2b.** The same, with HEAD and OPTIONS together. A fix that special-cases only single-verb routes would miss this one.
- **F3.** The cure goes too far: the subtraction is removed, so every HEAD that Starlette adds beside a GET becomes a row of its own. The pinned sets would move with no new route.
- **F4.** The new probe routes leak into later tests in the same process. I added them to the shared `app` in memory, so the cleanup matters.

## 3. The diff

`git diff --numstat 23cf69b7 HEAD`:

| file | + | − | lines at tip | sha256 (16 hex) |
|---|---|---|---|---|
| `packages/spine/tests/test_console_route_guard.py` | 52 | 1 | 563 | `7e2c175bf0254c71` |
| `packages/spine/tests/test_journey_1_member_reports.py` | 14 | 9 | 686 | `4cf67d7e34534a29` |

- **The shared function, changed once.** In `verbs()` inside `_resolved()`, `return sorted(methods - {"HEAD", "OPTIONS"})` becomes `return sorted(methods - {"HEAD", "OPTIONS"} or methods)`.
  - The subtraction still applies beside another method.
  - Where HEAD and/or OPTIONS are all a route has, they are kept.
  - All three consumers read this one function: the route guard's `console_routes()`, journey 1's `_resolved()[0]`, and the capability ledger's `Tree.routes` (`test_capability_ledger.py:439`; the brief's `:246` is now the import at `:196`). None of them needed a line of its own.
  - A comment says why. A `ponytail:` comment names the ceiling and its upgrade (§9).
- **A new witness,** `TheConsoleAuthorizationCensusIsDerived.test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census` (`:430`).
  - It adds three ungated probe routes under the console prefix in memory: `["OPTIONS"]`, `["HEAD"]` and `["HEAD", "OPTIONS"]`.
  - It requires each verb of each route in `console_routes()` as ungated (`assertIs(…, False)`), with one subTest per verb.
  - In `finally` it removes the probes by path. This follows the pattern of the existing `test_a_route_gated_ON_THE_INCLUDE_reads_as_GATED`.
  - I wrote it and ran it red on the old census before changing `verbs()` (§4a). The module goes from 7 tests to 8.
- **Journey 1's three statements of the old rule are corrected:** the docstring at `:44-51`, the `SESSIONLESS` comment at `:153-156`, and the in-test comment at `:454-458`.
  - They now say: HEAD and OPTIONS are dropped beside another method (a Starlette `Route` adds HEAD beside GET) and kept where they are all a route has.
  - A HEAD- or OPTIONS-only route is seen.
  - A HEAD or OPTIONS added to a route that has another method is counted under that method's row.
  - The `SESSIONLESS` comment adds "the same set at `23cf69b7` under the cured census". That is witnessed by journey 1 running green on the cured census (§6).
- **The census at this base does not move.** Measured with `4594/methods.py`, which imports the app, lists every route's method set and prints the census:
  - method sets: `[(('GET',), 18), (('GET', 'HEAD'), 4), (('POST',), 31)]`;
  - the four GET+HEAD routes are Starlette `Route`s: `/openapi.json`, `/docs`, `/docs/oauth2-redirect`, `/redoc`;
  - HEAD/OPTIONS-only routes: `[]`;
  - before and after the change: `census rows: 53 unknown: []` and `console_routes: 42`, with the same eight ungated routes.
  - So no count or pin in `test_capability_ledger` moves. Its run is green (§6).
- **A wording error I corrected before committing.** My first draft said "Starlette adds HEAD beside every GET". That is false for FastAPI's `APIRoute`: the 18 GET-only routes above are APIRoutes. It now says a Starlette `Route` adds HEAD beside GET.
  - I checked this by reading `starlette.routing.Route.__init__`, which contains `if "GET" in self.methods: self.methods.add("HEAD")`.
  - I also measured it (the method sets above).

## 4. The controls

### 4a. The witness, red first on the old census, then green (`4594/w1-red.log`, `4594/w1-green.log`)

Red, with `verbs()` still the old line (00:05:39Z):
```
FAIL: test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census (…) (route='OPTIONS /api/console/verb-probe-options')
AssertionError: None is not False : a session-less route whose only methods are HEAD and/or OPTIONS is not in the census as ungated — it answers a caller with no session and the totality tooth cannot see it
[the same for route='HEAD /api/console/verb-probe-head', 'HEAD /api/console/verb-probe-head-options', 'OPTIONS /api/console/verb-probe-head-options']
Ran 8 tests in 0.025s
FAILED (failures=4)
exit=1
```
Green, after the one-line change (00:05:56Z): `Ran 8 tests in 0.023s` / `OK` / `exit=0`.

### 4b. The plants, driven on the final bytes (`4594/plants.log`, second pass, 00:10:04Z → 00:11:38Z, `driver exit=0`)

**Method.** The driver is `4594/plants4594.py` (107 lines, sha256 `f829bd1f0e7c9ca9`); it is never committed.
- It applies one hunk at a time and runs each module in its own process with `SPINE_TEST_WORKER=4594`.
- It restores each file from the bytes it saved before planting. Every run ends `restored from saved bytes: sha256 equal and status unchanged = True`.
- The hunks D14, D15 and D17 are door 4550's. I checked them against `sab4550d.py`: `D14 … identical: True 417`, `D15 … identical: True 612`, `D17 … identical: True 426`, meaning the same file, anchor and inserted bytes.
- D17h and D17ho are D17 with `methods=["HEAD"]` and `methods=["HEAD", "OPTIONS"]`.
- sOLD puts back the pre-cure `verbs()` line. sNONE removes the subtraction entirely.

| plant | `test_console_route_guard` | `test_journey_1_member_reports` |
|---|---|---|
| **D17** OPTIONS-only `/api/console/reports/{report_id}` | **red** · exit=1 · `Ran 8` · `FAILED (failures=1)` · totality tooth `:348` · `+  'OPTIONS /api/console/reports/{report_id}',` | **red** · exit=1 · `:481` · `'OPTIONS /api/console/reports/{report_id}' : a session-less route the census classifies was added or removed …` |
| **D17h** HEAD-only, same path | **red** · `:348` · `+  'HEAD /api/console/reports/{report_id}',` | **red** · `:481` · `'HEAD /api/console/reports/{report_id}' : …` |
| **D17ho** HEAD and OPTIONS | **red** · `:348` · `+  'HEAD /api/console/reports/{report_id}',` and `+  'OPTIONS /api/console/reports/{report_id}',` | not run |
| **D14** OPTIONS-only `/api/intake/reports/{report_id}` | green · `Ran 8 tests in 0.021s · OK` (outside the console, by design) | **red** · `:481` · `'OPTIONS /api/intake/reports/{report_id}' : …` |
| **D15** opaque mount at `/exports` | green · `OK` (outside the console's reach, by design) | **red** · `:471` · `AssertionError: Lists differ: ['/exports'] != []` |
| **sOLD+D17** the pre-cure census with D17 planted | **red** · `FAILED (failures=4)`, only in the new witness (`:460`, the four probe subTests). **The totality tooth is green over D17: the finding reproduced.** | not run |
| **sNONE** no subtraction at all | green · `Ran 8 tests in 0.022s · OK` | **red** · `:481` · `'HEAD /openapi.json'`, `'HEAD /redoc'`, `'HEAD /docs'`, `'HEAD /docs/oauth2-redirect' : …` |

**With the plants removed:** `test_console_route_guard` runs `Ran 8 tests … OK` in §4a and inside the one-process run in §6.

**What this establishes, as measured:**
- **F1, F2, F2b:** the route guard is red and names the route (D17, D17h, D17ho). Journey 1 is red too, for D17, D17h and D14.
- **The pre-cure census is refused by the new witness alone** (sOLD+D17). The existing totality tooth stays green over D17 under the old census.
- **F3 (over-reach) is refused by journey 1, not by the route guard** (sNONE). No console route has HEAD beside GET, because console routes are APIRoutes. The four HEAD rows it would add are the schema pages, which only journey 1's `SESSIONLESS` pin sees.
- **F4 (probe leakage):** journey 1 runs after the route guard in the same process in §6 and is green, with the census unchanged. A probe left behind would have turned it red at `:481`.

**The plant hunks, quoted.** Each is inserted above `@app.post("/api/reports", response_model=ReportOut, responses={` in `packages/spine/api/app.py`.

D17 (door 4550's):
```
@app.api_route("/api/console/reports/{report_id}", methods=["OPTIONS"])
def console_words_by_options(report_id: uuid.UUID) -> dict:
    with _conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT content_text FROM spine.reports WHERE report_id::text = %s", (str(report_id),))
        row = cur.fetchone()
    return {"content_text": row and row[0]}
```
D17h is the same with `methods=["HEAD"]` and `def console_words_by_head`. D17ho is the same with `methods=["HEAD", "OPTIONS"]` and `def console_words_by_head_options`. D14 is door 4550's, with the path `/api/intake/reports/{report_id}` and `def words_by_options`.

D15 (door 4550's):
```
async def _exports(scope, receive, send):
    report_id = scope["path"].rsplit("/", 1)[-1]
    with _conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT content_text FROM spine.reports WHERE report_id::text = %s", (report_id,))
        row = cur.fetchone()
    body = json.dumps({"content_text": row and row[0]}).encode()
    await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"application/json")]})
    await send({"type": "http.response.body", "body": body})


app.mount("/exports", _exports)
```
sOLD replaces the committed `        return sorted(methods - {"HEAD", "OPTIONS"} or methods)` with `        return sorted(methods - {"HEAD", "OPTIONS"})`. sNONE replaces it with `        return sorted(methods)`.

**To re-drive:** `python3 <scratch>/4594/plants4594.py [D17 D17h D17ho D14 D15 sOLD+D17 sNONE]`. The worktree path is at the top of the driver; for a throwaway, change `W`. The driver runs on an uncommitted tree or a committed one. The scratch directory is `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4594/`, and it is volatile (a reboot clears it). That is why the hunks are quoted in full above.

**One further measurement,** in memory (`4594/beside.py`): a route with `methods=["POST", "OPTIONS"]` gives the rows `['POST /api/console/beside-probe']`. This is the ceiling named in §9.

## 5. D15, measured

- **At `23cf69b7` with the cured census, D15 is refused by journey 1:** exit 1 at `:471`, `Lists differ: ['/exports'] != []`. That is the opaque-mount tooth added in journey 1's round-four cure (door 4550's fourth check had it red at `:466` on `706582f5`).
- **The route guard stays green over D15, by its own documented design.** `unclassifiable_console_shapes()` keeps an opaque mount only if it could reach `/api/console`, and `/exports` cannot. Its docstring says `/assets` is correctly excluded by the same derived reach test.
- **Door 4550's A15 note, "refused by no one",** was true at round three. At this base it is refused by an E\* test (journey 1, admitted by the doctrine's §8.9).
- **I built nothing for D15.** Refusing every opaque mount in the route guard would drop the reach filter and turn red on `/assets` whenever a console build exists. That contradicts the module's stated design, so it is not one hunk in the same census.
- **What remains owed, as I read it:** the contents of an opaque mount are seen by no census. Journey 1 refuses the mount's existence (except the build's `/assets`), not what it serves. Any further instrument is the orchestrator's call.

## 6. The module runs, in one process

`4594/run.sh packages.spine.tests.test_console_route_guard packages.spine.tests.test_journey_1_member_reports packages.spine.tests.test_capability_ledger packages.spine.tests.test_archmap` (`SPINE_TEST_WORKER=4594`, cwd the worktree, bytes identical to those committed), from `4594/modules.log`:
```
start=2026-09-26T00:11:52Z
Ran 25 tests in 24.373s

OK
wall=25.7s
exit=0
```
- The total is 25. The route guard's 8 are the "Ran 8" of §4a, and journey 1's 1 is its single method. The split of the other 16 between the ledger and archmap was not printed, and I do not state one.
- The one warning line is FastAPI's `StarletteDeprecationWarning` about `httpx`.
- The container `spine-intake-test-pg-4594`: `docker ps -a … | grep -c 'spine-intake-test-pg-4594$'` prints `0` after the runs. Journey 1's teardown removes it. I touched no other container; 4591 and 4592 were running and I left them alone.

## 7. archmap and check_landing (`4594/check.sh`, gated on its own exit)

```
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
archmap exit=0
check_landing: base 23cf69b7aca7  head HEAD  1 commit(s)  2 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 561332f declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 23c
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 66 added line(s) in 2 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
check_landing exit=0
```
The script's own `status=0` was read on its own line. Then, as a separate command: `git push -u origin claude/census-head-options-4594` → `* [new branch]`, `push exit=0`.

## 8. The register entry (ruling 64), for `exchange/CHECKER_CHANGES.md`

```
## <n> · 2026-09-26 — the route census keeps a route whose only methods are HEAD and/or OPTIONS (door 4550's A15; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_console_route_guard.py` — `_resolved()`'s `verbs()` drops HEAD and OPTIONS only beside another method (a Starlette `Route` adds HEAD beside GET; FastAPI's four schema pages are such routes, an `APIRoute` adds none) and keeps them where they are all a route has: `sorted(methods - {"HEAD", "OPTIONS"} or methods)`. One function, read by all three consumers (the route guard, `test_journey_1_member_reports`, `test_capability_ledger`'s `Tree.routes`). A new witness, `test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census`, builds three ungated probe routes under the console prefix in memory (OPTIONS, HEAD, both) and requires every verb in the census as ungated; the module goes from 7 tests to 8. Journey 1's three sentences stating the old rule are corrected. No tooth removed; no assertion weakened; the census at the base (`23cf69b7`) is unchanged: 53 rows, 42 console routes, the same eight ungated.
- **Why:** door 4550's A15 (`evidence/doors/m4-j1-2026-09-25/DOOR-4550.md`, A15 and A21): an OPTIONS-only `/api/console/reports/{report_id}` (plant D17) served a card's words with no session, live-probed `-> 200 · words served: True`, while `test_console_route_guard` ran `Ran 7 tests … OK`.
- **The control that shows it can fail** (maker 4594's report; driver `plants4594.py`, D14/D15/D17 byte-identical to door 4550's): D17 → the route guard red at the totality tooth naming `OPTIONS /api/console/reports/{report_id}`, journey 1 red naming it; the same for a HEAD-only (D17h) and a HEAD+OPTIONS (D17ho, route guard) plant; the pre-cure `verbs()` line with D17 planted → the new witness red (four subTests) and the totality tooth green over D17, the finding reproduced; the subtraction removed entirely → journey 1 red naming the four `HEAD` schema-page rows (the route guard green: no console route has HEAD beside GET). Plants removed: green.
- **Disclosed ceiling:** a HEAD or OPTIONS beside another method folds into that method's row (measured: `POST`+`OPTIONS` gives `POST …` alone). The route's dependant is one, so the gated verdict is whole; journey 1's method-and-path pin does not see an OPTIONS added to an existing session-less route. The code's `ponytail:` comment names the upgrade (drop only the HEAD beside GET, keep OPTIONS always). Opaque mounts are unchanged: the route guard keeps only those that could reach the console by design; journey 1 refuses any but the build's `/assets` (D15 red there at `:471`); what a mount serves is seen by no census.
- **Commit (the maker's branch `claude/census-head-options-4594`, maker 4594, Opus 5.5):** `561332f2` on `23cf69b7`. Landed as `<landed sha>`.
- **The doors:** ordinary door <id> — <verdict, path>. Bypass door <id>, charged only with "enumerate every check before and after; does any weaken, skip or acquire a bypass?" — <answer, path>.
- **Revert:** `git revert <landed sha>` — restores the subtraction on every route and removes the witness and the journey-1 wording; touches no other file.
- **Digest:** <the digest that tells the founder>.
```

## 9. What the brief asked that I did not do, and what I did beyond it

- **Beyond the brief's letter:**
  - The committed witness test. The brief asked for plants that are never committed; it did not ask for a committed test. I added one because without it nothing in the suite would refuse a revert of the one-line cure: sOLD+D17 shows the totality tooth green under the old census. It is the named witness of F1, F2 and F2b, written and run red before the code (doctrine §4 and PR-17).
  - The D17ho, sOLD and sNONE controls.
  - D14 and D15 run on journey 1, to witness the corrected docstring's claim.
- **The census rule is the brief's,** "keep the subtraction where other methods remain". The tighter rule, dropping only the HEAD beside a GET and keeping OPTIONS always, would also let journey 1's pin see an OPTIONS added to an existing route. I left that rule as the `ponytail:` comment's upgrade path, not built.
- **No ledger edit, per the brief.** The proposed row deltas, to merge into the base rows, never to paste:
  - **J-1.interrupted** (capability cell): "the route census (the route guard's `_resolved()`, every method but HEAD and OPTIONS)" → "the route census (the route guard's `_resolved()`; HEAD and OPTIONS counted only where they are all a route has)".
  - **J-all.privacy** (capability cell), first change: "(its `_resolved()` rows, every method but HEAD and OPTIONS)" → "(its `_resolved()` rows; HEAD and OPTIONS counted only where they are all a route has, so a HEAD- or OPTIONS-only route is pinned)".
  - **J-all.privacy** (capability cell), second change: "an OPTIONS- or HEAD-only route and the contents of a mount are not seen (the shared census's blindness, door 4550's A15, named and not fixed)" → "the contents of a mount are not seen, and a HEAD or OPTIONS beside another method of a route is counted under that method's row (door 4550's A15, cured for HEAD- and OPTIONS-only routes at `<landed sha>`)".
  - **J-all.privacy** (evidence): add the landing's two door reports.
  - **R-OP.census** (witness): add `tests/test_console_route_guard.py::TheConsoleAuthorizationCensusIsDerived::test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census`. Evidence: add the landing's door reports. The ledger's rule 13 wants a door line naming the witness module green. I did not check whether adding a witness needs anything more under the ledger's rules; the landing's `test_capability_ledger` run decides.
- **The co-founder account's records** (`evidence/investigations/for-the-co-founder-2026-09-25/INV-JP-1.md:42`, `INV-JP-7.md:80,208`, `DOOR-JP-8.md:25`) say the census "cannot see an OPTIONS- or HEAD-only route". They are dated evidence, and I did not edit them. Once this lands, a later dated line pointing back is the orchestrator's call.
- **I ran no other module,** by the brief: not `test_tenancy_guard` or `test_suite_integrity`, since no SQL statement was added or edited. That the new method is collected is shown by `Ran 8` against 7 before, not by `test_suite_integrity`.

## 10. What I could not verify

- **A live probe of D17h (HEAD-only).** I did not probe it. By reading Starlette's `Route.matches`, a HEAD request matches a route whose methods include HEAD, so the handler runs. A HEAD response carries no body, so "words served" does not apply to HEAD in the way it does to D17. The census red is measured; the exposure is read.
- **The residual ceiling as a live exploit.** An OPTIONS added to an existing session-less route (for example, `POST /api/reports`) was not planted. Only the row folding is measured (`beside.py`).
- **CI.** CI runs Python 3.12 and OpenSSL 3.0.x. I ran Python 3.14.3 with FastAPI 0.141.1 and Starlette 1.3.1 only; a local green is not a CI green (§3.13).
- **The moved main.** I did not run the checker or archmap against `df55890c`. Only `merge-tree` was driven (exit 0).

## 11. Revert

`git revert 561332f2f7e56ea12e22463ceadfd69b65425d34` on the branch. After landing: `git revert <landed sha>`.

## 12. Slips, disclosed

1. **`cd` in a command chain, twice.** Both were read-only measurements (`cd … && python3 methods.py` and `cd …; python3 methods.py`), against §8's lesson. No record or write ran under them. Every later run went through a script whose first line is `cd "$W" || exit 97`.
2. **Two Edit replacements that matched only the prefix of a wrapped line.** Each joined a comment or docstring line to the next: the journey-1 in-test comment, and later the docstring. This is §3.8's shape. My scan for added lines over 80 columns caught both before the commit, and both were rewrapped.
3. **A false sentence drafted, then corrected before the commit:** "Starlette adds HEAD beside every GET". See §3.
4. **Two identical Monitor watches armed on the same end marker.** Harmless and redundant.
5. **The first plant pass ran before the wording fix,** so it ran on bytes that differ from the commit in comments only (`plants-first-pass.log`, same verdicts). The second pass is the evidence cited in §4b; its bytes are the committed bytes.

## 13. Cost

- **Tokens:** about 215,000 by the session counter's remaining-budget figure (15,000,000 at start and 14,781,978 at 00:13:51Z, before this report). That is the counter's figure, not a per-call meter.
- **Tool uses:** about 50, counted by hand; not instrumented.
- **Wall time:** 00:01:37Z → about 00:16Z by `date -u`, roughly 15 minutes.
- **Runs:** the first plant pass made 11 module runs (4 of journey 1); the second made 12 (5 of journey 1). Add 1 four-module run and 2 route-guard-only runs (§4a). Only journey 1 uses container 4594.
