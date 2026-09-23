# Runtime packet awaiting root review

T0/off-cliff preparation only. No import of the app, test modules or harness;
no Docker command, database, API call or runtime execution occurred. The original
app, receipt candidate and thirteen-test file remain byte-identical to
`source-checks.json`. No concurrency cure was made.

Root should read these new files before assigning a worker:

- `run.py`: parent-owned fresh PostgreSQL plus a timed test child.
- `runtime-sources.json`: the complete ordered SQL list, explicit Python module
  allowlist, source hashes and exact selected test methods.
- `runtime-fixture.sql`: fictional login role inheriting the historical
  `spine_app` privileges, member-table grants and database-side timeouts.
- `files/packages/spine/tests/test_member_report_lock_wait.py`: one additional
  actual PostgreSQL concurrency test.
- The previously prepared member SQL is an added runtime input:
  `exchange/member-session-foundation-2026-09-15/backend/member_sessions.prospective.sql`.

`runtime-review.json` binds those four new files and confirms that candidate and
original tests stayed unchanged. Source-only AST parsing passed for the harness
and new regression. Every manifest input's current hash matched during preparation.
That is source evidence, not a runtime result.

## Finite composition

The SQL order exactly reproduces the 130 SQL inputs from the root's successful
`exchange/report-text-boundary-2026-09-15/candidate-run01/inputs.json`, in the
basename order used by its named harness, then adds the member SQL and this
fixture's grants. This is **historical130 + two SQL inputs**, not current gapless
migrations. The prior helper and `db_util` are not imported. No migration glob or
test discovery is executed.

The 98 repository import bindings reproduce the prior selected production
composition, overlay this packet's app and receipt, then add the member module
and two test modules. Member `api/db.py`, tenancy, OIDC and reason dependencies
retain their fixed source hashes. The previously selected operator-session UUID
cure remains selected; the older operator module listed by the separate member
backend tests is not overlaid. The complete manifest contains 236 hash-bound
entries: 98 modules, 132 SQL inputs and six composition metadata files.

The runtime imports only those named repository modules. Each file is hashed
before import, loaded repository paths are checked afterward, and all input,
harness and manifest hashes are rechecked after the run. Third-party libraries
come from the selected existing Python environment; no install occurs. Tests use
FastAPI TestClient to exercise the real ASGI route and real PostgreSQL. There is
no external HTTP listener, browser or real-provider qualification.

## Concurrency regression and execution boundary

The separate regression holds the same request-key advisory lock in a second
transaction, launches the real report request, and observes that backend's actual
PostgreSQL advisory wait with the known blocker PID. It then commits member
session revocation, releases the lock, and asserts `(HTTP status, new receipt
count) == (401, 0)`. Both waits are bounded and the blocker is released in a
`finally` clause. The current candidate checks its session before the lock, so
this test is expected to expose that gap; it is neither skipped nor marked
expected-failure. Root must establish the actual baseline before authorizing a
cure.

The harness requires explicit `--worker`, `--run` and `--suite` arguments. Suites
are `ordinary` (the original thirteen named methods), `lock-wait` (the one new
method), and `all` (fourteen methods). Selecting the new method explicitly avoids
rerunning inherited ordinary tests through its fixture subclass. No worker is
selected by this preparation. Root can invoke the reviewed file with its chosen
existing Python runtime only after assigning that worker and a fresh run name.

The exact cached image is pinned in the manifest. Creation refuses an occupied
name or loopback port, uses `--pull=never`, a unique ownership label, a 1 GiB/
2 CPU/256 PID cap, and only a `127.0.0.1` PostgreSQL binding. No host mount is used.
The test child receives only explicitly constructed fictional DSNs and a small
environment; provider/account configuration is absent. Its database role is
NOSUPERUSER/NOBYPASSRLS, verified by each ordinary test's connection helper.
Queries have an eight-second ceiling, lock waits seven seconds, the test child
90 seconds, and ordinary parent work 180 seconds. Cleanup commands have their
own bounded allowance and remove only the uniquely labeled owned container and
its volumes, including after a failed baseline or uncertain create response.

No stopped wrong-card/ground or quarantine-normalizer work is selected for test
execution, inspected for a new defect, or changed. Existing prior source modules
remain dependencies of the actual app; their presence is not a new qualification
of their stopped paths. The next action is root review and worker assignment.
