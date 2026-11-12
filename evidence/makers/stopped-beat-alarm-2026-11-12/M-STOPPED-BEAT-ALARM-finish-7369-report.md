*Saved verbatim from the report of maker 7369 on STOPPED-BEAT-ALARM; nothing below this line is added or removed.*

#7369 — MAKER (alarm-cure2-finish): STOPPED-BEAT-ALARM's second cure finished; maker 7367's two commits verified, its owed rows run, one manifest commit

**Status: COMPLETE.** Maker 7367's two commits hold by my own diff and program; the row's body, derived from the route's model and reader, equals the row. FD-PM is red on main merged with HEAD and green with NEWHEAD; the whole web suite is 500 of 500 on the merged tree. Every owed Python row ran on the merged tree on both interpreters, green; the alarm's module is green on 3.12 and red on 3.14 in one wall-clock guard under load, classed by its matched pair and not tied to the unit. One manifest-only commit makes NEWHEAD `330d01d33`, a fast-forward of S. Main moved twice under me; every rerun its moves called for ran on the newest tree. Nothing pushed.

Names. W the campaign folder; `<F>` = `libration-worktrees/alarm-finish-7369`: `<F>/clone` (my clone, `--reference` to the founder's checkout's object store), `<F>/s/T0`, `<F>/s/T`, `<F>/s/T2`, `<F>/s/T3` (merged trees, below), `<F>/s/nh-wt` (NEWHEAD), `<F>/s/hd-wt` (HEAD), `<F>/s/m-wt`, `<F>/s/m1-wt`, `<F>/s/m2-wt` (main at M0, M1, M2), `<F>/s/eng-M` and `<F>/s/eng-M2` (main's `tools/landing` at M0 and M2 by `git archive`), `<F>/s/hand` (the stand-in hand, a byte copy of REC), `<F>/origin-i.git`, `<F>/origin-ii.git`, `<F>/fresh-i`, `<F>/fresh-ii` (the stand-ins). `scripts/`, `evidence/`, `runs/`, `screen/`, `msgs/`, `saves/`, `probes/` are under W/7369. A = `a7da1b34d8b838444af227059b50637d62a519a5`; HEAD = `9ca1d62ca6ba803e5d155b362599b1b6016a203b`; S = `3a05af35d6fd09d35382c8d9cb49d583cd2a2fb6`; NEWHEAD = `330d01d33f27f08074f62d514624b057048988cc`; M0 = `ee6dc5920ca41ce9c4236c26bcf76e5783ea3b33` (main at my start); M1 = `35041a28b5212fe436c6e97336a378472e3c6539` (main from the A43 record's landing, read at 04:50:35Z); M2 = `c6663adb0052e9f73a803e6d7faa188678e1d136` (main from J3-STALE's landing, read at 05:37:22Z, and at the final measure). The brief's sha256 was checked before my first write (equal). STARTED reads `2026-11-12T03:58:51.199321+00:00`. Every time is from the system clock.

## Main at each measure

Command: `git ls-remote https://github.com/librationhq/platform.git refs/heads/main refs/heads/claude/stopped-beat-alarm-cure-7367 refs/heads/claude/stopped-beat-alarm-recut-8124`.
- Start, 04:00:00Z (`evidence/main-start.txt`): main `ee6dc5920…`, `-cure-7367` `3a05af35d…` (= S), `-recut-8124` `9ca1d62ca…` (= HEAD), `ls-remote rc=0`. No `db/migrations/0135_*` on main (`0135 on main: 0`; last `0134_a_page_reaches_the_named_seat.sql`). GATE-ACTIVE, DRAIN, NO-NEW-WORKERS absent; load1 16.58.
- Before the merged-tree runs, 04:08:10Z (`evidence/main-before-merged-runs.txt`): the same three lines.
- At the J3-STALE gate marker, 04:50:35Z (`evidence/main-at-gate.txt`): main `35041a28b5212fe436c6e97336a378472e3c6539` (the A43 rulings record, #384); the two unit branches unchanged.
- After J3-STALE landed, 05:37:22Z (`evidence/main-after-j3.txt`): main `c6663adb0052e9f73a803e6d7faa188678e1d136` (#385); the two unit branches unchanged.
- The final measure, 07:48:55Z (`evidence/scans-M2.txt`): main `c6663adb0…`, the two unit branches unchanged. The newest main is M2 = `c6663adb0`; the final pair is read again by the close program (`evidence/main-before-final-dries.txt`).

## Digests checked (before use; each equal to the brief's)

`evidence/digests.txt`: W/7367/FINAL.md `a33be648…` (50,414 bytes); W/7353/FINAL.md `53e235c6…`; W/8189/FINAL.md `d210b20e…`; REC's 8189 save `3d7ceee1…` (34,493 bytes, last line SAFE); REC's 7353 save `ecb48e3e…` (62,334 bytes); the four tools `r241_screen.py` e7128348…, `push_scan.py` 9e80d041…, `wall_paths.py` ec76e45b…, `person_terms.py` 2187bec7…. REC holds 23 saves matching the unit's tag; W/7367/saves 23.

## The clone and the stack check

- The brief's clone command → `clone rc=0`; the two explicit refspecs → `fetch rc=0`; `git checkout -q -b claude/stopped-beat-alarm-cure-7369 3a05af35d…` → `checkout rc=0`; porcelain 0 (`evidence/clone.txt`).
- `git log --oneline M0..S`: 14 commits, one merge (`b3ae511e4`, parents `1184e02d9` then A). `git merge-base M0 S` → A (`evidence/stack-check.txt`).
- `git fetch -q origin '+refs/heads/claude/*:refs/origin-heads/claude/*'` → `fetch-claude rc=0`, 545 refs; refs with a `/codex/` segment 0. `for-each-ref --contains` over each of the 14: `3a05af35d` and `a2e884731` are in `-cure-7367` alone; the other twelve in `-cure-7367` and `-recut-8124` alone. Both are the unit's own superseded history: no stop (g). This reads origin's heads only; it does not reach other makers' separate clones.

## The commits

| sha | parents | subject | numstat |
|---|---|---|---|
| `a2e8847319164e858f7506ee7b60eaab193576b5` (7367) | `9ca1d62ca` | Answer the stopped-beat alarm's console read in the front-door fixture's calm table | `1 0 web/src/FrontDoor.fixture.tsx` |
| `3a05af35d6fd09d35382c8d9cb49d583cd2a2fb6` (7367, S) | `a2e884731` | Record the fixture's alarm row in the manifest and the register entry, and name the unit's two newest reports in its records | `1 0 exchange/CHECKER_CHANGES.md`; `5 2 tools/landing/manifests/stopped-beat-alarm.toml` |
| `330d01d33f27f08074f62d514624b057048988cc` (mine, NEWHEAD) | `3a05af35d` | Point the manifest at its branch and final maker's report, and name the fixture row's report as not carried | `3 2 tools/landing/manifests/stopped-beat-alarm.toml` |

My message is one line, an empty line and the brief's two trailer lines (my harness gave the same two). Screened before the commit, in its own row (`msg-screen`): `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`, `exit=0`. `git commit -q -F msgs/records.txt` → `commit rc=0`, porcelain 0 (`evidence/commit.txt`). The commit's author and committer are `Claude <noreply@anthropic.com>` (given with `-c user.*`); the unit's earlier commits carry the clone's default identity (For root 5).

Files changed (NEWHEAD's blob), each line count, bytes and sha256 (16 hex):

| path | HEAD..NEWHEAD | S..NEWHEAD | lines | bytes | sha256 |
|---|---|---|---|---|---|
| `tools/landing/manifests/stopped-beat-alarm.toml` | +6 −2 | +3 −2 | 148 | 10187 | 06a312b7c39da3ab |
| `web/src/FrontDoor.fixture.tsx` | +1 −0 | — | 174 | 11784 | 62b270c2218fbd92 |
| `exchange/CHECKER_CHANGES.md` | +1 −0 | — | 3507 | 721284 | b6937c0f686d1b7c |

Revert: my commit lives only in `<F>/clone`: `git -C <F>/clone branch -f claude/stopped-beat-alarm-cure-7369 3a05af35d6fd09d35382c8d9cb49d583cd2a2fb6` (after `git -C <F>/clone worktree remove --force` of the worktrees under `<F>/s`), or `rm -rf <F>`. **Branch sha pushed: none** (root pushes).

## 1. Maker 7367's two commits, by my own diff

`evidence/item1-commits.txt`: `is-ancestor HEAD S rc=0`; `merges HEAD..S: 0`; the two commits as in the table above.
- **The fixture.** `git diff -U0 HEAD S -- web/src/FrontDoor.fixture.tsx`: one hunk `@@ -23,0 +24 @@ export const calm = {`, one added line (the alarm's row, all seven keys `null`), none removed. `git diff --stat HEAD S -- web ':!web/src/FrontDoor.fixture.tsx'` → empty (0 lines); `*.test.tsx` changed: 0.
- **Blob equality** (`scripts/blobeq2_7369.py <clone> A HEAD S`, 7367's program re-aimed; `evidence/blobeq.txt`): `(1) paths other than the three: 2177; blob-equal at NEWHEAD and HEAD: 2177; of the three, moved: ['exchange/CHECKER_CHANGES.md', 'tools/landing/manifests/stopped-beat-alarm.toml', 'web/src/FrontDoor.fixture.tsx']`; `(2) register at NEWHEAD: starts with A whole (713649 bytes) True; with HEAD whole (721014 bytes, itself A + 7365) True; then 270 bytes in 1 line(s): one added line True`; `(3) fixture: lines added 1 (inside calm True), removed 0, every other line in order True`; `BLOB EQUALITY: failures 0`, `rc=0`. (The program's labels say NEWHEAD; its fourth argument here is S.) The one register line is the file's last line, after the unit's entry, which is the file's last entry. Control (`evidence/blobeq-control.txt`): a scratch clone, one byte appended to `packages/spine/worker.py` in commit `eabba6a01` → `FAIL (1) packages/spine/worker.py: NEWHEAD != HEAD`, `BLOB EQUALITY: failures 1`, `blobeq control rc=1`, `scratch clone removed: yes`.
- **The manifest diff HEAD..S**, whole (`git diff -U0`): `branch` `-recut-8124` → `-cure-7367` (line 16); `final_maker` 7353's save → 7367's (line 96); two lane rows added after 8164's (7353's save with its sha256 `ecb48e3e…`; 8189's with `3d7ceee1…`, `last = "SAFE"`); one `checker_moves` bullet (line 141) on the fixture's console table. Shown in `evidence/item1-commits.txt`.

**The row's body, derived** (`scripts/derive_body_7369.py <clone> S probes/derived-body.json`, my own program over the syntax trees of `posture.py` and `console_api.py` at S; `evidence/derived-body.txt`):
- `BeatAlarm fields in declared order (7): ['page_id', 'raised_at', 'delivery', 'seat_ref', 'acknowledged_by', 'acknowledged_at', 'observer_looked_at']`; `defaults: [None, None, None, None, None, None, None]`; `model_config: {'extra': 'forbid'}`.
- `decorator: router.get('/beat-alarm', {'response_model': 'BeatAlarm'})`; `router: APIRouter({'prefix': "'/api/console'", 'tags': "['console']"})`; `exclude or include options on the route: []; serialization keys in model_config: []; an absent value is serialized as a null key: True`. The app is `FastAPI(title=…, version=…)` and includes the console router with no option (`app.py:51`, `:109`).
- `read_beat_alarm builds: alarm = BeatAlarm(observer_looked_at=row[0] if row else None)`; `with no stopped_beat page: if page is None: -> ['return alarm']`; with no observer look (the tenant row's column NULL, or no tenant row) every field is `None`.
- `DERIVED BODY: {"page_id":null,"raised_at":null,"delivery":null,"seat_ref":null,"acknowledged_by":null,"acknowledged_at":null,"observer_looked_at":null}`.
- Compared by program with the row parsed from S's fixture (`scripts/rowctl_7369.py <clone> S probes/derived-body.json`; its labels say "probe body" for the file it is given, here the derived body): `rev 3a05af35d: calm rows 7; alarm row at line 24; keys 7`; `row == probe body (keys in order, values): True`; the seven controls (the body less each key) each `equal False`; `ROWCTL: equal True; controls equal 0 of 7 (want 0)`, rc 0.
- Maker 7367's probe through the app (its item 1, state (i), `W/7367/probes/out-i-fictional-campus.json`): `derived == 7367 probe body (i), keys in order and values: True`. My derivation agrees with its measurement.
- `BeatAlarmRows` (`web/src/console/ConsoleShell.tsx:332-375` at S) sets the alarm for any truthy body, renders the `Beat alarm` row only when `page_id` is a string and the `Observer looked` row only when `observer_looked_at` is a string; for this body it renders neither row and not the `could not read` admission.

**No front-door assertion is lost or weakened** (`scripts/assertcount_7369.py <clone> HEAD S`; `evidence/assertions.txt`): assertion calls outside comments, per file, at HEAD and at S, and their ordered text: `FrontDoor.fallback.test.tsx` 4 and 4, `FrontDoor.fixture.tsx` 6 and 6, `FrontDoor.honest.test.tsx` 24 and 24, `FrontDoor.production-error.test.tsx` 13 and 13, `FrontDoor.production-mount.test.tsx` 71 and 71, `FrontDoor.test.tsx` 62 and 62, `a11y.test.tsx` 100 and 100, each `same calls in order True`; `ASSERTIONS: files 7; files differing 0`, rc 0. Readers of the table `calm`: the fixture's own lines 17, 55 and 56 (the console branch of `closedFetch`); `a11y.test.tsx:88` names the word in a comment; every other hit is prose in console sources. `closedFetch(` callers (text joined across lines): one with `{ console: true }`, `FrontDoor.production-mount.test.tsx:9`; the other 17 calls never set `console`, so they never reach the branch that reads `calm`. Why the row only answers a request the fixture otherwise rejects: in console mode a GET whose path is a key of `calm` gets that body (`:55-56`); any other request falls to the last branch, which pushes `<n>: <METHOD> <path>` onto `unexpected` and rejects (`:65-66` at S), and `finish` asserts `unexpected` is empty (`:90` at S, `:89` at HEAD). The row moves the alarm's GET from the last branch to the table branch; no assertion, branch or comment moved.

## 2. On the main of that hour merged with the head

**The trees** (`scripts/mktree_7369.sh`, 7367's copy: a detached worktree of main, `git merge --no-ff --no-commit`, the register = main's file whole then the head's bytes after A's whole file, the map regenerated by the tree's own `tools/archmap.py` and `--check`, committed locally, never pushed):
- T0 = M0 merged with HEAD (`evidence/T0-build.txt`): `register: M 720488 bytes + X's suffix after A 7365 bytes (25 lines) = 727853`; `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap check rc=0`; commit `2dc9fe3901e7978a46529b50979c4dbbb249aca9`, tree `763f201fd77610f575faeb5ea3fa63d817d43e05` (the tree 8189 and 7367 report); porcelain 0.
- T = M0 merged with NEWHEAD (`evidence/T-build.txt`): `register: M 720488 bytes + X's suffix after A 7635 bytes (26 lines) = 728123`; archmap byte-equal, rc 0; commit `fdca7daea6ae88ae73b26739e339dad919bd973c`, tree `36afaa1bac2e897faba77fcf555dbe2ead84112c`; porcelain 0.
- T2 = M1 merged with NEWHEAD, built when main moved (`evidence/T2-build.txt`): the same register line, archmap byte-equal, rc 0; commit `14c405c8c1bcc4a7e78dab07b9c8fcf6333f7bc2`, tree `efcdcc92bc0ea8f3838ff01c6b19982a2c8a720f`; porcelain 0.

**FD-PM** (each tree's `npm --prefix web ci` first; then `npx vitest run src/FrontDoor.production-mount.test.tsx` with cwd `web/` through the incwd runner):
- **T0, red** (row `fdpm-T0`; `runs/fdpm-T0.txt`): `FAIL  src/FrontDoor.production-mount.test.tsx > FD-PM: actual main retains static nodes and confirms only committed help navigation`; `AssertionError: unexpected requests remain visible even if caught by product: expected [ …(2) ] to deeply equal []`; received `"12: GET /api/console/beat-alarm",` and `"16: GET /api/console/beat-alarm",`; `❯ Object.finish src/FrontDoor.fixture.tsx:89:92`; ` Test Files  1 failed (1)`, `      Tests  1 failed (1)`, `exit=1`. The gate's failure, line for line (the capture's last sixty lines).
- **T, green** (row `fdpm-T`): ` Test Files  1 passed (1)`, `      Tests  1 passed (1)`, `exit=0`.

**The whole web suite on T, once** (row `websuite-T`, `runs/sh/websuite.sh`, cwd T's root; never land.sh). land.sh at M0 (`git show ee6dc5920:scripts/land.sh`): `:532` `npm --prefix web ci || die …`, `:535` `npm --prefix web test  || die "land: ✗ RED — web tests failed. Nothing committed."`, `:536` `npm --prefix web run build || die "land: ✗ RED — web build failed. Nothing committed."`. Results (`runs/websuite-T.txt`): `web ci exit=0`; ` Test Files  17 passed (17)`, `      Tests  500 passed (500)`, `web test exit=0`; build's last line `✓ built in 1.46s`, `web build exit=0`. 500 lines marked passed, 0 marked failed; no timeout, no re-run.

**The search, derived again** (my copies of 7367's two programs, wrap-safe, walled paths never read): `scripts/search_7369.py` over M0 → `SEARCH rev ee6dc5920…: paths 2140 (walled names not read 43), text files read 2138; code files with a hit 85; docs and records with a hit 132`; over S → `paths 2137 …, text files read 2135; code files with a hit 89; docs and records with a hit 133`. `scripts/tables_7369.py` (literals holding 2 or more route strings, by syntax tree for Python, by a bracket counter for `.ts/.tsx`) over M0 → `files read 378; literals holding 2+ route strings 44`; over S the one literal naming the alarm's route is `calm` (`web/src/FrontDoor.fixture.tsx:17 | object | route strings 7 | alarm route YES | bound to calm`). **Compared by program with maker 7367's outputs:** `search-M equal to 7367's`, `tables-M equal to 7367's`, `search-S equal to 7367's search-NEWHEAD`, `tables-S equal to 7367's tables-NEWHEAD` (`cmp`, byte for byte). At M0 no file names the alarm's route. M1 changed no path under `web/` or `packages/` and no engine module (`git diff --name-only ee6dc5920 35041a28b -- web packages 'tools/landing/*.py'` → 0), so the search's inputs did not move with it.

Beyond the programs I read each hit's lines at M0 by `git grep` and by a third program of my own over the test modules (`scripts/modsearch_7369.py`, item 3), which found one fence 7367's table did not name.

| path:line (at M0) | what it lists | derived or by hand | must the alarm's GET stand in it | done |
|---|---|---|---|---|
| `web/src/FrontDoor.fixture.tsx:17` (`calm`) | the console GETs FD-PM's console mount is answered with (6) | by hand | yes: the shell reads it on mount, and any request not listed is recorded unexpected | one row (`:24` at S); FD-PM red on T0, green on T |
| `web/src/a11y.test.tsx:95` (`CONSOLE_READS`), `mockConsoleReads` `:114-123` | the console reads its a11y renders answer (the same 6) | by hand | no: every other URL is answered 200 `{}`, truthy with no string `page_id` or `observer_looked_at`, so `BeatAlarmRows` renders nothing, as for the calm body | not changed (outside scope); green in the whole suite on T |
| `packages/spine/tests/test_console_route_guard.py:84` (`RATIFIED_PUBLIC`), `:159` (`DOCKETED_OPEN`), census `_resolved()` `:180` | console routes declared open; the census reads every route from the app | the open lists by hand; the census derived | no: the route is gated (`Depends(require_operator)`); the census reads it from the app | 7367's rows on its T1, green on both (cited) |
| `packages/spine/tests/test_journey_1_member_reports.py:249` (`SESSIONLESS`, 24) | every route a caller reaches with no session | by hand, compared with the census | no: gated | 7367's rows, green on both (cited) |
| `packages/spine/tests/test_journey_2_operator_accepts.py:196` (`NO_SCREEN`), `:201` (`WITH_SCREEN`), scan `:714-716` | route segments of the operator acts that must or must not appear in a non-test source under `web/src` (the fixture is such a source) | by hand | no: the alarm's read is not one of the fourteen acts; the row's text matches none of the segments | **not in 7367's table** (it sat in its "about 40 modules" row); run on T2, item 3 |
| `packages/spine/tests/test_capability_ledger.py:469, 545` | each ledger row's `route:` items, checked against the app's routes | derived (row to route) | no | 7367's rows, green on both (cited) |
| `packages/spine/tests/test_health_seam.py:118-138, 575, 706` | the app's routes in order; a tuple of unknown paths | derived; the tuple by hand | no | 3.14 7367's (cited); 3.12 run on T, item 3 |
| `packages/spine/tests/test_api.py:409-414, 528-556` | the OpenAPI document: components, two routes' responses | derived | no | run on T, both, item 3 |
| `tools/archmap.py:45` (`WALK`) | the map's routes and symbols | derived | stands by regeneration | `--check` byte-equal at NEWHEAD, T0, T, T2; `test_archmap` item 3 |
| `packages/spine/tests/test_session.py:395-415` | four reads spot-checked | by hand | no: a spot-check, not a census | run on T, both, item 3 |
| `packages/spine/tests/test_tenancy_guard.py` | a fence over every SQL statement (the route's reader among them) | derived from the source | not a route table | item 3 |
| `web/src/console/Holds.test.tsx:378` (`ACTS`) | card acts (POSTs) | by hand | no | green in the whole suite on T |
| `web/src/console/ConsoleShell.test.tsx` (`url.includes` routers) | the unit's own console mocks | by hand | already answer the alarm's read | green on T |
| other web mocks (`Dispatch`, `Escalations`, `Quarantine`, `Storm`, `Ledger`, `CaseRoom`, `Holds`, `reason`, `LateDisposition`, `ReportPage`, `FrontDoor` tests) | one panel's reads or the member page's | by hand | no: each mounts one panel or the member page, or answers every other URL itself | green on T |
| other Python modules that call several console routes (for example `test_console_dispatch`, `test_living_loop`, `test_journey_1_member_reports.py:776, 1010`, `test_session_oidc.py:871`) | the routes each test drives | by hand, per call | no: none is a census | not run (no table) |
| `packages/spine/api/app.py:109-120`, `console_api.py:268`, `session.py`, `oncall_roster.py` | the routers | the source | declared by the unit (`console_api.py:645` at S) | — |
| route or schema snapshots; `evals/` | none (no OpenAPI or route snapshot file in the tree; no eval names or derives a route) | — | — | — |

**Differences from 7367's item 4 table, row by row:** (1) `test_journey_2_operator_accepts`'s screen fence is named as its own row (7367 counted that module among the per-call modules); it reads the fixture as a non-test web source; (2) the rows 7367 marked "not run (the drain)" are run here (item 3); (3) 7367 gave `console_api.py:266` for the router; the `APIRouter(` line is `:268` at S. No row's verdict differs.

**The verdict:** the one table the unit's route breaks is the front-door fixture's `calm`, and its one row cures it; no other table, fixture or fence must list the route, so stop (b) does not fire.

## 3. The owed Python rows, the unit's witnesses, the grep

**The module list, by my own search** (NOTES 12:14 IST). The paths the two commits and mine change are the fixture, the manifest and the register. `scripts/modsearch_7369.py` over S reads every Python file under a test or eval folder (185) for the paths' own text, a walk of `web/` and a walk of the whole tree, line by line and joined: `with a hit 22` (`evidence/modsearch-S.txt`). Read hit by hit:
- read the fixture: `test_member_surface_floor` (`WEB.rglob("*")` `:406`, `os.walk(WEB.parent)` `:449`), `test_readability_floor` (`:499`), `test_console_lexicon` (`:1227`), `test_reason_visible` (`:837`), `test_journey_2_operator_accepts` (`:714-716`, non-test sources under `web/src`), and the two whole-tree readers `test_fictional_register` (`git ls-files`, `:400`) and `test_corpus` (`root.rglob("*")`, `:2932`, in the stale-refusal test);
- read the manifest or the register: `test_landing_engine` (the wording test reads every manifest's generated texts; the own-manifest test reads the register at the repository root);
- left out, each read: `test_console_design`, `test_console_freeze`, `test_console_panel_sentences` (`web/src/console` only); `test_capability_ledger` (`git ls-files` for evidence paths; 7367 ran it green); `test_appeals:832`, `test_overlay_release:2321` (a comment), `test_session_tool:1709` (walks `.py` files under `tools` and the tests), `test_crucible_boot`, `test_door_verdict` (their own scratch repositories), `test_console_ledger:660`, `test_verification:1505`, `test_your_number…:154` (the word `web` as data), `stranger_capture.py:241` (its own capture folder), `evals/check_record.py` (an instrument, not a test module).
- With the route tables of item 2 (`test_api`, `test_archmap`, `test_session`, `test_tenancy_guard`, `test_health_seam`), this is 7367's list plus **one module it lacked: `test_journey_2_operator_accepts`**.

**How the rows ran.** `scripts/drive_7369.py` (7367's driver re-pointed): one row at a time; a row starts when the one-minute load is under 100 or every poll for twenty minutes read 100 or more; GATE-ACTIVE and DRAIN polled every 5 s during a row and every 60 s before it; `SPINE_TEST_WORKER=7369`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH` the tree, `python -P -m unittest <target>` with cwd the tree; 3.14 is `/opt/homebrew/bin/python3`, 3.12 is `W/6406/venv312/bin/python`. `sh` rows run a script in `runs/sh/` (a web run, a screen, the lane test, a dry, the matched pair); their exit column is the script's, whose last line carries the inner exit. The table is generated by `scripts/rows_table_7369.py` from `runs/progress.txt` and each row's log (`evidence/rows-table.md`); load1 is `sysctl -n vm.loadavg`'s first figure. Every row from 05:35:41Z on started under the twenty-minute rule (`START-UNDER-20MIN-RULE`, high since 05:14:57Z): the one-minute load stood between 258 and 663 from then to my last row. Rows waited 3,240 s in all for the load rule.

**Which tree.** Rows up to `test_session-312` ran on T (M0 merged with NEWHEAD); main then moved to M1 and the rest of the module rows ran on T2 (M1 merged with NEWHEAD); when main moved to M2, the rows that read a path M1..M2 changed (the map: `test_archmap`; manifests: `test_landing_engine`'s two tests; whole-tree readers: `test_fictional_register`, `test_corpus`'s test), the whole web suite and FD-PM ran again on T3 (M2 merged with NEWHEAD: commit `3d809808f3b322230188abc71e1a9715974eb267`, tree `43f235d553b6a9574a4ebe0d7c596e5401549437`, archmap byte-equal, `evidence/T3-build.txt`). T..T2 and T2..T3 differ only in main's paths (M0..M1: records, a rulings file, the trail, a manifest; M1..M2: the map, one new test module, a manifest, records); none is under `web/` or the engine's code, and none is read by `test_health_seam`, `test_api`, `test_session`, `test_tenancy_guard`, the four web floors or `test_journey_2_operator_accepts`, so those rows hold for T3.

| row | interpreter | start (UTC) | load1 start | end (UTC) | load1 end | exit | Ran | last line |
|---|---|---|---|---|---|---|---|---|
| lane-three | sh | 04:03:57 | 27.91 | 04:04:47 | 42.14 | 0 | - | `lanerun exit=0` |
| webci-T0 | sh | 04:04:47 | 42.14 | 04:05:02 | 50.06 | 0 | - | `web ci exit=0` |
| fdpm-T0 | sh | 04:05:03 | 50.06 | 04:05:13 | 52.74 | 1 | - | `exit=1` |
| msg-screen | sh | 04:06:43 | 36.71 | 04:06:58 | 36.52 | 0 | - | `exit=0` |
| websuite-T | sh | 04:08:59 | 54.02 | 04:10:38 | 138.76 | 0 | - | `web build exit=0` |
| fdpm-T | sh | 04:17:40 | 84.87 | 04:17:56 | 90.47 | 0 | - | `exit=0` |
| r241-range | sh | 04:17:56 | 91.47 | 04:18:28 | 95.94 | 0 | - | `exit=0` |
| draftdry | sh | 04:18:28 | 95.94 | 04:20:26 | 120.48 | 0 | - | `branchctl exit=0` |
| test_health_seam-312 | 312 | 04:22:27 | 92.89 | 04:25:37 | 100.76 | 0 | Ran 31 tests in 180.944s | `OK` |
| test_api-314 | 314 | 04:29:39 | 98.35 | 04:33:04 | 119.61 | 0 | Ran 23 tests in 198.830s | `OK` |
| test_api-312 | 312 | 04:37:05 | 80.22 | 04:39:54 | 97.27 | 0 | Ran 23 tests in 162.708s | `OK` |
| test_archmap-314 | 314 | 04:39:55 | 97.27 | 04:40:25 | 99.58 | 0 | Ran 13 tests in 24.933s | `OK` |
| test_archmap-312 | 312 | 04:40:26 | 99.58 | 04:40:52 | 100.28 | 0 | Ran 13 tests in 21.406s | `OK` |
| test_session-314 | 314 | 04:42:53 | 98.49 | 04:45:06 | 107.58 | 0 | Ran 18 tests in 128.373s | `OK` |
| test_session-312 | 312 | 04:46:07 | 95.4 | 04:49:09 | 157.61 | 0 | Ran 18 tests in 175.019s | `OK` |
| test_tenancy_guard-314 | 314 | 04:59:50 | 32.31 | 05:03:01 | 86.53 | 0 | Ran 11 tests in 182.294s | `OK` |
| test_tenancy_guard-312 | 312 | 05:03:01 | 86.53 | 05:05:40 | 110.37 | 0 | Ran 11 tests in 152.691s | `OK` |
| test_member_surface_floor-314 | 314 | 05:14:47 | 98.27 | 05:14:56 | 103.81 | 1 | Ran 5 tests in 0.535s | `FAILED (failures=1)` |
| msf-314-main-no-ci | 314 | 05:35:41 | 258.83 | 05:35:47 | 259.32 | 1 | Ran 5 tests in 0.195s | `FAILED (failures=1)` |
| webci-T2 | sh | 05:35:48 | 259.32 | 05:36:40 | 276.34 | 0 | - | `web ci exit=0` |
| test_member_surface_floor-314-rerun | 314 | 05:36:41 | 276.34 | 05:36:53 | 279.47 | 0 | Ran 5 tests in 9.369s | `OK` |
| test_stopped_beat_alarm-314 | 314 | 05:36:53 | 279.47 | 06:22:23 | 525.29 | 1 | Ran 31 tests in 2719.511s | `FAILED (failures=2)` |
| test_member_surface_floor-312 | 312 | 06:22:24 | 525.29 | 06:22:35 | 523.79 | 0 | Ran 5 tests in 5.211s | `OK` |
| test_readability_floor-314 | 314 | 06:22:36 | 523.79 | 06:22:42 | 523.96 | 0 | Ran 4 tests in 0.147s | `OK` |
| test_readability_floor-312 | 312 | 06:24:22 | 599.51 | 06:24:30 | 602.34 | 0 | Ran 4 tests in 0.527s | `OK` |
| alarm2-rerun-T2 | sh | 06:24:33 | 602.34 | 06:34:40 | 602.16 | 0 | Ran 2 tests in 587.820s | `exit=1` |
| alarm2-HEAD | sh | 06:34:41 | 602.16 | 06:41:33 | 595.7 | 0 | Ran 2 tests in 404.767s | `exit=0` |
| test_console_lexicon-314 | 314 | 06:41:35 | 595.7 | 06:41:46 | 583.96 | 0 | Ran 17 tests in 5.287s | `OK` |
| test_console_lexicon-312 | 312 | 06:41:47 | 583.96 | 06:41:58 | 574.6 | 0 | Ran 17 tests in 9.390s | `OK` |
| test_reason_visible-314 | 314 | 06:42:39 | 553.4 | 06:50:41 | 546.07 | 0 | Ran 22 tests in 466.272s | `OK` |
| test_reason_visible-312 | 312 | 06:50:41 | 542.94 | 06:57:55 | 485.14 | 0 | Ran 22 tests in 425.105s | `OK` |
| test_journey_2_operator_accepts-314 | 314 | 06:57:56 | 485.14 | 07:04:02 | 444.78 | 0 | Ran 1 test in 355.635s | `OK` |
| test_journey_2_operator_accepts-312 | 312 | 07:04:03 | 444.78 | 07:07:48 | 339.74 | 0 | Ran 1 test in 217.738s | `OK` |
| draftdry-M2 | sh | 07:07:49 | 339.74 | 07:09:26 | 316.61 | 0 | - | `final2 exit=0` |
| websuite-T3 | sh | 07:09:26 | 316.61 | 07:10:56 | 376.32 | 0 | - | `web build exit=0` |
| fdpm-T3 | sh | 07:10:56 | 376.32 | 07:11:07 | 356.64 | 0 | - | `exit=0` |
| test_archmap-314-T3 | 314 | 07:11:07 | 356.64 | 07:11:32 | 343.02 | 0 | Ran 13 tests in 23.052s | `OK` |
| test_archmap-312-T3 | 312 | 07:11:33 | 343.02 | 07:12:09 | 333.12 | 0 | Ran 13 tests in 30.278s | `OK` |
| test_fictional_register-314 | 314 | 07:12:09 | 333.12 | 07:13:10 | 284.85 | 0 | Ran 13 tests in 58.171s | `OK` |
| websuite-T3-rerun | sh | 07:13:10 | 284.85 | 07:14:22 | 319.69 | 0 | - | `web build exit=0` |
| test_fictional_register-312 | 312 | 07:14:22 | 319.69 | 07:15:28 | 299.55 | 0 | Ran 13 tests in 61.292s | `OK` |
| test_corpus-stale-314 | 314 | 07:15:44 | 292.0 | 07:15:54 | 286.47 | 0 | Ran 1 test in 3.465s | `OK` |
| test_corpus-stale-312 | 312 | 07:15:54 | 286.47 | 07:16:00 | 283.71 | 0 | Ran 1 test in 3.056s | `OK` |
| landing-wording-314 | 314 | 07:16:00 | 283.71 | 07:16:20 | 275.78 | 0 | Ran 1 test in 15.027s | `OK` |
| landing-wording-312 | 312 | 07:16:21 | 275.78 | 07:16:47 | 282.26 | 0 | Ran 1 test in 23.335s | `OK` |
| landing-ownmanifest-314 | 314 | 07:16:47 | 282.26 | 07:16:58 | 281.03 | 0 | Ran 1 test in 7.278s | `OK` |
| landing-ownmanifest-312 | 312 | 07:16:58 | 281.03 | 07:17:08 | 317.86 | 0 | Ran 1 test in 7.808s | `OK` |
| test_stopped_beat_alarm-312 | 312 | 07:17:08 | 317.86 | 07:48:44 | 241.1 | 0 | Ran 31 tests in 1889.468s | `OK` |
- Stopped by me, no row running: the driver at 04:51:14Z and 05:18:20Z (gate and tree changes above). No row was killed for a marker.

**7367's green rows, cited, not re-run.** `test_console_route_guard`, `test_journey_1_member_reports`, `test_capability_ledger` on both and `test_health_seam` on 3.14 ran on 7367's T1 (M0 merged with S). They read no path my commit changes (the manifest) and none M0..M2 changed (M0..M2 touched no path under `web/`, `packages/` but one new test module, which none of them imports). Verified by its run files (`W/7367/runs/<row>.txt` and its `progress.txt`): `test_console_route_guard-314 | Ran 9 tests in 0.097s | OK`, `-312 | Ran 9 tests in 0.077s | OK`; `test_journey_1_member_reports-314 | Ran 1 test in 93.978s | OK`, `-312 | Ran 1 test in 139.783s | OK`; `test_capability_ledger-314 | Ran 3 tests in 3.491s | OK`, `-312 | Ran 3 tests in 3.818s | OK`; `test_health_seam-314 | Ran 31 tests in 114.397s | OK`; each `END … rc=0`.

**Reds and their pairs.**
- `test_member_surface_floor-314` on T2 (`FAILED (failures=1)`): `test_the_BUILT_page_serves_the_reviewed_header_before_the_root`, whose precondition reads `web/node_modules/vite/bin/vite.js is missing: run npm ci in web/ first` (T2 had no `npm ci` yet; slip 3). The pair: the same module at M1 (`<F>/s/m1-wt`, no `npm ci`) → the same test, the same message, `FAILED (failures=1)`; after `webci-T2`, the one re-run on T2 → `Ran 5 tests in 9.369s`, `OK`. Class: a missing precondition of the tree, not the unit. The 3.12 row then ran green.
- `test_stopped_beat_alarm-314` on T2 (`Ran 31 tests in 2719.511s`, `FAILED (failures=2)`, load 279 at its start and 525 at its end): `test_W_db_down_an_observer_that_read_first_keeps_its_episode_with_no_new_beat` (line 596: its own reachability guard, no consistent read inside the stale bound, so the path under test was not reached; a wall-clock bound) and `test_W_observer_dies_the_next_worker_beat_pages_observer_silent` (a count `2 != 1` of a beat summary). The matched pair (row `alarm2-*`, the two tests alone, 3.14): on T2 → `Ran 2 tests in 587.820s`, `FAILED (failures=1)`, the first test again at line 596 with the same message, the second green; on HEAD's own tree (`<F>/s/hd-wt` at `9ca1d62ca`) → `Ran 2 tests in 404.767s`, `OK`; both at load about 600. The red that remains is the reachability guard at the wall clock. It is not tied to the unit: the unit is on both sides of the pair, and T2 differs from the tree on which reader 8189 ran this module whole and green on both interpreters (T0's tree `763f201fd776`, 8189's T) in no path under `packages/`, `db/` or `tools/*.py` (`git diff --name-only <T0> <T2> -- packages db 'tools/*.py'` → 0; the 12 paths that differ are records, two manifests and the fixture). Maker 7353 classed the same guard red at load 301 the same way. No stop (f).
- `websuite-T3` (`Test Files  4 failed | 13 passed (17)`, `Tests  4 failed | 496 passed (500)`, load 316 to 376): four axe tests, each `Error: Test timed out in 5000ms.` (`CaseRoom.test.tsx`, `Dispatch.test.tsx`, `Ledger.test.tsx`, `Quarantine.test.tsx`, each `finds no violation on …`); no assertion failure. The one re-run (row `websuite-T3-rerun`): ` Test Files  17 passed (17)`, `      Tests  500 passed (500)`, `web test exit=0`, build `✓ built in 1.24s`, `web build exit=0`. Class: 5-second timeouts under load.

**The cross-unit grep** (`scripts/crossunit_7369.py`; `evidence/crossunit.txt`). Each named unlanded head on origin (`claude/*` only, read by git at its tip), the paths it changes since its merge base with M0, met with the unit's 21 paths and with the 25 files the unit's tests import or read, and its added lines naming the alarm (`beat-alarm`, `beat_alarm`, `stopped_beat`, `0135`):

| head (tip) | paths changed | meets the unit's paths | meets what the unit's tests read | added lines naming the alarm |
|---|---|---|---|---|
| `rulings-record-a43-recut-8178` (`62e3edd80`; landed as #384) | 3 | 0 | 0 | 0 |
| `j3-stale-recut-7358` (`94f6e241b`; landed as #385) | 3 | `ARCHITECTURE_MAP.md` | 0 | 0 |
| `engine-admits-codex-recut-8186` (`22df68cf4`) | 7 | `exchange/CHECKER_CHANGES.md` | 0 | 0 |
| `gate-poll-union-8179` (`dbe2cd8d5`) | 5 | `exchange/CHECKER_CHANGES.md` | 0 | 0 |
| `bare-help-danger-recut-7350` (`c299282a8`) | 7 | `ARCHITECTURE_MAP.md` | `packages/spine/api/app.py` | 0 |
| `beat-clock-2-recut-7349` (`ab4a40f27`) | 12 | `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` | `packages/spine/api/app.py`, `packages/spine/worker.py` | 0 |
| `rp-1-recut-7365` (`69636f4bd`) | 9 | `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` | `packages/spine/api/app.py` | 0 |
| `c-hr2-tell-first-7364` (`66cecf910`) | 5 | `ARCHITECTURE_MAP.md` | 0 | 0 |
| `login-log-1-recut-7355` (`62dcfea62`) and `-7352` (`f710c05e2`) | 14 each | `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` | `packages/spine/api/session.py` | 0 |

The unit's tests read for pins another unit could move: hex digests of 16 or more characters, none; integer-literal expectations: `test_stopped_beat_alarm.py:211, 854, 1225, 1264, 1269, 1307` (HTTP status codes 200 and 401), `ConsoleShell.test.tsx:738` (a hold constant, 3000), `Dispatch.test.tsx:450` (a hold constant, 900); whole-population reads (rglob, `ls-files`, the register, the migrations folder, a route table): none. The map and the register are rowed both-sides paths regenerated or appended at landing. **What the grep cannot settle: BC2-beat-clock-2 changes `worker.beat` and `worker._dispatch` (`worker.py`, hunks in `_dispatch`, `_resume_stranded` and `beat`), and the alarm's tests call `worker.beat` (`test_stopped_beat_alarm.py:215-216`) and `worker._seal`.** No pinned value of the alarm's tests is a count or digest BC2 names, but whether BC2's change to `beat` moves any alarm verdict is not established here: neither unit has been run merged with the other. Whichever of the two lands second owes the alarm's module on main merged with it.

## 4. The manifest commit, the saves and the lane test

**The saves** (`evidence/saves.txt`). W/7367/saves' 23 files copied with `cp -p`: each `7367-saves equal` and `REC equal` (`cmp`); none re-made. Maker 7367's save made new: the unit-form line naming maker 7367, one empty line, W/7367/FINAL.md's bytes unchanged → `M-STOPPED-BEAT-ALARM-fixture-7367-report.md`, 50,530 bytes, sha256 `e5bc7555e5e3f751caa22024e003a06593e289e16a01c884b9e89dbe4034290a`; REC holds no save of that name. `scripts/saveslist_7369.py W/7369/saves` → every save `cmp equal | first line unit form`, `SAVES: saves 24 not equal 0`, rc 0; control (the same check over 7367's save with one byte changed) → `cmp DIFFERS`, `SAVES: control 1 not equal 1`, rc 1. My own save is made after this file's last byte (COMPLETION.json).

**The lane test** under M0's engine (`scripts/lanerun_7369.sh` → `scripts/lane_7369.py`, the installed screen in `--textfile` mode against M0, `carry.guard` reading M0's worktree; row `lane-three`; `evidence/lane-three.txt`):
- `M-STOPPED-BEAT-ALARM-fixture-7367-report.md | bytes 50530 | sha256 e5bc7555e5e3f751… | read as maker 7367 None | last INCOMPLETE | screen rc 0 [FAILING HITS: 20 | by class: {'NEW': 1, 'PRIOR': 19} …] | NEW 1 | guard passes | tilde-path lines 0 | temp-folder lines 1 [224] | person_terms rc 0 ['person terms: NEW 0 in 1 file(s)'] | home substitutions at carry 0 | placed not_carried`. The NEW row is one run of 24 characters on line 265 of the carried form (the save's line 265, the report's line 263), class T2; its words are not printed here. The temp-folder line is the save's line 224 (the report's slip 3). Person terms NEW 0, so this is not stop (d): the save goes to `not_carried`, with the reason main's own precedent gives for the same class (this manifest's row for `INV-STOPPED-BEAT-ALARM-8119.md`, copied byte for byte by the edit program).
- `M-STOPPED-BEAT-ALARM-cure-7353-report.md | bytes 62334 | sha256 ecb48e3e41dc3439… | read as maker 7353 None | last INCOMPLETE | screen rc 0 [FAILING HITS: 16 | by class: {'PRIOR': 16} …] | NEW 0 | guard passes | … | placed lane` → as at S, a maker row with no `last`.
- `DOOR-STOPPED-BEAT-ALARM-banner-r2-8189.md | bytes 34493 | sha256 3d7ceee161dc8d17… | read as door 8189 2 | last SAFE | screen rc 0 [FAILING HITS: 17 | by class: {'PRIOR': 17} …] | NEW 0 | guard passes | … | placed lane` → as at S, `last = "SAFE"`, its save's last line.
- Order: `lane` keeps 8164, 7353, 8189 in STARTED order, as at S; `not_carried` gains 7367's row last, after 8173's (8173 STARTED 2026-11-11T16:08:14Z; 7367 `2026-11-12T02:22:04.954711+00:00`). Every other row is as at S.

**The manifest commit** (`scripts/manifest_edit_7369.py`, each edit anchored on exactly one existing line: `edits 3; why copied from 8119's row (87 chars)`; `git diff -U0 S NEWHEAD`, whole, `evidence/manifest-diff-S-NH.txt`):
```
@@ -16 +16 @@
-branch = "claude/stopped-beat-alarm-cure-7367"
+branch = "claude/stopped-beat-alarm-cure-7369"
@@ -96 +96 @@
-final_maker = { path = "exchange/session-2026-10-11-claude/M-STOPPED-BEAT-ALARM-fixture-7367-report.md", sha256 = "at-dry" }
+final_maker = { path = "exchange/session-2026-10-11-claude/M-STOPPED-BEAT-ALARM-finish-7369-report.md", sha256 = "at-dry" }
@@ -122,0 +123 @@ not_carried = [
+  {path = "exchange/session-2026-10-11-claude/M-STOPPED-BEAT-ALARM-fixture-7367-report.md", why = "the ruling-text screen classes a run in its bytes as new, so the hand keeps it back"},
```
(hunk headers' section text shortened here.) `[unit].base` stays A; every other key, table, row and comment line is as at S. No mojibake (a count of the double-encoding lead character over the manifest → 0).

**`[unit].branch`, as the engine reads it** (`tools/landing/checks.py:153-161` at M0: `head = remote_head(d, c.u["branch"])`, refusing `--tip … is not the head of <branch> on origin`). Under stand-in i's own engine (`scripts/branchctl_7369.sh`, re-aimed at NEWHEAD; row `draftdry`; `evidence/branchctl.txt`): (a) a scratch copy whose branch names one that does not exist (2 lines differ) → `REFUSE: --tip 330d01d33 is not the head of claude/stopped-beat-alarm-no-such-branch-7369 on origin (no such branch)`; (b) the committed manifest with the branch removed from the stand-in origin → `REFUSE: --tip 330d01d33 is not the head of claude/stopped-beat-alarm-cure-7369 on origin (no such branch)`; (c) the committed manifest with the branch at NEWHEAD → `CHECK: every pre-merge refusal passed for STOPPED-BEAT-ALARM on main at ee6dc5920; register entry 56 is next; nothing written` (with `[unit].base` = A); `fresh-i porcelain after: 0`.

**The names, as M0's engine reads them** (`scripts/names_7369.py <F>/s/eng-M <draft saves>`; `evidence/names-draft.txt`): `M-STOPPED-BEAT-ALARM-finish-7369-report.md | kind maker | door_of (7369, None) | longest run 39 | runs of 43 0 | guard_name passes`; `M-STOPPED-BEAT-ALARM-fixture-7367-report.md | kind maker | door_of (7367, None) | longest run 40 | runs of 43 0 | guard_name passes`; `M-STOPPED-BEAT-ALARM-cure-7353-report.md | … door_of (7353, None) | longest run 37 | … | guard_name passes`; `DOOR-STOPPED-BEAT-ALARM-banner-r2-8189.md | kind door | door_of (8189, 2) | longest run 38 | … | guard_name passes`. The engine admits the brief's name for my save.

**The record checks** (`scripts/records_7369.py <NEWHEAD's manifest> <F>/s/hand`; the hand a byte copy of REC, `diff -rq` rc 0, 2,735 files, walled names 0, plus 7367's save and a 321-byte DRAFT of mine; `evidence/records-draft.txt`): `(a) decisions rows 0`; `(b) files under the glob 25; opening in the unit form 25`; `(c) lane rows 14, door rows with last 9`; `(d) glob files 25 named 25 equal True unnamed [] missing []`; `RECORDS: failures 0`, rc 0. Controls (`scripts/recctl_7369.py`, a scratch copy, removed after): `decisions row door 7369: NO DOOR- save`, `(b) M-STOPPED-BEAT-ALARM-8059-report.md: NOT in the unit form`, two `pin or last DIFFERS`, `unnamed ['M-STOPPED-BEAT-ALARM-9999-report.md']`, `RECORDS: failures 5`, `records control rc=1`, `scratch removed: True`. The same checks over the hand with my real save run after this file's last byte (COMPLETION.json `records_final`).

**The two sentences maker 7367 added, swept against the main of my hour.** The `checker_moves` bullet (manifest line 141) and the dated register line (`exchange/CHECKER_CHANGES.md:3507`) each say the fixture answers the console's alarm read with the body the route returns for a campus with no stopped-beat page and no observer look, and that no assertion moves. Over the whole population: the fixture answers that read only in console mode, and the 17 calls outside console mode are green in the whole suite on T, so none of them is sent the read unanswered; the body is the derived one above; no assertion moved (item 1). M0 and M1 changed neither the fixture, its callers, the route nor `posture.py` (both-sides, item 5; M1 touched no path under `web/` or `packages/`). Neither sentence is false on the main of my hour.

## 5. The engine, the dries and the scans

**archmap** at NEWHEAD (`python3 -B tools/archmap.py --check` with cwd `<F>/s/nh-wt`; `evidence/archmap-NEWHEAD.txt`): `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit=0`, porcelain 0. No stop (e).

**check_landing** on 3.12 (`scripts/check_landing_run_7369.py A NEWHEAD`, cwd my clone at NEWHEAD; `evidence/check_landing-A-NEWHEAD.txt`): `check_landing: base a7da1b34d8b8  head 330d01d33f27  15 commit(s)  21 path(s)`; `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`; `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer`; `• trailers: ✗ REFUSED 15 commit(s), parsed by `git interpret-trailers --parse``; `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`; `• person-data: ✓ clean over 2526 added line(s) in 21 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`; `• T3 trail: ✓ chain verifies over 33 row(s) at head (33 at base, its bytes kept as a prefix); 0 governed path(s) touched`; `check_landing: ✗ REFUSED — check(s) 3`; `exit=1`. Check 3 refusing on a maker head is KNOWN-ROOT. The range touches no governed path, so no trail row is owed.

**The both-sides set** (`scripts/both_7369.sh`, the two name lists under `LC_ALL=C`):
- over (A .. M0) and (A .. NEWHEAD) (`evidence/both-sides.txt`): `merge base a7da1b34d…`; `main paths 15 head paths 21`; `both-sides ARCHITECTURE_MAP.md: row`, `both-sides exchange/CHECKER_CHANGES.md: row`, `both-sides without a row: 0`; main changed none of the unit's six test modules, the fixture or FD-PM's test since A (each `0`).
- over (A .. M1) and (A .. NEWHEAD) (`evidence/both-sides-35041a28b.txt`): `main paths 22 head paths 21`; the same two paths, each with its row; `both-sides without a row: 0`; the same eight `0` lines. No `0135_*` on M1. No stop (c).

**The DRAFT pair** (labelled DRAFT: over a 321-byte DRAFT of my save in the stand-in hand, not final; row `draftdry`, `scripts/final2_7369.sh DRAFT`; `evidence/dries-DRAFT/dries.txt`; local date 2026-11-12). Stand-in i is M0. Stand-in ii is M0 plus one `land:`-form commit `f8dd71e2230141c98d2427a1702b4fac23410e75` (identity `standin-7369` at example.edu, date 2026-11-10), scanned before any update-ref (`evidence/standin-ii-scan.txt`): `push set ee6dc5920..f8dd71e22: 4 objects {'commit': 1, 'tree': 2, 'blob': 1}; commits 1`, `walled paths: 0`, `hits by class: none`, `push_scan rc=0`; `wall paths: 0 of 1 changed paths; control-character paths: 0`, `wall_paths rc=0`. NEWHEAD placed in each stand-in origin under `claude/stopped-beat-alarm-cure-7369`.
- (i) DRAFT: `DRAFT-i-main check exit=0: CHECK: every pre-merge refusal passed for STOPPED-BEAT-ALARM on main at ee6dc5920; register entry 56 is next; nothing written`; `DRAFT-i-main dry exit=0: PACKAGE 53c330f5e106313a — …`; `FINAL MAKER: exchange/session-2026-10-11-claude/M-STOPPED-BEAT-ALARM-finish-7369-report.md at sha256 5d746dd257618d3c, pinned at this dry run (the manifest says at-dry)`; `i clone porcelain after: 0`.
- (ii) DRAFT: `DRAFT-ii-main check exit=0: CHECK: every pre-merge refusal passed for STOPPED-BEAT-ALARM on main at f8dd71e22; register entry 57 is next; nothing written`; `DRAFT-ii-main dry exit=0: PACKAGE ac211b428005310c — …`; the same FINAL MAKER line; `ii clone porcelain after: 0`.
- The dry's banner names 7367's report as not carried (`banner-wrapped.txt:118` of the DRAFT output).
- This pair ran on M0, before main moved; the final pair runs on the main of the final measure.

**The three scans** from my clone (counts and locations only; `evidence/scans.txt`; tool digests as above):
- **9ca1d62ca..NEWHEAD**: `push set 9ca1d62ca..330d01d33: 19 objects {'commit': 3, 'tree': 12, 'blob': 4}; commits 3`, `walled paths: 0`, `hits by class: {'person-data:email': 3}` at the three messages, `push_scan rc=0`; `wall paths: 0 of 3 changed paths; control-character paths: 0`, `wall_paths rc=0`; `person terms: NEW 0, INHERITED 0, over 19 new object(s) of 9ca1d62ca..330d01d33`, `person_terms rc=0`; `scripts/a3class_7369.py`: each message `email hits 1; without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True`, `a3class rc=0`.
- **M0..NEWHEAD**: `push set ee6dc5920..330d01d33: 127 objects {'commit': 15, 'tree': 75, 'blob': 37}; commits 15`, `walled paths: 0`, `hits by class: {'person-data:email': 15}`, one per message, `push_scan rc=0`; `wall paths: 0 of 84 changed paths; control-character paths: 0`, `wall_paths rc=0`; `person terms: NEW 0, INHERITED 0, over 127 new object(s) of ee6dc5920..330d01d33`, `person_terms rc=0`; each of the fifteen messages as above, `a3class rc=0`. None of the fifteen is main's (the unit's twelve, 7367's two, mine); main's commits enter through the merge `b3ae511e4` and are ancestors of M0, so outside the range.
- **Control** (`evidence/scan-control.txt`): a scratch clone, one throwaway commit `5ff84cab3` over NEWHEAD adding a fictional file under a walled folder → `wall paths: 1 of 1 changed paths`, `wall_paths control rc=1`; push_scan's printed line `walled paths: 1`; `scratch clone removed: yes`.
- **For root's wording ledger only (the installed screen):** my commit message, `--textfile`, before the commit (row `msg-screen`): `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`, `exit=0`. Range mode over 9ca1d62ca..NEWHEAD (row `r241-range`): `T1 lines 18 messages 3  T2 added non-empty lines 8`, `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 3`, `exit=0`.

**The final pair** over my real save, on the main of the final measure (07:48:55Z: main `c6663adb0…`, unchanged since 05:37:22Z; stand-in i = `c6663adb0`, stand-in ii = it plus `land:`-form commit `cfb8f2d29c8e2090fc52dc6e8d2031063c4f86ec`, scanned before any update-ref: `push set c6663adb0..cfb8f2d29: 4 objects …; commits 1`, `walled paths: 0`, `hits by class: none`, `wall paths: 0 of 1 changed paths; control-character paths: 0`, `evidence/standin-ii-scan-M2.txt`): run by `scripts/completion_7369.py` after this file's last byte; its CHECK, FINAL MAKER and PACKAGE lines, labelled (i) and (ii) with the local date, are in `evidence/final-dries.txt` and COMPLETION.json (`final_dries`), since a file cannot carry the package of a dry over its own save.

**The second DRAFT pair, on M2** (row `draftdry-M2`, the same 321-byte DRAFT save; `evidence/dries-DRAFT-M2/dries.txt`; local date 2026-11-12): (i) `DRAFT-M2-i-main check exit=0: CHECK: every pre-merge refusal passed for STOPPED-BEAT-ALARM on main at c6663adb0; register entry 56 is next; nothing written`; `DRAFT-M2-i-main dry exit=0: PACKAGE d441c62f849bd34c — …`; (ii) `DRAFT-M2-ii-main check exit=0: CHECK: every pre-merge refusal passed for STOPPED-BEAT-ALARM on main at cfb8f2d29; register entry 57 is next; nothing written`; `DRAFT-M2-ii-main dry exit=0: PACKAGE 01dff39003f75ed5 — …`; each with the same FINAL MAKER line (`…finish-7369-report.md at sha256 5d746dd257618d3c, pinned at this dry run`); both stand-in clones' porcelain 0 after. Neither landing since M0 took a register entry, so entry 56 stays next.

**The scans over the main of the final measure, c6663adb0..NEWHEAD** (`evidence/scans-M2.txt`, each tool under `-I -B`): `push set c6663adb0..330d01d33: 127 objects {'commit': 15, 'tree': 75, 'blob': 37}; commits 15`, `walled paths: 0`, `hits by class: {'person-data:email': 15}`, `push_scan rc=0`; `wall paths: 0 of 96 changed paths; control-character paths: 0`, `wall_paths rc=0`; `person terms: NEW 0, INHERITED 0, over 127 new object(s) of c6663adb0..330d01d33`, `person_terms rc=0`; a3class: 15 of 15 messages with every address on its Co-Authored-By line, `a3class rc=0`; none of the 15 commits is an ancestor of `c6663adb0` (none is main's).

## Gate and pull-request waits; containers

- GATE-ACTIVE (the J3-STALE gate; the marker's own line names it, set 10:19:31 IST = 04:49:31Z): my driver first saw it at 04:50:10Z and last at 04:58:49Z; `GATE-WAIT-END … 04:59:49Z`. No row of mine ran while it stood (the row before it ended 04:49:09Z; the next started 04:59:50Z). Wait: 04:50:10Z to 04:59:49Z, **9 min 39 s**; my mandatory stop moves from 08:58:51Z to 09:08:30Z.
- Pull requests: the A43 record's (#384) merged at 09:45:36 IST (04:15:36Z, root's entry of 09:47 IST), between my measure at 04:08:10Z and my first DRAFT pair at 04:18:28Z, which ran on stand-ins of M0 (so that pair is on a main three minutes stale; I read the move at 04:50:35Z, and a second DRAFT pair runs on the newest main); J3-STALE's (#385) was open while my rows ran and merged before my final pair (main `c6663adb0` at 05:37:22Z). No `check` or `dry` of mine met an open pull request; waits 0.
- Driver stops of my own (no row running each time, `runs/progress.txt`): 04:51:14Z, to re-point the pending rows at T2 when main moved; 05:18:20Z, to put a web `ci` row and the matched pair before the next row.
- Containers: only `spine-intake-test-pg-7369` and `spine-scratch-pg-7369`, created by the rows and removed by the driver after each (`docker rm -f -v`). At 07:48:55Z, `docker ps -a --filter name=-7369` → 0 lines.

## Slips

1. One `git show` joined a revision to a path through an unbraced zsh variable (`$S:web/…`); the colon modifier broke it, git failed and wrote nothing; re-run braced.
2. I ran `push_scan.py` and `wall_paths.py` as their usage lines give them, `python3 -I` without `-B`; importing main's engine from my `<F>/s/eng-M` copy wrote a `__pycache__` folder there (my own throwaway copy, removed). Every later call of those two tools carried `-B`.
3. Row `test_member_surface_floor-314` ran on T2 before T2 had `web/node_modules` (I built T2 and did not run `npm ci` in it first); it failed its precondition (item 3). Classed by its pair; the web `ci` row now precedes every row on a new tree.
4. My commit's identity is `Claude <noreply@anthropic.com>`, set on the command line; the unit's earlier commits carry the clone's default identity. Not a rewrite; root may prefer one form (For root 5).
5. Background waits of mine (the harness's `run_in_background`) wrote their output under the harness's own task folder, not by my hand.
6. The first wait loop I wrote matched the intended red of `fdpm-T0` and returned at once; re-written to exclude it.

## Self-check

- A production byte moved: no (item 1 blob equality: 2,177 of 2,177 paths other than the three equal at HEAD and S; my commit moves the manifest alone, `git diff --stat S NEWHEAD`: 1 file).
- A fixture byte outside the one row moved: no (blob equality (3)).
- A byte maker 7367 committed changed: no (NEWHEAD is S plus one commit; `git diff --stat S NEWHEAD` names the manifest only, and its three hunks are mine).
- An assertion of a front-door test lost, weakened or changed: no (item 1: 7 files, counts and ordered calls equal).
- The row's body not derived from the route's model and reader: no (item 1, by syntax tree; equal to the row; seven controls unequal).
- The whole web suite not run on the merged tree, run more than once for a pass, or run on the head alone: it ran on T (500 of 500) and once more on T3 because main moved under it (the brief's rule for a moved main), not for a pass; never on the head alone.
- A route table found by grep of one name only: no (the route's text, every `/api` route, the router's derivation and request tables, line by line and joined; a syntax-tree pass for literals; my own module search).
- A module list copied rather than searched: no (item 3; one module added to 7367's list).
- The unit's own witnesses not run on both interpreters on the merged tree: they ran whole on T2 on both: 3.12 `Ran 31 tests in 1889.468s`, `OK`; 3.14 `Ran 31 tests in 2719.511s`, `FAILED (failures=2)` at a load of 279 to 525, classed by its matched pair (item 3): not tied to the unit; a green whole-module 3.14 run on today's merged tree is not established.
- A verdict another unlanded unit could move left unsearched: no (item 3's grep; the BC2 overlap named, not settled).
- A both-sides path without its row: no (over M0, M1 and M2).
- `[unit].base` not the merge base: no (A; `check` passes with it).
- A save not byte-equal to its report: no (24 of 24 before mine; mine in COMPLETION.json).
- A save re-made that REC already held: no (23 carried by `cp -p`, each `REC equal`).
- A lane row's `last` not its save's last line: no (record check (c)).
- Rows out of STARTED order: no.
- A dry over a draft save presented as final: no (the DRAFT pairs are labelled).
- A dry without its local date: no.
- A run started while GATE-ACTIVE existed, or two runs at once: no test, web run, screen or dry (the driver's single queue). Git-only programs, the scans, check_landing and the merged-tree builds ran beside rows; none runs a test.
- A timeout tied to the unit without its matched pair: none tied (item 3).
- A heading token of 60 characters or more: no.
- A ruling's words or a failing span printed: no ruling's words; the screen's NEW row in 7367's save is given by line and length only.
- The person-terms pattern copied: no.
- My own FINAL.md and saves: person terms and the lane test over my save run after this file's last byte (COMPLETION.json).
- A `codex/*` ref fetched or read: no (single-branch clone; the claude-heads fetch named `refs/heads/claude/*` only; refs with a `/codex/` segment 0).

## What I could not establish

- CI: nothing here ran on Linux; the 3.12 rows ran in the macOS venv.
- Whether BC2-beat-clock-2's change to `worker.beat` moves any verdict of the alarm's module: not run merged together (item 3).
- The alarm module's reachability-guard red on T2 is classed by its pair and by the tree comparison with reader 8189's green tree; a green whole-module run of it on 3.14 on today's merged tree is not established here.
- `test_stopped_beat_alarm` on 3.14 green on today's merged tree: not established (item 3; the pair leaves one wall-clock guard red on T2 at load about 600, green on HEAD's tree).
- Other makers' separate clones: the stack check reads origin's heads only.
- My save, its lane test and person terms over it, the record checks with it and the final pair run after this file's last byte; their lines are in COMPLETION.json and `evidence/final-dries.txt`, not here.

## Commands and result lines

- `shasum -a 256 W/7369/BRIEF.md` → `8a9d0479631e052caf64799a2abf676715c8072519959bbca37654cb133a58f9`, equal to the pin.
- STARTED by the brief's one-liner → `2026-11-12T03:58:51.199321+00:00`.
- Every other command is in the item it serves, with its result line and its evidence file. Scripts: `scripts/SOURCES.txt` (each copied script's first line names its source and the source's sha256; replacements and my changes are listed there). My new scripts: `derive_body_7369.py`, `assertcount_7369.py`, `modsearch_7369.py`, `crossunit_7369.py`, `manifest_edit_7369.py`. Worktrees under `<F>/s`: `T0`, `T`, `T2`, `T3`, `nh-wt`, `m-wt`, `m1-wt`, `m2-wt`, `hd-wt`, kept for root's reading until it removes `<F>`.

## For root

1. **The saves root copies into REC** (bytes and sha256 each also in COMPLETION.json `saves_root_copies_into_REC`): two new: `M-STOPPED-BEAT-ALARM-fixture-7367-report.md` (50,530 bytes, sha256 `e5bc7555e5e3f751caa22024e003a06593e289e16a01c884b9e89dbe4034290a`; named `not_carried`), and mine, `M-STOPPED-BEAT-ALARM-finish-7369-report.md` (the `final_maker`; COMPLETION.json `final_save`). REC already holds the other 23 under W/7369/saves, each `REC equal`.
2. **KEEP-BRANCH:** `claude/stopped-beat-alarm-cure-7369` at NEWHEAD `330d01d33f27f08074f62d514624b057048988cc` in `<F>/clone` only, a fast-forward of origin's `claude/stopped-beat-alarm-cure-7367` at S by one commit. 9ca1d62ca..NEWHEAD: `walled paths: 0`; `wall paths: 0 of 3 changed paths; control-character paths: 0`; `person terms: NEW 0, INHERITED 0, over 19 new object(s) of 9ca1d62ca..330d01d33`. M0..NEWHEAD: `walled paths: 0`; `wall paths: 0 of 84 changed paths; control-character paths: 0`; `person terms: NEW 0, INHERITED 0, over 127 new object(s) of ee6dc5920..330d01d33`. Every address hit is on a Co-Authored-By trailer line. On the main of the final measure, c6663adb0..NEWHEAD: `walled paths: 0`; `wall paths: 0 of 96 changed paths; control-character paths: 0`; `person terms: NEW 0, INHERITED 0, over 127 new object(s) of c6663adb0..330d01d33`.
3. **Not acted on, listed:** door 8173's A3 (a failed page lane is not on the console) and A5 (the DRAFT operator words in `ConsoleShell.tsx`); reader 8189's A1 to A7 (W/8189/FINAL.md, Advisory; A3 and A5 among them); maker 7367's For root 3: (a) `a11y.test.tsx:95`'s `CONSOLE_READS` does not list the alarm's read (answered 200 `{}`, rendering as the calm body does), (b) FD-PM's and a11y's admission-word checks do not match the alarm's own admission words. Wording points of mine for the ledger: none. The not-carried reason on 7367's row is main's precedent sentence, copied, not new prose.
4. **In four lines:** the row's body, derived from `BeatAlarm` and `read_beat_alarm` at S: all seven keys `null` in declared order, equal to the fixture's row and to 7367's probe. FD-PM: red on T0 with the gate's two `GET /api/console/beat-alarm`, ` Tests  1 failed (1)`; green on T and on T3, ` Tests  1 passed (1)`. The whole web suite on T: ` Test Files  17 passed (17)`, `      Tests  500 passed (500)`, build `✓ built in 1.46s`. The search: one table the route breaks, the fixture's `calm`, cured by its one row; no other table must list the route.
5. **Where my method chose between readings:** (a) 7367's save goes to `not_carried` with main's precedent reason, because the lane test placed it there (screen NEW 1; person terms NEW 0, so not stop (d)); (b) main moved twice during my clock, so the rows ran on T, T2 and T3 as item 3 says, and the rows whose inputs a move changed ran again on the newest tree; (c) the alarm module's matched pair is the two failing tests on T2 and on HEAD's tree, as 7353 did, since the module is not on main; (d) my commit's identity (slip 4); (e) the whole web suite ran a second time on T3 because main moved under it, and once more there after four 5-second timeouts; (f) 7367's green rows cited by its run files, not re-run (item 3); (g) the alarm's 3.12 row put last in my queue so that the owed rows could not be starved by it.
6. **Stops:** none of (a) to (g) fired. Item 1 holds; item 2 holds (FD-PM red then green; the whole suite 500 of 500 on T and, after one re-run of four 5-second timeouts, on T3); no table but `calm` must list the route; every both-sides path has its row over M0, M1 and M2; no person-terms hit in a save that lands; archmap byte-equal; no red tied to the unit; no other head stacked on the unit's commits. Main moved twice during my clock (the A43 record #384, J3-STALE #385); no `0135_*` on any of them.

COMPLETE
