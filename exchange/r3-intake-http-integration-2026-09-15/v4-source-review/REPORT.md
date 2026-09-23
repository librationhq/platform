# Source-only readiness review: HTTP harness v4

**READY for the root-owned run using exact backend iteration-06 and client v5.** No blocking source finding in this extension. This is harness readiness, not a runtime result, implementation approval or authority to execute stopped service work. I executed no harness, API import, Docker, connection or HTTP request.

Verified primary bindings:

- `run-v4.py`: `22253d15086d715523cae2909eb92c9ec1fa8a741be05863f25e9912b3a5d72a`.
- `ReportHttp-v4.test.tsx`: `8c8489a0ed9f67bd7849d5195f5d60ca5d325dbec983e7f6df659c2b6bae9fb5`.
- Unchanged helper: `d2c0d93a248fd9f56a06f858b2ad5615dd763c232bf1f3e6f8a6572cb6a3b933`.
- Selected backend manifest: `f0ea3464fa33b7935ab899a033a393de94ecb9de34f4d1e2931f05da493b3eec`.
- Client v5 manifest: `46eddc7d2c7c895c32369ee8c9f3803d85911180e7a21feeb36791adb28f6f54`.

`source-checks.json` binds 14 inspected files. Both runtime client copies match the v5 manifest, and the executed HTTP-test copy matches its frozen source. The old four-test file is an exact prefix of the six-test successor. I read both complete new files, their old/new differences, unchanged helper/config, and finite AST-extracted intake/connection functions. No other v5 implementation review was read.

## Isolation and execution boundary

The reused helper checks worker 4320 absent, loopback PostgreSQL port 9821 free and the exact cached image before creation. Creation retains no-pull, 1 GiB / 2 CPU / 256 PID limits. The run sets a fresh exclusive label; removal checks that label and removes its volumes. The normal invocation must retain that preflight, without `--child`.

The HTTP listener is bound to a fresh `127.0.0.1` socket before startup and that same socket is passed to Uvicorn. The client rejects non-loopback origins and verifies the fresh fixture identity before intake. The wrapper exposes only the marker and actual report route; lifespan is off. Application connections use the owned fixture DSN and role, and the API's `_dsn()` requires the patched environment value rather than falling back to another database. The durable health-reader factory also resolves that patched DSN. The test child receives the owned HTTP origin/identity and has `SPINE_*` variables removed.

Cleanup requests server exit, joins the thread, closes listener/owner connection and removes the owned container. Success requires stopped listener, absent worker, unchanged bound inputs and no newly unbound repository Python imports. Execution failures must remain failures in the captured result. This is inspected cleanup logic, not measured cleanup yet. The fixture is not a global network-denial sandbox, and an empty outbox is not by itself provider-send proof.

The runner accepts a manifest/hash argument rather than hard-coding iteration-06. This readiness binds **only** `--inputs` to the named iteration-06 manifest with its exact hash and a fresh output directory under this packet. It does not approve arbitrary other iterations accepted by the generic argument parser.

## Assertions and accounting

Six tests imply eight successful HTTP response observations plus one 422, and seven distinct receipts/reports: the lost-response case accounts for two successful responses on one receipt. The retained cases imply five grounds/engagements: two affirmative and three lexical. The two new admitted reports add no ground. The expected zero overflow/outbox counts are consistent with those inputs.

The code-point test checks the actual JSON body and then database equality to the complete 20,000-emoji string, with 20,000 characters and 80,000 UTF-8 bytes. If it passes, that establishes this exact client→HTTP→stored-text boundary. It does not establish native textarea behavior or every Unicode input.

The validation test checks an actual 422, retains the frozen request with no client receipt, requires the explicit separate-report action, preserves editing text and the earlier-unconfirmed warning, then checks a corrected request uses a distinct ID. The database cross-check verifies no receipt for that particular rejected request in this fixture. It does not infer that an arbitrary later 422 disproves acceptance of an earlier uncertain attempt. The retained lost-response test separately checks actual duplicate recovery; it is not a combined lost-response→422 scenario.

These assertions are sufficient for the claimed bounded extension if the run actually passes. They do not qualify stopped ground/quarantine changes, general protected access, provider behavior, all input/persistence cases, current gapless/P0 migrations, native browser/AT or the complete R3 journey. No historical SQL body was inspected in this review.

**Recorded stop:** source-only readiness review complete. Execution and its outcome belong to root; this review has no active process.
