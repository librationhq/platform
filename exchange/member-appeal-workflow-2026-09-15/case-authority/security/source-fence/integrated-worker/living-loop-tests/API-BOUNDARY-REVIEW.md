# LivingLoop: bounded API source review — 2026-09-19

T0, off-cliff, independent report only; prospective product integration is T2. I made none of the five API subjects or the LivingLoop adaptation. This is static source evidence, not execution readiness, an 18-test result, an API-wide approval, or a landing approval. No target import, request, SQL, Docker, installation or network operation occurred. Only this report was written.

**Two concrete defects need follow-up: the selected ratification HTTP caller cannot enter the new transaction-owned ratifier, and OIDC token expiry accepts non-finite numbers. Neither is exercised by these 18 LivingLoop methods.** The selected password-login, notice review/approval and confession connection/session mechanisms already exist; replacing them would duplicate work.

## Exact reviewed selection

`F` below means `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence`; `L` means `F/integrated-worker/living-loop-tests`.

All five files were read completely in bounded chunks and their hashes rechecked against `DEPENDENCIES.json`:

| Subject | Actual source | Lines | SHA-256 |
|---|---|---:|---|
| app | `packages/spine/api/app.py` | 1307 | `4a2b33e6776983313b2d40f22249a434fd1833192ede4e3ff99fb6f1023c4e5e` |
| db | `exchange/tenant-session-integration-2026-09-15/files/packages/spine/api/db.py` | 19 | `1ee11469bce223a5a4a710ed7ff6b87567674f0011c1ecc8ae2f36f40b67f63f` |
| session | `exchange/member-appeal-workflow-2026-09-15/operator-action/candidate02/session.py` | 865 | `c28cf87748ad0b3a33791a39c46d4b9fa3dfc430d1260d668990f3c6d995c0e3` |
| oidc | `packages/spine/api/oidc.py` | 436 | `2f404deacd34e3d141babb48606fe882d1b426396bbff22bcd0216de6dcc30de` |
| console | `F/confession-owner/candidate01/console_api.py` | 2703 | `a024a5d10326c0f5215a9f944847bdf593eff441dde4a900e49e330aaf9916fc` |

Selection anchors: `L/DEPENDENCIES.json` `00a6492b3c10c4d7a69afea31b1f73f494f9a16d82960c6bbf279ef7df4ad959`; `L/PREPARATION.json` `a87f030848e77415b8f96f69179219c896bd863652bf7b2820297124c6328ecd`; `L/test_living_loop.py` `d7534bd8d5400795ee8514f77ef18c8d4977d351e1600e7e1eaf71bd952e9281`. The preparation enumerates the exact 18 identities. I inspected their executable bodies and relevant helpers, using AST rendering to omit historical docstrings where useful. This is not a fresh audit of all 32 added modules.

## Material findings

### F1 — Ratification HTTP composition rejects its legitimate caller

The selected console's `console_ratify_card` (986–1072) uses `_conn` (336–361). That factory opens an autocommit connection and installs a SESSION tenant; it does not create a `tenant_transaction` owner. `F/worker-ratified-owner/retention-candidate02/ratify.py:74` immediately calls `enter_security_admission`. The selected `F/candidate01/security_fence.py:37–43` calls `assert_tenant_transaction` before any admission SQL. The selected typed tenancy requires an actual current owner. Thus even a valid cookie and valid card reach a `TenantContextError`; the console's `except ValueError` converts this implementation mismatch to HTTP 409. No ratification is recorded. This follows directly from the selected call chain; no HTTP reproduction is claimed.

The ordinary integration cure must also preserve current authorization:

- Reuse the existing clean `tenant_connection` owner. Merely opening it around the old call is insufficient: `Depends(require_operator)` resolves a seat before the action's later lock waits, and the old handler trusts that earlier handle.
- Reuse `operator_for_action` in the same owned transaction. Its existing contract locks the exact operator row and rechecks the cookie and active directory seat after that wait. Enter the source/security fence before identity and downstream action locks; the ratifier's later admission is then a reentrant acquisition. Recheck authorization after substantial later waits/work as its contract requires. A fresh lookup on another connection cannot hold the action's identity fence.
- `operator_for_action` explicitly grants **no case, role or shield permission**. The selected ratification handler contains no case-access authorizer. Its typed card ID, current tenant and named seat do not establish that missing authority. A focused follow-on must identify and reuse the applicable existing case-access mechanism, evaluate it against current locked evidence in this owner, and preserve its refusal semantics.
- `RatifyIn` (927 onward) carries verdict fields and a reason, but no reviewed-artifact commitment; this handler has no corresponding review endpoint. The five-file selection therefore does not establish artifact-bound ratification. Where the approved interaction requires a reviewed artifact, its identity, current case facts and exact proposed act must be checked in the same owner before the write. Do not invent a new policy or imply that a transaction wrapper supplies this evidence.

