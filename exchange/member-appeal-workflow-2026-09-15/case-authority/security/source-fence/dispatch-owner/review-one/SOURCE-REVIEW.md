# Independent dispatch ownership source review

T0/off-cliff; exchange-only. Reviewer `/root/member_record_client_review_two` authored none of the three implementation files. **Bounded source approval: no material defect found in this ownership delta.** This is neither execution evidence nor landing/full-dispatch approval.

## Exact subject

All paths below are relative to `dispatch-owner/candidate01/`:

- `dispatch.py`: `1c4f4d2031d2aa96b697ba338353be24493013053c47699d7ea2ebc2c8b24d5b`
- `send.py`: `b57a70f6372d69bec63c0bc1ce753cf084ed553494cfdfad488e8057f05c190e`
- `worker.py`: `add28b920ad9623bdbd39d794a177371a54424cf32bd4d0fedd93b77cf982c65`
- `SOURCE-BINDINGS.json`: `be8be442a554dfbf3104a7f120ddc0653921f97b36429040bdb3e27dc8c03631`

I verified all 12 input and seven artifact digests, all three exact parent-relative patches, and definition preservation using stdlib text/AST inspection without importing targets. Dispatch preserves 13 definitions, adding only its entry validator and changing preparation; send preserves 19, changing only `run_send`; worker preserves 28, changing only `_dispatch` and `beat`. The send wire/recovery suffix is byte-identical. The earlier compose-union review remains separate (`compose-review/SOURCE-REVIEW.md`, `9f3ecd562838017cdda2722e2ab88742969c451cacea53826ed54d4806c4df4a`).

## Supported disposition

`dispatch.py:1095` checks explicit nonblank configuration and the actual legacy connection's open, idle, autocommit, READ COMMITTED and tenant contract before claiming through `run_send`. Worker propagation uses its existing configured DSN; no ambient credential reconstruction was introduced.

`dispatch_preparation` opens a separate connection and enters the actual tenant owner, then source admission X before its first outbox lookup. It retains lineage → notice → claim → parent/freeze ordering. Selected notice locking reenters X without a shared-to-exclusive upgrade. Every initial recipient preparation cursor, helper call and nested transaction in `send.py:490` uses the yielded connection; an AST inspection found no legacy `conn` use in that body. Audience/consent reads, consumption, staging and fan-out therefore share the owned transaction.

The final epoch and database-wall-clock lease checks follow yielded work and its waits. Commit and connection exit precede `_drive_queued` at `send.py:715`; provider calls remain outside this owner. Checkout, body or commit exceptions unwind the new connection before release on the legacy connection. The unchanged release predicate targets only the matching still-claimed attempt; it cannot reset an executed row after a commit/close ambiguity. Release failure propagates rather than asserting successful cleanup.

## Limits and owed evidence

This review does not prove physical database identity for arbitrary DSNs. Empty queues validate configuration and the legacy connection, not fresh checkout/owner readiness. Final checks are admission-time checks, not a promise covering later commit delay or provider time. BaseException/process-death recovery and retained wire/refusal semantics remain inherited.

Actual PostgreSQL ownership, rollback, matching-claim races, final-check waits and commit failures still require reviewed runtime tests. Complete import/schema/role composition, correction-origin prerequisites, direct-caller adaptation, timeout/fairness, production authority and whole-source-writer closure remain unqualified. No target imports, SQL, services or runtime tests were executed for this review.
