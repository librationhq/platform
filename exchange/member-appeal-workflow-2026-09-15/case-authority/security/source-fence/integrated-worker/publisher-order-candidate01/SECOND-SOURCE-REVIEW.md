# Independent publisher acquisition-order review

2026-09-19. `/root/runtime_preflight_review`; T0/off-cliff, source-only.
I authored neither this publisher candidate nor its v3 regression methods.
I previously authored the inherited ratification fixture helpers; this review
is independent of the new publisher/query/test changes, not of every reused
fixture byte. Only this report was written. No target import, SQL, Docker,
runtime, Git or canonical change was performed.

**No material source or regression defect found in the bounded cure.** It is
suitable for the separately reviewed, identical-test old/candidate comparison.
This is not an executed pass, general deadlock-freedom claim or landing door.

| Reviewed artifact | SHA256 |
| --- | --- |
| `fold.py` | `21c59e7467230273aaad0cd31fd1c734b3ac0312fa1ea733b622b924a235675e` |
| `SOURCE-BINDINGS.json` | `d1ad1c2d5caf459f792bf166f31a760277da4450fdee416106135f88cc2a33f8` |
| `README.md` | `54390c087cc0c60dd16759aaf53607cd3b8c7a901c22e43882e5018a993ea4f6` |
| `publisher-tests/test_publisher_integration_v3.py` | `b6d72743b1216d2bde14e0b9ed09a30c1d91cfe674d01a6c6125fc6b895b3d60` |
| `publisher-tests/PREPARATION-v3-baseline.json` | `9a6d2ae228580474f20a3e7ca607b3c7e4c16545ab8ffd21651f2190a8f5818b` |
| `publisher-tests/PREPARATION-v3-cure.json` | `c532ac89f77b9509d20bd9a478ed73c0d18fb8b7d5d151a88883f856e6392458` |

I read the complete candidate and v3 test, exact patches, selected ratifier
locking/classification code, retention identity guards, fixture job/ownership
helpers, baseline transcript and independent outcome report. Static isolated
stdlib checks reproduced all source-binding hashes, established that the
publisher's only executable AST change is this one SQL constant, confirmed the
first six test methods are unchanged, and confirmed both preparations select
the same eight-method test bytes.

The old subject locks by clock/sequence while the actual ratifier locks its
pending source rows by UUID. The recorded v2 failure is a real
`DeadlockDetected`, after the required database blocker observations; it remains
RED. The candidate acquires the overlapping rows in ascending `staging_id`
inside a materialized locking CTE. The outer sort then assigns publication
order using `created_at, staging_seq` from those returned, locked rows. It
does not publish by UUID, skip locked work or retry away a database error.
Tenant filtering, chain-state serialization, batch transaction, poison
savepoints, exact-source receipts and attribution are unchanged.

The ordering key for overlapping ratification identities is stable: the
current guard refuses changing their tenant, ID, card or literal, and the
capture guard refuses reuse. Payload and clock edits remain possible; the
locking read must supply their current values after waiting and the outer
sort must use them. The new eighth method directly discriminates this point:
an actual uncommitted clock/actor edit blocks publication, then commits; the
test requires B,A publication, the changed actor, a valid canonical chain and
no second publication. The old one-level sort should not receive credit for
its initially captured ordering merely because it returns a fresh payload.

The seventh method retains the strict database-error rejection and exact
effects, adding explicit A,B publication order. Allowing the B probe's blocker
to be either publisher or ratifier is necessary because the cure changes
acquisition order. It still requires a real lock wait with the actual probe
query, cancels and joins that probe, then requires both real jobs to complete
without a deadlock/timeout. `pg_blocking_pids` proves a blocking edge, possibly
a soft queue edge; neither that assertion nor this review calls every blocker
the row holder. A narrowly classified, no-new-act producer refusal is allowed
only with source-count preservation followed by a fresh actual act.

The candidate adds materialization/sorting cost over the existing whole-batch
read; this review makes no volume or latency claim. Mutable non-ratification
identities, other maintenance acquisition orders, full receipt regression,
retention/recovery authority, full heartbeat and production qualification
remain outside this result. Preserve both actual outcomes when run; a prepared
discriminating regression is not yet evidence that either outcome occurred.
