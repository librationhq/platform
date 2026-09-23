# Correction operation storage v2

2026-09-15. Delegated maker, report-only T0/off-cliff preparation. **The preserved checkpoint20 was refused by independent review for a real P1 source-substitution race. This is a separately versioned cure for rechecking, not independent approval.** HTTP, current record access and the complete issuance workflow remain unfinished.

The old BEFORE guard could query ownership before another transaction committed a new operation and raw-source deletion. A competing INSERT or identity-changing UPDATE then waited on the old staging key, proceeded after that commit, and reused the identity. The original operation binding subsequently returned a sealed event containing a replacement reason. The independent report and exact probes are retained under `evidence/upstream/`; neither they nor checkpoint20 were edited.

The sole behavioral change adds an **ALWAYS AFTER INSERT OR UPDATE** trigger that invokes the same existing `keep_correction_operation_input` function. The new check runs after row/key waits; its VOLATILE queries obtain current READ COMMITTED visibility. It checks both INSERT and identity-UPDATE destinations without introducing another identity framework, content copy, private digest, table, privilege or retention FK. The original BEFORE refusal remains. The helper is byte-identical to checkpoint20.

The supported producer finishes its staging INSERT before recording the operation. Within one transaction, folding inserts the exact terminal association before updating `folded`; the repeated guard therefore accepts that path. Raw pending deletion remains lawful. When deletion commits with operation ownership, a replacement identity is refused and the original binding stays unavailable. Unavailable is neither proof of no effects nor permission to issue again.

## Exact sources and reconstruction

`source-manifest.json` binds the three submitted storage sources, parent60, both patches and actual evidence. `dependency-manifest.json` retains every frozen parent source binding. The parent manifest remains `6c1522ef744daf1cb8b224074c6ada1438beec60353c8d24315455fdf7a233dd`; its cumulative patch remains `75204c7439b5e0e5d071b5cb4217d04c991c268633011c44056e0787c1a5ada7`.

- Final allocated source: `files/db/migrations/0130_correction_operations_keep_their_input.sql`, SHA `3ebee6dbf8ef0b689c8e0ab87e2428b5babc2bd106c40830bd08167499f299a9`.
- Unchanged helper: `files/packages/spine/notify/correction_operations.py`, SHA `e08691ed98b4748ce5f0e96293362cb72c0ba45f849f8a5cdf1601f2019631bd`.
- Maintained regression source: `files/packages/spine/tests/test_correction_operations.py`, SHA `d55e77e99c1e78f3f35dbcd1cbb02cf3afcfe42277d89b4f7621c3e06d9315d8`.

`candidate.patch` is the complete three-source storage addition against their measured absent actual originals. It is not a whole-platform patch. `guard-only.patch` is the two-file behavioral/test delta against checkpoint20 using the historical migration path. Both reconstruct exactly without offset or fuzz in `reconstruction/`; `reconstruction.json` records the results. Both Python files compile without writing bytecode.

**Numbering boundary:** final allocation is0130. The actual PG runs used exact historical parent128 plus the owned old0129 component. `green01/0129_correction_operations_keep_their_input.sql` is mechanically identical to final0130 except its schema-migration value and previous-receipt comment, with both substitutions recorded in the manifest and runner. The root's two historical original-input aliases are used only as fallbacks. The frozen candidate `test_approval_review.py` SHA `01aacba4799f4b04c85dfcf3830e8724b93fd16d235947d7b2b559ebba3c871d` wins over the historical original; the actual selected path is recorded in each `runtime-sources.json`. This does not qualify the current migration-numbering overlay or P0.

## Actual verification

| Run | Measured result | Duration |
|---|---|---|
| `red01` — exact checkpoint SQL, new maintained race methods | 3 expected-refusal failures; 0 errors. INSERT, identity UPDATE and bulk INSERT all substituted and actually sealed the replacement reason. | 16.05 s |
| `green01` — successor historical component | 28 passed; 0 failures/errors. | 35.18 s |

The green run used ordinary unittest module discovery: exactly20 predecessor methods plus8 added methods, without imported TestCase or inherited-suite duplication. Four added methods maintain the reviewer's two reuse schedules and tenant/operator controls; four cover a bulk-statement rollback, both owner-rollback schedules, same-transaction stage→operation→fold→cleanup, and actual BEFORE/AFTER ALWAYS/VOLATILE catalog properties. Each concurrency schedule asserts the real blocking backend, not just elapsed time.

After committed ownership/deletion, both replacement statements fail with SQLSTATE P0001. The original binding remains unavailable before and after actual folding, with zero events tied to its staging ID. In the identity-UPDATE case the other, unchanged, unowned source can still fold under its own identity; the test does not falsely count that as a failure or as the original operation's event. The bulk case rolls back its earlier otherwise admissible row as well. When the owner instead rolls back, the original row survives, the competing writes fail on the original primary key, no operation record survives, and the original reason seals unchanged.

Existing controls still cover pending-content protection, metadata immutability, raw cleanup, actual quarantine/redaction, nested transactions, same-key retries with equivalent UUID spellings, signed-source qualification/unavailability, exact captured references after withdrawal, and stale-snapshot write refusal. The READ COMMITTED restriction remains exactly the predecessor's: operation INSERT, every staging INSERT or identity-changing UPDATE, and correction-input UPDATE. Read-only receipts in other isolation modes remain allowed; this is not a claim that all PostgreSQL write isolation modes are supported.

Both runs used Python3.12.14 and only existing pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Assigned worker4319, loopback9820, no pull, 1GiB/2CPU/256PIDs and a unique ownership label were checked. Both ended with label-checked container/volume removal, absence and unchanged-input assertions. Worker4318 was not used. No runtime remains.

## Limits and next owner

The new trigger introduces no new diagnostic or user-facing text; it reuses the previously classified internal refusal. This maker does not issue a new independent D10 or safety verdict. The inherited storage helper still requires caller-owned operation locking, already-qualified source capture, full request/staged-content comparison, current record authorization and final post-wait reauthentication. This cure does not implement those HTTP duties, protected-role or ancestry authority, C1c, portable/historical human review proof, arbitrary privileged bypass prevention, current numbering/P0 integration, a full oracle or enactment. Two maker-distinct rechecks and later coherent integration remain required.

Work stops at this bounded frozen storage cure, as assigned. All edits and reconstruction evidence are under this storage-v2 directory; parent and predecessor sources, product/canon/Git, protected/parked packages and providers were untouched.
