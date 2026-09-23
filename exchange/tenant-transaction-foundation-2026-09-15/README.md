# Tenant transaction foundation candidate — 2026-09-15

T0/off-cliff, fictional exchange preparation. One proposed production target:
`packages/spine/tenancy.py`. No product, canon, schema, API, worker, dispatch,
Git, gate or parked package was changed. This is maker evidence for independent
review, not enactment or a landing approval. Root separately owns the first
API/session integration.

## Exact interface

`tenant_transaction(conn, *, tenant_id)` yields that same connection inside one
explicit, independently committed READ COMMITTED transaction. It accepts a
valid UUID string or UUID object and establishes its canonical value with
`set_config(..., true)`. Entry refuses a non-idle or non-autocommit connection,
a nested owner, a non-READ-COMMITTED transaction, or any inherited nonempty
tenant/ownership GUC. A refused ambient entry does not adopt a savepoint or
roll back the caller's existing work. Root's new connectors therefore must not
run the historical session-level tenant setter first.

`assert_tenant_transaction(cur, tenant_id)` requires the same connection,
thread, canonical tenant, active transaction and LOCAL ownership nonce. The
connection registry and nonce are complementary: a bare matching GUC/BEGIN has
no registered owner; COMMIT followed by BEGIN loses the LOCAL nonce. Ordinary
same-tenant `conn.transaction()` savepoints inside the owned unit remain valid.
The owner context is not another SQL framework or a user/operator authority
mechanism. It expects exclusive, cooperating use of a synchronous connection.
It does not sandbox arbitrary trusted SQL: a caller that explicitly commits
its own work cannot have that earlier commit undone by the exit guard.

On normal exit the guard runs again. RESET clears both settings' underlying
session values; the same LOCAL tenant and nonce are then restored before
COMMIT, so deferred RLS/constraint checks still see the tenant. Rollback
restores the clean entry baseline. Ownership is released in `finally`, including
body exceptions, SQL errors and failed deferred commit. The helper does not
own connection checkout/close or a pool's reset callback.

The complete original file remains a byte-identical prefix. `_canonical`,
`assert_session_tenant` and `session_tenant` have unchanged ASTs and behavior;
unmigrated callers do not gain transaction ownership from this addition.

## Actual evidence

| Capture | Result and scope |
| --- | --- |
| `baseline01/` | Zero methods ran. Unix-socket readiness caught the image entrypoint's temporary bootstrap server, which then shut down. Failure preserved; own worker removed. |
| `baseline02/` | Corrected readiness requires final-server TCP. Two actual-PG methods: one passes because the old session guard accepts ambient context; one fails because the new ownership guard is absent. This is a missing-interface baseline, not an assertion that the old guard purported to enforce the new contract. |
| `candidate01/` | 28/28 methods pass in 0.390s, 2.164s including fixture lifecycle. |
| `candidate02/` | The same production bytes; one additional deferred-COMMIT failure witness and its fictional trigger branch. 29/29 pass in 0.417s, 2.256s including fixture lifecycle. |

The final tests use actual PostgreSQL, actual `0001_tenants_and_rls.sql`, and a
small fictional FORCE-RLS relation with a deferred constraint. They do **not**
apply the full selected platform migration chain. The login role is an actual
non-owner, NOSUPERUSER/NOBYPASSRLS role with only schema usage, tenant SELECT,
and test-relation SELECT/INSERT. Both direct reuse and a real max-size-one
`psycopg_pool` alternate A → B → A on one measured backend PID. Tests cover
cross-tenant write refusal; independent commit visibility; ambient, isolation,
invalid UUID and wrong-context refusal; ordinary savepoint rollback; another
connection/thread; manual transaction replacement; session-setting cleanup;
read-only READ COMMITTED; deferred context through commit; failed commit then
later durable work; body/SQL/BaseException cleanup. No provider or model calls.

Each run records exact inputs, copied runner/subject/test/fixture bytes, output,
results and physical-reuse observations. Inputs were unchanged at each run's
completion. The initial 28-method capture remains unchanged; only the final
harness/fixture added the 29th deferred-commit check. The one-file patch was
applied to an owned disposable copy and reproduced the candidate exactly;
source compilation and preservation of the three original function ASTs passed.

The assigned `spine-intake-test-pg-4318` / localhost9819 was absent before each
run, created from existing pinned image
`sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`
with `--pull=never`, 1GiB/2CPU/256PIDs and the exact owner label, then removed with
its volumes after label verification. Final evidence records it absent. Python
was `/private/tmp/libration-r6-py312-olh27u7l/bin/python` (3.12).

## Reproduction and bindings

From the repository root, with authorization for that absent owned fixture:

```sh
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/tenant-transaction-foundation-2026-09-15/run.py --output exchange/tenant-transaction-foundation-2026-09-15/fresh-review-run
```

The output directory must be new. The runner refuses an occupied worker or
port and does not pull images. `source-manifest.json` separates the one
production target from the packet-only test harness. Although that harness is
stored under `files/packages/spine/tests/`, it uses explicit SUBJECT_PATH and
TEST_DSN supplied by the safe runner; it is **not** included in the production
patch or claimed to be ready for normal oracle discovery. Integrating durable
regression coverage into the ordinary gate remains required before landing.

- Production original: `8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24`
- Production candidate: `bca1aee2214b29b47b7657806dee6b43cf78b9e8e0a93732885fab32642dd784`
- One-file patch: `0e2af7fd482e815cb194f2c84dc727ddc4010030fc4753e90e63750c9c5de790`
- Manifest: `d919d80eac08d8a3be8fb983b180b18cd35abac4079f9a1ffb4675b67976a2ec`
- Final actual-PG result: `2135e7ad2169dd659bf4883654be3ae4522db06cff1f578b6fa00304b6cd9c0d`

## New diagnostic copy — classification proposed, not ratified here

These seven fixed internal ValueError strings state a failed mechanical
precondition; they do not assert absent data, human approval, dispatch success,
a new permission, or clinical safety. A caller may expose an exception, so
independent copy classifications and any reserved initial D10 enactment remain
separate. Exact text:

1. `Tenant transaction requires a valid tenant UUID.`
2. `This caller does not own an active transaction for the requested tenant.`
3. `The active tenant transaction context no longer matches its owner.`
4. `Tenant transaction requires an idle autocommit connection.`
5. `This connection already has a tenant transaction owner.`
6. `Tenant transaction requires READ COMMITTED isolation.`
7. `Tenant transaction refuses inherited tenant context.`

## Remaining acceptance boundary

This proves a bounded foundation, not full §7.2 compliance: the separately
owned notice/session integration, unmigrated API/worker families, actual server
transaction-pooler multiplexing and reset behavior, and ordinary gate coverage
remain. A client pool is not a server transaction proxy; no available proxy was
installed or simulated as one. Production least-privilege review remains.

The dispatch strict post-entry wire/event P0 and independent database-loss
ordering problem remain unchanged. No full AC2/AC10, full oracle, deployment,
provider qualification, formal door identity or whole-platform completion is
claimed. Preparation stops at these frozen bytes for independent review.
