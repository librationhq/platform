# Independent member-session backend review one — 2026-09-15

I built none of this candidate. This is a T0/off-cliff, exchange-only source
and evidence review of fictional preparation. It does not approve a landing,
authentication privileges, real data, or a complete platform. No other review
or peer conclusion was supplied to me.

No blocking finding was established in this bounded candidate. The current
source supports the proposed member-session foundation and the report keeps
the distinction between that foundation and the remaining composition work.

## Exact review target

All paths below are relative to
`exchange/member-session-foundation-2026-09-15/backend/` unless stated otherwise.

| File | SHA-256 |
| --- | --- |
| `files/packages/spine/api/member_session.py` | `68d7870e24998c0cdddec75f0ebb2224811e19dcac6dbede8420e116a0761b46` |
| `member_sessions.prospective.sql` | `5394e65ca4bc685d4afb9649d9d09217cf9abe8a95c3b35607d4b07d1188f7d6` |
| `files/packages/spine/tests/test_member_session.py` | `d496ebb525ec74c1041c1cc735e03c018b508c289d5e0057f98492fa32f97500` |
| `sources.json` | `86ca9e909d3ad44bc193d97be3045ba8c08aecc8c965a2a2a9828b9f96af7270` |
| `run.py` | `f602d08a437c1e1d7310f0d8d54168f9e4e2f6b97e8b79e72cefee0259d76955` |
| `REPORT.md` | `94a725d285d9dc1f0ed42a7ae5eaac007352816a889c0b996127f0945d8d4863` |

I read the full goal objective, packet interface, candidate API, candidate SQL,
fixture, tests, harness, maker report and run captures. Dependency inspection
was limited to the named source manifest: the transaction owner and database
helper, relevant operator-session dependency and OIDC posture functions, and
the two existing bootstrap migrations. I did not review the rest of the
operator/IdP implementation as a new qualification target.

`MEASUREMENTS.json` records my independent finite hash comparisons. Its
population is fourteen declared inputs: nine repository Python module bindings,
four SQL inputs, and one test module. All fourteen current input hashes match;
the harness hash matches separately. `run02/inputs.json` equals the current
manifest. All nine recorded runtime module bindings match that manifest.
This establishes current source/evidence binding, not immutable history or
independently observed runtime behavior.

## Source findings

- **Authentication is cookie-derived and tenant-bound.** The opaque token has
  32 random source bytes, and only its SHA-256 digest is inserted into the
  session table. Public member/session UUIDs cannot substitute for that token.
  Resolution explicitly predicates tenant and digest, joins the current member
  row in that tenant, and requires active membership, no revocation, and current
  expiry. The internal composition helper first checks transaction ownership.
- **Unverified and unavailable remain distinct.** Only an absent cookie returns
  `None`. A present malformed, unknown, expired, revoked or inactive-session
  credential refuses with 401. Context confirms an anonymous tenant through an
  actual tenant read. Database failures in the standalone boundaries map to 503;
  they cannot supply an anonymous context or a successful authenticated result.
- **Logout waits for its durable unit.** A valid-shaped presented token is
  revoked by tenant and digest inside the owned transaction. Cookie clearing and
  the success result occur after the context manager exits. A deferred commit
  refusal therefore prevents that success. Repetition is safe; no other session
  is revoked by this operation. Missing/malformed tokens never authenticate, so
  their cookie-clearing path needs no database revocation claim.
- **Identity and session references are not reassigned by ordinary row writes.**
  Composite foreign keys preserve tenant/member linkage. The member trigger
  refuses identity-field changes and deletion, while uniqueness retains the
  original namespace/subject association. Handles and display names may change.
  The session trigger refuses identity, digest, creation or expiry changes, and
  prevents clearing or changing an existing revocation. These are ordinary SQL
  constraint/trigger guarantees; they do not constrain a privileged schema owner
  that deliberately disables or replaces them.
- **Member and operator authority remain separate.** This module uses its own
  directory and cookie; it does not mint an operator token, create an operator,
  or call an operator action. The existing operator dependency expects a signed
  operator token. Report attribution and access to member records are still
  separate consumers to implement and review.
