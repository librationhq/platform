# Own-record adapter through actual HTTP — prepared only

T0/off-cliff fictional exchange preparation. **Root must read `run.py`, `fixture.py`, the single HTTP test file, and `runtime-sources.json`, then explicitly assign a worker before execution.** No server, API, database, socket, container, or HTTP test has been run or allocated by this preparation. The finite TypeScript check passed; both Python files parse as AST.

The proposed worker is **4326**, PostgreSQL port **127.0.0.1:9827**; this is a proposal, not a reservation. After root assignment, the proposed command from the repository directory is:

```sh
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/member-record-http-integration-2026-09-15/run.py --worker 4326 --run candidate01 --suite http
```

The harness accepts an explicitly assigned worker in the inherited 4000–5000 range and refuses an existing named worker or occupied loopback database port. HTTP uses a separately owned loopback port selected by binding port zero, plus a unique run-identity marker. No public listener or deployment is involved.

## Exact source composition

`base-run-focus-v3.py` and `base-focus-v3-inputs.json` preserve the reviewed predecessor HTTP lifecycle. `base-assembled-inputs.json` preserves the current assembled backend source manifest. `harness.diff` shows the exact lifecycle changes. All **246 assembled input entries, 103 import bindings, and 135 SQL inputs in their existing order remain unchanged**. Additions yield **272 fixed repository inputs and 104 named import bindings**. No backend test suite is selected, and no migration or import discovery occurs.

The application is the actual `backend/composition/app.py` with the actual cured `backend/cursor-cure/member_record.py`; the route is natively included. The application, session resolver, report acceptance, record query, transaction, and response are not mocked. The exact independently reviewed adapter is unchanged:

```text
memberRecord.ts  99d2e5a344278740797142f398fb0793a54e8addf79e0065bab15ff2bf868929
app.py           619dfc007bb6b1739434bf4c7ba84f3070d8c756cc3dd5bf745cdec5a92747eb
member_record.py 0deb56f9185dea033b9324b4c55176e2e94346b6fa6688b630fe94fa39db8535
```

The copied memberReporting/reportSession/reportSubmission sources retain their earlier reviewed bytes. Current backend `README.md` (`90dd3169…`), `ASSEMBLED-EVIDENCE.json`, client `EVIDENCE.json`, and `REFERENCE-SUCCESSOR.json` are explicitly bound. The earlier client manifest and its historical README reference remain untouched. No peer review text was used to author these integration tests.

## Three discriminating flows

1. Two authenticated members submit **22 reports through the actual existing submission adapter and HTTP acceptance route**. One member's 21 reports span two record pages; the other member sees only their one report. The first member signs out and obtains a new session, retaining the eligible original history. Cross-member and old-session cursors receive 409. Old or different client expected scope rejects the actual response even when the server correctly returns a page for the current cookie.
2. A missing cookie receives 401. A real login reads an empty authorized page, then real logout commits revocation; a copied old token receives 401. The empty successful page remains auditable.
3. Direct synthetic notice fixtures distinguish a shared recipient-specific projection, a corrupt approval with unavailable guidance, and an exclusively other-person notice. Actual read-adapter/HTTP projections exclude other recipients, endpoints, approval detail, and unqualified guidance. **These notices are direct SQL read fixtures, not output of `run_send`, enrollment/contact ingestion, approval, or delivery providers.**

The expected combined trace is **6 actual login sessions, 2 revocations, 14 record requests: 10 HTTP 200, 2 HTTP 401, and 2 HTTP 409**. Two HTTP 200 responses are deliberately rejected by the client because its expected scope is stale or different. Those successful server reads still owe an access audit; client rejection is not evidence the server did no work.

`fixture.verify` reads committed PostgreSQL rows after HTTP completion. It checks all 22 receipt/report/source/origin/comparison/session-provenance links, the exact session set and revocations, and an exact multiset of all **10** expected `access.member_view` payloads: actor, member scope, view kind, ordered object references, pagination cutoff, and read-start timestamp. This checks durable staging, **not completed sealing**. The earlier 17 ASGI regressions and 22 adapter tests are not rerun or added to these three scenarios' count.

## Runtime and cleanup boundaries

