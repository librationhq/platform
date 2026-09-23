# Expiration test compatibility — independent source review

**Disposition: no blocking fixture/assertion incompatibility found; approve the
bounded preparation for later independently reviewed instrumentation.** No target
imports, SQL or tests ran. This reviewer authored neither the expiration changes
nor these eight maker-authored methods; the earlier source review is separate.
This is not runtime readiness, PostgreSQL/package-closure or landing approval.

| Frozen input | SHA-256 |
| --- | --- |
| tests/test_expiration_owner.py | `ecdc5638cff29cf4c3e120ff6af5c7e22bc4aba2a4251a7feb6e2525eefc76e7` |
| tests/fixture.sql | `a6d3f805feaaf553e400e40a504ef0286188086cd23c9f261f43be9f45ec74f1` |
| tests/PREPARATION.json | `1d0f8a6e3df61773bb1d692f3a26e6de45756125af684467f4147e4564ee4bf9` |
| tests/README.md | `218ac0362f4ee9f70655b67f8d7118ecb5e1656c539a6eb5b73390c6e3ebb719` |
| candidate01/worker.py | `72ef5060afe3b9e369b179813cd2e5c05df42307102f0c89ae856348b3f8d96d` |
| candidate01/lifecycle.py | `6d809ff7ae55704abdd3246155a247839b51e54780b02137e60b9ddcb7aa4326` |

Read the complete tests, fixture and preparation docs; checked relevant actual
schema/guard spans and the previously reviewed owner/lifecycle contracts. A
stdlib-only hash/AST instrument matched all 143 declared entries (8 inputs,
3 artifacts, 132 schemas), verified the ordered schema list equals the first
132 entries of bound case SQL-v2 manifest `5c8d53f0…`, and matched all eight
method spans. Appending this fixture makes 133 SQL inputs; none were applied.

The structural seeds supply actual approval/card/audience foreign keys and
required approval/expiry fields. Discharged audiences supply both discharge
columns. Legal queued/sending direct INSERTs preserve the historical creation
freedom; queued-to-suppressed is an admitted edge in the selected final delivery
guard, with unchanged identity/receipt fields. Active/NULL expiry is refused by
the exact `expiry_in_flight` CHECK, then the test uses a legal draft/NULL row.
The notice content guard leaves state/expiry mutable; the current-source witness
ignores those two fields, while selected tenant coherence remains enforced.
Receipt-event guards return early for these lifecycle literals. No trigger is
disabled or replaced. The fixture adds only ordinary-role fence access and a
narrow invoker deferred fault; historical app grants are broad, not a minimum
production role. Admin approval/projection rows establish no signer, dispatch,
rendered content or proof provenance.

The schedules are discriminating: source-X exclusion requires the exact source-S
query to block, followed by a successful holder NOWAIT notice lock. Separate
notice-row waits occur before the holder changes expiry/state, and still-due
expiry checks the actual new reason. Duplicate workers must both exhibit real
row waits and total one ending. Blocker PIDs/query fragments, bounded polling,
unique job names and SQL timeouts replace timing-only assertions. Source/row
holders leave their context before cleanup; thread cancellation is limited to
owned application names and followed by a bounded join. UTC options align the
SQL expiry representation with exact reason assertions.

The deferred failure is substantive: `PX901` means missing second-ending
prerequisites and cannot satisfy expected `PX902`. The latter requires expired
notice, served audience, suppressed queued row, unchanged sending row, and both
staging effects (including the notice's exact system actor). Independent observations then require the
first earlier-expiry notice to remain committed and every observed second effect
to match its pre-state; retry counts only that remainder. The direct convenience
case separately observes uncommitted endings from its owner, no change from a
different connection, and complete restoration after outer rollback.

Setup checks real selected module identities and ordinary NOSUPERUSER/
NOBYPASSRLS behavior. The connect observer delegates actual psycopg. No fake
clock/owner/query or outcome stands in for these contracts. Exact-boundary tests
exercise an explicit cutoff, but reuse of one worker cutoff remains source-only
evidence, as disclosed. Future execution still owes actual extraction/import/
binary bindings, parent deadline/disposal, zero skips and retained failures.
No all-writer ordering, whole-worker, provider delivery, protected-content,
fold/proof, fair backlog or uncertain-commit recovery claim follows.
