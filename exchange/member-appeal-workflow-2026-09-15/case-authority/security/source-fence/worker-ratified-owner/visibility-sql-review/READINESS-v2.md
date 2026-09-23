# Independent v2 SQL-only readiness

**Approved for one root-owned SQL-only rerun.** This narrow successor corrects
the actual fixture omission exposed after the original source review; neither
that review nor the failed run establishes complete query acceptance.

Read full migration 0101 (`e0abea1ed745d4f62acf865638225db7758beef0102e8dae3f4cc2dce0364107`),
the exact contracts/runner patches, extraction successor and recorded failure.
`sqltest02/results.json` binds to
`ef45b8b071390986e7242601eae1ae9327f98ba848c651b1c48fb0d335db08e5`:
133 inputs applied, four markers, psql 3, 15.619460958987474 seconds, complete
empty drift and owned worker absent. Stderr names the real
`staging_quarantine_reconciled_together` constraint, not a candidate query error.

0101 requires the timestamp, nonblank reconciled_by and nonblank reconciled_reason
together. V2 supplies precisely those two fictional attribution values plus an
explanatory comment. It changes no guard, query, assertion or authority. The
values satisfy the actual TEXT/nonblank constraint; this is not evidence of a
witnessed human reconciliation or withdrawal.

Exact reviewed successor bindings:

- Contracts: `1553b50c4d717eefcea011cf969a3d03380e957db3ba8bdf2f3eb8a1e3fcc456`.
- Generated tests: `d75f31c4989780524be27c2e7443bfa05413bf4e5f19d116a60716e865cba7dc`.
- Extraction: `e0bea8ab3d11bf2af7011f82780510dd515e56d96f99dfb526e1456aded9507a`.
- Manifest: `a87ca8f1672bcefbf38826d41bdd891b52b1c95ad4dc7a614008603d3d2fc30c`.
- Runner: `c54fe7fd1916e9ac5fd98f4090aa133666e85257ee2bc5d83185d00c7d79c390`.

Independent stdlib file/text/hash checks matched all 151 bindings, the unchanged
133 setup inputs, 13 ordered markers and 28 assertions. Query prelude and both
extraction records are unchanged. Generated tests equal the new contracts with
that exact prelude inserted. Both successor patches reconstruct exactly.
Runner changes only the manifest digest and filename in preflight/final drift;
worker 4345 ownership, cached image, network isolation, bounds and label-checked
cleanup remain as reviewed in READINESS.md.

No runtime/import/SQL/container action by this reviewer. All original evidence
is preserved. Original SQL-only limitations, including retention/reclassification
insufficiencies and separate Python/concurrency/atomic-tail obligations, remain.
