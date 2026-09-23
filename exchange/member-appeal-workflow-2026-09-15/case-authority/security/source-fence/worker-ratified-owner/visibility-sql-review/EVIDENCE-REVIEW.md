# Independent visibility SQL outcome audit

**Bounded evidence acceptance: sqltest03 completed the reviewed SQL-only
contracts.** No discrepancy found between the frozen instrument, inputs and
recorded outcome. This is an audit of existing files, not a rerun or fresh
container inspection.

Exact evidence:

- Results: `c1b8dfe58e242d9379e4545ac3dc2e98ea869ed5d08e4283c64db01c14e46732`.
- Stdout: `2bd053b780e0ae6306535780c02cba8b8ef49ff64572636cbcfc424b15405a55`.
- Stderr: zero bytes, `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- Runner: `c54fe7fd1916e9ac5fd98f4090aa133666e85257ee2bc5d83185d00c7d79c390`.
- Manifest: `a87ca8f1672bcefbf38826d41bdd891b52b1c95ad4dc7a614008603d3d2fc30c`.
- Executed tests: `d75f31c4989780524be27c2e7443bfa05413bf4e5f19d116a60716e865cba7dc`.

Read both streams and the complete parsed result record. Independent stdlib
checks matched all 151 current file bindings and all 133 applied setup paths in
their exact manifest order. Stdout's nonempty lines are precisely the 13 expected
markers, in order, also matching both result arrays. The frozen test script
contains 27 substantive assertion inserts and the final inventory assertion:
28 total. The final marker, psql exit 0 and NOT NULL/CHECK-backed inventory
support completion of those assertions, not 28 separately reported test methods.
Generated tests still equal v2 contracts plus the unchanged extracted query
prelude (`5f1bb42201a62a0b2e16e12f8deda1d3fba99ddd243c12ea8d24740928debcd9`).

The record reports 15.680229124962352 seconds, successful preflight, no
interruption, complete empty drift and owned worker 4345 absent. No run,
cleanup or drift error is recorded. Runner/image/network-none/no-host-port
identities agree with READINESS-v2.md. Absence is the reviewed runner's cleanup
observation; this reviewer did not contact Docker.

History remains intact: sqltest01 has zero applied SQL and a Docker socket
permission denial; sqltest02 applied the same setup, reached four markers and
failed the actual 0101 reconciliation constraint. Its corrected fixture is
explicitly v2, not a rewritten prior pass.

The query evidence includes important negative conclusions. Removing raw staging
exposes the prior claim, and moving completed staging leaves the original card
without that deferral. These are reproduced retention/reclassification
insufficiencies, not repaired safety properties. Serial source changes are not
concurrency evidence. This result does not qualify Python parameter/return
handling, actual spine_app/authentication, owner registry, source fences, atomic
route/draft/retry, ratification/fold/proof producers, full worker or landing.
The prior six-method atomic-tail and seven-method adapter suites remain
unexecuted; none is promoted by these SQL results.
