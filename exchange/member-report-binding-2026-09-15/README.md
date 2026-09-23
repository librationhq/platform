# Member identity at report acceptance — prospective candidate

T0/off-cliff source preparation, exchange-only. The enacted authentication and
person-data change would require its gated review and integration. This packet
does not enact it. All authored files are inside this directory.

`files/packages/spine/api/app.py` starts from the exact source-minimal report-text
candidate named in `tests-before-implementation.json`. The receipt copy starts
from iteration06 only. `implementation.diff` is their complete delta.

The actual POST `/api/reports` now resolves the presented member cookie in the
receipt acceptance transaction, before replay lookup or writes. A valid member
stores `reporter_ref=str(member.member_id)` and `authenticated_member`; a supplied
body contact is ignored for authenticated identity, including on retry. The
existing report schema has a textual `reporter_ref` and an independent tier
(`db/migrations/0004_intake_and_cures.sql`). The new member directory permanently
binds its UUID to tenant/identity namespace/subject. This uses that immutable
UUID, never the login handle, email or session ID, as the durable person reference
required by ARCHITECTURE §7.1.

`X-Libration-Report-Scope` must exactly equal `tenant UUID/session UUID` for a
member, or `tenant UUID/unverified` for the explicit anonymous client. It is a
consistency precondition, not a credential. Missing/stale/foreign scope with a
valid member returns 409; a missing cookie with a member scope also returns 409.
A presented invalid, expired, revoked or disabled-member cookie returns 401,
never unverified. Cookie-free legacy requests may omit the header and remain
unverified with their self-asserted contact. Their existing no-header retry class
is retained.

Iteration06 owns the acceptance transaction and rejects an enclosing caller
transaction. Its minimal new `bind_in_transaction` callback invokes the app's
member resolver inside that transaction. This preserves acceptance COMMIT before
the later admission transaction. The server writes the exact scoped-client
value into `provenance.report_session_scope`; the body still cannot supply
provenance, tier, tenant, member or scope. Replay compares the stored tier and
scope as well as the existing external-input comparison. A UUID-like anonymous
contact cannot retrieve an authenticated receipt, another member cannot replay
it, and a new session cannot reuse an earlier session's request identity. A
same-session retry retains the receipt even if the unused body contact changes.

Receipt mismatches/unavailable comparisons remain 409 without returning the old
receipt. Database, transaction and configuration failures return a sanitized
503 saying receipt could not be confirmed; they neither authenticate a member
nor assert that acceptance failed. Member router inclusion makes its existing
session endpoints available to the eventual composed app. SMS remains unverified.

## Actual checks and pending work

Thirteen test methods were authored and hash-frozen before the app/receipt copies
were changed. They use the actual HTTP route and receipt store against a future
root-reviewed disposable PostgreSQL fixture. They cover identity substitution,
legacy/scoped anonymous intake, scope mismatch, a cookie switched after context
confirmation, scope IDs without credentials, anonymous/member/session replay
collisions, another member's replay, rename, logout/inactivity/expiry, actual
acceptance-transaction identity resolution, service failure, and forbidden body
authority. The transaction test compares the resolver's transaction ID with the
receipt INSERT's PostgreSQL `xmin`, rather than trusting a mocked receipt result.

Only source AST parsing and exact input/output hashes were checked. The tests
remain unchanged from the pre-implementation snapshot. **No test, app import,
database or runtime harness was executed.** No committed red-before-green
history, integration pass, oracle result or independent review is claimed.
`source-checks.json` records that distinction. The next action is root review of
this packet, then a separately reviewed finite harness and assigned worker. Two
nonauthor reviews remain owed before integration.

## Runtime composition and limits

- Bind this packet's app and receipt modules together with
  `exchange/member-session-foundation-2026-09-15/backend/files/packages/spine/api/member_session.py`,
  its unnumbered SQL, and its existing `sources.json` bindings for
  `api/db.py` and tenant transactions. The app also retains all its existing
  imports. Receipt schema, iteration06 damper/intake dependencies, and their
  existing base schema must be composed by the root; this packet supplies none
  of those migrations or grants.
- Tests allocate no worker and apply no schema. A runner must provide an isolated
  fictional database, admin fixture DSN `MEMBER_REPORT_ADMIN_DSN`, and an explicit
  application DSN `MEMBER_REPORT_APP_DSN` whose role is NOSUPERUSER/NOBYPASSRLS and
  has the reviewed member/receipt grants. The child environment must keep real
  provider configuration and credentials absent. Tests set only the fictional
  tenant/database binding and suppress the unrelated safety-posture read.
- Authentication retains the member module's documented statement-snapshot
  semantics. It does not hold member/session row locks through receipt COMMIT;
  expiry or revocation after that read can race with already in-flight work,
  including a wait for an existing request's advisory lock. This candidate does
  not claim logout cancels accepted work or serializes with every in-flight
  acceptance. A stronger action-boundary guarantee remains unestablished.
- The session scope is preserved in existing source provenance, not a new
  independent metadata column. If that source becomes unavailable or its
  comparison is retired, retries continue to refuse rather than rebind it.
  The existing immutable-input/transfer guarantees are prerequisites, not newly
  verified claims here. NORMALIZER_VERSION, normalized_fields, external_input,
  ground, quarantine, transfer and fold implementations were not changed. The
  two service-stopped investigations were not reopened or retried.
- Authenticated `reporter_ref` is now a principal UUID. This packet does not
  resolve it to a contact address, implement own-record reads, inbox or appeals,
  complete reporter ride-back, or qualify those downstream consumers. Root owns
  frontend composition. No browser persistence or H-17 activation is included.

No product/canon/Git/sealed/vault/parked-package edits, provider contact, account
access or deployment occurred. This source-preparation task stops here pending
root's next bounded assignment.

Post-baseline update: root ran the fourteen-method packet and supplied two
failures. The narrow receipt cure, corrected INSERT-time test witness, preserved
baseline sources and current verification limits are recorded in
`CURE_REVIEW.md`. Earlier no-runtime statements above describe the initial
preparation; the revised candidate has not yet run.

## Executed successor and completed reviews, 15 September

The preceding no-runtime statements describe earlier preparation. Root's
`candidate01` now records14 passing ASGI/PostgreSQL methods, including the
unchanged lock-wait regression and corrected INSERT-time transaction witness.
Both independent source/evidence reviews approve this bounded delta; neither
reviewer executed API/DB tests. `EVIDENCE.json` binds the exact source, runtime
and reviews. Four additional reviewer-authored methods were then executed by
root and passed, separately recorded in
`../member-binding-extra-checks-2026-09-15/EVIDENCE.json`.

The remaining revocation boundary is the session read after the request-key
lock, not serialization through commit. Session-scope provenance can become
durable correlation metadata. Member contact/own-record/inbox/appeal consumers,
actual client HTTP/native-browser composition, current migrations/full oracle
and the separate refused receipt paths remain outstanding. No landing or
real-use authorization follows from these results.
