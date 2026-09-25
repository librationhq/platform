# DOOR 4455: u2e-sms-webhook (U2e)

Checker: worker 4455, Claude Opus 5.5. I built none of this, I spawned no agents, and this is a report only. Under ruling 89 only a BEHAVIOUR or SECURITY finding blocks; everything else here is advisory.

## Tip pinned

- Branch `claude/u2e-sms-webhook-4453`. `git rev-parse HEAD` → `8f831ce3dfa4824738b1676244b219cba7421753`. Parent `68351ac5` (U2c).
- `git diff --stat 68351ac5 HEAD` → `packages/spine/api/app.py | 24 +++` · `packages/spine/tests/test_sms_inbound.py | 88 +++` · `2 files changed, 112 insertions(+)`. Nothing else is touched (no `sheets/` path).
- Toolchain: Python 3.14.3, fastapi 0.141.1, pydantic 2.13.4, pydantic-core 2.46.4, starlette 1.3.1, psycopg 3.3.4.
- Database: `spine-intake-test-pg-4455` on port 9956, from the local `pgvector/pgvector:pg18` image. There was no pull.
- Every run used `PYTHONDONTWRITEBYTECODE=1`. At the end the worktree's `git status --porcelain` was empty, and the `--ignored` set matched the snapshot taken before any run.

## Item 1: Behaviour

**Method.** I wrote my own probe, `scratchpad/door4455/probe.py`. It drives `POST /webhooks/sms/inbound` through the app's TestClient against my own database. I ran it twice: on the tip (the worktree) and on the base (`git archive 68351ac5 packages db` unpacked into the scratchpad; its `app.py` is byte-identical to `git show 68351ac5:…`).

For each probe it records:
- the status, the response body and the response headers;
- whether an ASCII marker taken from the input appears in the body, the headers, any LogRecord created (a record factory on the root logger at DEBUG) or stdout/stderr;
- spies on `api._conn`, `psycopg.connect` and `psycopg.Connection.connect`;
- Postgres's own `log_connections='all'` lines, a witness on the server side;
- row counts for every base table in every schema, and the tenant counts in `member_contacts`, `channel_suppressions` and `reports`.

**Tip results.** All 22 refusal probes answered 400. The one exception to the fixed body is `\xff`, which gets FastAPI's own 400 (below).

| probe | tip | base (68351ac5) |
|---|---|---|
| NUL `\u0000` in body ("STOP\x00…") | 400 `{"detail":"Invalid inbound message."}` | **500**, `_conn` opened |
| raw 0x00 byte in body string | 400 fixed | 422 `json_invalid` |
| NUL in from_number | 400 fixed | **500**, `_conn` opened |
| lone surrogate as raw UTF-8 (ED A0 80) in body | 400 fixed | **500** |
| lone surrogate as raw UTF-8 (ED B0 80) in from_number | 400 fixed | **500** |
| `\ud800` escape in body / `\udfff` escape in from_number | 400 fixed / 400 fixed | **500** / **500** |
| surrogate in UTF-16-LE body; surrogate in a JSON key | 400 fixed; 400 fixed | 500; 500 |
| `\xff` (undecodable) | 400 `{"detail":"There was an error parsing the body"}` | same |
| missing field, extra field, over-length body, over-length from, short from, empty body, wrong type, malformed JSON, non-object JSON, empty request, no content-type, text/plain | all 400 fixed | all 422 with the default detail, input echoed in 9 of the 12 |

- **Across all 22 tip refusals:** marker in body, headers, logs or stdio = `False` every time. `_conn` = 0 and psycopg connect = 0 every time. No table in any schema changed; the tenant delta was `[0, 0, 0]` every time.
- **The only log records** were `DEBUG:asyncio:Using selector: KqueueSelector` and `INFO:httpx:HTTP Request: POST http://testserver/webhooks/sms/inbound "HTTP/1.1 400 Bad Request"`.
- **Headers:** `{'content-length': '37', 'content-type': 'application/json'}`.
- **Server-side witness.** `docker logs` shows my own counting connection (pid 960) at `05:30:20.246`. The next `connection received` is at `05:31:31.370`, which is the spy control. So no connection reached Postgres during any of the 22 refusals. The `srv=2` on the first tip probe is pid 960 falling in the same second as the `--since` stamp; the Python spies for that probe read 0.
- **Spy control (the spies can see).** A well-formed report registered `_conn=2`, psycopg connect `=3` and 3 server connections, and wrote `spine.reports +1` (plus cards, event_staging, content_keys and dek_registry).

