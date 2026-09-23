# Operator action identity preparation

T0/off-cliff, exchange-only. Candidate02 extends the captured session module
with `operator_for_action(conn, tenant_id=..., session=...)`. It verifies the
existing signed cookie inside an owned tenant transaction, locks the exact
operator row, rereads the active seat, and checks the cookie again after the
database work. No identity comes from an action body.

The shared verifier now refuses non-string/non-ASCII input and boolean or
non-finite expiry. Signing, cookie format, TTL and the existing expiry comparison
remain unchanged. This repair serves existing verifier consumers too.

Candidate01's tenant-format defect is preserved with its review: an existing
valid raw tenant spelling was incorrectly compared with a canonical UUID.
Candidate02 retains the existing raw deployment/credential rule, then uses
canonical UUIDs for the owned transaction, SQL and returned tenant. Consumers
comparing old and new identity objects must compare tenant UUID identity.

This helper grants no role, case, appeal or shield access. Call it before
downstream action locks and immediately before short local work; multi-seat
composition still owes a common lock order. It commits nothing. A containing
savepoint rollback invalidates admission; later substantial waits or work need
a fresh check. Clock expiry and signing configuration cannot be row-locked.

Logout still deletes only the browser copy of the stateless cookie. Durable
revocation, current production grants, institutional identity qualification and
actual action-route adoption remain unfinished. Historical0001/0092 with
fictional grants will qualify only the selected local identity fixture. It does
not establish complete migrations, the full appeal workflow or a landing.

Two source reviewers approved candidate02. Database, existing-router and
malformed-input verification remain pending until the owned runtime is complete.

2026-09-18 continuation: the actual corrected suite now passes 13/13 methods;
the first run's test-expectation failure is preserved. Read `EVIDENCE.md` and
`AUDIT.json` for the exact scope, source bindings, cleanup and remaining limits.
This supersedes the pending-runtime sentence above, not the integration limits.

The final independent evidence audit is accepted in
`review-two/EVIDENCE-REVIEW.md`. No further operator runtime is needed without
a new finding. Product adoption and the listed wider obligations remain open.
