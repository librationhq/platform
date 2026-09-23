# Member-session backend maker report — 2026-09-15

Prepared the actual prospective API, unnumbered SQL, and ordinary regressions
inside `exchange/member-session-foundation-2026-09-15/backend/` only. T0/off-cliff
fictional preparation. No live application, canon, Git history, numbered
migration, external account/provider, or enacted authority change was made.

Candidate: `files/packages/spine/api/member_session.py` plus
`member_sessions.prospective.sql`. The separate member directory retains
immutable tenant/member and namespace/subject identity; handles and display
names may change. The bearer cookie has 256 random bits and only its digest is
stored. Session rows cannot be reassigned, extended, or resurrected. Current
directory status, session expiry and revocation are read on each authenticated
request. Logout commits durable revocation of the presented scoped session
before clearing its cookie. A deferred database refusal leaves the session
unrevoked and returns service failure.

Login is synthetic-local only and closes under the existing OIDC provider or
required latch. It adds no enrollment. Login/whoami return exactly the four
agreed fields. Context confirms unverified mode only for an absent cookie;
present invalid cookies refuse and database failures do not become anonymous.
The cookie is host-only, HttpOnly, Secure, SameSite=strict, path `/`; browser
foreign-Origin POSTs refuse and login requires JSON. Validation responses omit
plaintext inputs. The cookie never satisfies the operator dependency.

Composition hooks: include `router`; `optional_member` returns `WhoAmI | None`
through the cookie dependency, and `member_in_transaction(conn, tenant_id=...,
token=...)` resolves within a caller-owned tenant transaction. UUID fields are
typed UUIDs. The prospective module reuses the existing `tenant_connection`
candidate and its exact `tenant_transaction` foundation, pinned in `sources.json`.
Report acceptance/scope comparison is left to root's composition, as assigned.

The root read the harness, fixture, source bindings, API and tests before
authorizing a run. Its requested final comparison of every input, harness and
manifest was added and frozen before execution. Ordinary command:

```text
/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/member-session-foundation-2026-09-15/backend/run.py --worker 4321 --run run02
```

Actual `run02/results.json` result:

```json
{"tests_run":17,"failures":0,"errors":0,"skipped":0,"successful":true,"source_stable":true,"source_drift":[],"owned_worker_removed":true}
```

The count means 17 `unittest` test methods, including their subcases, in the one
named test module; it is not a count of acceptance criteria. The database used
existing `0001` + existing `0092` + the unnumbered unit + the fictional fixture.
The API connected as a measured NOSUPERUSER/NOBYPASSRLS role. Evidence is in
`run02/tests.txt`, `run02/results.json`, `run02/runtime-sources.json`, and
`run02/inputs.json`; the full process output is `run02.log`. The existing
Starlette/httpx deprecation warning was retained; no dependency was installed.

The first command used `--run run01` inside the ordinary sandbox and failed
at `docker ps`, before creating a database or importing API/test modules.
`run01.log` and `run01/results.json` preserve that failure. Root independently
diagnosed Docker socket permission denial and approved `run02` with
`require_escalated` for the same finite worker. Automatic review permitted that
requested action. No workaround, new worker, or source cure followed the
permission failure. No source changed between the two attempts.

Coverage includes missing/forged/public-scope/expired/revoked/cross-tenant
credentials, inactive-directory rereads, exact response scope, rename and
recycled-handle identity separation, blocked identity reassignment/deletion,
per-session logout and copied-token refusal, local-login/SSO posture, strict
credential parsing without echo, database unavailability, actual deferred
commit refusal, no operator authority, and actual RLS/transaction cleanup.

Test ordering is prospective, not committed E3.5 evidence. The first test
source was frozen before implementation; two additive tests were frozen before
their browser origin/content-type cure. `tests.initial.py` mechanically
reproduces `tests-before-implementation.json`'s original hash. No application
test ran red before the cure, and no Git change was made. Source-only AST
parsing preceded the runtime run.

Limitations: this is not full/current-migration integration or an independent
review. No final auth policy, real-user qualification, member IdP crossing,
provisioning/recovery authority, timing-oracle resistance, rate-limiting policy,
or production session-retention plan is claimed. The twelve-hour expiry is a
prototype value. Reactivating a membership can restore an unexpired session
unless that session was explicitly revoked. Reads authenticate at their
database statement snapshot; subsequent action boundaries must own their
concurrency discipline. HTTPS/trustworthy localhost is required for the Secure
cookie. Unverified report intake is not changed by this backend module.

Next: root's app/report composition, current-migration compatibility, and two
nonauthor reviews. No further worker or run is armed by this maker report.