**Well-formed messages are unchanged.** Base and tip returned identical status, reply JSON, per-table deltas, contact rows, suppression rows and report rows (provenance `time` removed) for all seven controls:
- C1: STOP from a matched member
- C2: START
- C3: a non-STOP report
- C4: HELP
- C5: STOP from an unmatched number
- C6: EMERGENCY
- C7: STOP after the refusals

C1 on both trees:
- delta `{"spine.channel_suppressions": 1, "spine.member_contacts": 1}`
- contacts `[["d4455-member-00","sms","+15550157",false,"sis.contacts",false], ["d4455-member-00","sms","+15550157",true,"member_sms_stop",true]]`
- suppressions `[["sms","+15550157",true,"sms_stop",true]]`

C3 row: `["member_sms","unverified","+15550157","the lobby light in Wire Hall is out",{"chain":"relay","source":"member_sms","endpoint_matched":true}]`.

Base `test_sms_inbound` run from the scratch copy: `Ran 10 tests in 16.087s` / `OK`. The tip's test file run against the base app: `Ran 12 tests in 16.026s` / `FAILED (failures=5)`, each failure `AssertionError: 500 != 400 : Internal Server Error`. The new witnesses are red on the base.

**The delegation is one rule with no drift.**
- `app.py:174–179` (`ReportIn.storable_text`: `if value is not None and '\x00' in value: raise ValueError(...)`).
- `app.py:241–248` (`SmsInboundIn.storable_text` → `return ReportIn.storable_text(value)`).
- `grep -rn --include='*.py' -E '\\x00|\\u0000|chr\(0\)|null character' packages/spine` outside tests finds only `app.py:177–178` as a text-storage rule. The other hits are hash prefixes (`verify.py:98`, `merkle.py:23`, `oidc.py:352–353`) and a display control-char regex (`console_api.py:2129`).
- Sabotage 1 below shows the delegation carries the load.

**The branch matches the path literally** (`app.py:55`: `request.method == "POST" and request.url.path == "/webhooks/sms/inbound"`).
- Driven with `TestClient(app, root_path="/spine")` on the tip:
  - NUL → `422` `{"detail":[{"type":"value_error","loc":["body","body"],"msg":"Value error, Text contains an unsupported null character.","input":"STOP\u0000d4455rp","ctx":{"error":{}}}]}`, with the input echoed;
  - surrogate → `500`;
  - HELP → `200`, so the route still routes.
- The base under the same root_path: 500 and 500.
- The named deployment is not affected: `Dockerfile` runs `uvicorn packages.spine.api.app:app` with no `--root-path`, and `grep -iE "root[-_]path|--proxy-headers|forwarded-allow-ips|mount\("` over Dockerfile, infra, packages, web/src, evals and scripts finds only the `/assets` static mount (`app.py:1300`). Advisory A1, the same shape as door 4447's A6.

**The 400 covers every refusal on this route.** Every RequestValidationError on this path gets one constant body: missing or extra field, over- or under-length, wrong type, malformed JSON (FastAPI turns a `JSONDecodeError` into a RequestValidationError, `fastapi/routing.py:451–462`), non-object JSON, and a missing or non-JSON content type. A body that fails to decode as text (`\xff`) never reaches validation: FastAPI raises its own `HTTPException(400, "There was an error parsing the body")` (`routing.py:466–472`), which is constant and carries no echo. This is the same posture as U2b's `/api/reports`: one fixed body for every validation refusal, with nothing echoed. I drove `/api/reports` with a surrogate: `422 {"detail":"Invalid report input."}`. The status differs (400 against 422) on purpose, as the comment at `app.py:53–54` says.

**Nothing depends on the former 422.** `grep -rn "sms/inbound" packages web evals` outside this module found:
- `test_health_seam.py:620`, which posts `json={}` and asserts only `!= 404` and no SPA shell (compatible);
- `test_living_loop.py:440` and `test_full_loop_rehearsal.py:392`, which post well-formed STOPs and expect 200;
- nothing in `web/`.

The docs that name the route (`WIRE_GATE_CHECKLIST.md:120` and two `evidence/maps` files) state no 422.

## Item 2: Security

