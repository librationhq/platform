# DOOR-QG1r-b: the third-vantage bypass door (ruling 64(b)) over QG-1r, worker 4901

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Subject.** Branch `claude/qg1r-session-guard-4883`, worktree W `/Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-4883`.
- BEFORE is main `a2eed0dfb`.
- AFTER is `b6b0eef4f4636045924476c979c85d1c30a04708`, nine commits (`git log --oneline a2eed0dfb..b6b0eef4f`).

**Clock.** Finished 2026-10-11 05:48 IST, read from `date`.

**Environment.** Python 3.14.3, FastAPI 0.141.1, Starlette 1.3.1, Docker 29.8.1. CI runs 3.12, so this is not the same oracle.

**How I worked.**
- Every run used a `git archive` export by sha under `<scratchpad>/4901/` (`after/`, `before/`, `plant-a..d/`, `websab/`), with `sheets`, `exchange`, `crucible`, `*DOSSIER*` and `.env` excluded.
- Every run used `SPINE_TEST_WORKER=4901` and `PYTHONDONTWRITEBYTECODE=1 python3 -B`.
- The web runs used a copy of `em1-texted-end-witness-4765/web/node_modules`, whose lockfile digest `b30a76703eeea7bf` equals AFTER's. There was no `npm install`.

**End state.**
- W is clean: `git status --porcelain --ignored | wc -l` gives 0, and HEAD is still `b6b0eef4f`.
- Container `spine-intake-test-pg-4901` is removed (count 0).
- No fetch, no push, no full oracle, no `tools/session.py`.

**Report file.** Not attempted. The harness forbids sub-agent report files, so this text is the deliverable. The root may save it verbatim to `exchange/session-2026-10-11-claude/qg/DOOR-QG1r-b-bypass.md`.

---

## 1. BEFORE/AFTER assertion table

**How I counted.** A static AST count of `*.assert*` calls plus `assert` statements in each function body, made by `tools/astcount.py` over both exports. Helpers called by tests are counted in the helper.

| module | assert calls B→A | test functions B→A | functions whose count changed |
|---|---|---|---|
| test_console_route_guard | 13→39 | 9→21 | +12 new tests and helpers (`_qg_shared_mounts` 6, C1 3, C2 2, F1 3, F2 2, M5 2, exact-four 1, pins 3, totality-refuses 4); **no existing function lost an assertion** |
| test_session | 46→73 | 18→23 | −`test_reads_stay_open_no_session_required` (4); +`qg_refusal_matrix` 13, `qg_login` 2, `MalformedSessionMessageTest` (helper 6, tests 1+1+1+7) |
| test_api | 86→88 | 23→23 | 422 probe 5→6; evidence 11→12 |
| test_console_ledger | 45→48 | 9→9 | 6→9 |
| test_console_notices | 39→42 | 12→12 | 3→6 |
| test_full_loop_rehearsal | 96→97 | 1→1 | 89→90 |
| test_sms_help | 41→41 | 4→4 | none (a class-level sign-in that raises on refusal) |
| journey 1 | 96→101 | 1→1 | 91→96 |
| journey 3 | 55→57 | 1→1 | 55→57 |
| ConsoleShell.test.tsx (vitest run) | **65→76 passed** | n/a | `grep -c expect(` 160→212; skip/only/todo 0→0 |