A discriminating successor HTTP regression should cover actual authenticated ratification and an operator revoked while the request waits, using the real directory/owner/fence/ratifier. Case-access and review binding require their own existing-source mapping before claiming the entire ratification flow. **None of the current 18 methods requests `/api/console/cards/{id}/ratify`.** Their success could not resolve F1.

### F2 — OIDC expiry admits NaN/positive infinity

`oidc.validate_id_token` decodes claims using default `json.loads` (395–398), accepts an `int` or `float` `exp` (425–427), and rejects only `expiry + CLOCK_SKEW_SECONDS < now` (428). Default JSON decoding admits non-finite constants; NaN and positive infinity pass that comparison. An otherwise correctly signed token with matching issuer, audience, nonce and subject can therefore return a subject without a meaningful expiry. This is conditional on a valid issuer signature, not a forged-signature bypass.

The prepared session cookie verifier already rejects non-finite float expiry (`session.py:302`). The narrow OIDC correction is ordinary input validation plus signed malformed-expiry regression coverage. It is independent of the existing JOSE-versus-stdlib, PKCE, nonce-reuse and proxy/redirect policy choices described in the public source. Those choices are not silently settled here. LivingLoop exercises the seeded password-login branch, not OIDC; no OIDC execution or comprehensive cryptographic review is claimed.

## What the 18 methods actually exercise

Common setup submits a fictional SMS `STOP`, seeds one fictional campus/graph/roster and uses real password login for seeded operator seats. Requests run through `TestClient(app)`; the API obtains its actual selected database/session dependencies without a dependency override.

| Methods (source location) | Actual request/worker boundary |
|---|---|
| Main incident (773) | Report intake → full worker beats → GET approval artifact + POST action review + final approval → fake SMS dispatch/STOP suppression → escalation read → freeze review/confirm and lift review/confirm → ledger → correction → publication → confession. Includes absent-cookie and forged body-actor refusals, distinct correcting/authorizing seats, duplicate confession refusal, last-inch isolation, stop flag and fake card anchoring. |
| Expired apology (1180), rail (1364) | Same actual report/approval/correction/confession routes; real expiry and dispatch owners, quiet-hour release, exact SQL expiry-commit fault, outbox uniqueness and concurrent uncommitted-arm refusal. The rail positive control drops the index inside a deliberately rolled-back administrator transaction. |
| Heartbeat (1543), process entry (1615), durable breaker (1646) | Actual beat/posture persistence; `main(["--once"])` and `run_forever(..., once=True)` are called **in this Python process**; durable health uses real separate database connections. No executable launch, supervisor restart or service deployment is tested. |
| Provider and served-model accounting, three methods (1736, 1792, 1866) | Actual report/worker/pipeline/persistence and real local streaming HTTP; checks provider provenance, echoed served identity/mismatch and missing echo. This is accounting, not qualification of any vendor or served model. |
| Configuration/shape, four methods (1915, 1946, 2020, 2263) | Actual assembler gap handling, malformed model refusal, absent key, default prompt-builder identity and honest unconfigured beat. The last method also deliberately calls a default vendor-host bundle to test refusal. |
| Egress refusal (1986), real local wire (2038), dead wire (2095), spend ceiling, two methods (2125, 2174) | Actual transport parsing/validation, durable failure, budget refusal and prompt-builder degraded path. The egress method intentionally attempts both a TEST-NET address and the default vendor host; both must be refused locally. |

Concrete HTTP path set: `/api/reports`; `/webhooks/sms/inbound`; `/api/console/session/login`; notices `approval-review` (GET and POST) and `approve`; `escalations`; `send-posture/freeze-review`, `freeze`, `freeze/lift-review`, `freeze/lift`; cards `ledger`, `corrections`, `confessions`. No OIDC, ratification, own-record/export, member guidance-page, ordinary queue, browser or static-asset journey is exercised.