- **Nothing echoed or logged.** The branch (`app.py:53–56`) reads neither `exc` nor the body. The validator (`:241–248`) only tests `'\x00' in value`. Neither contains a logging call, and FastAPI does not log validation errors (its only `logger.` calls are at `applications.py:931`, `openapi/models.py:30,38` and `dependencies/utils.py:125,128`, none of them on this path). The probe found the marker nowhere in 22 of 22 refusals. Sabotages 2 (echo) and 6 (log) are both red.
- **The fixed body leaks no structure.** It is one constant, `{"detail":"Invalid inbound message."}`, for every validation refusal. It carries no location, field name or error type, and it is computed before any database read, so it cannot act as an oracle.
- **The spy proves `_conn()` stays closed** (`test_sms_inbound.py:296`, `mock.patch.object(api, "_conn", wraps=api._conn)`, asserted at `:306`). Sabotage 5 opens `_conn()` inside the validator while keeping the fixed 400. It goes red five times with `AssertionError: True is not false : a refused body opened a database connection`, so the spy discriminates on its own. My wider spies and the Postgres connection log agree: zero connections.
- **The tenant predicate is present** in the new SQL: `_rows` at `:281–283` (`tenant_id = %s` ×3), the positive control at `:332` and `:337`, and the fixture INSERT at `:316–320`, which carries `T1`.
- **Fixtures are fictional only:** `+15550142` (the 555-01xx range), `u2e-member-00`, `sis.contacts`. My probe used `+1555015x` numbers and the 0001 seed tenant.
- **The maker's disclosure is confirmed** (advisory A7). The existing module's SELECTs carry no tenant predicate: `:71`, `:97`, `:121`, `:138`, `:163`, `:169`, `:193`, `:200`, `:267`. The only earlier `tenant_id` mentions are `set_config` at `:65` and INSERT column lists at `:68` and `:151`. The tenancy guard skips tests (`test_tenancy_guard.py:566` and `:698` `if "/tests/" in rel`; `:618` `if rel.startswith("tests/")`). These tests connect as the postgres superuser, which bypasses RLS, against a single-tenant database, so this has no effect today.

## Item 3: Tests

Each module ran in its own process, from the worktree root, with `SPINE_TEST_WORKER=4455`:

| module | verbatim |
|---|---|
| test_tenancy_guard | `Ran 11 tests in 16.327s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 23.674s` / `OK` |
| test_sms_inbound | `Ran 12 tests in 16.168s` / `OK` |
| test_api | `Ran 20 tests in 33.598s` / `OK` |
| test_intake_interstitial | `Ran 4 tests in 15.931s` / `OK` |
| test_health_seam | `Ran 31 tests in 16.102s` / `OK` |
| test_full_loop_rehearsal | `Ran 1 test in 16.459s` / `OK` |
| test_living_loop (last) | `Ran 18 tests in 24.389s` / `OK` |

**Sabotages.** Each was applied in place, run through `test_sms_inbound`, then undone with `git checkout -- packages/spine/api/app.py`. After every restore: `porcelain-lines= 0`.

| # | sabotage | verbatim |
|---|---|---|
| 1 | NUL check removed (`return value` instead of the delegation) | `Ran 12 tests in 17.240s` / `FAILED (failures=2)`, `AssertionError: 500 != 400 : Internal Server Error` (u2e-nul-body, +15550142) |
| 2 | branch answers `{"detail": repr(exc.body)}` | `Ran 12 tests in 16.572s` / `FAILED (failures=5)`, e.g. `'u2e-sur-raw' unexpectedly found in '{"detail":"{\'from_number\': \'+15550142\', \'body\': \'STOP\\\\ud800u2e-sur-raw\'}"}' : the refusal echoed the input` |
| 3 | `body: str`, both bounds dropped | `Ran 12 tests in 16.522s` / `FAILED (failures=2)`, `500 != 400` (u2e-sur-raw, u2e-sur-esc) |
| 3b | `body: str = Field(min_length=1)`, max bound only dropped | `Ran 12 tests in 16.117s` / `OK` (the refusal still holds; see A2) |
| 4 | branch disabled (`if False and …`) | `Ran 12 tests in 16.314s` / `FAILED (failures=5)`: surrogates `500 != 400`; NUL `422 != 400 : {"detail":[{"type":"value_error",…"input":"STOP\u0000u2e-nul-body"…` |
| 5 | `with _conn(): pass` inside the validator, fixed 400 kept | `Ran 12 tests in 16.454s` / `FAILED (failures=5)`, `True is not false : a refused body opened a database connection` |
| 6 | branch logs `exc.body` at WARNING, fixed 400 kept | `Ran 12 tests in 16.043s` / `FAILED (failures=5)`, `'u2e-sur-raw' unexpectedly found in 'DEBUG:…probe\nDEBUG:asyncio:…\nWARNING:packages.spine.api.app:refused {'from_num…` |

