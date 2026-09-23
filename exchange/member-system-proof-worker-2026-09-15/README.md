# Tenant proof in the worker chain

The prospective worker now folds events, anchors cards, and checkpoints the
observed tenant head when a signer and explicit trusted CA are supplied. This
extends the earlier proof component to the worker's chain step, including
card-less member-access events. All implementation remains under `exchange/`.

The checkpointer verifies both existing and new receipts against the supplied CA.
An unchanged verified head makes no new signing request. Invalid historical
receipts remain immutable and allow an additive valid replacement; the existing
exporter and independent verifier can use that replacement. Empty tenants sign
nothing. An inconsistent sequencer refuses, and the worker checks tenant context
before folding. Signer failure leaves folded events available for a later retry.

The candidate preserves the separate legacy card lane. `tenant_anchored` counts
new tenant receipts, while `tenant_anchoring` reports configuration. Absent CA
turns off the tenant lane only; it does not turn off a configured card signer.
The CLI still supplies neither a production signer nor trust material.

The actual local PostgreSQL run passed **24/24 methods**, with no failures,
errors or skips: 14 independent worker contracts and 10 previous proof contracts
adapted only for the assigned port and explicit CA argument. Tests cover real
staging → public fold → checkpoint → file export/read → independently pinned
verification, mixed cards/system events, receipt repair, trust changes, cadence,
wrong-tenant refusal, and existing schema/isolation requirements. Exact `beat`
control flow also passed its CA through and reported a chain failure while later
operations continued; all unrelated operations were explicitly inert in those
two tests. This is not a whole-worker qualification.

The run used the prior historical 0001–0123 schema plus the unchanged prospective
tenant-checkpoint schema and fictional grants. All 152 file bindings, 15 imports
and 125 SQL inputs remained exact. Worker 4333 at localhost:9834, the child and
temporary TSA key material were cleaned. Two independent bounded source reviews
found no blocking issue. See [evidence](EVIDENCE.json), [test output](workertest01/tests.txt),
[first review](review/REPORT.md) and [second review](assessment/SOURCE-REVIEW.md).

Remaining work is explicit. The inherited per-card leaf-presence test can still
suppress repair of an invalid card timestamp; that is the next proof dependency
to resolve. Concurrent workers or a crash after signing can still cause duplicate
TSA requests. Nonempty malformed caller CA data can cause a failed signing
attempt, so this does not qualify production trust configuration. Whole-tenant
exports remain privileged, never member projections; inherited event-ID metadata
is not authenticated by the chain format. Actual member API composition, current
migrations, production TSA/custody and full-platform acceptance remain separate.
No oracle, landing, parked package or activation was advanced.

A [separate post-run evidence review](review/FINAL-EVIDENCE.md) confirms the
24 method results, exact bindings, applied SQL and recorded cleanup. It did not
rerun the tests or expand the qualification scope.
