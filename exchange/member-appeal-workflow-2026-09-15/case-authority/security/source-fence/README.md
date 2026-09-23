# Tenant source-fence preparation

T0/off-cliff; exchange-only concurrency foundation. No case-access evaluator,
configuration/issuer role, protected-reference validator, HTTP endpoint, deadline,
runtime qualification or landing is provided here. No canonical file is changed.

The module alias is `appeal_security_fence`. Both entry functions return `None`:

```python
enter_source_write(conn, *, tenant_id)       # KEY SHARE
enter_security_admission(conn, *, tenant_id) # UPDATE
```

They require the actual captured `assert_tenant_transaction`: same-tenant owned
READ COMMITTED transaction, not a matching GUC alone. The dedicated immutable row
is `spine.case_security_fences(tenant_id)`, **not** `spine.tenants`. Admin/bootstrap
must explicitly insert one row after creating a tenant and before participating
writes. No entry creates, increments or updates that row. Existing tenant FKs do
not themselves contend with this separate row; participating source guards do.

Shared source writers run concurrently. Exclusive admissions exclude every
participating writer and other admissions in that tenant. Different tenant rows
are independent. Reentrant write/write and admission/admission are permitted;
admission/write retains the stronger admission mode. Write/admission raises
`SourceFenceModeError` before attempting an upgrade. A read-then-write unit must
choose admission at entry; never acquire shared mode and upgrade later. Shared
mode does not give writer-versus-writer snapshot coherence.

SQL entry functions always execute the actual row-locking SELECT, including
every reentrant path. A transaction-local mode marker binds the tenant to the
captured owner's nonce. It is bookkeeping only, never accepted as a lock witness
or permission capability. Successful SAVEPOINT RELEASE preserves both marker and
locks; containing rollback reverts both, and later entry acquires again. Missing
rows raise `SourceFenceUnavailable`; malformed/stale marker scope raises
`SourceFenceStateError`. Python uses its own entry savepoint and maps only custom
SQLSTATE `PFS01/PFS02/PFS03` after rollback, preserving the caller's outer unit.
Other database errors retain their actual type. Raw SQL guard errors retain those
SQLSTATEs. Helpers do not commit the caller.

This is a cooperating transaction/privilege boundary. SQL can inspect the declared
tenant and nonce but cannot authenticate the Python ownership registry. Arbitrary
trusted SQL can forge/change GUCs, take row locks out of order, bypass helpers, or
change schema; none of those powers is sandboxed here. A stale marker with a
different owner/tenant refuses, and a current-looking marker never skips actual
lock acquisition. Callers must not manually rewrite mode state. No in-memory
connection cache is used.

`schema/source_fence.prospective.sql` adds BEFORE STATEMENT shared entry, BEFORE
ROW tenant coherence, and an explicit BEFORE TRUNCATE refusal on exactly:

- `reports`, `intake_receipts`, `report_card_ancestry`, `cards`, `dek_registry`;
- `graph_releases`, `graph_nodes`, `graph_edges`.

All guards are ALWAYS triggers and SECURITY INVOKER. Statement triggers fence
inserts/new set members, including new nodes/edges in an existing graph release.
They cannot precede earlier caller reads, SELECT FOR UPDATE, CTE side effects or
row locks. The actual entry adapters below are therefore required. Arbitrary
SQL statements and unadapted callers are not a proven global lock-order protocol.
No notice, copy, protected-artifact or full-platform source closure is claimed.

Captured files live under `candidate01/files/packages/spine/` and retain their
canonical import aliases. Their patches add only the helper import and entry
calls; storage/content/state semantics remain unchanged:

| Entry | Mode and placement |
|---|---|
| `intake.intake.intake_report` | Shared before its first domain query/write. |
| `store.envelope.ensure_envelope`, `shred_envelope` | Shared before reads; shred fences before its DEK FOR UPDATE and preserves DEK→report order. DEV-IDENTITY and report-content-only semantics remain. |
| `route.apply.commit_action`, `override` | Shared at entry; source-free validation/CAS remains the existing implementation. Nested calls from exclusive units keep admission mode. |
| `route.apply.route_card` | Exclusive before actual graph resolution and shield reads, not merely at its inner commit_action. |
| `triage.ratify.ratify`, `dispose_not_campus` | Exclusive before actual base/prior-ratification reads and subsequent mutation. |

Triage's existing chain/staging-order limitations remain; those tables' general
fold writers are not newly fenced by this unit. Routing's empty-report Boolean
aggregation is unchanged and is not a general clearance predicate. Existing
envelope concurrency, content handling and policy are not redesigned. Canonical
callers that relied on unowned/autocommit transactions now refuse in these
captured successors; adopting them requires the actual owned boundary. A long
pipeline/worker must not wrap model/provider work in a fence-bearing unit.

Required order is preliminary credential signature/opaque lookup if needed →
chosen tenant fence → sorted identity rows → config/permission heads → parent/
source rows → domain writes. A caller must not hold a downstream row and then
enter. Grant-only helpers remain unchanged; a composed publisher must prefence
before calling them. The helper has no way to prove that arbitrary earlier SQL
did not already hold an incompatible lock.

Privileges: the new table and all seven functions revoke inherited PUBLIC and
spine_app rights. A fixture role needs SELECT and UPDATE(tenant_id) on the fence
for PostgreSQL row locking; the immutable trigger refuses actual key mutation.
Explicit EXECUTE is needed on `case_source_fence_mode(uuid)`,
`enter_case_source_write(uuid)` and `enter_case_security_admission(uuid)`; guarded
source DML reaches those same invoker functions. Trigger execution does not turn
them into definer writers. Source privileges remain explicitly scoped by each
test operation; bootstrap INSERT is not an admission capability.

Schema selection is the exact existing member-target 127-file closure, followed
by this unnumbered SQL (128 schemas; the independent fictional fixture follows).
No R3 Python, fold replacement, parked store, broad module import or new source
schema is introduced. Direct captured-writer imports additionally name canonical
tripwire, reasons, route resolver and statespec model; the root must bind/read
their actual finite import closure rather than allowing unlisted imports.

Outer transaction lifetime governs lock hold time. RELEASE does not make a lock
short. Neither captured tenancy nor this helper enforces an outer timeout;
bounded request/statement/lock timeouts, abort/retry, fairness and starvation are
still runtime qualification obligations. No external work should occur while
holding a fence. Performance acceptance must include parallel ordinary writers,
queued admission versus intake/shred progress, cross-tenant progress and stalled
outer owners. This source preparation claims none of those measurements.

Maker verification is static AST parsing, exact source hashes and mechanical
patch comparison only; no imports, SQL, tests or services executed. Root and
independent agents own full review and the finite PostgreSQL rehearsal. Historical
assessments and all predecessor sources remain preserved.