Authentication evidence is meaningful but bounded: the real cookie signature and current active directory seat are used; approval reauthenticates under its existing owner; confession uses the already prepared `operator_for_action` callback. The fixture supplies `postgres/test` to **both API and worker**, explicitly permitted by its own preparation. It does not establish ordinary-role grants, cross-campus RLS, complete case-access policy or production session custody. An expired/revoked-during-action cookie race is not among these 18 methods.

## Import, execution and launcher boundaries

1. The five modules perform no database request merely by importing. They construct the FastAPI app/routers, Pydantic classes, HTTP exceptions and constants. OIDC constructs a urllib opener at import (`oidc.py:104`); that is not an HTTP request, but default proxy discovery and SSL/native dependencies need to be included in runtime review. Preserve an explicit environment without ambient provider keys, OIDC configuration or proxies; do not inspect or borrow secrets.
2. App import checks `web/dist` and mounts assets plus the SPA fallback when present (`app.py:1297`). A read-only metadata check during this review found that directory **present**. `StaticFiles(check_dir=False)` is constructed and routes are registered; no asset-content read is needed for these named API routes. Record this branch and prevent an accidental fallback from reading unbound web files. It is not a qualified frontend build, and deleting or hiding it is not part of this review.
3. `TestClient` uses in-process ASGI, portal/event-loop and sync-handler threads, not an API TCP listener. The test does not use its lifespan context manager. No lifecycle hooks exist in the five read subjects, but this is still not a server startup/shutdown qualification. Guards and origin/cleanup observations must cover worker, portal, handler and provider threads, not just the main thread.
4. Actual permitted network is PostgreSQL at `127.0.0.1:9856` and tracked ephemeral `127.0.0.1` fake-provider listeners. There is no real SMS transport; `FakeWire` supplies the explicit adapter seam. `understand/client.py:521–532` uses real stdlib HTTP(S) connections and its stream watchdog. HTTPS construction on the intentional refused default-host path can load SSL/native libraries even though no handshake is allowed.
5. `packages/spine/tests/__init__.py` really patches `socket.socket.connect/connect_ex`. Its own text correctly states that DNS may occur first. `test_living_loop.py:2017` and `2344` call the default provider host. A launcher must prevent **external DNS before resolution**, retain the original tripwire, and record which instrument actually refused each path. If an added resolver guard satisfies a refusal assertion, that is evidence for the combined guard, not proof that the original connect guard prevented DNS. No permission to resolve or contact a real vendor follows from an assertion expecting refusal.
6. The test DSN bounds connect to three seconds; API factories otherwise supply no statement/lock deadline. Preserve the exact configured DSN while the disposable server/outer instrument supplies declared SQL and process deadlines. `main` installs signal handlers and calls logging setup; the test saves/restores the handlers. The launcher must retain an external parent deadline that these in-process changes cannot disarm. Actual process-entry logging is expected output, not an empty-output invariant.
7. FakeProvider tracks/closes its listener, accepted sockets and non-daemon threads with bounded joins. Real worker/provider concurrency adds threads requiring observation too. The expiry fault uses `sys.settrace` and asserts no existing trace; avoid colliding with it. No OpenSSL subprocess, TSA HTTP call, external worker process or console asset process is needed by the selected paths. The fake signing callback returns `b"fake-token"` without trusted CA; `_seal` explicitly uses its unverified legacy card lane. This establishes neither RFC3161 verification nor tenant anchoring.
8. Two historical isolation legs still replace `worker.open_restore_reach_tasks` and `worker._sweep`. They measure beat isolation at those seams; they do not qualify an actual sweep SQL failure. The separate new expiry fault does exercise real SQL/commit behavior. Most positive provider tests use scripted prompts; the actual default prompt builder is exercised on the spend-decline path and checked for identity. Seven model steps reach the fake wire; U5 honestly records the missing recall producer. None of these facts can be renamed complete model functionality.

## Recommended next scope

Continue the already planned fresh HTTP-runtime qualification and finite LivingLoop launcher review, with the explicit DNS, threads, native images, signal and SQL bounds above. Reuse the existing db/session/confession cures and keep all 18 strict expectations. Finish the finite remaining helper/publisher source readiness separately; this five-file review does not replace it.

Prepare the narrowly scoped ratification caller/authorization successor and its authenticated-route regression from F1, then the independent OIDC finite-expiry correction from F2. Neither issue warrants reopening settled founder choices or treating an unspecified pending decision as a universal blocker. Real SSO configuration/activation and any genuinely reserved policy decisions remain separate. No source correction or execution was made by this review.