- **The local login boundary is deliberately narrow.** It requires a synthetic
  tenant and a synthetic-local directory identity, does not enroll members, and
  refuses when the existing OIDC provider or required latch is active. Body
  parsing is strict, extra fields are rejected, input is bounded, and validation
  errors use fixed text without echoing credentials. Password validation rejects
  NUL and UTF-8 values exceeding bcrypt's 72-byte bound. Same-origin comparison
  rejects a foreign browser Origin; login also requires JSON. Secure, HttpOnly,
  host-only, Strict SameSite cookies are set explicitly. Successful identity and
  context responses are marked no-store.

## What the recorded tests establish

The maker's `run02/tests.txt` records **17 unittest methods**, including their
subcases, passing in 1.283 seconds. My AST count independently finds those same
17 method definitions. These are maker-run tests, not seventeen independent
reviews or seventeen platform acceptance conditions.

The tests cover scope and cookie format, missing/forged/public-ID credentials,
expiry/revocation/inactivity/cross-tenant refusal, rename/recycled-handle
separation, immutable identity and session fields, copied-token logout refusal,
per-session revocation, local/SSO posture, malformed credential input, database
failure, foreign-Origin POSTs, member/operator separation, and an actual
NOSUPERUSER/NOBYPASSRLS role with transaction cleanup. The deferred logout test
installs a real deferred SQL trigger, observes 503 without Set-Cookie, and then
observes the original identity still authenticating. This is stronger than
mocking an early connection failure and directly supports the commit-order claim.

The run uses only existing `0001`, existing `0092`, this unnumbered SQL and its
fictional fixture. `run02/results.json` records no failures, errors or skips,
stable inputs, and removal of its owned worker. I inspected the harness's
absence/port/image preflights, pinned-image/no-pull launch, loopback port,
resource limits, bound imports, final comparisons and label-checked cleanup.
I did not independently contact Docker or observe that worker's lifetime.

`run01` records failure at its first `docker ps`, before API/test loading or
database creation. The capture alone does not identify the underlying Docker
reason; the report attributes the permission diagnosis and subsequent approval
to root. I have not independently reconstructed that outer approval event.

The preserved initial test file matches its recorded pre-implementation hash.
That verifies retained bytes, not authorship timing independently. There is no
runtime red-before-cure or committed E3.5 proof here, and the maker correctly
claims neither. The recorded Starlette/httpx deprecation warning remains visible.

I executed **zero API imports, HTTP requests, database tests or containers**.
My execution comprised finite standard-library metadata/hash/AST checks and one
discarded parser hypothesis: the configured Python 3.12.14 JSON parser accepted
a 2,001-byte nested input, so that probe established no validation defect and
adds no API coverage. No provider, secret, full oracle, scanner, remote, parked
campaign package or service-stopped task was accessed or retried.

## Limits to preserve through integration

1. Report acceptance must authenticate within its owned action transaction and
   compare the expected member/session scope with the actual cookie scope.
   `member_in_transaction` is an authentication read at its statement snapshot;
   it deliberately supplies no locking, action authority, or stale-request fence.
   No report route was changed in this candidate.
2. Wire the browser to confirmed context, including invalid-cookie recovery and
   logout failure. A successful login or cookie flag assertion in TestClient
   does not qualify actual browser storage, HTTPS/proxy configuration, session
   switching, or removal of prior drafts and receipts. Keep character-count
   rules aligned: the SQL permits up to 200 PostgreSQL characters in a display
   name; a consumer must not reject a valid name by silently changing units.
3. Full/current-migration compatibility, app-role grants in the real composition,
   and integration with existing member references remain unestablished. The
   isolated fixture is evidence of this unit's behavior, not those later joins.
4. Preserve the maker's explicit prototype limits: twelve-hour duration,
   possible restoration of an unexpired session when membership is reactivated,
   no enrollment/recovery/retention policy, no member IdP crossing, and no
   rate-limit or timing-oracle qualification. A transition from fictional local
   login to real use needs an explicit session-transition policy and evidence;
   this approval grants no such crossing.
5. The commit-failure runtime witness exercises logout. Login has the same
   success-after-context-exit structure, but an independently executed deferred
   login-commit failure is not present in this capture. Native browser and full
   application integration can add that targeted regression without calling
   existing evidence broader than it is.

These are disclosed composition/qualification boundaries, not a claim that the
complete build can omit them. The next act belongs to root: integrate this
foundation within the retained authority, preserve the bindings, and obtain
actual end-to-end evidence. This review schedules no run and opens no landing.

APPROVED FOR BOUNDED PREPARATION
