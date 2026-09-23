# Additive card-proof recovery

The prospective card proof path now recovers from invalid timestamps even when
all Merkle leaves already exist. With an explicit trusted CA, the worker examines
every current card proof; the producer verifies existing and new receipts against
the exact root and actual sequence range. A valid receipt suppresses signing.
Missing leaves can be filled against that receipt without inventing a new
checkpoint. Conflicting immutable leaves refuse before signing and after insertion.

The independent verifier considers every matching receipt rather than choosing
one by list order. Null, empty, malformed and foreign-authority tokens can coexist
with a valid replacement. Invalid-only evidence still refuses. Checkpoint structure,
canonical events, chain linkage, leaves, exact ranges, caller CA/head pins and
tenant coverage remain checked. Exact actual-range enforcement now also applies
to legacy exports, deliberately refusing mismatched ranges previously accepted.

The old receipts and issuance records remain intact. A new timestamp proves its
later anchoring; it does not validate an earlier failed timestamp. This ordinary
repair does not replace the architecture's separate restore/gap/supersession duties.
No schema or exporter change was needed. Without CA configuration, the historical
card-signing lane remains explicitly unverified; the new `card_verification`
metric reports that distinction.

Actual verification passed **37/37 verifier methods** and **38/38 PostgreSQL
methods**, without failures, errors or skips. The preserved verifier predecessor
passed the original 29 methods but produced 17 failed assertions and four errors
across seven new methods. Those are subtest observations, not 21 separate defects.
The candidate passes the unchanged 29 plus eight new independent methods.
The database run preserves the prior 24 methods and adds 14 independent cases.

The database cases exercise real staging/folding, card and tenant checkpoints,
file export/read, recovery and idle behavior. A second connection deliberately
inserts a conflicting leaf inside the signer callback: the producer refuses and
rolls back its own writes, retaining that conflict. This is a controlled schedule,
not simultaneous stress. Exact worker chain/beat functions run through a bounded
AST loader; unrelated beat operations are inert. No whole-worker claim follows.

The seven verifier bindings and 161 database bindings stayed exact. The same 125
historical/prospective SQL inputs applied. Worker 4334 at localhost:9835, the child
and temporary timestamp keys were cleaned. [Evidence](EVIDENCE.json),
[verifier transcript](candidate01-run/tests.txt), [database transcript](dbtest01/tests.txt),
[source review](review/REPORT.md) and [independent verifier review](verifier-tests/RUNTIME-EVIDENCE-REVIEW.md)
record the scope and results.

The complete platform remains unfinished. Production-scale anchoring cadence,
institutional push, two independent TSAs, LTV, restore-gap handling, real member API
composition, current migrations and external custody are not established here.
Revalidating every current card has a cost that still needs scale qualification.
Whole-tenant exports remain privileged and never become member-record projections.
All changes remain in `exchange/`; no parked package, oracle, landing or activation
was advanced. The next rights-workflow preparation must retain both anchored and
unanchored appeals, named human responsibility and protected content storage.

The [final producer/worker and DB evidence review](tests/FINAL-REVIEW.md)
independently confirms the paired source changes, all 38 method results, exact
source/schema bindings and recorded cleanup. No additional run was performed.
