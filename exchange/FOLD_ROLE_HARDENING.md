# FOLD-ROLE-1: runtime authority and handoff-lock audit

Candidate engineering record, 2026-11-12. Root Codex is the accountable owner
and author of this record; database maker 9023 and runtime maker 9026 own the
implementation. This is a T3 trust-boundary change. Independent source and
runtime review, integration, and the checked landing remain prerequisites.
This record does not assert SAFE, completion, managed-service readiness, or
permission to provision credentials, deploy, or use real people's data.

## Purpose and preserved behavior

The application may produce tenant-scoped staging facts and maintain the
existing mutable workflows. It must not construct tenants, change their
synthetic classification, mark its own staging facts folded, or write sealed
events and proof sidecars. A separate non-owner, non-bypass fold connection
performs those sealing operations. Production connections verify their actual
authenticated role, tenant context and effective privileges; the paired app
and fold connections must prove that they reach the same database. An absent
or invalid fold connection is an explicit failure, never an owner/app fallback.

The API and observer receive no fold credential. A worker reconnects and
rechecks both connections after a fold socket failure while preserving the
counts of effects already committed. A terminal pass retains its final sealing
counts under `terminal.sealing`, on success and partial failure; the chain
organ reports its own earlier pass. Recovery must not silently lose those
counts or repeat the committed effects. The fold covers quarantine, card and
tenant checkpoints, and the seal following terminal work. Existing proof
fixtures that intentionally corrupt records use a disclosed administrator
transaction; their success is not evidence of runtime authority.

App DELETE is retained only on the mutable intake overflow queue under its
existing tenant policy. Successful dequeue and poison handling remove the
unshreddable queued payload after its canonical outcome is recorded. This is
distinct from DELETE on sealed records, which remains unavailable. Quarantine
reconciliation and paging retain only their required mutable columns.

## The Fold reads proof fields, not contact snapshots

The events constraint calls the invoker function `spine.eh_artifact_shape`.
Its old composite-row reads require access to every artifact and revocation
column, although validation uses only proof fields. An actual Fold insert
exposed this missing dependency during the full apply. A proposed whole-table
SELECT grant was rejected before execution: artifact snapshots contain contact
endpoints that the Fold does not need to validate a seal.

Migration 0136 therefore replaces that function additively, retaining its
signature, invoker authority, early return for other literals, missing-row
refusals and exact JSON comparisons. It reads four artifact columns:
`tenant_id`, `artifact_id`, `artifact_sha256` and `ratification_proof`. It reads
six revocation columns: `tenant_id`, `artifact_id`, `request_id`,
`replacement_artifact_id`, `revoked_at` and `reason`. The Fold receives only
those column SELECT privileges and no write authority on either relation.
Request snapshots, contact snapshots and other non-proof fields remain denied.
The proof fields are already represented in the events being validated; this
change does not grant the Fold a contact lookup interface.

The two relations retain their original installer ownership and exact tenant
policies, with RLS and FORCE RLS attested by the catalog guard and independent
census. Disabling ordinary RLS or widening its policy is a concrete isolation
failure. Removing FORCE alone does not bypass RLS for the current non-owner,
non-bypass Fold role, but still violates the required posture. The function
body and the events CHECK binding are also attested. Socket admission checks
its relevant source, privilege and isolation dependencies.

The final database source passed the full migration apply and a same-cluster
restore rehearsal. The focused Python 3.12 run witnessed both artifact literals
sealing through the actual Fold, missing or wrong-tenant evidence refusing,
and direct snapshot reads denied. That run completed 79 tests with one stale
error-message assertion: the newer exact ACL guard refused a forbidden tenant
column grant before the older helper-specific guard. The assertion now names
the observed guard and column, retaining the SQLSTATE and catalog checks.
The corrected source still requires the broader affected-module runs on both
Python versions and independent final review; the focused run is not GREEN.

## Additive correction to contract 4650

The historical [governed-handoff contract](GOVERNED_HANDOFF_CONTRACT_4650.md)
remains unchanged. Its sections 4 and 5 prohibited a definer/grant workaround
and required a return of scope if actual app-role table-lock privileges failed.
That condition occurred during this unit: after tenant UPDATE was narrowed to
`last_beat_at`, actual app-role handoff setup failed at the existing tenants
`LOCK TABLE ... IN SHARE MODE` operation. Owner success did not establish app
compatibility.

The returned scope is resolved here through the audited exception permitted
by [ARCHITECTURE section 7.2](../ARCHITECTURE.md): a definer must reassert the
caller's tenant and be tested. This changes the former unit's engineering
constraint; it changes no founder ruling, purpose, person's right, or handoff
policy. The new migration, not an edit to migration 0127, replaces the SQL
helper. The Python callers change at the corresponding existing lock sites.

The selected design preserves the global SHARE table lock, its position in
the authority-lock order, its transaction lifetime, and the existing bounded
lock/statement timeouts. Other authority locks and the first-freeze fence
remain in place. Replacing this lock with a row lock would require a complete
ordering redesign: existing paths later upgrade to tenant FOR UPDATE, some
SQL guards already hold card/episode locks, and a row lock cannot lock an
absent row. That is the second engineering course if the bounded helper fails
independent review; a local row-lock substitution is not an equivalent cure.

