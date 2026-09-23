# Exact staging identity seam — prospective, not executed

T0 off-cliff preparation of a prospective T2 producer change. This packet
implements only the INSERT/return seam in the existing
`integrated-worker/ratification-api-preparation/RETRY-CONTRACT.md`. It is not an
HTTP operation-reconciliation implementation, a landing, or a policy amendment.

`candidate01/apply.py` starts from the current F-010 apply candidate, preserving
its actual U2-run validation and route payload. `candidate01/ratify.py` starts
from retention-candidate02's classified predecessor implementation. The exact
two-file delta is `candidate01/candidate.patch`; originals remain untouched.

Both entry points accept an optional keyword-only `staging_id: UUID | None`.
Strings (even UUID-shaped strings), bytes, numbers and other non-UUID values
raise TypeError before fence entry. No UUID version policy is added. Omission
retains the existing database default, including intentional sequential new
ratification behavior. An explicit UUID selects the actual INSERT identity;
there is no upsert, swallowed conflict, inferred success, latest-row lookup or
automatic replacement identity. Both paths return the actual PostgreSQL
`RETURNING staging_id` value. The generic engine's internal actions still stage
nothing and return None; supplying an identity for such an action is refused.

The card CAS, statespec effects, literal membership, actor/reason/claim payload,
source admission before row locks, predecessor classification and supersession
pointer semantics remain. The returned UUID identifies a pending association in
the current transaction. Even a successful function return can be followed by
outer-owner COMMIT failure. A caller must successfully exit its typed tenant
owner before exposing a result; neither return nor commit establishes a seal.

Identity protection is existing database behavior, not UUID probability:

- `0002` gives raw staging its global `staging_id` primary key.
- The unchanged retention schema captures `(tenant_id, staging_id, card_id,
  literal)` atomically for claim insertions. Its immutable witness survives raw
  erasure. Its volatile AFTER guard checks after unique-key arbitration at READ
  COMMITTED, refusing reuse within that tenant even under another card/literal.
- `0128` also protects completed source identities through retained outcomes.
  These retained guards are tenant-scoped. This packet does not claim permanent
  global cross-tenant identity uniqueness, or retained identity coverage for
  every uncompleted non-claim action that uses the generic engine.

No new ledger, literal, migration, retention duty, publication order, source
discharge or key policy is introduced. Server issuance, reviewed-act binding,
stable authenticated operator identity, current card authorization, matching
payload/receipt reconciliation and safe HTTP response timing remain future
integration. An arbitrary HTTP-supplied UUID must never become an authority
grant. Erased or unprovable bindings remain unavailable; this seam does not
infer the old actor or make unknown history eligible.

`tests/PREPARATION.json` specifies a compact, finite selection: 13 actual full
modules (five real empty package files), seven methods and 134 ordered SQL
inputs. The schema recipe takes exactly the first 132 records of the pinned
F-010 preparation, then the unchanged retention schema and this packet's
fictional fixture. That prefix contains neither the retention schema nor a
previous test fixture. There is no worker, publisher, provider or HTTP import.
Only the already qualified psycopg dependency is exercised by this proposal;
the referenced runtime is reused, not broadened or installed here.

The ordinary-role tests cover generated/explicit returned identities and exact
payload equality; early type/internal-action refusal; a deferred real SQL
COMMIT failure after return, rollback and same-ID retry; raw conflicts and CAS
rollback; retained reuse refusal after erasure (including another literal);
intentional pending and published sequential supersession; and generic CAS,
literal and internal-action behavior. A minimal separate eraser role supplies
the test-only DELETE capability; spine_app does not gain DELETE. The deferred
fault is restricted to synthetic fixture tenants, the ordinary app role,
explicit test application_name and actual staged-card/witness prerequisites.

The published-predecessor fixture inserts exact source-bound event/outcome SQL
under an ordinary typed owner. It deliberately does not call fold, advance a
chain head or claim cryptographic proof; no genuine publisher follows that
structural fixture. The suite creates no threads and uses no product callable
replacement, SQL mock or bypassed guard. The original metadata schema's race
coverage is a separate obligation, not re-proven by this sequential seam suite.

Static checks only: syntax/AST parsing, unchanged-function comparison, exact
repository import-symbol resolution, method inventory and finite input hashes.
No target module was imported, no SQL was applied and no test was run. Root must
obtain independent source/test review and a separately reviewed launcher before
any bounded execution. Port 9861 is proposed only; an actual runner must acquire
it through the existing owned atomic loopback bind and cleanup lifecycle.