**Docker.** `docker ps -a --filter name=spine-intake-test-pg-4455` returned 0 lines at the end. The container had already been removed, with its volume, by `test_living_loop`'s `tearDownClass` → `db_util.stop_db()` (`docker rm -f -v`), so there was nothing to remove. I touched no other container.

## Item 4: What the maker left

**(a) Is the surrogate witness enough, or is an explicit check owed?**

Model probe (`scratchpad/door4455/pyd_probe.py`):
- `Bare 'STOP\ud800x' ACCEPTED`
- `Bounded 'STOP\ud800x' REFUSED ['string_unicode']`
- `MinOnly 'STOP\ud800x' REFUSED ['string_unicode']`

So any single length constraint is enough; a bare `str` admits the surrogate. Sabotage 3 is red; sabotage 3b is green.

Could the current code store a surrogate? No. Both fields are bounded, so pydantic refuses first. Behind it, psycopg refuses to encode one: `'STOP\ud800x' TEXT|BINARY|AUTO REFUSED UnicodeEncodeError … surrogate`. The worst regression, if the refusal broke, is a return of the 500, not storage.

The dependency is unpinned. The image pins `fastapi==0.141.1` (`Dockerfile:80–84`), whose metadata requires `pydantic>=2.9.0` with no upper bound, so pydantic-core is resolved when the image builds.

An explicit check is **not owed** under ruling 89. It remains a cheap hardening (A3). The `ponytail:` comment is imprecise (A2).

**(b) Is the STOP statement honest and complete?** It is honest; its incompleteness is advisory.
- **"This route is the only place a texted STOP is recorded" is true.** The only callers of `_sms_consent` are `app.py:613` and `:616`. The other caller of `record_endpoint_suppression` is the complaint path (`send.py:1431`), and `_COMPLAINT_CHANNELS` evaluates to `['email']`.
- **"No provider adapter yet" is true:** `notify/sms.py:3–8`.
- **Parity with the base holds.** The base also recorded nothing for a NUL-bearing STOP: it answered 500 and wrote no rows (base probe: NUL in body, then NUL in from_number with STOP). So U2e loses no STOP that the base recorded.
- **The statement is incomplete in two small ways:**
  - it holds only at the root mount (A1);
  - it describes the refusal as NUL or surrogate, but the fixed 400 now replaces the old 422 detail for every validation refusal on the route (A8).

**(c) OpenAPI still documents 422.** Measured: `/webhooks/sms/inbound {'200': …SmsInboundOut, '422': ('Validation Error', …HTTPValidationError)}`. `/api/reports` has the same drift. This is one follow-up for both routes (A4).

## Item 5: Claims beyond the evidence

| maker's claim | verdict |
|---|---|
| eight modules OK | **Holds.** Re-run above, all OK. |
| six sabotages red | **Holds in kind.** My own six (1, 2, 3, 4, 5, 6) are red. The maker's six were not named to me. |
| 10 → 12 tests | **Holds.** Base `Ran 10`, tip `Ran 12`. |
| NUL and surrogate refused before the handler and `_conn()`, fixed 400, nothing echoed or logged, nothing written | **Holds.** Probe, server connection log and sabotages 2, 5, 6. |
| positive control: a well-formed STOP writes both rows as before | **Holds.** C1 and C7 are identical between base and tip. |
| "drop a bound and the surrogate witness goes red" (`app.py:245–247`) | **Partly.** Only dropping both bounds (a bare `str`) goes red; dropping `max_length` alone stays green and correctly so (A2). |
| the wall-slip disclosure | **Could not verify** (walled). The commit touches only the two files. |

**Cherry-pick onto main.** `gh pr view 186 --json state,mergeCommit,…` → `"mergeCommit":{"oid":"3beaedce4b57d8260f615558664f99920aefa3b7"},"mergedAt":"2026-09-24T05:32:50Z","state":"MERGED"`. This read-only GitHub call was run because the mandate named it; there was no `git fetch`.

