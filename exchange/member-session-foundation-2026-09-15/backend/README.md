# Prospective member-session backend

T0/off-cliff fictional preparation, report-only under the root's bounded brief.
All authored files are inside this backend directory. No live application,
canon, Git history, migration allocation, provider, or real account changes.

Candidate files are `files/packages/spine/api/member_session.py` and
`member_sessions.prospective.sql`. Composition must supply the existing
`tenant_connection` and `tenant_transaction` candidates pinned in `sources.json`.
The SQL is unnumbered and introduces no application role grants or seeded members.
The disposable fixture supplies its own limited role and fictional records.

The member router provides login, whoami, context, and logout. `optional_member`
returns no member only when the cookie is absent; a presented invalid cookie
refuses. `member_in_transaction(conn, tenant_id=..., token=...)` provides the
same read in a caller-owned tenant transaction for later report integration.
The immutable `(tenant_id, member_id, identity_namespace, subject)` identity
survives handle/display changes. Session rows retain their original member,
digest, creation and expiry; revocation cannot be reversed. Membership does
not construct or resolve an operator.

The local password path is restricted to synthetic tenants and the
`synthetic-local` namespace, and is closed when `oidc.provider()` or
`oidc.required()` applies. There is no self-enrollment, provisioning UI,
identity recovery, or member IdP crossing. The cookie has 256 random bits;
only its SHA-256 digest is stored. Its public UUID session ID cannot authenticate.
Cookies are host-only, HttpOnly, Secure, SameSite=strict, with path `/`. HTTPS
(or trustworthy localhost handling by the browser) is required. Browser POSTs
with a foreign Origin refuse; login requires JSON. Password validation errors
do not echo credential values.

The twelve-hour expiry is a prototype value, borrowed from the current local
session duration, not a policy decision about future users. Inactive membership
refuses immediately on subsequent reads. Reactivation can restore an unexpired,
unrevoked session; explicit session revocation remains permanent. A session read
authenticates at its database statement snapshot, and does not lock the member
against changes during a later action. The later report integration owns its
scope comparison and action-boundary semantics. Session retention has no cleanup
policy here; a production lifecycle decision is unestablished.

`run.py` is a finite harness for a root-assigned worker. It loads only the exact
source bindings in `sources.json`, applies existing `0001`, existing `0092`, the
unnumbered candidate and the local fixture to a fresh loopback PostgreSQL, then
runs ordinary regressions under a NOSUPERUSER/NOBYPASSRLS role. It performs no
image pull, mount, public listener, full-app import, repository scanner, or full
migration sweep. It refuses occupied workers and removes only its labeled
container and volumes. This bootstrap is not current-migration integration.

Test ordering: `tests-before-implementation.json` freezes the initial tests
before candidate code/SQL. `test-additions-before-cure.json` freezes two
additional tests before their origin/content-type cure; initial methods are
unchanged. No test has yet executed, no red-before-green history is committed,
and no E3.5 compliance is claimed. Source-only AST parsing passed. Runtime
execution is waiting for root's harness review and worker assignment. Independent
reviews, current-migration integration and enactment are separate obligations.

Runtime addendum, 2026-09-15: root approved the finite harness and assigned
worker 4321. `run01` stopped at Docker's socket permission boundary, before
container creation or API imports. The root diagnosed that refusal and approved
the exact harness with sandbox escalation as `run02`. That run executed 17
unittest methods: 0 failures, 0 errors, 0 skipped. All bound sources and the
harness remained stable; the labeled owned container and volumes were removed.
See `run02/results.json`, `run02/tests.txt`, and `run02/runtime-sources.json`.
The original `run01` evidence remains. No candidate change occurred between
these attempts. `tests.initial.py` preserves the exact initial source and
reproduces the pre-implementation hash after removal of the two additions.
