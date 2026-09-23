# Overflow permission fault: grant-only repair is insufficient

T0/off-cliff, exchange-only root diagnostic. No schema cure or permission is
enacted. The runtime uses the unchanged common dispatcher/session61 selection
and its historical127 migrations. The test deliberately changes privileges
only in its owned disposable database: allow DELETE on `spine.intake_overflow`,
then revoke INSERT on `spine.reports` to induce a real destination failure.

`run01` executes one method. It **fails** the required assertion that an actual
permission failure propagates and leaves the valid report queued. The real
`drain_overflow` call instead returns an empty list; the queue entry disappears;
a new quarantine row contains the original overflow ID and the reason
`undrainable intake_overflow row: InsufficientPrivilege`. The method does not
mock intake, its SQL, exception class or the drain. PostgreSQL enforces the
revoked permission during the actual store attempt.

This is evidence of misclassification and lost automatic retry under the
hypothetical grant, not a claim of irretrievable report-content loss: the
payload is copied to quarantine. The current unmodified role has a different
failure: both DELETE attempts fail and the complete re-entry rolls back, as
the separate quarantine-tenant-unit packet establishes. Neither state is an
accepted complete intake flow.

The source cause is `packages/spine/intake/damper.py`: WORLD omits
ProgrammingError and its comment explicitly classifies it as row-shaped.
Actual InsufficientPrivilege belongs to that family. After the failed row
savepoint rolls back, the fallback stages quarantine and deletes the queue
entry. Once queue DELETE is available, that false disposition can commit.
Any privilege repair therefore needs a coupled failure-classification cure
and regression coverage. This diagnostic does not itself establish the right
complete error taxonomy or authorize a new consume capability.

The test restores its two privilege changes in `finally`; the containing
fixture is also removed. Runtime: cached PG18 image and Python3.12.14 as recorded
in results, worker4320/loopback9821, no pull,1GiB/2CPU/256PIDs, preflight and
ownership-label checked cleanup with volumes. One failed method,0 errors,
16.61s; all281 inputs unchanged; worker absent. No full oracle, parked/protected
source access, product/canon/Git, provider or live environment action occurred.

Independent assessment is in progress at
`../overflow-permission-review-2026-09-15/`. The pending decision must compare
a narrowly privileged consume operation with an explicit table-level grant,
using actual destination evidence and honest app-compromise limits. It must
account for the deliberate no-DELETE safeguard in public migration0116 and
ARCHITECTURE §7.2's requirements for any privileged routine. No founder choice
or safeguard enactment is presumed by these local tests.