The inherited application role is `member_report_candidate`, **NOSUPERUSER/NOBYPASSRLS**, inheriting `spine_app` and the already reviewed explicit read/event-staging grants. It is not a read-only-role qualification. The administrator exists solely for disposable setup and durable-row assertions, and has no HTTP endpoint. The listener exposes only the run marker, existing member context/login/logout, report submission, and member-record GET routes. There is no alternative reader connection or second identity registry.

The fixed cached Python 3.12.14 and Node 22.23.2 executable digests are checked. Cached TypeScript 5.9.3, Vitest 4.1.10, and Vite 8.2.0 named entry files/package metadata are bound. The inherited image is `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, with `--pull=never`, no mounts, 1 GiB memory, 2 CPUs, and 256 PIDs. This finite binding does not hash the entire third-party dependency tree.

The Python child receives only fixed PATH/LANG/Python flags, the two owned fictional database DSNs, the application DSN, and the fictional session secret. Node receives fixed PATH/LANG/test flags, run-local temporary/cache directories, loopback origin, run marker, and public fictional fixture identities/password. Node receives no DSN or signing secret. The explicit memory-cookie bridge reads actual Set-Cookie responses and sends the token over owned HTTP; it does **not** enforce native browser Secure/HttpOnly/SameSite policy or establish hosted HTTPS behavior. It neither alters record responses nor creates session authority.

The parent work deadline is 210 seconds, child 110 seconds, typecheck 25 seconds, and Vitest 50 seconds. Individual HTTP operations are bounded at eight seconds; application statement/lock timeouts retain eight/seven seconds. PostgreSQL readiness is bounded at 30 seconds; HTTP readiness at ten. Server shutdown requests a five-second graceful deadline and joins its thread for ten seconds. The Python child owns its Node descendants' process group; the parent applies TERM/KILL only to that exact group and reaps it before database cleanup, including after a failed child returns. TERM waiting is three seconds, reaping five. Cleanup commands have separate 30-second limits, not one combined 30-second cleanup budget. Container removal requires the original unique ownership label. A forced external kill is not proof of cleanup; successful evidence requires stopped HTTP, reaped child, and absent owned worker.

Root's source review required the exact parent TERM/INT handler from `exchange/member-native-rehearsal-2026-09-15/run.py`. It is now carried in `main`: ordinary interruption raises `KeyboardInterrupt` into the owned parent's existing cleanup. Child process-group disposal is unchanged. The header now accurately names the finite reviewed fixture import. `before-signal/` preserves the initial prepared harness/manifest/README; `review-followup.diff` shows only these requested harness corrections. `preparation-checks-v2.json` binds the final hashes and exact handler-source comparison. No runtime was used for this follow-up.

## Preparation evidence and remaining claims

`tests-before-harness.json` preserves the three new tests before the derived harness existed. `preparation-checks.json` records AST checks and unchanged inherited bindings; `preparation-types.json` records only the successful finite typecheck. No runtime pass is claimed. Root owns subsequent runtime and evidence consumption.

This is one fictional tenant over actual loopback HTTP. It does not add another foreign-tenant scenario to the existing ASGI evidence. SQL remains the historical assembled fixture, not current migration qualification. No UI/SPA/browser/assistive-technology integration, source-retirement ownership, general redaction, full inbox, appeal, departed-member, real producer, provider, full-oracle, landing, or live-use claim follows. Existing parked and stopped work remains untouched.

Stop: prepared for root review and worker assignment; **HTTP/API/DB/server execution remains unarmed here**.


## Root execution successor

Root read the complete final harness, fixture, three HTTP scenarios, configs and
source manifest, then assigned worker4326. candidate01 passes3/3 with TypeScript0
and no failures, errors or skips. Twenty-two actual accepted reports, six sessions
and two revocations match the database. Ten successful server record reads have
ten exact durable access rows; the four server refusals add no successful read.
Two client scope rejects follow correctly audited HTTP200 responses. All272
source bindings and2 executables reverified, HTTP stopped, child reaped and owned
worker removed. EVIDENCE.json binds the result. No service remains running; all
prototype, native-cookie, producer, retention, redaction and full-journey limits
above remain. No other scope or landing advanced.
