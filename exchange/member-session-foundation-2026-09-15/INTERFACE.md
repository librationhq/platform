# Member session and report scope — prospective interface

T0/off-cliff fictional preparation. This does not enact authentication privileges,
open real-data use, or allocate a live migration number. Basis: ARCHITECTURE
§§5.0, 5.7 and 7.1; GROUNDWORK §6 local authentication; the full-build sequencing
decision. H-17 remains dormant. No operator authority is granted by membership.

The backend candidate owns an immutable tenant-scoped member identity and
revocable, expiring server sessions. A high-entropy opaque cookie is a bearer
credential; store only its digest. Session IDs returned to the client are public
scope identifiers, never sufficient to authenticate a request. A directory change
or revoked/expired session is checked on every authenticated request. Display
names and login handles are not durable keys; rename preserves identity, recycled
handles with a new subject never join an old person's records. No self-enrollment
or identity-recovery authority is introduced.

The local fictional login is POST `/api/member/session/login`, with strict
`{handle, password}` input. It is restricted to synthetic tenants and disabled
when existing OIDC configuration or its required latch is present. No claim of
SSO qualification follows. Unknown/disabled/incorrect credentials have one
bounded failure response. No plaintext credentials enter the database record
or diagnostic output.

GET `/api/member/session/whoami` and a successful login return exactly:
`{tenant_id, member_id, session_id, display_name}`. The first three fields are
UUIDs; their tuple is the browser's scope, never its authority. Missing or invalid
credentials receive 401; service failure must remain distinguishable from an
unverified/absent session. Logout is POST `/api/member/session/logout`: revoke the
specific presented session durably, clear its cookie, and support safe repetition.
A copied token must stop authenticating after successful logout commit. A failed
revocation must not be reported as server-side logout success.

The frontend owns one in-memory report submission per confirmed scope. A route
remount retains that owner. Session verification uncertainty hides and suspends
the previous owner rather than presenting it as unverified; only confirmation of
the same scope may resume it. Logout or a confirmed scope change disposes the old
owner, cancels local waiting and prevents late responses from restoring its text,
receipt or request identity. No browser persistence is added. Anonymous reporting
remains a separate confirmed unverified mode; it never acquires member authority.

Implementation ownership: the delegated backend maker writes only `backend/`
in this packet; root owns client lifecycle changes and later composition. Backend
tests and fixture code are prepared before execution; root reads a new runtime
harness before authorizing its bounded local run. Ordinary regression evidence,
two nonauthor reviews, current-migration integration and reserved enactment remain
distinct. No parked campaign package or service-stopped backend task is selected.

## Context and report composition, 15 September continuation

GET `/api/member/session/context` returns `{tenant_id, member:null|WhoAmI}`.
Missing cookie is confirmed unverified only after the configured tenant is
available. A presented invalid, expired or revoked cookie returns401; database
failure returns503. Neither is an anonymous fallback. Responses use no-store.

The scoped frontend sends `X-Libration-Report-Scope: {tenant_id}/{session_id}`
for a member and `{tenant_id}/unverified` for confirmed unverified mode. This
header is an intent precondition, never a credential. Acceptance resolves the
actual cookie inside its owned tenant transaction before accepting or replaying
any receipt. Member report identity is the immutable member UUID; body contact
cannot override it. Tier and server-derived session scope must also match on
replay. Legacy clients without a cookie/header retain unverified intake.

The receipt service owns its transaction, so the app cannot wrap the existing
entry point in a new transaction. The separately assigned prospective binding
packet adds only an acceptance-time callback and replay scope comparison. Its
scope excludes the service-stopped ground-subject and quarantine-normalizer
changes, and cannot establish those paths safe. Authentication at the statement
snapshot does not promise to undo a report already accepted before revocation.

The frontend's current owner hides on route unmount, backgrounding or uncertain
verification and checks context on return. User-requested sign-in/out clears
its current report before the HTTP action; the surface explains that a submitted
report may already have been received. Local clearing does not prove server
logout. Password input is cleared at submit; no browser persistence is added.
New interface wording and deployment/real-use qualification remain prospective.
