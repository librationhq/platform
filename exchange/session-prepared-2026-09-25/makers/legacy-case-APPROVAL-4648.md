# Approval proposal: explicit legacy case representation

Status: proposed only. Automatic approval review rejected creating the helper
and operation document. Neither was written or run. Core send enforcement can
be prepared independently; the branch is not a complete rollout candidate.

## Requested operation

Authorize writing and fictional local testing of an opt-in maintenance API that
represents an already valid immutable approval with its initial persisted case
token. This would authorize development of the facility, not a real inventory,
real database invocation, send, deployment or operational enablement. A real
maintenance run would require a separately approved explicit inventory.

Proposed API: `materialize_legacy_cases(conn, tenant_id=..., approval_ids=[...],
execute=False, lock_timeout_ms=1000)`. Accept only 1–20 explicit unique UUIDs,
never discover candidates from absence. Inventory provenance must establish
known pre-enforcement approvals; an absent token cannot prove that history was
never deleted. Return only approval ID, notice ID and category, no content,
contacts or token values.

Both dry-run and execute revalidate under the same transaction: immutable signed
artifact/hash, matching notice content and card, snapshot/digest/lineage,
eligible phase/expiry, and all case history. Approved ordinary notices retain
newest-assessment semantics; held cohorts and confessions use their signed
snapshot. Reuse a valid live case, including an explicit replacement with revoked
predecessors. Refuse revoked-only history, invalid cases, unsigned artifacts,
wrong bindings, ended/expired notices and stale initial snapshots. Mint only
where the known eligible legacy approval has no case history. Dry-run rolls
back; execute does not trust the earlier dry-run result. No new human approval,
words, audience, expiry, dispatch intent, event or policy authority.

## Exclusion and operational cost

One transaction takes `EXCLUSIVE` on `spine.notices` then `EXCLUSIVE` on
`spine.approval_tokens`. These locks affect all tenants: ordinary readers can
continue, but writers and row-locking readers wait. EXCLUSIVE notices excludes
the ROW SHARE lock approval takes before its UPDATE; SHARE ROW EXCLUSIVE would
not, creating a possible notice-row/table-upgrade deadlock. Existing approval
and per-item send order is notice→token. Standalone token writes do not acquire
a notice lock afterward. The final writer trace and both orderings need bounded
real-DB functional witnesses before acceptance.

Proposed bounds: lock wait 1 second (allowed 100–2000 ms), statement timeout
5 seconds, PostgreSQL 18 transaction timeout 15 seconds, 20 IDs per batch.
Timeout rolls back all inserts; whole-transaction timeout may close the dedicated
connection. No automatic retry. Dry-run uses the same locks and rolls back.
These are short database-wide maintenance pauses, not tenant-local operations.

## Callability and authority boundary

No API route, heartbeat or send fallback would call the helper. It would require
an explicitly bound tenant and a dedicated autocommit, idle, READ COMMITTED
database connection with existing token-insert/table-lock privileges. The
Python function itself is not a new identity or permission system: an operator
holding those database privileges can already insert tokens. Its added risk is
making materialization convenient and repeatable, so trusted inventory and
separate operational authorization remain essential. No new role/grant would
be introduced. The real sender independently revalidates the persisted case.

## Why fresh approval is not the same operation

The current approval writer permits the draft→approved transition and signs the
then-current assessment/content. Existing approved, dispatching or active notices
have immutable approval rows and frozen content/cohorts. Calling the ordinary
approval writer on them is refused; changing them back to draft or signing a
new assessment would change the promise and is outside this mechanical cure.

The safe alternative is to leave legacy notices refused by the new sender and
require a fresh, explicit human action through a separately reviewed workflow.
That preserves safety but can strand valid held work, so a rollout cannot claim
compatibility or silently resume those notices. Preserve all existing rows and
history; do not delete or rotate tokens to make the sender pass.

## Reversal

Before execute, dry-run has no persisted change. A failed execute transaction
rolls back its entire batch. After a successful real execution, preserve issued
tokens and immutable approvals: disabling/removing the helper prevents future
materialization but does not erase issued authority. Any revocation or rollback
of sender enforcement needs its own reviewed operational sequence; do not
re-enable revoked/expired sends or delete authority history.

## Exact approval-review rejection

> Adds a persistent maintenance API that can mint dispatch-authorizing case tokens for legacy approvals and takes database-wide EXCLUSIVE locks; the transcript lacks trusted user authorization for this security-sensitive capability and blast radius.

Maker is waiting for explicit authorization of this development facility. No
retry or alternate path around that rejection has been attempted.
