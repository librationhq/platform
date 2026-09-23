# Member UI / HTTP / receipt preparation

T0, off-cliff, exchange-only preparation by `/root/member_continuity_scope`.
The implementation and harness inputs are frozen for root review. **No API,
database, browser, TypeScript or jsdom runtime was executed in this preparation.**
Worker 4323 (PostgreSQL port 9824) is reserved and unarmed.

Read `run.py`, `web/src/MemberHttp.test.tsx`, `web/vitest.config.mts`,
`runtime-sources.json` and `harness.diff`. `SOURCE-CHECKS.json` records the finite
hash comparison and source-only Python AST parse. The exact proposed invocation,
from the repository root after root's review, is:

```sh
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/member-http-integration-2026-09-15/run.py --worker 4323 --run candidate01 --suite http
```

## Three cross-boundary scenarios

| Scenario | Actual interaction and acceptance assertion |
|---|---|
| Unverified | The mounted `MemberReport` fetches actual context, displays unverified reporting, and sends a report with null `reporter_ref`. The UI must show its real receipt. PostgreSQL must retain unverified tier, null principal and the exact tenant/unverified scope. |
| Member and logout | UI sign-in clears the prior draft and password field. Actual login sets the bearer; actual context determines the scope header. The next receipt must store the immutable member UUID and `authenticated_member` tier. UI sign-out clears a later draft immediately, confirms anonymous context, and leaves no old receipt visible. The copied, now-revoked bearer must get 401 on the actual report API. PostgreSQL must show durable `revoked_at`. |
| Switched/new session | A second actual HTTP login changes the shared synthetic jar. Returning to the UI must hide the earlier member's receipt and provide a blank report. Replaying that receipt's input under the other member's valid scope must get 409. A second session of the same member must reject a still-visible draft's old scope before revalidation; revalidation must dispose the old draft. Replaying that member's prior receipt under the new session scope must also get 409. Neither replay may disclose the prior receipt ID. |

The database witness expects exactly four accepted receipts across eight report
requests: four 200s, one 401 and three 409s. It joins actual receipt inputs to
actual session principals, checks each request ID, verification tier and exact
scope provenance, and requires no extra receipt after refused attempts. Four
actual login sessions and one durable revocation must match the HTTP observations.
No acceptance/admission/session/context behavior is mocked. The standing safety
posture lookup also remains actual; these scenarios assert receipt/principal
semantics, not crisis presentation or downstream action.

## Bound sources and runtime delta

The five implementation modules are byte-identical captures from client
`REVIEW-INPUTS-v7.json`: `MemberReport`, `memberReporting`, `reportSession`,
`reportSubmission` and `ReportPage`. No implementation file was edited.
The 95 production Python import bindings exactly retain member-binding
candidate01; the three unused test-module bindings were removed. Its 133 ordered
SQL bindings are also identical and directly referenced: historical130 plus
prospective member SQL, disposable role grants and the existing insert witness.
No SQL was authored or copied into this packet. This is **not current-migration
integration**. The unused insert witness stays only to preserve the reviewed
fixture without another schema variant.

The parent keeps the prior cached-image, label ownership, occupied-name/port
refusal, loopback-only publication, no-mount, `--pull=never`, 1 GiB/2 CPU/256 PID
limits and final hash/Docker cleanup. The child now starts one loopback HTTP
listener and invokes cached TypeScript and Vitest with explicit
`--configLoader runner`. A new owned child process group covers its Node
descendants; bounded TERM/KILL and reaping prevent a timeout from stranding them.
The HTTP thread has bounded shutdown. Per-run client captures and caches stay in
the new packet. The parent budget is 210 seconds, child 110, typecheck 25, Vitest
50; individual HTTP fetches time out at eight seconds. PostgreSQL keeps its
reviewed non-superuser/non-BYPASSRLS role and database-side timeouts.

The route boundary exposes only context, login, logout and report plus a
read-only run-identity marker. Fictional tenant/member seeding happens through
the owned fixture's admin connection, never an HTTP admin endpoint. Actual APIs
connect as `member_report_candidate`. The Node process receives fictional
fixture values and run identity; no DSN, provider setting or bearer is exported
to it through environment variables. Bearers remain only in the synthetic jar
and are omitted from observations.

The manifest binds 272 repository/cache files plus the exact existing Python
and Node executable hashes. Eleven package versions and eleven tool/library
entrypoint hashes are included. This is a finite cached-dependency witness,
not a full transitive dependency integrity census. There are no downloads or
installs. The source check records no drift.

## Cookie and completion limits

Node's explicit bridge forwards the actual `Set-Cookie` bearer as an actual
`Cookie` header on loopback HTTP and adds the matching Origin. It checks the
server's Secure, HttpOnly, SameSite=Strict, path and host-only cookie attributes.
**It deliberately does not enforce native browser cookie rules.** It proves
the client/API/principal seam only if these pending tests pass; it proves
neither native Secure/HttpOnly/SameSite enforcement nor hosted HTTPS operation.

The lean native follow-up would build a minimal entry mounting these same five
modules with the cached Vite tool, then serve the fixed build assets on the same
owned loopback origin alongside these actual API routes. An isolated native
browser context could exercise login, report, focus return and logout with its
own cookie jar, without an admin endpoint, provider configuration or OS trust
change. No such entry, server mode or browser runtime was added here. Observed
native loopback behavior would still be described as loopback behavior; hosted
HTTPS, deployment cookie configuration and cross-site enforcement need their
own appropriately scoped verification.

The two binding reviews' limits remain: authentication is checked at a statement
snapshot after the request advisory wait, without locking session validity
through commit. Logout does not cancel already accepted work. Member/session
retention, member contact resolution, own-record/inbox/appeal/recovery and the
full mounted route journey remain separate unfinished work. The broader backend
refusal and the service-stopped ground-subject/quarantine-normalizer paths are
unchanged; these three scenarios neither compose their proposed cures nor
requalify them. Integration preparation is not landing or real-use approval.

Preparation stops with root's runtime review and assignment as the next action.
No background worker or follow-up runtime is armed by this packet.