## The sole handoff-lock capability

`spine_guard.lock_handoff_tenants(t uuid)` is SECURITY DEFINER. Its required
argument must be non-null and equal `spine.current_tenant()`. A mismatch or
missing tenant context raises the named `eh_tenant_context` refusal before
the lock. Its fixed body then executes only the qualified tenants SHARE lock;
there is no dynamic SQL, caller-selected relation, data read/write, or default
tenant argument. Its search path is pinned to `pg_catalog, pg_temp`.

The function's dedicated owner, `spine_handoff_lock`, is NOLOGIN, NOINHERIT,
NOSUPERUSER, NOBYPASSRLS, NOCREATEDB, NOCREATEROLE and NOREPLICATION. It owns
only this function. Its direct grants are MAINTAIN on `spine.tenants`, necessary
schema USAGE, and EXECUTE on the tenant-context function. It has no tenant
SELECT, INSERT, UPDATE, DELETE or TRUNCATE. App receives EXECUTE on the exact
wrapper; PUBLIC and fold do not. Neither runtime role receives direct MAINTAIN
or any transitive INHERIT, SET or ADMIN route to the owner role.

Installer-only ownership transfer must leave no schema CREATE or SET/INHERIT
membership behind. PostgreSQL's non-superuser role-creator ADMIN edge, where
present, belongs to the explicitly attested privileged installer domain; it
must never make a runtime principal an administrator of this role. Local
superuser installation does not prove the managed-service transfer procedure.

Existing PUBLIC EXECUTE grants on older functions may remain effective for
the helper owner through schema USAGE. This record does not claim that its
effective EXECUTE set contains only the tenant-context function. Containment
rests on the exact fixed body, trusted resolution, absent data privileges and
inability of runtime callers to assume or alter the owner. Historical PUBLIC
grants are not broadly revoked as part of this correction.

The tenant comparison checks consistency with the caller's transaction
context; it is not independent proof of authenticated human identity. The app
can call this helper directly and hold a global lock until its transaction
ends. That availability cost is explicit and follows from preserving the old
table fence. This helper neither reads other tenants nor grants a new send or
handoff authorization.

## Attestation and acceptance evidence

The protected-catalog guard must pin role flags and reachability, ownership,
exact function identity/body/configuration/ACL, tenant policies and allowed
column privileges. Checking only the app and Fold rights would miss an owner
grant to a third role. The guard must also refuse unexpected protected write
grantees and runtime grant options, including column ACLs; an owner must not
create another sealed writer or let a runtime role delegate that authority.
Implicit owner privileges and privileged role administration remain the
disclosed trust ceiling. Exact configuration comparisons must reject NULL as
well as wrong values. An external source-bound census checks trusted guard bodies
and bindings before invoking their own assertions, including after restore.
The apply harness admits only this fully attested definer; an unrelated
non-system definer must still fail its census.

The ordinary protected-table owner's DDL refusal and an administrator's
ability to remove the guard are separate facts. The event-trigger administrator
remains a trust ceiling. No claim here fences that administrator or substitutes
local PostgreSQL for actual RDS and pooler verification.

Role and membership changes are shared-object DDL, outside PostgreSQL's DDL
event-trigger coverage. Explicit catalog attestation and connection admission
check the role flags and ownership paths enumerated by this unit; the event
trigger does not synchronously roll back those changes. A trusted role
administrator can also add membership edges this unit does not enumerate,
including allowing a third role to assume the Fold. That administrator remains
above the threat boundary. A role-mutation test must state which path it checks.

Acceptance requires the following observable behavior on the candidate source:

- Actual app connections can ratify, revoke, claim, reserve, enter and recover
  a governed fictional handoff, including direct guarded SQL. App direct table
  LOCK remains denied; the helper succeeds only with the required context.
- Null, unset and mismatched context refuse before taking the lock. Fold lacks
  helper EXECUTE and both runtime roles lack direct MAINTAIN and owner-role
  reachability. Commit and rollback release the held SHARE lock.
- The existing tenant-mutation and first-freeze interleavings, C-W16 and E27,
  preserve their accepted/refused outcomes without a newly introduced lock
  ordering defect. Historical acceptance remains recoverable after revocation.
- Wrong helper body, reset search path, owner/ACL drift, runtime role grants,
  disabled guard and unrelated definer controls fail for the intended reason.
  Dump/restore is checked before rearming; a same-cluster rehearsal does not
  establish restoration of global roles in a new cluster.
- Affected access, RLS, staging, API, worker, handoff and proof modules pass
  on Python 3.12 and 3.14, with full isolated migration apply and independent
  maker-distinct review. Earlier greens apply only to their measured inputs.

Exact terminal evidence and independent dispositions belong in the unit's
existing carried reports and checker register. No pending result is converted
into an acceptance claim by this audit entry.
