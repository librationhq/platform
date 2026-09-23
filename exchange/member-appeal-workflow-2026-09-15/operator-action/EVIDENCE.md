# Operator identity admission — actual local evidence, 2026-09-18

Candidate02 passed the corrected 13-method suite against actual PostgreSQL:
zero failures, errors or skips; 5.570 seconds of tests, 7.858 seconds total.
This is prospective T0/off-cliff identity preparation under `exchange/`, not
product integration, a full-platform gate or a landing approval.

The tests use actual HMAC cookies, directory rows, non-bypass tenant isolation,
PostgreSQL-confirmed blocking and an in-process FastAPI session router. They
exercise both disable/admission orders, expiry while waiting, savepoint release
and rollback, independent operator progress, preserved caller transactions,
database-error propagation, uniform credential refusals, valid brace-spelled
tenant compatibility, parser/flow behavior and login/whoami/logout. Logout's
copied-token limitation is explicitly asserted, not described as revocation.

The first run remains failed evidence: 12 passes and one erroneous expected-
identity assertion. Root changed exactly that assertion to compare the second
operator with its own fixture; candidate code was unchanged. The independent
reviewer confirmed the failure cause and the complete test/manifest/runner
delta before the corrected run. See `tests02/expectation.patch` and
`review-two/EXPECTATION-CURE-REVIEW.md`. Candidate01's earlier tenant-format
finding and both source reviews of its candidate02 cure also remain preserved.

Both runs separately reproduced the captured predecessor's non-ASCII encoding
exception and acceptance of correctly fixture-signed NaN/+Infinity expiry.
Those observations are outside the test count and establish neither forged
signatures nor an active authenticated seat. The repaired verifier rejects
those inputs; signing, ordinary TTL and cookie format remain unchanged.

Root read the complete new sources before execution, inspected all actual
outputs, and compared all 15 current input hashes, ten loaded imports and
three ordered SQL inputs. `AUDIT.json` binds the exact evidence. The SQL is
historical 0001/0092 plus fictional grants, not complete current migrations.
The child terminal contains only a Starlette/httpx deprecation warning.
No package was installed or changed. Both terminal sessions ended and were
consumed; the owned worker, child and scratch were cleaned up.

Limits remain explicit: signing-key changes during a wait and tenant UUID
letter-case variation were not exercised. The brace case is meaningful; the
numeric tenant's uppercase case is not. Identity admission grants no case,
role or shield power. It is admission-time validation, requiring rechecks after
later substantial waits or containing-savepoint rollback. Production privileges,
institutional identity, durable logout revocation, multi-seat/downstream writer
ordering and action-route adoption remain unqualified. The complete appeal
workflow and full platform remain unfinished. Independent final evidence audit
is the next check; no additional runtime is warranted without a new finding.