**Every change of witness, judged.**
- **test_session.** The removed test asserted 200 sessionless for send-posture and queue (the posture ruling 213 retires) and 401 for escalations and the ledger. Both 401s are carried by the matrix's absent-cookie arm: escalations and `/ledger` are in `all_reads`, and `test_session.py:52` asserts `len(all_reads) == 18`. **Inverted, not weakened.**
- **test_api 422 probe.** The notices probe with a malformed id was sessionless and is now seated, after a login asserted 200. The 422 no-echo assertions all stand, and seated is the only place a 422 can now be reached. Sessionless, it is now a flat 401: I drove this, and no test pins it with a malformed id (A2). The two login probes need no session, so they are unaffected. **Not weaker.**
- **test_api evidence read.** It now runs seated, and the shield assertions are retained. **Not weaker.**
- **test_console_ledger.** Adds an anonymous queue 401 that names neither the reporter nor the card. The seated 200 shield control is retained. The ledger 401 stays cookieless because of an added `cookies.clear()`, and without that clear it would fail rather than pass. **Stronger.**
- **test_console_notices.** Adds anonymous 401s for a present card and an absent card, with equal bodies, so the guard gives no enumeration oracle. The seated reads are retained. **Stronger.**
- **test_full_loop_rehearsal.** Adds an anonymous notices 401 and then signs in. The next `_sign_in` at `:814` already existed. **Stronger.**
- **test_sms_help.** The queue 200s are now seated. The webhook reads no cookie: I measured `dependant.cookie_params == []` and no sub-dependencies on `/webhooks/sms/inbound`, so the cookie in the jar changes nothing it witnesses. **Not weaker.**
- **Journey 1.**
  - The four console GETs are removed from `SESSIONLESS` (`:188`).
  - `with_words` goes from `{queue}` to `set()` and `with_ids` from `{queue, notices}` to `set()` (`:560–563`). Both are computed over the **derived** ungated set (`:534`), so a de-guarded read would re-enter it and break the `SESSIONLESS` equality.
  - The content and schema checks (QUEUE_ROW, `content_text`, EVIDENCE_ROW, NOTICE) moved to seated, with an added matrix call at `:524`.
  - The ledger and export 401s stay cookieless because of an added clear.
  - **Stronger.**
- **Journey 3.** Each notices read is now preceded by a cookieless 401 and then a sign-in. Escalations stays cookieless because of an added clear. **Stronger.**
- **Web test.**
  - "Offers NO ACT AT ALL" no longer asserts `.freezebox .unsigned`; it now asserts the rail is absent and no protected calls are made.
  - In the lifetime tests, the `out` state panels now render `''` instead of their refusal sentence.
  - Both follow from `SessionRead` returning null unless the session is `in` (`ConsoleShell.tsx:80`). **Product-consistent, not a security weakening** (A5).

## 2. The open list fires both ways (AFTER census, each plant in its own fresh export)

- **(a) plant-a: an ungated `@router.get("/x")` appended to `console_api.py`.** `FAILED (failures=1)`, from `test_EVERY_console_route_is_gated_except_the_named_exemptions`, with `+  'GET /api/console/x',` in the diff.
- **(b) plant-b: `Depends(require_operator)` added to `logout`, which is still listed.** `FAILED (failures=1)`, from the totality tooth: `-  'POST /api/console/session/logout']` is the stale left column.
- **(c) plant-c: the logout pair removed from `RATIFIED_PUBLIC`.** `FAILED (failures=2)`:
  - totality: `+  'POST /api/console/session/logout']`;
  - `test_only_the_EXACT_FOUR_bootstrap_pairs_are_public`: "Items in the second set but not the first".
- **(d) plant-d: `DOCKETED_OPEN = {"GET /api/console/queue": …}`.** `FAILED (failures=3)`:
  - totality: `- ['GET /api/console/queue',`;
  - `test_the_DOCKET_is_not_a_ratification`: `Lists differ: [] != ['GET /api/console/queue']`;
  - `test_totality_REFUSES_…`.

**Can the census be satisfied falsely?** An ungated data route passes only if a checker edits two pins together: `RATIFIED_PUBLIC` and the exact-four literal (`test_console_route_guard.py:581–585`), or `DOCKETED_OPEN` and the docket literal (`:573–578`). That is a visible checker change. The totality tooth compares a sorted *set* of declarations with a sorted *list* of ungated rows (`:381–383`), so a duplicate also goes red.

**Product sabotage, both directions.**
- AFTER's census on BEFORE's app: `FAILED (failures=1)`, adding evidence, notices, queue and send-posture.
- AFTER's census on AFTER: `Ran 21 tests … OK`.

