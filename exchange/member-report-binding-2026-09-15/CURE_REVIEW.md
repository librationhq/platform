# Post-baseline cure and test-instrument correction

T0/off-cliff source preparation only. Root supplied the actual baseline runtime;
this task inspected its capture and prepared the changes below. **No revised
runtime was executed here.** Root must read these changes before the next run.

Root's `baseline01` selected fourteen methods: twelve passed, two failed, zero
errors and zero skips. All 236 input entries stayed unchanged and the owned
worker was removed. The two failures have distinct supported causes:

1. The lock-wait test observed the actual report backend waiting on the exact
   advisory lock, committed session revocation, then released the lock. The
   result was HTTP 200 and one receipt. The callback ran before waiting, so
   acceptance used a session result obtained before the committed revocation.
2. The transaction test compared the resolver's transaction 907 with the
   receipt's current row `xmin` 911. `submit_received_report` commits acceptance
   before `damper.admit_receipt` opens its later transaction. The existing
   `observe_intake_source` report-insert branch updates `intake_receipts` with
   `source_kind='report'`, report ID and original card ID
   (`iteration-06/prospective/receipt_engagement.sql:280`). Thus the test was
   measuring the later row version, not the receipt's original INSERT. The
   application transaction was not shown wrong by that assertion.

## Exact changes for review

- `files/packages/spine/intake/receipt_intake.py`: acquire the existing request
  advisory lock before invoking `bind_in_transaction`, then resolve identity
  before replay lookup or insertion. READ COMMITTED now gives that resolution
  a post-wait snapshot. A revocation committed during the wait must produce the
  existing 401 and roll back the acceptance unit. The no-request-key path still
  validates before its first write. No other acceptance/replay behavior,
  normalization, ground, quarantine, transfer or fold logic changed.
- `files/packages/spine/tests/test_member_report_binding.py`: only the failing
  method's final observation changes. It compares the real resolver transaction
  ID with a real INSERT-time witness, requiring exactly one matching row. The
  member resolver spy still calls the actual implementation; neither acceptance
  nor admission is mocked or bypassed. The other twelve ordinary methods and
  the complete lock-wait test stay unchanged.
- `runtime-insert-witness.sql`: an additional disposable test instrument creates
  an audit schema and an AFTER INSERT trigger on `intake_receipts`. The trigger
  records only tenant UUID, receipt UUID and `pg_current_xact_id()`. It never
  updates the receipt or changes its content. The table receives no application
  grants; a fixed-search-path, fixture-owned trigger function writes it. Later
  admission updates cannot overwrite the witness. This is not a platform
  migration or a change to any existing receipt SQL.
- `runtime-sources.json`: updates the receipt/test hashes and appends the new
  witness SQL after the existing fixture. There are now 237 bound input entries
  and 133 SQL inputs: historical130 plus member SQL, fixture grants and this
  test witness. The same fourteen test methods remain selected. `run.py` changes
  only its human-readable schema description to name the added test witness.

The complete code/test/witness delta is `cure.diff`. The app and lock-wait test
retain their original hashes. `insert-witness-before-cure.json` records the
revised test instrument and SQL before the callback move. `cure-source-checks.json`
binds the changes: source AST parsing and all current hashes passed; runtime
verification and both independent reviews remain owed.

## Baseline preservation and remaining limit

Before any cure edit, `baseline-source01/` copied every one of the 236 bound
baseline input entries, plus the harness and four packet records. Its
`source-map.json` gives each original path, preserved path and digest, along with
the failed capture's hashes. The original `baseline01/` capture, including
failed tests and original manifest, was not edited. The original failing test
source remains in that snapshot. The snapshot and capture hashes were rechecked
after preparing the cure, so live source paths changing does not erase the
baseline's bytes.

This fixes the source ordering responsible for the demonstrated
revocation-during-request-lock-wait gap; a passing revised runtime has not yet
been established. It does not claim to serialize every revocation after the
final member read against receipt COMMIT, nor to cancel already accepted work.
That stronger action-boundary guarantee remains outside this narrow cure. No
stopped task was reopened, and no new migration, provider action, Git/canon edit
or real-data use occurred.

Next action: root reads `cure.diff`, the new witness SQL, the revised test and
runtime manifest, then assigns the next bounded runtime. The original baseline
failure remains evidence.