- The local `origin/main` is already `3beaedce`.
- `68351ac5` is not an ancestor of main: it landed re-cut as `5189453d`, `d5adbb4c`, `2b67437d` and `3beaedce`.
- Even so, `git diff 68351ac5 origin/main -- packages/spine/api/app.py packages/spine/tests/test_sms_inbound.py` is empty.
- In a scratch worktree of `origin/main` (created, then removed with `git worktree remove --force` + `prune`; `git worktree list | grep -c door4455` → `0`), `git cherry-pick --no-commit 8f831ce3…` → `rc=0`, `M packages/spine/api/app.py`, `M packages/spine/tests/test_sms_inbound.py`, `2 files changed, 112 insertions(+)`.
- The index equals the tip for both files (an empty diff against `8f831ce3`).
- On that tree:
  - `test_tenancy_guard`: `Ran 11 tests in 16.039s` / `OK`
  - `test_suite_integrity`: `Ran 6 tests in 24.483s` / `OK`
  - `test_sms_inbound`: `Ran 12 tests in 15.968s` / `OK`
  - `test_living_loop` (changed on main): `Ran 18 tests in 25.322s` / `OK`

**It cherry-picks cleanly onto the merged main.**

## BLOCKING findings

none

## Advisory (non-blocking)

1. **A1. The path match is literal** (`app.py:55`). Under a root_path or mounted deployment the branch misses. Driven with root_path `/spine`: a NUL gets the default 422 with the input echoed (base: 500), and a surrogate gets 500 (unchanged). The named deployment has no root_path. One follow-up could cover both branches, for example matching `request.scope["route"].path`. This is the same issue as door 4447's A6.
2. **A2. The `ponytail:` comment overstates** (`app.py:245–247`). The surrogate witness goes red only when a field becomes a bare `str`, not when a single bound is dropped (sabotages 3 and 3b). Reword it.
3. **A3. The surrogate refusal rests on unpinned pydantic-core behaviour** (`fastapi==0.141.1` → `pydantic>=2.9.0`). A one-line explicit check in `ReportIn.storable_text` (reject when `value.encode('utf-8')` raises), or a pin, would free both routes from pydantic internals. The current code cannot store a surrogate, because psycopg refuses to encode it.
4. **A4. OpenAPI contract drift.** Both `/webhooks/sms/inbound` and `/api/reports` advertise `422 HTTPValidationError`. The real answers are a 400 or 422 with a string `detail`. One `responses=` follow-up covers both.
5. **A5. The sibling route still 500s.** `/webhooks/email/events` answers `500 'Internal Server Error'` to `{"d4455":"\ud800"}`. It is the only remaining body-taking route on the default handler; `app.routes` has three body routes. This is the same class as door 4447's A7 and outside this packet. The cure at the root would be to make the handler's default branch refuse without echoing when the error input cannot be encoded, rather than adding one branch per path.
6. **A6. Small gaps in the test.**
   - The `\ud800` escape form is witnessed only in `body`. My probe drove `\udfff` in `from_number`: fixed 400.
   - The spy covers `_conn()` only. My psycopg-level spies and the server log agree with it.
   - Log capture sees only records that propagate to root.
7. **A7. Pre-existing tenant predicates.** The module's earlier SELECTs carry no tenant predicate (the maker's disclosure, confirmed above). The guard skips `tests/`.
8. **A8. Docstring scope.** The docstring (`app.py:598–607`) frames the refusal as NUL or surrogate. The 400 with the fixed body now also replaces the former 422-with-detail for every validation refusal on the route, including a missing or non-JSON content type. `\xff` gets FastAPI's separate constant 400. One clause would tell the future Twilio-adapter author.

## Could not verify

- The identities of the maker's own six sabotages. They were not given to me; I drove six of my own.
- The maker's wall slip (three route-list lines from two `sheets/` files). Walled, so not opened. The commit touches only the two files.
- Real uvicorn or proxy root_path handling. I emulated it only with `TestClient(root_path="/spine")`.
- The pydantic version a future image build will resolve. That needs a build and network access.
- A real Twilio webhook: form-encoded `From`/`Body`, and the provider's handling of a 400. No adapter exists; this JSON route refuses form bodies on both base and tip.
- `test_fictional_register.py`, the full oracle, `scripts/land.sh` and `crucible/boot.sh`. Walled, so not run.

## Cost

No agents spawned. About 190k tokens in this single worker. Test and probe runtime was about 12 minutes in total (8 modules, 1 base run, 1 cross run, 7 sabotage runs, 4 runs on main plus the cherry-pick, 2 probe passes). Scratch artifacts are in `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/door4455/`, including `probe.py`, `probe-base.json`, `probe-tip.json` and `runs/*.log`.

SAFE