## 3. Bypass drives (container 4901, TestClient plus raw ASGI scopes; `tools/bypass.py`)

**Control.**
- The four reads with no cookie each return **401**, with the flat "no witnessed session" detail.
- Seated: queue 200, send-posture 200, evidence 200 `[]`, and notices 404 for an unknown card.
- At BEFORE the same no-cookie GETs return queue 200, send-posture 200 and evidence 200, which is the gap the change closes.

**(a) Methods.**
- HEAD and OPTIONS on all four reads return **405**, both with no cookie and seated. HEAD has an empty body; OPTIONS has `{"detail":"Method Not Allowed"}`.
- FastAPI's `APIRoute` does not auto-answer HEAD for a GET route, so the endpoint never runs and no data is served. The dependency is not consulted, and no answer is given (A9).

**(b) Paths.** Results are given as no cookie / seated.

| variant | no cookie | seated |
|---|---|---|
| `/api/console/queue/` | 307, empty body | 307 |
| the same, redirects followed | 401 | not run |
| `/api//console/queue` | 404 | 404 |
| `//api/console/queue` | 404 | 404 |
| `/API/console/queue` | 404 | 404 |
| `/api/Console/queue` | 404 | 404 |
| `/api/console/./queue` | 404 | 404 |
| `/api/console/x/../queue` | 404 | 404 |
| undecoded `%71ueue` | 404 | 404 |
| decoded path with raw_path `%71ueue` (the uvicorn shape) | **401** | 200 (the guarded route, guard ran) |
| httpx `%71ueue` | 401 | not run |
| query string carrying identity | 401 | not run |
| root_path `/spine`, path `/spine/api/console/queue` | 401 | 200 |
| root_path `/spine`, path `/api/console/queue` | 401 | 200 |
| no root_path, path `/spine/…` | 404 | not run |
| notices with a trailing slash | 307 | not run |
| evidence with a double slash | 404 | not run |
| `send%2Dposture` | 404 | not run |

Every variant that reaches the handler runs the guard; every other variant serves nothing.

**(c) Ordering.** A malformed `card_id` on evidence or notices gives:
- no cookie: **401**;
- a bad cookie: **401**;
- seated: **422** (`uuid_parsing`, `"Invalid input."`).

A malformed query on queue with no cookie gives 401. So the guard runs before validation on each of the two parameterized reads. The other two take no parameters.

**(d) Second router or mount (`tools/mounts.py`, planted in memory first in `app.router.routes`).**

| plant | served with no cookie | AFTER census | journey-1 `SESSIONLESS` derived delta |
|---|---|---|---|
| V1 `Mount('/api/console/m')` over `APIRoute('')` | 404 | **red** (refusal tooth: empty-path dependant leaf) | none |
| V2 `Mount('')` over `APIRoute('')` | 404 | **red** (refusal tooth) | none |
| V3 `Mount('/api/console')` over `/mx` | 200 | **red** (totality) | `GET /api/console/mx` |
| V4 `include_router` with a new ungated endpoint at prefix `/api/v2` | **200** | green | `GET /api/v2/queue` |
| V5 `include_router` of the **guarded** `console_queue` function at `/api/v2` | **401** | green | none |
| V6 route at exactly `/api/console` | 200 | red | caught |
| V7 route at `/api/consolex/queue` | 200 | red (`startswith` over-includes) | caught |
| V8 FastAPI sub-app mounted at `/api` | 200 | green | `/api/x` plus the sub-app's schema pages |

- On main's app with main's census, V2 is **not** refused (no reds; the row reads `'GET '`), while AFTER refuses it. That is the b2dc refinement measured as a strengthening.
- V5 shows the guard travels with the handler's signature, so re-serving the same function stays guarded.
- V4 and V8 are the census's prefix scope. They are identical at main and caught by journey 1's whole-app pin (A1).
- QG_M1–M5 cover a shared sub-app mounted under `/public` and `/api/console` in either order, nested mounts, a guarded shared child, and a repeated identical leaf. QG_M5 reaches the shadow refusal (`test_console_route_guard.py:629–684`).

**(e) Session.** On all four reads:
- an expired token returns **401**;
- a token for a foreign tenant returns **401** (`session.py:508–510`);
- a tampered signature returns **401**;
- the old-key cookie after setting `SPINE_SESSION_SECRET` to a second fictional value returns **401**, and restoring the key returns 200 (`_secret()` reads the environment on every call, `session.py:285`);
- a valid cookie whose seat was disabled after sign-in returns **401**.

So nothing caches `require_operator` across requests: no `lru_cache` or `@cache` in `session.py`, and no `dependency_overrides` anywhere under `packages/`, `tools/` or `evals/` (grep, 0 hits).

**(e) Non-ASCII.**
- Latin-1, UTF-8 and appended non-ASCII bytes in the message, and a non-ASCII signature, all return **401** on queue and notices.
- On BEFORE, `whoami` and `escalations` with a non-ASCII message **raised `UnicodeEncodeError`**, which is a 500 in a server. On AFTER they return 401.
- No other path signs before checking encoding. `_sign` (`session.py:306–307`) is reached only from the two minters, whose input is base64 output, and from `_verify_token`, which is now guarded at `:331–333`. `_read_flow` goes through `_verify_token` (`:376`). `oidc.py:409` encodes only parts that `_b64d` has already accepted at `:398–399`, and `urlsafe_b64decode` refuses non-ASCII str as a `ValueError`. `send.py:1324` MACs bytes.

**(f) ConsoleShell.** `SessionRead` returns null unless the session is `in` (`ConsoleShell.tsx:80`). Every data panel, by name:
- Escalations: wrapped (`:827`).
- Quarantine: wrapped (`:851`).
- Storm (queue): wrapped (`:881`).
- Dispatch: wrapped (`:900`).
- CaseRoom (notices): wrapped (`:909`).
- Holds: wrapped (`:947`).
- Ledger: wrapped (`:951`).
- ThisSeat (send-posture and the FreezeSwitch inside it): wrapped (`:961`).
- **LateDisposition: unwrapped but self-gated.** It fetches only when its identity is non-null (`LateDisposition.tsx:60–68`).
- SignIn (the bootstrap) and the masthead `whoami` stand outside by design.

Sabotages on a fresh web export, each red:
- S1, Storm unwrapped: `9 failed | 67 passed (76)`.
- S2, ThisSeat unwrapped: `9 failed`.
- S3, CaseRoom unwrapped: `6 failed`.
- S4, `SessionRead` reverted to BEFORE's 'out'-renders: `15 failed`.
- The pristine file gives `76 passed`.

## 4. Nothing red turned green

- **Main's census on AFTER's app:** `Ran 9 tests … FAILED (failures=1)`. Only the totality tooth fails, with its left column holding the four stale exemptions (evidence, notices, queue, send-posture).
  - Main's old open list is **not** satisfied by AFTER. Its refusal direction fires: the declaration went stale.
  - The other 8 pass, including main's docket pin, which compares main's own dict with main's own literal.
- **Main's `test_session` on AFTER:** `Ran 18 … FAILED (failures=1)`. The one failure is `test_reads_stay_open_no_session_required`, with `401 != 200`, which is the intended inversion. 17 of 18 hold.
- **AFTER on AFTER:**
  - route guard `Ran 21 … OK`;
  - test_session `Ran 23 … OK`;
  - journey 1 `Ran 1 … OK`;
  - journey 3 `Ran 1 … OK`.
- **The `_resolved` rewrite is at least as strong as main's.**
  - Main's global `seen` set dropped a second occurrence of a shared route (QG_M1/M2) and a repeated leaf (QG_M5).
  - Main stopped silently on a cycle; AFTER refuses it (C1/C2).
  - An empty-path leaf was a row in main; in AFTER it is a refusal (V2 above).

## 5. Discovery

- `git diff --name-status -M` lists every file as `M`: no renames, no new test file, no subpackage.
- The loader finds test_session 23 (Malformed 5 + Seam 18) and route_guard 21.
- `evals/statespec_shards.py:140` reads `GLOB = "test*.py"`.
- Every added Python `try:` pairs with `finally:` (restoration). The only added `except` is `except StopIteration:` (iteration control in `children()`). The web `try {` blocks pair with `finally { view.unmount() … }`. No added skip, only, todo or catch.
- The 7 added `assertRaises(AssertionError)` wrappers each assert that a planted state makes a pin fail.
- `vitest.config.ts` `include: ['src/**/*.test.tsx']` is unchanged and matches `src/console/ConsoleShell.test.tsx`.

## BLOCKING

**None.**

## Advisory

- **A1. The census only covers the console prefix, and that predates this unit.** A new ungated endpoint at a path that is not under `/api/console` serves data with this module green: V4 `/api/v2/queue` 200, V8 `/api/x` 200, the same on main's census at main. The only refusal is journey 1's whole-app `SESSIONLESS` pin, which needs the database. The derived delta is non-empty for both, measured statically with journey 1's own derivation; I did not run a planted journey.
- **A2. No test pins the sessionless malformed-id answer.** I drove it: a flat 401 that echoes nothing. The 422 probe moved to seated (`test_api.py:504–513`), and the matrix uses valid UUIDs only.
- **A3. Stale "open" prose (P3).**
  - `ConsoleShell.tsx:923–926` still says "Queue, notice and send-posture GETs remain open." It dates from 2026-09-28 (blame `31654785ff`) and is only nominally covered by the QG note at `:783–785`.
  - The maker also names `session.py:48` and `escalation_read.py:96–103`.
- **A4. An unasserted visible string.** `ConsoleShell.tsx:744` adds `DRAFT, not locked`, and `ConsoleShell.test.tsx` never asserts it (grep, 0 hits). It is not part of the guard. `Ledger.test.tsx` stays `43 passed`. The basis is presumably ruling 147, cited by `Ledger.test.tsx:895`; the hand should confirm it.
- **A5. Design witnesses inverted (no security effect).**
  - A signed-out seat now sees no rail at all, so the DON'T-11 calm sentence `.freezebox .unsigned` is gone.
  - The `out` state panels render nothing instead of their refusal sentence.
  - This is consistent with ruling 213. If it touches DESIGN §5.5 / DON'T 11, that is for the founder, not a door.
- **A6. LateDisposition self-gates and is outside the S1–S4 sabotage set.** I did not sabotage its gate.
- **A7. Unbound import, and a register not yet applied.** Both are by the maker's claim; I did not run `test_stranger`.
  - Journey 1 imports `qg_refusal_matrix` from `test_session.py`, which `check_source` does not bind.
  - The journey 1 and 3 register binding is prepared but not applied, so `test_stranger` is red at the tip by construction.
- **A8. The matrix's narrow arm.** The six bad credentials run only against the four newly guarded reads. The other 14 reads see only the absent cookie, and earlier per-route modules cover them.
- **A9. HEAD and OPTIONS return 405 without running the endpoint.** If a later framework version auto-answers HEAD for GET, the same endpoint and its dependency would run.

## Could not verify

- CI's Python 3.12. Every run was 3.14.3.
- The full oracle and the whole web suite. I ran only ConsoleShell.test.tsx and Ledger.test.tsx.
- These modules were judged from their diffs, not run by me:
  - `test_api`, `test_console_ledger`, `test_console_notices`, `test_full_loop_rehearsal`, `test_sms_help`;
  - `test_stranger`, `test_suite_integrity`.
- The OIDC flow-cookie non-ASCII path. The callback answered 503 ("no identity provider is configured") before reading the cookie, so this rests on reading (`session.py:376`).
- Real uvicorn decoding. It was simulated with raw ASGI scopes (a decoded `path` with an encoded `raw_path`).
- The node_modules were copied rather than produced by `npm ci`, though their lockfile digest matches.
- Saving the report file was not attempted.

SAFE
